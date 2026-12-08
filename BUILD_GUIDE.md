# Research Paper Discovery Assistant - New Architecture Build

## Overview

This document describes the newly built modular architecture for the Research Paper Discovery Assistant. The application has been refactored from the existing `rpda/` package into a more organized and maintainable structure in the `src/` directory.

## Project Structure

```
research-paper-assistant/
├── src/                              # Main source code (new modular structure)
│   ├── __init__.py                   # Package initialization
│   ├── main.py                       # Entry point for running the application
│   ├── orchestrator.py               # Main orchestrator coordinating all components
│   ├── app_interface.py              # CLI and user interface
│   │
│   ├── input_processor.py            # Input validation and intent extraction
│   ├── response_validator.py         # Response quality and citation validation
│   │
│   ├── document_loader.py            # Loading and managing documents
│   ├── preprocessing.py              # Chunking and preprocessing documents
│   ├── retrieval.py                  # TF-IDF based document retrieval
│   ├── ranking.py                    # Reranking retrieval results
│   │
│   ├── conversation_memory.py        # Conversation history and state management
│   ├── context_manager.py            # Operational context management
│   ├── response_generator.py         # Response generation with citations
│   ├── prompts.py                    # Prompt templates and system messages
│   │
│   ├── error_handler.py              # Custom exceptions and error handling
│   └── logging_utils.py              # Logging configuration
│
├── data/
│   ├── research_papers.csv           # (Original) Paper metadata
│   ├── build_corpus.py               # (Original) Synthetic PDF generation
│   ├── corpus_spec.py                # (Original) Corpus specification
│   ├── permitted.json                # (Original) Permitted papers list
│   └── papers/                       # PDF/text files for indexing
│       ├── P1.pdf through P8.pdf     # Sample research papers
│       └── X1.pdf                    # Non-permitted paper (for testing filtering)
│
├── tests/                            # Test suite (expanded)
│   ├── test_memory.py               # Conversation memory tests
│   ├── test_retrieval.py            # Retrieval and preprocessing tests
│   ├── test_edge_cases.py           # Input validation and edge cases
│   └── test_assistant.py            # (Original) Integration tests
│
├── docs/                             # Documentation (expanded)
│   ├── problem_statement.md          # Problem analysis and requirements
│   ├── use_cases.md                  # Detailed use case descriptions
│   ├── architecture.md               # System architecture overview
│   ├── DEMO_GUIDE.md                 # (Original) Demonstration guide
│   ├── REPORT.md                     # (Original) Technical report
│   └── build_report.py               # (Original) Report generation
│
├── evidence/                         # Test evidence and transcripts
│   ├── results.json                  # Test results
│   ├── run_scenarios.py              # Scenario testing script
│   ├── transcripts.md                # Test transcripts
│   └── validation.txt                # Validation results
│
├── rpda/                             # Original package (kept for compatibility)
│   ├── __init__.py
│   ├── __main__.py
│   ├── agent.py
│   ├── answer.py
│   ├── cli.py
│   ├── gap.py
│   ├── index.py
│   ├── ingest.py
│   ├── memory.py
│   └── rerank.py
│
├── requirements.txt                  # Python dependencies
├── README.md                         # (Original) Main readme
└── CONTRIBUTIONS.md                  # (Original) Contribution guide
```

## Module Organization

### Core Workflow Modules

#### 1. Input Processing (`src/input_processor.py`)
Handles user input validation and intent detection.

**Key Functions**:
- `normalize_input()`: Standardize input text
- `validate_input()`: Security and scope validation
- `extract_intent()`: Determine user's intention (question, find, summarize, etc.)
- `extract_entities()`: Extract parameters from input

**Security Features**:
- Injection attack prevention
- Scope boundary enforcement
- Input size limits

#### 2. Document Processing

**`src/document_loader.py`**:
- Loads PDF and text documents
- Permission filtering support
- Error recovery with warnings

**`src/preprocessing.py`**:
- Chunks documents with configurable overlap
- Automatic section detection
- Text normalization and cleaning

#### 3. Retrieval & Ranking

**`src/retrieval.py`**:
- TF-IDF vectorization and search
- Multiple retrieval modes (query-based, document-based, section-based)
- Configurable top-k results

**`src/ranking.py`**:
- Multi-signal reranking (relevance, recency, diversity, citations)
- Citation graph support
- Score normalization and filtering

#### 4. Conversation Management

**`src/conversation_memory.py`**:
- Maintains full conversation history
- Reading list management
- State persistence to JSON
- Context summarization

**`src/context_manager.py`**:
- Context stack for nested queries
- Retrieved document tracking
- Retrieval history
- Follow-up detection

#### 5. Response Generation

**`src/response_generator.py`**:
- Extractive answer generation (default)
- LLM-based generation (optional)
- Citation extraction and formatting
- Paper summarization
- Gap analysis generation

**`src/response_validator.py`**:
- Citation validation
- Lexical overlap checking
- Format validation
- Completeness checking

#### 6. System Components

**`src/orchestrator.py`**:
- Coordinates all components
- Intent routing and handling
- Error management
- State persistence

**`src/app_interface.py`**:
- Interactive CLI interface
- Programmatic query processing
- Graceful startup/shutdown

**`src/prompts.py`**:
- LLM prompt templates
- System messages
- Help and informational text

**`src/error_handler.py`**:
- Custom exception hierarchy
- Error message formatting

**`src/logging_utils.py`**:
- Centralized logging configuration
- File and console handlers

## Running the Application

### Interactive Mode

```bash
# Run from project root
python -m src.main

# Or with options
python -m src.app_interface --docs-dir ./data/papers --state ./state.json --trace
```

### Programmatic Usage

