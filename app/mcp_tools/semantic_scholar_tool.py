import requests
from typing import List, Dict

class SemanticScholarTool:
    BASE_URL = "https://api.semanticscholar.org/graph/v1/paper/search"

    def __init__(self, max_results: int = 5):
        self.max_results = max_results

    def fetch(self, query: str) -> List[Dict]:
        """
        Fetch papers from Semantic Scholar based on a query.
        Returns a list of dictionaries with keys: id, title, abstract, authors, year, and content.
        """
        params = {
            "query": query,
            "limit": self.max_results,
            "fields": "title,abstract,authors,year,url"
        }
        response = requests.get(self.BASE_URL, params=params)
        if response.status_code != 200:
            raise Exception(f"Semantic Scholar API request failed with status code {response.status_code}")

        data = response.json()
        papers = []
        for paper in data.get("data", []):
            authors = [author.get("name") for author in paper.get("authors", [])]
            papers.append({
                "id": paper.get("paperId"),
                "title": paper.get("title"),
                "summary": paper.get("abstract") or "",
                "authors": authors,
                "published": str(paper.get("year")),
                "content": paper.get("abstract") or ""
            })
        return papers


# Example usage
if __name__ == "__main__":
    tool = SemanticScholarTool(max_results=3)
    papers = tool.fetch("deep learning medical imaging")
    for p in papers:
        print(f"Title: {p['title']}")
        print(f"Authors: {', '.join(p['authors'])}")
        print(f"Year: {p['published']}")
        print(f"Summary: {p['summary'][:200]}...\n")
