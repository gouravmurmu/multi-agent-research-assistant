# app/__init__.py

# Expose RAG components
from .rag.chunker import chunk_text
from .rag.embedder import OpenAIEmbedder
from .rag.vector_store import VectorStore
from .rag.retriever import Retriever

# Expose Agents
from .agents.fetch_agent import FetchAgent
from .agents.summarize_agent import SummarizeAgent
from .agents.report_agent import ReportAgent
from .agents.slides_agent import SlidesAgent

# Expose ResearchPipeline
from .workflows.research_pipeline import ResearchPipeline

# Optional: define __all__ for cleaner `from app import *` usage
__all__ = [
    "chunk_text",
    "OpenAIEmbedder",
    "VectorStore",
    "Retriever",
    "FetchAgent",
    "SummarizeAgent",
    "ReportAgent",
    "SlidesAgent",
    "ResearchPipeline",
]
