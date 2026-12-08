"""Application interface and main entry point."""
import sys
from pathlib import Path
from typing import Optional

from .orchestrator import DEFAULT_MANIFEST, DEFAULT_PAPERS, Orchestrator
from .error_handler import handle_error
from .logging_utils import logger


class AppInterface:
    """Command-line interface for the Research Paper Discovery Assistant."""

    def __init__(
        self,
        manifest: Path = DEFAULT_MANIFEST,
        papers_dir: Path = DEFAULT_PAPERS,
        state_file: Optional[Path] = None,
    ):
        """Only papers listed in the manifest are indexed."""
        self.orchestrator = Orchestrator(manifest, papers_dir, state_file)
        self.running = True

    def start_interactive_session(self) -> None:
        """Start an interactive conversation session."""
        print("\n" + "=" * 60)
        print("Research Paper Discovery Assistant")
        print("=" * 60)
        print("\nType 'help' for available commands, or 'quit' to exit.\n")

        while self.running:
            try:
                # Get user input
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                # Check for exit commands
                if user_input.lower() in ("quit", "exit", "bye"):
                    print("\nAssistant: Goodbye! Your conversation has been saved.")
                    break

                # Process query
                success, response = self.orchestrator.process_query(user_input)

                # Display response
                print(f"\nAssistant: {response}\n")

                if not success:
                    logger.warning(f"Query processing failed: {response}")

            except KeyboardInterrupt:
                print("\n\nAssistant: Session interrupted. Goodbye!")
                break
            except Exception as e:
                error_msg = handle_error(e, "An error occurred while processing your query")
                print(f"\nAssistant: {error_msg}\n")
                logger.error(f"Unhandled error in interactive session: {e}", exc_info=True)

    def process_query(self, query: str) -> str:
        """
        Process a single query programmatically.

        Args:
            query: User query

        Returns:
            Assistant response
        """
        try:
            success, response = self.orchestrator.process_query(query)
            return response
        except Exception as e:
            return handle_error(e, "Failed to process query")

    def close(self) -> None:
        """Close the application gracefully."""
        logger.info("Closing application interface")
        self.running = False


def main():
    """Main entry point for the application."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Research Paper Discovery Assistant"
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST,
                        help="JSON list of permitted articles")
    parser.add_argument("--papers", type=Path, default=DEFAULT_PAPERS,
                        help="Directory containing the PDFs")
    parser.add_argument("--state", type=Path, help="File to persist conversation state")
    parser.add_argument("--trace", action="store_true", help="Enable detailed logging")

    args = parser.parse_args()

    if args.trace:
        import logging
        logging.getLogger("rpda").setLevel(logging.DEBUG)
        for handler in logging.getLogger("rpda").handlers:
            handler.setLevel(logging.DEBUG)

    try:
        app = AppInterface(args.manifest, args.papers, args.state)
        app.start_interactive_session()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
