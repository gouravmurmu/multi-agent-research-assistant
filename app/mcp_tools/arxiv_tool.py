import requests
import xml.etree.ElementTree as ET
from typing import List, Dict

class ArxivTool:
    BASE_URL = "http://export.arxiv.org/api/query"

    def __init__(self, max_results: int = 5):
        self.max_results = max_results

    def fetch(self, query: str) -> List[Dict]:
        """
        Fetch papers from ArXiv based on a query.
        Returns a list of dictionaries with keys: id, title, summary, authors, and published date.
        """
        params = {
            "search_query": query,
            "start": 0,
            "max_results": self.max_results
        }
        response = requests.get(self.BASE_URL, params=params)
        if response.status_code != 200:
            raise Exception(f"ArXiv API request failed with status code {response.status_code}")

        papers = []
        root = ET.fromstring(response.content)
        for entry in root.findall("{http://www.w3.org/2005/Atom}entry"):
            paper_id = entry.find("{http://www.w3.org/2005/Atom}id").text
            title = entry.find("{http://www.w3.org/2005/Atom}title").text.strip()
            summary = entry.find("{http://www.w3.org/2005/Atom}summary").text.strip()
            published = entry.find("{http://www.w3.org/2005/Atom}published").text
            authors = [author.find("{http://www.w3.org/2005/Atom}name").text
                       for author in entry.findall("{http://www.w3.org/2005/Atom}author")]
            papers.append({
                "id": paper_id,
                "title": title,
                "summary": summary,
                "authors": authors,
                "published": published,
                "content": summary  # use summary as content for ingestion
            })
        return papers


# Example usage
if __name__ == "__main__":
    tool = ArxivTool(max_results=3)
    papers = tool.fetch("machine learning")
    for p in papers:
        print(f"Title: {p['title']}")
        print(f"Authors: {', '.join(p['authors'])}")
        print(f"Published: {p['published']}")
        print(f"Summary: {p['summary'][:200]}...\n")
