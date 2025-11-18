import os
from typing import Optional
from openai import OpenAI
import logging

logger = logging.getLogger(__name__)


class SummarizeAgent:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the summarization agent.
        Args:
            api_key (Optional[str]): OpenAI API key. If None, it reads from environment variable 'OPENAI_API_KEY'.
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None
        self.chat_model = os.getenv('CHAT_MODEL', 'gpt-4o-mini')
        # flags for callers/UI
        self.used_fallback = False
        self.last_fallback_reason = ""

    def run(self, paper_text: str) -> str:
        """
        Generate a structured summary for the given paper text.

        Args:
            paper_text (str): The text of the paper to summarize.

        Returns:
            str: Structured summary in markdown format. If API key is missing or 'test', returns a canned summary.
        """
        if not paper_text:
            return "[No summary available]"

        # Return a canned summary if API key is missing or set to 'test'
        if not self.api_key or self.api_key.strip().lower() == "test":
            return (
                "**Title:** [stub]\n\n"
                "**Summary:** This is a canned summary for local testing.\n\n"
                "**Contributions:**\n"
                "- Contribution 1\n"
                "- Contribution 2\n"
                "- Contribution 3\n\n"
                "**Limitations:**\n"
                "- Limitation 1\n"
                "- Limitation 2"
            )

        # Construct the prompt for the model
        prompt = (
            "You are an academic assistant. "
            "Extract and return in the following format:\n"
            "**Title:** [title]\n"
            "**Summary:** [2-3 sentence summary]\n"
            "**Contributions:**\n"
            "- [contribution 1]\n"
            "- [contribution 2]\n"
            "- [contribution 3]\n"
            "**Limitations:**\n"
            "- [limitation 1]\n"
            "- [limitation 2]\n\n"
            f"Paper text: {paper_text[:6000]}\n"
            "Answer in markdown."
        )

        # reset flags
        self.used_fallback = False
        self.last_fallback_reason = ""
        try:
            if not self.client:
                logger.warning("OpenAI client not configured, returning canned summary")
                self.used_fallback = True
                self.last_fallback_reason = "no_api_key"
                return self._canned_summary()

            resp = self.client.chat.completions.create(
                model=self.chat_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
                temperature=0.1
            )
            return resp.choices[0].message.content
        except Exception as e:
            err = str(e)
            logger.exception("Summarization failed: %s", err)
            # Detect quota/rate-limit errors and fall back to canned summary
            if 'insufficient_quota' in err or 'quota' in err.lower() or '429' in err or 'rate limit' in err.lower():
                logger.warning("OpenAI quota/rate-limit detected; returning canned summary")
                self.used_fallback = True
                self.last_fallback_reason = err
                return self._canned_summary(note="(Returned canned summary due to OpenAI quota/rate limit)")
            return f"[Error summarizing: {e}]"

    def _canned_summary(self, note: str = None) -> str:
        base = (
            "**Title:** [stub]\n\n"
            "**Summary:** This is a canned summary for local testing.\n\n"
            "**Contributions:**\n"
            "- Contribution 1\n"
            "- Contribution 2\n"
            "- Contribution 3\n\n"
            "**Limitations:**\n"
            "- Limitation 1\n"
            "- Limitation 2"
        )
        if note:
            return f"{base}\n\n> {note}"
        return base
