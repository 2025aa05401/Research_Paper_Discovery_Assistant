"""Orchestrator: validates input, then delegates retrieval, memory and answering to the rpda engine."""
from pathlib import Path
from typing import Optional, Tuple

from rpda.agent import Assistant
from rpda.ingest import IngestError

from .error_handler import DocumentLoadError, RPDAError
from .input_processor import validate_input
from .logging_utils import logger

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "data" / "permitted.json"
DEFAULT_PAPERS = ROOT / "data" / "papers"


class Orchestrator:
    """Single entry point used by the interface layer."""

    def __init__(self, manifest: Path = DEFAULT_MANIFEST, papers_dir: Path = DEFAULT_PAPERS,
                 state_file: Optional[Path] = None):
        try:
            self.assistant = Assistant(Path(manifest), Path(papers_dir), state_file)
        except IngestError as exc:
            raise DocumentLoadError(str(exc)) from exc
        for warning in self.assistant.warnings:
            logger.warning(warning)
        logger.info("Indexed %d papers / %d chunks", len(self.assistant.papers), len(self.assistant.chunks))

    @property
    def warnings(self) -> list:
        return self.assistant.warnings

    @property
    def papers(self) -> list:
        return self.assistant.papers

    @property
    def chunks(self) -> list:
        return self.assistant.chunks

    @property
    def conversation_state(self):
        return self.assistant.state

    def process_query(self, user_input: str) -> Tuple[bool, str]:
        """Return (success, response text). Rejected or failed requests return success=False."""
        text = (user_input or "").strip()
        ok, error = validate_input(text)
        if not ok:
            return False, error
        try:
            reply = self.assistant.handle(text)
        except RPDAError as exc:
            logger.error("RPDA error: %s", exc)
            return False, f"Error: {exc.message}"
        logger.debug("intent=%s trace=%s", reply.intent, reply.trace)
        return reply.intent not in {"error", "refused", "invalid"}, reply.text
