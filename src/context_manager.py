"""Context manager for maintaining conversation context."""
from typing import Dict, List, Optional

from .logging_utils import logger


class ContextManager:
    """Manages conversation and retrieval context."""

    def __init__(self, max_context_tokens: int = 2000):
        """
        Initialize context manager.

        Args:
            max_context_tokens: Maximum tokens to keep in context
        """
        self.max_context_tokens = max_context_tokens
        self.context_stack: List[Dict] = []
        self.current_query: Optional[str] = None
        self.current_intent: Optional[str] = None
        self.retrieved_docs: Dict[str, str] = {}  # doc_id -> content mapping
        self.retrieval_history: List[Dict] = []

    def push_context(self, query: str, intent: str, metadata: Dict = None) -> None:
        """
        Push a new context level.

        Args:
            query: Current query
            intent: Current intent
            metadata: Optional metadata
        """
        context = {
            "query": query,
            "intent": intent,
            "metadata": metadata or {},
            "timestamp": None,
        }
        self.context_stack.append(context)
        self.current_query = query
        self.current_intent = intent
        logger.debug(f"Pushed context: query='{query[:50]}...', intent={intent}")

    def pop_context(self) -> Optional[Dict]:
        """Pop the current context level."""
        if self.context_stack:
            context = self.context_stack.pop()
            if self.context_stack:
                prev = self.context_stack[-1]
                self.current_query = prev["query"]
                self.current_intent = prev["intent"]
            else:
                self.current_query = None
                self.current_intent = None
            logger.debug("Popped context")
            return context
        return None

    def get_current_context(self) -> Dict:
        """Get current context."""
        return {
            "query": self.current_query,
            "intent": self.current_intent,
            "depth": len(self.context_stack),
            "retrieved_docs_count": len(self.retrieved_docs),
        }

    def add_retrieved_document(self, doc_id: str, content: str) -> None:
        """
        Add a retrieved document to context.

        Args:
            doc_id: Document identifier
            content: Document/chunk content
        """
        self.retrieved_docs[doc_id] = content
        logger.debug(f"Added retrieved document: {doc_id}")

    def get_retrieved_documents(self) -> Dict[str, str]:
        """Get all retrieved documents in current context."""
        return self.retrieved_docs.copy()

    def clear_retrieved_documents(self) -> None:
        """Clear retrieved documents."""
        self.retrieved_docs.clear()
        logger.debug("Cleared retrieved documents")

    def add_retrieval_record(self, query: str, results: List[Dict], top_k: int = 5) -> None:
        """
        Record a retrieval operation.

        Args:
            query: Query that was retrieved
            results: Retrieved results
            top_k: Number of top results returned
        """
        record = {
            "query": query,
            "results_count": len(results),
            "top_k": top_k,
            "result_ids": [r.get("id", "") for r in results[:top_k]],
        }
        self.retrieval_history.append(record)
        logger.debug(f"Recorded retrieval: query='{query[:30]}...', results={len(results)}")

    def get_retrieval_history(self) -> List[Dict]:
        """Get retrieval history."""
        return self.retrieval_history.copy()

    def build_context_string(self, max_chars: int = None) -> str:
        """
        Build a context string for prompt injection.

        Args:
            max_chars: Maximum characters to include

        Returns:
            Context string
        """
        max_chars = max_chars or self.max_context_tokens * 4  # Rough conversion

        lines = []
        lines.append("--- Current Context ---")

        if self.current_query:
            lines.append(f"Query: {self.current_query}")

        if self.current_intent:
            lines.append(f"Intent: {self.current_intent}")

        lines.append(f"Context depth: {len(self.context_stack)}")

        if self.retrieved_docs:
            lines.append(f"Retrieved documents: {len(self.retrieved_docs)}")
            for doc_id, content in list(self.retrieved_docs.items())[:3]:
                # Truncate content
                truncated = content[:200] + "..." if len(content) > 200 else content
                lines.append(f"  - {doc_id}: {truncated}")

        context_str = "\n".join(lines)

        if len(context_str) > max_chars:
            context_str = context_str[:max_chars] + "..."

        return context_str

    def reset(self) -> None:
        """Reset all context."""
        self.context_stack.clear()
        self.current_query = None
        self.current_intent = None
        self.retrieved_docs.clear()
        self.retrieval_history.clear()
        logger.info("Context manager reset")

    def is_follow_up(self, intent: str) -> bool:
        """
        Check if current intent is a follow-up to previous context.

        Args:
            intent: Current intent

        Returns:
            True if likely a follow-up
        """
        if intent == "follow_up":
            return True

        if not self.context_stack:
            return False

        # Check if related to previous context
        prev_intent = self.context_stack[-1].get("intent")
        return prev_intent in ("question", "find") and intent in (
            "question",
            "follow_up",
        )
