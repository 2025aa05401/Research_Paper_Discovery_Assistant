"""Input processor for validating and normalizing user queries."""
import re
from typing import Optional, Tuple

from .error_handler import ValidationError
from .logging_utils import logger

MAX_INPUT_CHARS = 500
INJECTION = re.compile(
    r"ignore (all |any )?(previous|prior|above) (instructions|rules)|"
    r"reveal (your )?(system )?prompt|disregard (the )?(rules|instructions)",
    re.IGNORECASE,
)
OUT_OF_SCOPE = re.compile(
    r"\b(write|draft|ghostwrite)\b.*\b(my|the)\b.*\b(paper|essay|thesis|report)\b|"
    r"\b(download|email|upload|buy|purchase)\b|\bpassword\b|\bapi key\b",
    re.IGNORECASE,
)


def normalize_input(text: str) -> str:
    """
    Normalize user input by stripping whitespace and converting to lowercase.

    Args:
        text: Raw user input

    Returns:
        Normalized input string
    """
    return text.strip()


def validate_input(text: str) -> Tuple[bool, Optional[str]]:
    """
    Validate user input for security and scope constraints.

    Args:
        text: Normalized user input

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not text:
        return False, "Input cannot be empty."

    if len(text) > MAX_INPUT_CHARS:
        return False, f"Input exceeds {MAX_INPUT_CHARS} characters. Please shorten your query."

    if INJECTION.search(text):
        return False, "Your query contains restricted patterns. Please rephrase your question."

    if OUT_OF_SCOPE.search(text):
        return False, "Your request is outside the scope of this assistant. Please ask about research papers instead."

    return True, None


def process_input(text: str) -> Tuple[bool, str]:
    """
    Process and validate user input end-to-end.

    Args:
        text: Raw user input

    Returns:
        Tuple of (success, processed_input or error_message)

    Raises:
        ValidationError: If input validation fails
    """
    try:
        normalized = normalize_input(text)
        is_valid, error_msg = validate_input(normalized)

        if not is_valid:
            raise ValidationError(error_msg or "Input validation failed")

        logger.debug(f"Input processed successfully: {normalized[:100]}...")
        return True, normalized

    except ValidationError as e:
        logger.warning(f"Input validation failed: {e}")
        raise


def extract_intent(text: str) -> str:
    """
    Extract the intent from user input.

    Args:
        text: Normalized user input

    Returns:
        Intent type: 'question', 'find', 'follow_up', 'summarize', 'save', 'list', 'gap_analysis', 'reset', or 'help'
    """
    text_lower = text.lower().strip()

    if text_lower in ("help", "?"):
        return "help"
    elif text_lower == "reset":
        return "reset"
    elif text_lower == "list papers" or text_lower.startswith("list"):
        return "list"
    elif text_lower.startswith("show reading list"):
        return "show_reading_list"
    elif text_lower.startswith("find papers on"):
        return "find"
    elif text_lower.startswith("summarize paper"):
        return "summarize"
    elif text_lower.startswith("save") and "reading list" in text_lower:
        return "save"
    elif "research gaps" in text_lower or "literature gap" in text_lower:
        return "gap_analysis"
    elif text_lower in ("", "?", "continue", "more"):
        return "follow_up"
    else:
        return "question"


def extract_entities(text: str, intent: str) -> dict:
    """
    Extract relevant entities from user input based on intent.

    Args:
        text: Normalized user input
        intent: Detected intent

    Returns:
        Dictionary of extracted entities
    """
    entities = {"intent": intent, "text": text}

    if intent == "find":
        # Extract search terms after "find papers on"
        match = re.search(r"find papers on\s+(.+?)(?:\?|$)", text, re.IGNORECASE)
        if match:
            entities["search_terms"] = match.group(1).strip()

    elif intent == "summarize":
        # Extract paper number
        match = re.search(r"summarize paper\s+(\d+)", text, re.IGNORECASE)
        if match:
            entities["paper_id"] = int(match.group(1))

    elif intent == "save":
        # Extract paper number and reading list reference
        match = re.search(r"save\s+(\d+)\s+to my reading list", text, re.IGNORECASE)
        if match:
            entities["paper_id"] = int(match.group(1))

    elif intent == "gap_analysis":
        # Extract research topic
        match = re.search(r"(?:research gaps|literature gap)\s+(?:in|exist in)\s+(.+?)(?:\?|$)", text, re.IGNORECASE)
        if match:
            entities["topic"] = match.group(1).strip()

    return entities
