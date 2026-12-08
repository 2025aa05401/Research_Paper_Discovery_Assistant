"""Preprocessing module for normalizing and chunking documents."""
import re
from typing import List, Tuple

from .error_handler import PreprocessingError
from .logging_utils import logger


class Chunk:
    """Represents a chunk of text from a document."""

    def __init__(
        self,
        chunk_id: str,
        doc_id: str,
        content: str,
        section: str = "",
        position: int = 0,
    ):
        """
        Initialize a chunk.

        Args:
            chunk_id: Unique chunk identifier
            doc_id: Parent document ID
            content: Chunk text content
            section: Section or heading this chunk belongs to
            position: Position in document
        """
        self.chunk_id = chunk_id
        self.doc_id = doc_id
        self.content = content
        self.section = section
        self.position = position

    def __repr__(self) -> str:
        return f"Chunk(id={self.chunk_id}, doc={self.doc_id}, section={self.section})"


class Preprocessor:
    """Handles document preprocessing and chunking."""

    def __init__(self, chunk_size: int = 300, overlap: int = 50):
        """
        Initialize preprocessor.

        Args:
            chunk_size: Number of tokens/words per chunk (approximate)
            overlap: Number of overlapping tokens between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
        self.chunk_counter = 0

    def preprocess_document(self, doc_id: str, content: str) -> List[Chunk]:
        """
        Preprocess a document into chunks.

        Args:
            doc_id: Document identifier
            content: Full document content

        Returns:
            List of Chunk objects

        Raises:
            PreprocessingError: If preprocessing fails
        """
        try:
            # Clean content
            cleaned = self._clean_text(content)

            # Identify sections
            sections = self._extract_sections(cleaned)

            # Create chunks
            chunks = []
            for section_name, section_content in sections:
                section_chunks = self._chunk_text(doc_id, section_content, section_name)
                chunks.extend(section_chunks)

            logger.debug(f"Created {len(chunks)} chunks from document {doc_id}")
            return chunks

        except Exception as e:
            raise PreprocessingError(f"Failed to preprocess document {doc_id}: {str(e)}")

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove extra whitespace
        text = re.sub(r"\s+", " ", text)
        # Remove control characters
        text = re.sub(r"[\x00-\x1f\x7f-\x9f]", "", text)
        # Normalize quotes and dashes
        text = text.replace(""", '"').replace(""", '"')
        text = text.replace("–", "-").replace("—", "-")
        return text.strip()

    def _extract_sections(self, text: str) -> List[Tuple[str, str]]:
        """
        Extract sections from text based on common heading patterns.

        Args:
            text: Document content

        Returns:
            List of (section_name, section_content) tuples
        """
        sections = []
        current_section = "Introduction"
        current_content = ""

        # Simple section detection based on capitalized lines
        lines = text.split(". ")
        for line in lines:
            # Check if line is likely a section heading (short, all caps or title case)
            if self._is_section_heading(line):
                if current_content.strip():
                    sections.append((current_section, current_content.strip()))
                current_section = line.strip()
                current_content = ""
            else:
                current_content += line + ". "

        if current_content.strip():
            sections.append((current_section, current_content.strip()))

        return sections if sections else [("Full Document", text)]

    def _is_section_heading(self, text: str) -> bool:
        """Check if text is likely a section heading."""
        # Heuristic: short lines with mostly uppercase or title case
        words = text.split()
        if len(words) > 10:  # Headings are typically short
            return False

        uppercase_words = sum(1 for w in words if w.isupper() and len(w) > 2)
        return uppercase_words / max(len(words), 1) > 0.5

    def _chunk_text(
        self, doc_id: str, text: str, section: str = ""
    ) -> List[Chunk]:
        """
        Split text into chunks with optional overlap.

        Args:
            doc_id: Document ID
            text: Text to chunk
            section: Section name

        Returns:
            List of Chunk objects
        """
        words = text.split()
        chunks = []

        step = max(1, self.chunk_size - self.overlap)
        for i in range(0, len(words), step):
            chunk_words = words[i : i + self.chunk_size]
            if chunk_words:
                chunk_text = " ".join(chunk_words)
                self.chunk_counter += 1
                chunk = Chunk(
                    chunk_id=f"chunk_{self.chunk_counter}",
                    doc_id=doc_id,
                    content=chunk_text,
                    section=section,
                    position=i,
                )
                chunks.append(chunk)

        return chunks

    def tokenize(self, text: str) -> List[str]:
        """
        Simple tokenization of text.

        Args:
            text: Text to tokenize

        Returns:
            List of tokens
        """
        # Simple whitespace tokenization
        return text.lower().split()

    def get_statistics(self, chunks: List[Chunk]) -> dict:
        """
        Get statistics about chunks.

        Args:
            chunks: List of chunks

        Returns:
            Dictionary with statistics
        """
        if not chunks:
            return {"total_chunks": 0, "avg_chunk_size": 0, "total_words": 0}

        word_counts = [len(c.content.split()) for c in chunks]
        total_words = sum(word_counts)

        return {
            "total_chunks": len(chunks),
            "avg_chunk_size": total_words / len(chunks),
            "total_words": total_words,
            "min_chunk_size": min(word_counts) if word_counts else 0,
            "max_chunk_size": max(word_counts) if word_counts else 0,
        }
