"""
Tests for RAG retrieval system.
"""
import pytest
from app.rag.retriever import retrieve, build_index, documents, knowledge_base_items


def test_rag_retrieval_has_knowledge_base():
    """Test that RAG system has a knowledge base."""
    assert len(documents) > 0
    assert len(knowledge_base_items) > 0
    assert len(documents) == len(knowledge_base_items)


def test_rag_retrieval_knowledge_base_content():
    """Test that knowledge base contains expected topics."""
    topics = [item["topic"] for item in knowledge_base_items]
    
    assert "machine learning" in topics
    assert "overfitting" in topics
    assert "python" in topics


def test_rag_retrieval_empty_query():
    """Test RAG retrieval with empty query."""
    result = retrieve("")
    
    assert result == "No relevant content found"


def test_rag_retrieval_irrelevant_query():
    """Test RAG retrieval with completely irrelevant query."""
    result = retrieve("quantum physics black holes")
    
    # Should either return no content or something generic
    assert isinstance(result, str)


def test_rag_retrieval_documents_format():
    """Test that documents are properly formatted."""
    for doc in documents:
        assert isinstance(doc, str)
        assert ":" in doc  # Format is "topic: content"
        assert len(doc) > 0
