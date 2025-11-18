#!/usr/bin/env python3
"""
Test script to verify real embeddings and summaries are used with OpenAI API.
Run this to confirm the system is working with a billing-enabled key.
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)

def test_openai_api_key():
    """Test if API key is valid and has quota."""
    logger.info("=" * 60)
    logger.info("TEST 1: OpenAI API Key Validation")
    logger.info("=" * 60)
    
    from openai import OpenAI
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        logger.error("❌ OPENAI_API_KEY not found in .env file")
        return False
    
    logger.info(f"API Key: {api_key[:20]}...{api_key[-10:]}")
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Test with a simple embedding call
        logger.info("Testing embeddings.create() with small test...")
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input="test"
        )
        
        if response.data and len(response.data[0].embedding) > 0:
            logger.info(f"✅ Embeddings working! Generated embedding of dimension {len(response.data[0].embedding)}")
            logger.info(f"   First 5 values: {response.data[0].embedding[:5]}")
            return True
        else:
            logger.error("❌ Embedding call succeeded but returned empty")
            return False
            
    except Exception as e:
        logger.error(f"❌ Embedding test failed: {type(e).__name__}: {e}")
        return False


def test_summarize():
    """Test if real summaries can be generated."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Summarize Agent (Chat Completions)")
    logger.info("=" * 60)
    
    from app.agents.summarize_agent import SummarizeAgent
    
    try:
        agent = SummarizeAgent()
        
        sample_text = """
        This paper presents a novel approach to retrieval-augmented generation (RAG) using 
        advanced transformer architectures. We demonstrate that by combining semantic search 
        with large language models, we can achieve significant improvements in accuracy and 
        latency compared to traditional methods. Our experiments show a 25% improvement in 
        F1 scores across multiple benchmarks.
        """
        
        logger.info("Calling SummarizeAgent.run() with sample text...")
        result = agent.run(sample_text)
        
        logger.info(f"Summary Generated:\n{result}")
        logger.info(f"Used Fallback: {agent.used_fallback}")
        logger.info(f"Fallback Reason: {agent.last_fallback_reason}")
        
        if agent.used_fallback:
            logger.warning("⚠️  Fallback was used (no real API quota available)")
            return False
        else:
            logger.info("✅ Real summary generated successfully!")
            return True
            
    except Exception as e:
        logger.error(f"❌ Summarize test failed: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_embedder():
    """Test if real embeddings can be generated."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Embedder (Real vs Fallback)")
    logger.info("=" * 60)
    
    from app.rag.embedder import OpenAIEmbedder
    
    try:
        embedder = OpenAIEmbedder()
        
        test_texts = [
            "Retrieval-augmented generation improves LLM accuracy",
            "Vector databases enable semantic search at scale"
        ]
        
        logger.info(f"Generating embeddings for {len(test_texts)} texts...")
        embeddings = embedder.embed(test_texts)
        
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        for i, (text, emb) in enumerate(zip(test_texts, embeddings)):
            is_stub = all(v == 0.0 for v in emb)
            logger.info(f"\nText {i+1}: '{text[:50]}...'")
            logger.info(f"  Embedding dimension: {len(emb)}")
            logger.info(f"  First 5 values: {emb[:5]}")
            logger.info(f"  Is stub embedding (all zeros): {is_stub}")
        
        logger.info(f"\nEmbedder State:")
        logger.info(f"  Used fallback: {embedder.used_fallback}")
        logger.info(f"  Last fallback reason: {embedder.last_fallback_reason}")
        
        # Check if any embeddings are real (non-zero)
        is_real = any(not all(v == 0.0 for v in emb) for emb in embeddings)
        
        if is_real and not embedder.used_fallback:
            logger.info("✅ Real embeddings generated successfully!")
            return True
        elif embedder.used_fallback:
            logger.warning("⚠️  Fallback embeddings used (no real API quota available)")
            return False
        else:
            logger.warning("⚠️  Embeddings appear to be zeros")
            return False
            
    except Exception as e:
        logger.error(f"❌ Embedder test failed: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_redis_cache():
    """Test if Redis cache is working."""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: Redis Cache Status")
    logger.info("=" * 60)
    
    try:
        import redis
        redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
        r = redis.from_url(redis_url, socket_connect_timeout=5)
        r.ping()
        
        # Get stats
        info = r.info()
        logger.info(f"✅ Redis is connected at {redis_url}")
        logger.info(f"  Redis version: {info.get('redis_version', 'unknown')}")
        logger.info(f"  Used memory: {info.get('used_memory_human', 'unknown')}")
        logger.info(f"  Connected clients: {info.get('connected_clients', 'unknown')}")
        
        return True
        
    except Exception as e:
        logger.warning(f"⚠️  Redis not available: {e}")
        logger.warning("   (System will work without cache, but performance may be reduced)")
        return False


def main():
    """Run all tests."""
    logger.info("\n" + "=" * 70)
    logger.info("REAL DATA VALIDATION TEST SUITE")
    logger.info("=" * 70)
    logger.info(f"Working directory: {os.getcwd()}")
    logger.info(f"Python: {sys.version.split()[0]}")
    
    results = {}
    
    # Add project root to path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    
    results['api_key'] = test_openai_api_key()
    results['redis'] = test_redis_cache()
    results['embedder'] = test_embedder()
    results['summarizer'] = test_summarize()
    
    # Summary
    logger.info("\n" + "=" * 70)
    logger.info("SUMMARY")
    logger.info("=" * 70)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        logger.info(f"{test_name.upper():20} {status}")
    
    all_passed = all(results.values())
    
    logger.info("\n" + "=" * 70)
    if all_passed:
        logger.info("✅ ALL TESTS PASSED - System is using REAL embeddings and summaries!")
    else:
        logger.info("⚠️  Some tests failed - Check output above for details")
        logger.info("   If embedder/summarizer show fallback, API quota may be insufficient")
    logger.info("=" * 70 + "\n")
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
