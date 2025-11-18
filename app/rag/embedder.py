import os
import logging
import time
import random
import hashlib
import json
import redis
from datetime import datetime
from openai import OpenAI
from typing import List, Dict


logger = logging.getLogger(__name__)


def _sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


class OpenAIEmbedder:
    def __init__(self, api_key: str = None, model: str = None):
        api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=api_key) if api_key else None
        self.model = model or os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')
        self.api_key = api_key
        # Redis connection for multi-instance safe cache
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
        try:
            self.redis = redis.from_url(redis_url, socket_connect_timeout=5)
            # test connection
            self.redis.ping()
        except Exception:
            logger.exception('Failed to connect to Redis at %s; falling back to no cache', redis_url)
            self.redis = None
        # state flags for callers/UI to inspect
        self.used_fallback = False
        self.last_fallback_reason: str = ""

    def _save_to_cache(self, key: str, embedding: List[float], degraded: bool = False):
        if not self.redis:
            return
        try:
            payload = {
                'embedding': embedding,
                'degraded': 1 if degraded else 0,
                'created_at': datetime.now().isoformat(),
            }
            # store JSON string
            self.redis.set(key, json.dumps(payload))
        except Exception:
            logger.exception('Failed to write embedding to redis cache')

    def _read_from_cache(self, key: str):
        if not self.redis:
            return None
        try:
            raw = self.redis.get(key)
            if not raw:
                return None
            data = json.loads(raw)
            return data
        except Exception:
            logger.exception('Failed to read embedding from redis cache')
            return None

    def _call_embeddings_with_retry(self, inputs: List[str], max_retries: int = 3, backoff_base: float = 1.0) -> List[List[float]]:
        # Read retry/backoff policy from environment so we can tune in prod
        env_max_retries = int(os.getenv('EMBEDDING_MAX_RETRIES', max_retries))
        backoff_base = float(os.getenv('EMBEDDING_BACKOFF_BASE', backoff_base))
        backoff_max = float(os.getenv('EMBEDDING_BACKOFF_MAX', 10.0))

        attempt = 0
        while True:
            try:
                resp = self.client.embeddings.create(input=inputs, model=self.model)
                return [d.embedding for d in resp.data]
            except Exception as e:
                attempt += 1
                err = str(e)
                logger.warning("Embedding attempt %d failed: %s", attempt, err)
                # If we've exhausted retries, raise
                if attempt >= env_max_retries:
                    logger.error("Exceeded max embedding retries (%d)", env_max_retries)
                    raise
                # If it's likely transient (429/rate limit/quota), wait and retry with jittered exponential backoff
                if '429' in err or 'rate limit' in err.lower() or 'quota' in err.lower():
                    sleep_time = min(backoff_max, backoff_base * (2 ** (attempt - 1)))
                    # add jitter
                    sleep_time = sleep_time * (0.5 + random.random() / 1.0)
                    logger.info("Retrying embeddings in %.2fs (attempt %d/%d)", sleep_time, attempt, env_max_retries)
                    time.sleep(sleep_time)
                    continue
                # For other errors, re-raise immediately
                raise

    def embed(self, texts: List[str], batch_size: int = None) -> List[List[float]]:
        """Embed a list of texts with caching, chunking, retries and graceful fallback.

        Returns list of embeddings in same order as input texts.
        """
        if not texts:
            return []

        dim = int(os.getenv('FAISS_DIM', 1536))
        batch_size = batch_size or int(os.getenv('EMBEDDING_BATCH_SIZE', 32))

        # Reset fallback state
        self.used_fallback = False
        self.last_fallback_reason = ""

        # For tests or missing API key, return deterministic stubs
        if not self.api_key or self.api_key.strip().lower() == 'test':
            return [[0.0] * dim for _ in texts]

        results: List[List[float]] = [None] * len(texts)
        to_call_map: Dict[str, list] = {}  # key -> list of indices

        # First, try to fetch from cache
        degraded_ttl = int(os.getenv('EMBEDDING_DEGRADED_TTL', 3600))
        for i, t in enumerate(texts):
            key = _sha256_hex(t)
            cached = self._read_from_cache(key)
            if cached is None:
                to_call_map.setdefault(key, []).append((i, t))
                continue

            # If cache has degraded flag, check TTL: if recent, use degraded embedding; otherwise re-fetch
            if isinstance(cached, dict) and cached.get('degraded'):
                try:
                    created = cached.get('created_at')
                    if created:
                        created_dt = datetime.fromisoformat(created)
                        age = (datetime.now() - created_dt).total_seconds()
                    else:
                        age = float('inf')
                except Exception:
                    age = float('inf')

                if age <= degraded_ttl:
                    # Use degraded cached embedding (still a fallback)
                    results[i] = cached.get('embedding')
                    self.used_fallback = True
                    self.last_fallback_reason = 'cached_degraded'
                else:
                    # expired degraded cache -> try to re-fetch
                    to_call_map.setdefault(key, []).append((i, t))
            else:
                # normal cached embedding
                results[i] = cached.get('embedding') if isinstance(cached, dict) else cached

        # Prepare batches of texts that need to be requested
        keys_and_texts = []
        index_map = []  # parallel arrays mapping position
        for key, items in to_call_map.items():
            for idx, txt in items:
                keys_and_texts.append((key, txt))
                index_map.append(idx)

        # chunk and call
        try:
            for start in range(0, len(keys_and_texts), batch_size):
                batch = keys_and_texts[start:start + batch_size]
                batch_texts = [t for (_k, t) in batch]
                # attempt to get embeddings for batch with retry/backoff
                try:
                    batch_embeddings = self._call_embeddings_with_retry(batch_texts)
                except Exception as e:
                    # On repeated failure, treat as fallback for these items but DO NOT cache stub embeddings
                    self.used_fallback = True
                    reason = str(e)
                    self.last_fallback_reason = reason
                    logger.exception("Batch embedding failed after retries: %s", reason)
                    # fill remaining requested embeddings with stub (do NOT write to cache)
                    for j in range(len(batch)):
                        idx = index_map[start + j]
                        results[idx] = [0.0] * dim
                    # continue to next batch (which will also fallback)
                    continue

                # store embeddings back to results and cache
                for j, emb in enumerate(batch_embeddings):
                    key = _sha256_hex(batch[j][1])
                    idx = index_map[start + j]
                    results[idx] = emb
                    # cache embedding
                    try:
                        self._save_to_cache(key, emb)
                    except Exception:
                        logger.exception("Failed to cache embedding for key %s", key)

        except Exception as outer_e:
            # If anything unexpected occurs, set fallback and return stubs for any unset
            logger.exception("Unexpected error during embedding: %s", outer_e)
            self.used_fallback = True
            self.last_fallback_reason = str(outer_e)
            for i, r in enumerate(results):
                if r is None:
                    results[i] = [0.0] * dim

        # Any remaining None entries (shouldn't happen) -> fill with stubs
        for i, r in enumerate(results):
            if r is None:
                results[i] = [0.0] * dim

        return results
