from typing import List, Dict
from app.rag.chunker import chunk_text
from app.rag.embedder import OpenAIEmbedder
from app.rag.vector_store import VectorStore
from app.rag.retriever import Retriever
from app.agents.summarize_agent import SummarizeAgent
from app.agents.report_agent import ReportAgent
from app.agents.slides_agent import SlidesAgent
from app.agents.fetch_agent import FetchAgent


class ResearchPipeline:
    def __init__(self, embedding_model: str = None, embedding_dim: int = 1536):
        # Initialize core RAG components
        self.embedder = OpenAIEmbedder(model=embedding_model)
        self.vector_store = VectorStore(dim=embedding_dim)
        self.retriever = Retriever(self.embedder, self.vector_store)

        # Initialize agents
        self.fetch_agent = FetchAgent()
        self.summarize_agent = SummarizeAgent()
        self.report_agent = ReportAgent()
        self.slides_agent = SlidesAgent()

    def ingest_papers(self, papers: List[Dict]):
        """
        Ingest raw papers into the RAG pipeline:
        1. Chunk the papers
        2. Index chunks in the vector store
        """
        docs = []
        for paper in papers:
            text = paper.get("content") or paper.get("abstract") or ""
            if not text.strip():
                continue
            chunks = chunk_text(text)
            docs.append({"id": paper.get("id"), "chunks": chunks})

        # Index all chunks into vector store
        self.retriever.index_documents(docs)

    def query(self, query_text: str, top_k: int = 5) -> List[str]:
        """
        Retrieve top_k most relevant chunks for a query
        """
        return self.retriever.retrieve(query_text, top_k=top_k)

    def summarize_query(self, query_text: str, top_k: int = 5) -> str:
        """
        Retrieve relevant chunks and generate a summary using the summarize agent
        """
        relevant_chunks = self.query(query_text, top_k)
        summary = self.summarize_agent.run(" ".join(relevant_chunks))
        return summary

    def generate_report(self, query_text: str, top_k: int = 5) -> str:
        """
        Generate a structured report for a query
        """
        relevant_chunks = self.query(query_text, top_k)
        report = self.report_agent.run(" ".join(relevant_chunks))
        return report

    def generate_slides(self, query_text: str, top_k: int = 5) -> List[str]:
        """
        Generate slide content for a query
        """
        relevant_chunks = self.query(query_text, top_k)
        slides = self.slides_agent.run(" ".join(relevant_chunks))
        return slides

    def fetch_and_process(self, query: str) -> str:
        """
        Fetch papers using FetchAgent, ingest, and return a summary
        """
        papers = self.fetch_agent.run(query)
        if not papers:
            return "No papers found for the given query."
        self.ingest_papers(papers)
        return self.summarize_query(query)


# Example usage
if __name__ == "__main__":
    pipeline = ResearchPipeline()
    query = "Deep Learning in Medical Imaging"
    summary = pipeline.fetch_and_process(query)
    print("Summary:\n", summary)

