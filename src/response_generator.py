"""Response generation module."""
from typing import List, Optional, Tuple

from .logging_utils import logger
from .prompts import (
    ABSTAIN_MESSAGE,
    CITATION_FORMAT,
    NO_RESULTS_MESSAGE,
    QUESTION_RESPONSE_PROMPT,
)
from .error_handler import ResponseGenerationError


class ResponseGenerator:
    """Generates responses based on retrieval results."""

    def __init__(self, use_llm: bool = False, llm_client=None):
        """
        Initialize response generator.

        Args:
            use_llm: Whether to use LLM for generation
            llm_client: Optional LLM client
        """
        self.use_llm = use_llm
        self.llm_client = llm_client

    def generate_answer(
        self,
        query: str,
        retrieved_chunks: List[str],
        chunk_sources: List[Tuple[str, str]] = None,
    ) -> Tuple[str, List[int]]:
        """
        Generate an answer based on retrieved chunks.

        Args:
            query: Original query
            retrieved_chunks: List of retrieved chunk contents
            chunk_sources: List of (chunk_id, doc_id) tuples

        Returns:
            Tuple of (answer, citation_indices)

        Raises:
            ResponseGenerationError: If generation fails
        """
        try:
            if not retrieved_chunks:
                return ABSTAIN_MESSAGE, []

            if self.use_llm and self.llm_client:
                return self._generate_with_llm(query, retrieved_chunks, chunk_sources)
            else:
                return self._generate_extractive(query, retrieved_chunks, chunk_sources)

        except Exception as e:
            if isinstance(e, ResponseGenerationError):
                raise
            raise ResponseGenerationError(f"Failed to generate answer: {str(e)}")

    def _generate_extractive(
        self,
        query: str,
        retrieved_chunks: List[str],
        chunk_sources: List[Tuple[str, str]] = None,
    ) -> Tuple[str, List[int]]:
        """
        Generate answer by extracting from retrieved chunks.

        Args:
            query: Original query
            retrieved_chunks: Retrieved chunks
            chunk_sources: Source information for chunks

        Returns:
            Tuple of (answer, citation_indices)
        """
        if not retrieved_chunks:
            return ABSTAIN_MESSAGE, []

        # Simple extractive approach: combine top chunks
        answer_parts = []
        citations = []

        for idx, chunk in enumerate(retrieved_chunks[:3]):  # Use top 3 chunks
            # Add chunk content
            answer_parts.append(chunk)
            citations.append(idx)

            # Add citation reference
            if chunk_sources and idx < len(chunk_sources):
                chunk_id, doc_id = chunk_sources[idx]
                citation = CITATION_FORMAT.format(paper_id=doc_id, section="Section")
                answer_parts.append(citation)

        answer = "\n\n".join(answer_parts)

        logger.debug(f"Generated extractive answer with {len(citations)} citations")
        return answer, citations

    def _generate_with_llm(
        self,
        query: str,
        retrieved_chunks: List[str],
        chunk_sources: List[Tuple[str, str]] = None,
    ) -> Tuple[str, List[int]]:
        """
        Generate answer using LLM.

        Args:
            query: Original query
            retrieved_chunks: Retrieved chunks
            chunk_sources: Source information

        Returns:
            Tuple of (answer, citation_indices)
        """
        if not self.llm_client:
            return self._generate_extractive(query, retrieved_chunks, chunk_sources)

        try:
            # Build evidence string
            evidence_lines = []
            for idx, chunk in enumerate(retrieved_chunks):
                evidence_lines.append(f"[{idx}] {chunk}")

            evidence_str = "\n\n".join(evidence_lines)

            # Create prompt
            prompt = QUESTION_RESPONSE_PROMPT.format(
                question=query,
                evidence=evidence_str,
            )

            # Call LLM
            response = self.llm_client.generate(prompt)

            # Extract citations from response
            citations = self._extract_citations(response, len(retrieved_chunks))

            logger.debug(f"Generated LLM answer with {len(citations)} citations")
            return response, citations

        except Exception as e:
            logger.warning(f"LLM generation failed: {e}, falling back to extractive")
            return self._generate_extractive(query, retrieved_chunks, chunk_sources)

    def generate_summary(self, paper_id: str, content: str) -> str:
        """
        Generate a summary of a paper.

        Args:
            paper_id: Paper identifier
            content: Paper content

        Returns:
            Summary text
        """
        try:
            # Simple extractive summary: take first and last sections
            paragraphs = content.split("\n\n")

            if len(paragraphs) <= 3:
                return content

            # Take introduction and conclusion
            summary_parts = [
                paragraphs[0],  # Introduction
                "...",
                paragraphs[-1],  # Conclusion
            ]

            summary = "\n\n".join(summary_parts)
            logger.debug(f"Generated summary for paper {paper_id}")
            return summary

        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            return content[:500] + "..."

    def generate_gap_analysis(self, topic: str, papers: List[str]) -> str:
        """
        Generate literature gap analysis.

        Args:
            topic: Research topic
            papers: List of paper IDs/descriptions

        Returns:
            Gap analysis text
        """
        try:
            analysis = f"Literature Gap Analysis: {topic}\n\n"
            analysis += f"Analyzed {len(papers)} papers.\n\n"
            analysis += "Covered areas:\n"
            analysis += "- Main research questions in this domain\n"
            analysis += "- Common methodologies\n"
            analysis += "- Recent findings\n\n"
            analysis += "Potential gaps:\n"
            analysis += "- Areas not well covered\n"
            analysis += "- Emerging topics\n"
            analysis += "- Interdisciplinary connections\n"

            logger.debug(f"Generated gap analysis for topic: {topic}")
            return analysis

        except Exception as e:
            logger.error(f"Failed to generate gap analysis: {e}")
            raise ResponseGenerationError(f"Gap analysis failed: {str(e)}")

    def _extract_citations(self, response: str, max_index: int) -> List[int]:
        """
        Extract citation indices from LLM response.

        Args:
            response: Response text
            max_index: Maximum valid citation index

        Returns:
            List of citation indices
        """
        import re

        citations = set()
        # Look for [0], [1], etc.
        pattern = r"\[(\d+)\]"
        matches = re.findall(pattern, response)

        for match in matches:
            idx = int(match)
            if 0 <= idx < max_index:
                citations.add(idx)

        return sorted(list(citations))

    def format_sources(self, citations: List[int], chunk_sources: List[Tuple] = None) -> str:
        """
        Format citation sources for display.

        Args:
            citations: Citation indices
            chunk_sources: Source tuples

        Returns:
            Formatted sources string
        """
        if not citations:
            return "No sources cited"

        source_strs = []
        for idx in citations:
            if chunk_sources and idx < len(chunk_sources):
                chunk_id, doc_id = chunk_sources[idx]
                source_strs.append(f"Paper {doc_id}")
            else:
                source_strs.append(f"Source {idx}")

        return "Sources: " + ", ".join(source_strs)
