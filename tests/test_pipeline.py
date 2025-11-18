import pytest
from app.rag.chunker import chunk_text
from app.agents.summarize_agent import SummarizeAgent
from app.agents.fetch_agent import FetchAgent

def test_chunk_text_basic():
    text = "Hello world. This is a test. Short sentence. Another one."
    chunks = chunk_text(text, size=20)
    assert len(chunks) >= 2
    for c in chunks:
        assert len(c) <= 30  # allow small overshoot due to sentence split

def test_summarize_agent_stub():
    agent = SummarizeAgent(api_key="test")
    sample_text = "This is a sample abstract about AI research."
    summary = agent.run(sample_text)
    assert "Contribution" in summary or "stub" in summary

def test_fetch_agent_stub():
    agent = FetchAgent(sources=[])
    results = agent.run("graph neural networks")
    # No sources, should return empty list
    assert isinstance(results, list)
    assert len(results) == 0

if __name__ == "__main__":
    pytest.main()
