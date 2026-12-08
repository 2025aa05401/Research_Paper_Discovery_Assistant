"""Document loading module for research papers."""
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import fitz  # PyMuPDF

from .error_handler import DocumentLoadError
from .logging_utils import logger


class Document:
    """Represents a loaded document."""

    def __init__(self, doc_id: str, title: str, content: str, source_path: str):
        """
        Initialize a document.

        Args:
            doc_id: Unique document identifier
            title: Document title
            content: Full document content
            source_path: Path to source file
        """
        self.doc_id = doc_id
        self.title = title
        self.content = content
        self.source_path = source_path
        self.metadata: Dict[str, str] = {"source": source_path, "title": title}

    def __repr__(self) -> str:
        return f"Document(id={self.doc_id}, title={self.title})"


class DocumentLoader:
    """Loads and manages research paper documents."""

    SUPPORTED_FORMATS = {".pdf", ".txt"}

    def __init__(self, docs_dir: Path):
        """
        Initialize document loader.

        Args:
            docs_dir: Path to directory containing documents
        """
        self.docs_dir = Path(docs_dir)
        if not self.docs_dir.exists():
            raise DocumentLoadError(f"Documents directory not found: {docs_dir}")

    def load_all_documents(self) -> Tuple[List[Document], List[str]]:
        """
        Load all documents from the configured directory.

        Returns:
            Tuple of (documents list, warnings list)
        """
        documents = []
        warnings = []

        for doc_path in sorted(self.docs_dir.iterdir()):
            if doc_path.suffix.lower() not in self.SUPPORTED_FORMATS:
                continue

            try:
                doc = self.load_document(doc_path)
                documents.append(doc)
                logger.info(f"Loaded document: {doc.title}")
            except DocumentLoadError as e:
                warning = f"Failed to load {doc_path.name}: {e.message}"
                warnings.append(warning)
                logger.warning(warning)

        if not documents:
            raise DocumentLoadError(f"No documents found in {self.docs_dir}")

        logger.info(f"Loaded {len(documents)} documents with {len(warnings)} warnings")
        return documents, warnings

    def load_document(self, file_path: Path) -> Document:
        """
        Load a single document.

        Args:
            file_path: Path to document file

        Returns:
            Loaded Document object

        Raises:
            DocumentLoadError: If document cannot be loaded
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise DocumentLoadError(f"File not found: {file_path}")

        if file_path.suffix.lower() not in self.SUPPORTED_FORMATS:
            raise DocumentLoadError(f"Unsupported format: {file_path.suffix}")

        try:
            if file_path.suffix.lower() == ".pdf":
                return self._load_pdf(file_path)
            else:
                return self._load_text(file_path)
        except Exception as e:
            raise DocumentLoadError(f"Error loading {file_path.name}: {str(e)}")

    def _load_pdf(self, file_path: Path) -> Document:
        """Load a PDF document."""
        try:
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()

            # Extract title from filename
            title = file_path.stem

            return Document(
                doc_id=file_path.stem,
                title=title,
                content=text,
                source_path=str(file_path),
            )
        except Exception as e:
            raise DocumentLoadError(f"Failed to parse PDF: {str(e)}")

    def _load_text(self, file_path: Path) -> Document:
        """Load a text document."""
        try:
            content = file_path.read_text(encoding="utf-8")
            title = file_path.stem

            return Document(
                doc_id=file_path.stem,
                title=title,
                content=content,
                source_path=str(file_path),
            )
        except Exception as e:
            raise DocumentLoadError(f"Failed to load text file: {str(e)}")

    def filter_permitted_documents(
        self, documents: List[Document], permitted_ids: List[str]
    ) -> Tuple[List[Document], List[str]]:
        """
        Filter documents to only those in the permitted list.

        Args:
            documents: List of loaded documents
            permitted_ids: List of permitted document IDs

        Returns:
            Tuple of (permitted documents, warnings for filtered out documents)
        """
        warnings = []
        filtered = []

        for doc in documents:
            if doc.doc_id in permitted_ids:
                filtered.append(doc)
            else:
                warning = f"Document {doc.doc_id} is not in permitted list"
                warnings.append(warning)
                logger.warning(warning)

        return filtered, warnings
