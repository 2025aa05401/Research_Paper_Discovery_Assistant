"""Retrieval module for finding relevant documents and chunks."""
from typing import List, Tuple

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .error_handler import RetrievalError
from .logging_utils import logger


class RetrievalResult:
    """Represents a retrieval result."""

    def __init__(self, chunk_id: str, doc_id: str, content: str, score: float):
        """
        Initialize retrieval result.

        Args:
            chunk_id: Chunk identifier
            doc_id: Parent document ID
            content: Chunk content
            score: Relevance score
        """
        self.chunk_id = chunk_id
        self.doc_id = doc_id
        self.content = content
        self.score = score

    def __repr__(self) -> str:
        return f"RetrievalResult(chunk={self.chunk_id}, score={self.score:.3f})"


class Retriever:
    """Retrieves relevant chunks based on queries."""

    def __init__(self, chunks: List, top_k: int = 5):
        """
        Initialize retriever.

        Args:
            chunks: List of Chunk objects
            top_k: Number of top results to return
        """
        self.chunks = chunks
        self.top_k = top_k
        self.vectorizer = None
        self.tfidf_matrix = None
        self._build_index()

    def _build_index(self):
        """Build TF-IDF index from chunks."""
        try:
            if not self.chunks:
                raise RetrievalError("No chunks available for indexing")

            chunk_texts = [c.content for c in self.chunks]
            self.vectorizer = TfidfVectorizer(
                max_features=1000,
                lowercase=True,
                stop_words="english",
                min_df=1,
                max_df=0.95,
            )
            self.tfidf_matrix = self.vectorizer.fit_transform(chunk_texts)
            logger.info(f"Built TF-IDF index with {len(self.chunks)} chunks")

        except Exception as e:
            raise RetrievalError(f"Failed to build retrieval index: {str(e)}")

    def retrieve(self, query: str, top_k: int = None) -> List[RetrievalResult]:
        """
        Retrieve top-k relevant chunks for a query.

        Args:
            query: Search query
            top_k: Number of results (uses default if not specified)

        Returns:
            List of RetrievalResult objects

        Raises:
            RetrievalError: If retrieval fails
        """
        try:
            if not query or not query.strip():
                raise RetrievalError("Query cannot be empty")

            if self.vectorizer is None or self.tfidf_matrix is None:
                raise RetrievalError("Retrieval index not initialized")

            top_k = top_k or self.top_k
            query_vector = self.vectorizer.transform([query])
            scores = query_vector.dot(self.tfidf_matrix.T).toarray().flatten()

            # Get top-k indices
            top_indices = np.argsort(scores)[::-1][:top_k]

            results = []
            for idx in top_indices:
                if scores[idx] > 0:  # Only include results with non-zero score
                    chunk = self.chunks[idx]
                    result = RetrievalResult(
                        chunk_id=chunk.chunk_id,
                        doc_id=chunk.doc_id,
                        content=chunk.content,
                        score=float(scores[idx]),
                    )
                    results.append(result)

            logger.debug(f"Retrieved {len(results)} results for query: {query[:50]}...")
            return results

        except Exception as e:
            if isinstance(e, RetrievalError):
                raise
            raise RetrievalError(f"Retrieval failed: {str(e)}")

    def retrieve_by_document(self, doc_id: str) -> List[RetrievalResult]:
        """
        Retrieve all chunks from a specific document.

        Args:
            doc_id: Document identifier

        Returns:
            List of RetrievalResult objects for the document
        """
        results = []
        for chunk in self.chunks:
            if chunk.doc_id == doc_id:
                result = RetrievalResult(
                    chunk_id=chunk.chunk_id,
                    doc_id=chunk.doc_id,
                    content=chunk.content,
                    score=1.0,  # All chunks from document have same relevance
                )
                results.append(result)

        return results

    def retrieve_by_section(self, section: str, top_k: int = None) -> List[RetrievalResult]:
        """
        Retrieve chunks from a specific section.

        Args:
            section: Section name
            top_k: Number of results

        Returns:
            List of RetrievalResult objects
        """
        top_k = top_k or self.top_k
        results = []

        for chunk in self.chunks:
            if chunk.section and section.lower() in chunk.section.lower():
                result = RetrievalResult(
                    chunk_id=chunk.chunk_id,
                    doc_id=chunk.doc_id,
                    content=chunk.content,
                    score=1.0,
                )
                results.append(result)

        return results[:top_k]

    def get_chunk_by_id(self, chunk_id: str) -> Tuple[bool, str]:
        """
        Get chunk content by ID.

        Args:
            chunk_id: Chunk identifier

        Returns:
            Tuple of (found, content)
        """
        for chunk in self.chunks:
            if chunk.chunk_id == chunk_id:
                return True, chunk.content

        return False, ""
