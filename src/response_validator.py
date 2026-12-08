"""Response validation module for checking answer quality and citation accuracy."""
from typing import List, Optional, Tuple

from .error_handler import ValidationError
from .logging_utils import logger


class ResponseValidator:
    """Validates generated responses for quality, relevance, and citation accuracy."""

    def __init__(self, evidence_texts: List[str]):
        """
        Initialize the validator with evidence texts.

        Args:
            evidence_texts: List of retrieved evidence paragraphs
        """
        self.evidence_texts = evidence_texts

    def validate_response(self, response: str, citations: List[int]) -> Tuple[bool, Optional[str]]:
        """
        Validate that a response has valid citations and contains overlapping content.

        Args:
            response: Generated response text
            citations: List of evidence indices referenced in the response

        Returns:
            Tuple of (is_valid, error_message or None)
        """
        if not response or not response.strip():
            return False, "Response cannot be empty"

        # Validate citation indices
        is_valid_citations, error_msg = self._validate_citations(citations)
        if not is_valid_citations:
            return False, error_msg

        # Check for lexical overlap with evidence
        has_overlap = self._check_overlap(response, citations)
        if not has_overlap:
            return False, "Response lacks sufficient support from evidence"

        logger.debug("Response validation passed")
        return True, None

    def _validate_citations(self, citations: List[int]) -> Tuple[bool, Optional[str]]:
        """
        Validate that all citation indices are within bounds.

        Args:
            citations: List of evidence indices

        Returns:
            Tuple of (is_valid, error_message or None)
        """
        if not citations:
            return True, None  # No citations is acceptable

        max_index = len(self.evidence_texts) - 1
        for idx in citations:
            if idx < 0 or idx > max_index:
                return False, f"Citation index {idx} out of bounds (0-{max_index})"

        return True, None

    def _check_overlap(self, response: str, citations: List[int]) -> bool:
        """
        Check if the response contains significant lexical overlap with cited evidence.

        Args:
            response: Generated response text
            citations: List of evidence indices

        Returns:
            True if there is sufficient overlap
        """
        if not citations:
            return True  # Accept responses without citations

        response_words = set(response.lower().split())
        evidence_words = set()

        for idx in citations:
            if 0 <= idx < len(self.evidence_texts):
                evidence = self.evidence_texts[idx].lower()
                evidence_words.update(evidence.split())

        # Check for at least 20% word overlap
        overlap = response_words & evidence_words
        overlap_ratio = len(overlap) / max(len(response_words), 1)

        return overlap_ratio >= 0.2

    def validate_format(self, response: str) -> bool:
        """
        Validate that response has proper formatting.

        Args:
            response: Response text to validate

        Returns:
            True if format is valid
        """
        if not response:
            return False

        # Check for minimum length
        if len(response.strip()) < 20:
            return False

        # Check that response is not just numbers/special characters
        alpha_count = sum(1 for c in response if c.isalpha())
        if alpha_count < len(response) * 0.3:  # At least 30% alphabetic
            return False

        return True

    def validate_completeness(self, response: str, expected_aspects: List[str]) -> Tuple[bool, List[str]]:
        """
        Check if response addresses expected aspects of the query.

        Args:
            response: Generated response text
            expected_aspects: List of aspects that should be addressed

        Returns:
            Tuple of (is_complete, missing_aspects)
        """
        response_lower = response.lower()
        missing = []

        for aspect in expected_aspects:
            if aspect.lower() not in response_lower:
                missing.append(aspect)

        is_complete = len(missing) == 0
        return is_complete, missing