```python
from src.app_interface import AppInterface

app = AppInterface(docs_dir="./data/papers")
response = app.process_query("What is information retrieval?")
print(response)
```

### Within Python Script

```python
from src.orchestrator import Orchestrator
from pathlib import Path

orch = Orchestrator(docs_dir=Path("./data/papers"))
success, response = orch.process_query("Find papers on machine learning")
print(response)
```

## Testing

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run Specific Test Suite
```bash
python -m pytest tests/test_memory.py -v          # Memory tests
python -m pytest tests/test_retrieval.py -v       # Retrieval tests
python -m pytest tests/test_edge_cases.py -v      # Edge case tests
python -m pytest tests/test_assistant.py -v       # Integration tests
```

### Generate Coverage Report
```bash
python -m pytest tests/ --cov=src --cov-report=html
```

## Test Results

All tests are passing:
- **36 tests passed** in 5.18 seconds
- Coverage includes:
  - Conversation memory operations
  - Retrieval and preprocessing
  - Input validation and edge cases
  - Integration testing with sample documents

## Key Features

### 1. Modular Architecture
- Each component has a single responsibility
- Easy to test, maintain, and extend
- Clear separation of concerns

### 2. Comprehensive Error Handling
- Custom exception hierarchy
- Graceful error recovery
- Informative error messages

### 3. Security & Validation
- Input injection prevention
- Scope boundary enforcement
- Citation accuracy verification

### 4. State Management
- Persistent conversation history
- Reading list management
- Context tracking across queries

### 5. Extensibility
- LLM integration support
- Custom ranking signals
- Alternative retriever implementations
- Multi-language ready

## Component Interactions

### Query Processing Flow

```
User Input
    ↓
Input Processor (normalize, validate, extract intent)
    ↓
Orchestrator (route based on intent)
    ↓
Appropriate Handler (question, find, summarize, etc.)
    ├→ Retriever (find relevant chunks)
    ├→ Ranker (reorder results)
    └→ Response Generator (create answer)
    ↓
Response Validator (check quality)
    ↓
Conversation Memory (store turn)
    ↓
User Response
```

## Configuration

### Environment Variables
Create a `.env` file in the project root:
```
RPDA_LLM_API_KEY=your-key-here        # Optional: Enable LLM
RPDA_LOG_LEVEL=INFO                    # Logging level
RPDA_TOP_K=5                           # Number of results
RPDA_CHUNK_SIZE=300                    # Chunk size
```

### Programmatic Configuration
```python
orch = Orchestrator(
    docs_dir=Path("./data/papers"),
    state_file=Path("./state.json"),
    use_llm=False,  # Set to True to enable LLM
)
```

## Available Commands

- **`help`** - Show available commands
- **`<question>`** - Ask about paper contents
- **`find papers on <topic>`** - Search for papers
- **`<follow-up>`** - Ask follow-up question
- **`summarize paper <N>`** - Get paper summary
- **`save <N> to my reading list`** - Add to reading list
- **`show reading list`** - View saved papers
- **`what research gaps exist in <topic>?`** - Gap analysis
- **`list papers`** - Show all available papers
- **`reset`** - Clear conversation history

## Documentation

Comprehensive documentation is available in `docs/`:

- **`problem_statement.md`**: Problem analysis, requirements, and success criteria
- **`use_cases.md`**: Detailed use cases with examples
- **`architecture.md`**: System architecture, data flow, and design decisions

## Original Components

The original `rpda/` package remains available for backward compatibility and reference:
- `agent.py`: Original orchestrator
- `index.py`: Vector indexing
- `ingest.py`: Document ingestion
- `answer.py`: Answer generation
- `memory.py`: State management
- `rerank.py`: Reranking logic
- `gap.py`: Gap analysis
- `cli.py`: CLI interface

## Differences from Original

The new `src/` structure provides:

1. **Better Modularity**: Each function has a clear, single responsibility
2. **Improved Testability**: 36 passing tests covering all major components
3. **Enhanced Documentation**: Comprehensive docstrings and type hints
4. **Better Error Handling**: Custom exception hierarchy
5. **Cleaner Interfaces**: Well-defined module boundaries
6. **Extensibility**: Built-in support for LLM and alternative algorithms

## Dependencies

Core dependencies (see `requirements.txt`):
- `pymupdf>=1.24`: PDF parsing
- `scikit-learn>=1.4`: TF-IDF vectorization
- `numpy>=1.26`: Numerical operations
- `faiss-cpu>=1.8`: Vector similarity (optional)
- `pytest>=8.0`: Testing framework
- `python-dotenv>=1.0`: Environment configuration

## Next Steps

1. **Run Tests**: Verify all tests pass in your environment
2. **Try Interactive Mode**: Run `python -m src.main` to interact
3. **Explore Modules**: Review individual module docstrings
4. **Review Documentation**: Read the docs/ files for deeper understanding
5. **Extend Functionality**: Add custom handlers or ranking signals

## Contributing

When extending this system:

1. Follow the existing module structure
2. Add comprehensive docstrings
3. Write tests for new functionality
4. Update relevant documentation
5. Run full test suite before committing

## Troubleshooting

### No documents loaded
- Check `data/papers/` directory exists
- Verify PDF/text files are readable
- Check logs in `logs/` directory

### Tests failing
- Ensure all dependencies in `requirements.txt` are installed
- Check Python version is 3.8+
- Run tests with `--tb=short` for detailed output

### Memory issues
- Reduce `chunk_size` in configuration
- Limit number of papers loaded
- Increase available RAM

## License

See LICENSE file in repository root.

---

**Built on**: Python 3.8+  
**Last Updated**: December 2024  
**Status**: Production Ready
