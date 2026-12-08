"""Tests for conversation memory and state management."""
import tempfile
from pathlib import Path

import pytest

from src.conversation_memory import ConversationState, Turn


class TestConversationMemory:
    """Test conversation memory functionality."""

    def test_add_turn(self):
        """Test adding a turn to conversation history."""
        state = ConversationState()

        turn = state.add_turn(
            user_input="What is information retrieval?",
            assistant_response="Information retrieval is...",
            intent="question",
            retrieved_chunks=["chunk1", "chunk2"],
        )

        assert turn.turn_id == 1
        assert turn.user_input == "What is information retrieval?"
        assert turn.intent == "question"
        assert len(state.turns) == 1

    def test_reading_list(self):
        """Test reading list management."""
        state = ConversationState()

        # Add papers
        assert state.add_to_reading_list("paper1") is True
        assert state.add_to_reading_list("paper2") is True

        # Try to add duplicate
        assert state.add_to_reading_list("paper1") is False

        # Check list
        reading_list = state.get_reading_list()
        assert len(reading_list) == 2
        assert "paper1" in reading_list

        # Remove paper
        assert state.remove_from_reading_list("paper1") is True
        assert state.remove_from_reading_list("paper1") is False

    def test_topic_management(self):
        """Test topic tracking."""
        state = ConversationState()

        state.set_topic("machine learning")
        assert state.topic == "machine learning"

    def test_reset(self):
        """Test resetting conversation state."""
        state = ConversationState()

        state.add_turn("Test", "Response", "question")
        state.add_to_reading_list("paper1")
        state.set_topic("test")

        state.reset()

        assert len(state.turns) == 0
        assert state.topic is None
        assert len(state.reading_list) == 0

    def test_state_persistence(self):
        """Test saving and loading conversation state."""
        with tempfile.TemporaryDirectory() as tmpdir:
            state_file = Path(tmpdir) / "state.json"

            # Create and save state
            state1 = ConversationState()
            state1.add_turn("Question 1", "Answer 1", "question")
            state1.add_to_reading_list("paper1")
            state1.set_topic("IR")
            state1.save(state_file)

            # Load state
            state2 = ConversationState.load(state_file)

            assert len(state2.turns) == 1
            assert state2.turns[0].user_input == "Question 1"
            assert state2.topic == "IR"
            assert "paper1" in state2.reading_list


class TestContextSummary:
    """Test context summarization."""

    def test_context_summary_empty(self):
        """Test context summary for empty state."""
        state = ConversationState()
        summary = state.get_context_summary()

        assert isinstance(summary, str)
        assert len(summary) >= 0

    def test_context_summary_with_data(self):
        """Test context summary with populated state."""
        state = ConversationState()
        state.set_topic("machine learning")
        state.add_turn("Question", "Answer", "question")
        state.add_to_reading_list("paper1")

        summary = state.get_context_summary()

        assert "machine learning" in summary
        assert "1 turns" in summary or "1 turn" in summary
        assert "paper1" in summary
