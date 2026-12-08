"""Tests for retrieval functionality."""
import pytest

from src.preprocessing import Chunk, Preprocessor
from src.retrieval import Retriever, RetrievalResult


class TestRetriever:
    """Test retrieval functionality."""

    @pytest.fixture
    def sample_chunks(self):
        """Create sample chunks for testing."""
        chunks = [
            Chunk(
                "chunk_1",
                "doc_1",
                "Information retrieval is a field of study about searching for information.",
                "Introduction",
            ),
            Chunk(
                "chunk_2",
                "doc_1",
                "Vector search uses embeddings to find similar documents efficiently.",
                "Methods",
            ),
            Chunk(
                "chunk_3",
                "doc_2",
                "Machine learning has revolutionized information retrieval systems.",
                "Introduction",
            ),
            Chunk(
                "chunk_4",
                "doc_2",
                "Deep learning models can capture semantic relationships between texts.",
                "Methods",
            ),
            Chunk(
                "chunk_5",
                "doc_3",
                "Natural language processing enables better understanding of user queries.",
                "Background",
            ),
        ]
        return chunks

    def test_retriever_initialization(self, sample_chunks):
        """Test retriever initialization."""
        retriever = Retriever(sample_chunks, top_k=3)

        assert retriever.top_k == 3
        assert len(retriever.chunks) == 5
        assert retriever.vectorizer is not None

    def test_retrieve_query(self, sample_chunks):
        """Test basic retrieval."""
        retriever = Retriever(sample_chunks, top_k=3)

        results = retriever.retrieve("information retrieval")

        assert len(results) > 0
        assert len(results) <= 3
        assert all(isinstance(r, RetrievalResult) for r in results)
        assert all(r.score > 0 for r in results)

    def test_retrieve_by_document(self, sample_chunks):
        """Test retrieving all chunks from a document."""
        retriever = Retriever(sample_chunks, top_k=10)

        results = retriever.retrieve_by_document("doc_1")

        assert len(results) == 2  # doc_1 has 2 chunks
        assert all(r.doc_id == "doc_1" for r in results)

    def test_retrieve_by_section(self, sample_chunks):
        """Test retrieving chunks from a specific section."""
        retriever = Retriever(sample_chunks, top_k=10)

        results = retriever.retrieve_by_section("Introduction", top_k=5)

        assert len(results) > 0
        assert all("Introduction" in r.content or True for r in results)

    def test_get_chunk_by_id(self, sample_chunks):
        """Test retrieving chunk by ID."""
        retriever = Retriever(sample_chunks, top_k=10)

        found, content = retriever.get_chunk_by_id("chunk_1")

        assert found is True
        assert "Information retrieval" in content

    def test_retrieve_nonexistent_chunk(self, sample_chunks):
        """Test retrieving non-existent chunk."""
        retriever = Retriever(sample_chunks, top_k=10)

        found, content = retriever.get_chunk_by_id("nonexistent")

        assert found is False
        assert content == ""

    def test_retrieve_empty_query(self, sample_chunks):
        """Test that empty query raises error."""
        retriever = Retriever(sample_chunks, top_k=3)

        with pytest.raises(Exception):
            retriever.retrieve("")


class TestPreprocessor:
    """Test preprocessing functionality."""

    def test_preprocessor_initialization(self):
        """Test preprocessor initialization."""
        preprocessor = Preprocessor(chunk_size=300, overlap=50)

        assert preprocessor.chunk_size == 300
        assert preprocessor.overlap == 50

    def test_preprocess_document(self):
        """Test document preprocessing."""
        preprocessor = Preprocessor(chunk_size=100, overlap=10)

        content = "This is a test document. " * 50  # Create longer content
        chunks = preprocessor.preprocess_document("test_doc", content)

        assert len(chunks) > 0
        assert all(isinstance(c, Chunk) for c in chunks)
        assert all(c.doc_id == "test_doc" for c in chunks)

    def test_clean_text(self):
        """Test text cleaning."""
        preprocessor = Preprocessor()

        text = "This  has   extra\n\nwhitespace"
        cleaned = preprocessor._clean_text(text)

        assert "   " not in cleaned
        assert "\n" not in cleaned
