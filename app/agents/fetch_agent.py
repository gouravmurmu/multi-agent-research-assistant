from typing import List
from app.mcp_tools.arxiv_tool import ArxivTool


class FetchAgent:
    """Fetches paper metadata and summaries from multiple sources."""
    def __init__(self, sources: List[str] = None):
        self.sources = sources or ["arxiv"]
        self.arxiv_tool = ArxivTool(max_results=3)

    def fetch(self, query: str, max_results: int = 3):
        """Alias for run() to match pipeline expectations"""
        return self.run(query, max_results)

    def run(self, query: str, max_results: int = 3):
        results = []
        if "arxiv" in self.sources:
            try:
                arxiv_results = self.arxiv_tool.fetch(query)
                results.extend(arxiv_results)
            except Exception as e:
                print(f"Error fetching from ArXiv: {e}")
        
        # dedupe by link/title
        seen = set()
        deduped = []
        for r in results:
            key = (r.get('link') or r.get('title'))
            if key and key not in seen:
                deduped.append(r)
                seen.add(key)
        return deduped