"""Conversation memory management."""
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional

from .error_handler import MemoryError
from .logging_utils import logger


@dataclass
class Turn:
    """Represents a single turn in conversation."""

    turn_id: int
    user_input: str
    assistant_response: str
    intent: str
    retrieved_chunks: List[str]
    metadata: dict


class ConversationState:
    """Manages conversation memory and context."""

    def __init__(self):
        """Initialize conversation state."""
        self.turns: List[Turn] = []
        self.topic: Optional[str] = None
        self.reading_list: List[str] = []
        self.last_results: List[dict] = []
        self.context: dict = {}
        self.turn_counter = 0

    def add_turn(
        self,
        user_input: str,
        assistant_response: str,
        intent: str,
        retrieved_chunks: List[str] = None,
        metadata: dict = None,
    ) -> Turn:
        """
        Add a turn to conversation history.

        Args:
            user_input: User's input
            assistant_response: Assistant's response
            intent: Detected intent
            retrieved_chunks: Chunks retrieved for this turn
            metadata: Additional metadata

        Returns:
            Created Turn object
        """
        self.turn_counter += 1
        turn = Turn(
            turn_id=self.turn_counter,
            user_input=user_input,
            assistant_response=assistant_response,
            intent=intent,
            retrieved_chunks=retrieved_chunks or [],
            metadata=metadata or {},
        )
        self.turns.append(turn)
        logger.debug(f"Added turn {self.turn_counter}: intent={intent}")
        return turn

    def get_last_turn(self) -> Optional[Turn]:
        """Get the most recent turn."""
        return self.turns[-1] if self.turns else None

    def get_last_n_turns(self, n: int) -> List[Turn]:
        """Get the last n turns."""
        return self.turns[-n:] if self.turns else []

    def set_topic(self, topic: str) -> None:
        """Set the current conversation topic."""
        self.topic = topic
        logger.debug(f"Set conversation topic: {topic}")

    def add_to_reading_list(self, paper_id: str) -> bool:
        """
        Add paper to reading list.

        Args:
            paper_id: Paper identifier

        Returns:
            True if added, False if already in list
        """
        if paper_id not in self.reading_list:
            self.reading_list.append(paper_id)
            logger.debug(f"Added {paper_id} to reading list")
            return True
        return False

    def remove_from_reading_list(self, paper_id: str) -> bool:
        """
        Remove paper from reading list.

        Args:
            paper_id: Paper identifier

        Returns:
            True if removed, False if not in list
        """
        if paper_id in self.reading_list:
            self.reading_list.remove(paper_id)
            logger.debug(f"Removed {paper_id} from reading list")
            return True
        return False

    def get_reading_list(self) -> List[str]:
        """Get current reading list."""
        return self.reading_list.copy()

    def set_last_results(self, results: List[dict]) -> None:
        """Store results from last query for follow-ups."""
        self.last_results = results
        logger.debug(f"Stored {len(results)} results for follow-up queries")

    def get_last_results(self) -> List[dict]:
        """Get results from last query."""
        return self.last_results.copy()

    def reset(self) -> None:
        """Reset conversation state."""
        self.turns = []
        self.topic = None
        self.reading_list = []
        self.last_results = []
        self.context = {}
        self.turn_counter = 0
        logger.info("Conversation state reset")

    def save(self, file_path: Path) -> None:
        """
        Save conversation state to file.

        Args:
            file_path: Path to save state file

        Raises:
            MemoryError: If save fails
        """
        try:
            file_path = Path(file_path)
            file_path.parent.mkdir(parents=True, exist_ok=True)

            state_dict = {
                "topic": self.topic,
                "reading_list": self.reading_list,
                "last_results": self.last_results,
                "context": self.context,
                "turn_counter": self.turn_counter,
                "turns": [asdict(turn) for turn in self.turns],
            }

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(state_dict, f, indent=2, default=str)

            logger.info(f"Saved conversation state to {file_path}")

        except Exception as e:
            raise MemoryError(f"Failed to save conversation state: {str(e)}")

    @classmethod
    def load(cls, file_path: Path) -> "ConversationState":
        """
        Load conversation state from file.

        Args:
            file_path: Path to state file

        Returns:
            Loaded ConversationState

        Raises:
            MemoryError: If load fails
        """
        try:
            file_path = Path(file_path)

            if not file_path.exists():
                logger.debug(f"State file not found, creating new state")
                return cls()

            with open(file_path, "r", encoding="utf-8") as f:
                state_dict = json.load(f)

            state = cls()
            state.topic = state_dict.get("topic")
            state.reading_list = state_dict.get("reading_list", [])
            state.last_results = state_dict.get("last_results", [])
            state.context = state_dict.get("context", {})
            state.turn_counter = state_dict.get("turn_counter", 0)

            # Reconstruct turns
            for turn_dict in state_dict.get("turns", []):
                turn = Turn(
                    turn_id=turn_dict["turn_id"],
                    user_input=turn_dict["user_input"],
                    assistant_response=turn_dict["assistant_response"],
                    intent=turn_dict["intent"],
                    retrieved_chunks=turn_dict.get("retrieved_chunks", []),
                    metadata=turn_dict.get("metadata", {}),
                )
                state.turns.append(turn)

            logger.info(f"Loaded conversation state from {file_path}")
            return state

        except Exception as e:
            raise MemoryError(f"Failed to load conversation state: {str(e)}")

    def get_context_summary(self) -> str:
        """Get a summary of conversation context for prompt injection."""
        lines = []

        if self.topic:
            lines.append(f"Current topic: {self.topic}")

        if self.turns:
            lines.append(f"Conversation history: {len(self.turns)} turns")
            last_turn = self.get_last_turn()
            if last_turn:
                lines.append(f"Last intent: {last_turn.intent}")

        if self.reading_list:
            lines.append(f"Reading list: {', '.join(self.reading_list)}")

        if self.last_results:
            lines.append(f"Available results: {len(self.last_results)} papers")

        return "\n".join(lines)
