"""Custom error handling for the Research Paper Discovery Assistant."""
from typing import Optional


class RPDAError(Exception):
    """Base exception for RPDA."""

    def __init__(self, message: str, error_code: Optional[str] = None):
        self.message = message
        self.error_code = error_code or "UNKNOWN_ERROR"
        super().__init__(self.message)

    def __str__(self) -> str:
        return f"[{self.error_code}] {self.message}"


class DocumentLoadError(RPDAError):
    """Raised when document loading fails."""

    def __init__(self, message: str):
        super().__init__(message, "DOC_LOAD_ERROR")


class PreprocessingError(RPDAError):
    """Raised during preprocessing failures."""

    def __init__(self, message: str):
        super().__init__(message, "PREPROCESS_ERROR")


class RetrievalError(RPDAError):
    """Raised when retrieval operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "RETRIEVAL_ERROR")


class RankingError(RPDAError):
    """Raised when ranking operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "RANKING_ERROR")


class MemoryError(RPDAError):
    """Raised when conversation memory operations fail."""

    def __init__(self, message: str):
        super().__init__(message, "MEMORY_ERROR")


class ResponseGenerationError(RPDAError):
    """Raised when response generation fails."""

    def __init__(self, message: str):
        super().__init__(message, "RESPONSE_GEN_ERROR")


class ValidationError(RPDAError):
    """Raised when input/output validation fails."""

    def __init__(self, message: str):
        super().__init__(message, "VALIDATION_ERROR")


class ContextError(RPDAError):
    """Raised when context management fails."""

    def __init__(self, message: str):
        super().__init__(message, "CONTEXT_ERROR")


def handle_error(error: Exception, context: str = "") -> str:
    """
    Convert an exception to a user-friendly error message.

    Args:
        error: The exception to handle
        context: Additional context about where the error occurred

    Returns:
        A user-friendly error message
    """
    if isinstance(error, RPDAError):
        message = f"Error {error.error_code}: {error.message}"
    else:
        message = f"An unexpected error occurred: {str(error)}"

    if context:
        message = f"{context}\n{message}"

    return message
