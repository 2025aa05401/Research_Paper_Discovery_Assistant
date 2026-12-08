# Research Paper Discovery Assistant - Architecture

## System Overview

The Research Paper Discovery Assistant is a conversational AI system designed to help users discover, understand, and analyze research papers from a curated collection. The system uses a modular architecture built on Python with state-of-the-art retrieval and ranking techniques.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     User Interface                           │
│                   (CLI / App Interface)                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                   Orchestrator                               │
│          (Main coordination and routing logic)               │
└─┬──────────────────┬──────────────────┬────────────────────┬─┘
  │                  │                  │                    │
  ▼                  ▼                  ▼                    ▼
Input            Retrieval &         Memory &            Response
Processing       Ranking             Context             Generation
  │                  │                  │                    │
  ├─────────────┐    ├─────────────┐    ├──────────────┐    └───────────────┐
  │             │    │             │    │              │                    │
  ▼             ▼    ▼             ▼    ▼              ▼                    ▼
Validation   Retriever      Conversation   Context      Response         Validation
  │             │           Memory         Manager      Generator        & Formatting
  │             │               │              │            │                │
  └─────────────┘               │              │            └────────────────┘
              │                 │              │                    │
              └─────────────────┴──────────────┴────────────────────┘
                            ▲
                            │
                    Document Processing
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
         Document Loader            Preprocessing
              │                           │
              ├─► PDF/Text files      Chunking
              │                       Section Extraction
              │                       Tokenization
              └───────────────────────────┘
                            │
                            ▼
                       Document Store
                            │
                    ┌───────┴───────┐
                    ▼               ▼
                  Chunks         Metadata
                    │
                    ▼
              TF-IDF Index
                    │
            (Retrieval Results)
```

## Module Organization

### Core Modules

#### 1. **Input Processing** (`input_processor.py`)
- **Responsibility**: Normalize and validate user input
- **Key Functions**:
  - `normalize_input()`: Clean and standardize input text
  - `validate_input()`: Check for security issues and scope
  - `extract_intent()`: Determine what the user wants to do
  - `extract_entities()`: Pull out relevant details from input
- **Security Features**: Injection prevention, scope boundary enforcement

#### 2. **Document Loading** (`document_loader.py`)
- **Responsibility**: Load research papers from disk
- **Key Classes**:
  - `DocumentLoader`: Loads PDF and text files
  - `Document`: Represents a loaded document
- **Supported Formats**: PDF, TXT
- **Features**: Permission filtering, error recovery

#### 3. **Preprocessing** (`preprocessing.py`)
- **Responsibility**: Break documents into manageable chunks
- **Key Classes**:
  - `Preprocessor`: Handles chunking and cleaning
  - `Chunk`: Represents a text segment
- **Features**:
  - Automatic section detection
  - Sliding window chunking with overlap
  - Text normalization and cleaning

#### 4. **Retrieval** (`retrieval.py`)
- **Responsibility**: Find relevant chunks for a query
- **Key Classes**:
  - `Retriever`: Vector search engine
  - `RetrievalResult`: Represents a retrieved chunk
- **Algorithm**: TF-IDF with cosine similarity
- **Features**:
  - Query-based retrieval
  - Document-based retrieval
  - Section-based retrieval

#### 5. **Ranking** (`ranking.py`)
- **Responsibility**: Rerank retrieval results
- **Key Classes**:
  - `Ranker`: Reranking engine
  - `RankingResult`: Ranked result with metadata
- **Signals**:
  - Relevance score
  - Recency (position in results)
  - Diversity (avoid duplicate sources)
  - Citation count (optional)
- **Features**: Score normalization, threshold filtering

#### 6. **Conversation Memory** (`conversation_memory.py`)
- **Responsibility**: Maintain conversation history and context
- **Key Classes**:
  - `ConversationState`: Manages all conversation data
  - `Turn`: Represents a single exchange
- **Capabilities**:
  - Track conversation history
  - Maintain reading list
  - Store last query results
  - Persist state to disk
  - Support context summarization

#### 7. **Context Management** (`context_manager.py`)
- **Responsibility**: Manage operational context
- **Key Class**: `ContextManager`
- **Features**:
  - Context stack for nested queries
  - Retrieved document tracking
  - Retrieval history
  - Follow-up detection
  - Context string building for prompts

#### 8. **Response Generation** (`response_generator.py`)
- **Responsibility**: Create natural language responses
- **Key Class**: `ResponseGenerator`
- **Methods**:
  - Extractive answer generation (default)
  - LLM-based generation (optional)
  - Paper summarization
  - Literature gap analysis
  - Citation extraction and formatting
- **Features**: Citation tracking, evidence linking

#### 9. **Response Validation** (`response_validator.py`)
- **Responsibility**: Ensure response quality
- **Key Class**: `ResponseValidator`
- **Checks**:
  - Valid citation indices
  - Lexical overlap with evidence
  - Response completeness
  - Format validation
- **Purpose**: Catch hallucinations and inconsistencies

#### 10. **Orchestrator** (`orchestrator.py`)
- **Responsibility**: Coordinate all components
- **Key Class**: `Orchestrator`
- **Features**:
  - End-to-end query processing
  - Intent routing
  - Component coordination
  - Error handling
  - State management

#### 11. **Application Interface** (`app_interface.py`)
- **Responsibility**: User interaction
- **Key Class**: `AppInterface`
- **Features**:
  - Interactive CLI session
  - Programmatic query processing
  - Graceful startup/shutdown

#### 12. **Utilities**
- **`logging_utils.py`**: Centralized logging setup
- **`error_handler.py`**: Custom exceptions and error handling
- **`prompts.py`**: Prompt templates for LLM integration

## Data Flow

### Query Processing Pipeline

1. **Input** → User enters a query
2. **Normalize** → Clean and standardize input
3. **Validate** → Check security and scope
4. **Detect Intent** → Understand what user wants (question, find, summarize, etc.)
5. **Route** → Handle based on intent
   - **Question**: Retrieve relevant documents
   - **Find Papers**: Search by topic
   - **Follow-up**: Use previous context
   - **Summarize**: Extract paper summary
   - **Other**: Handle commands
6. **Retrieve** → Find relevant chunks from vector index
7. **Rank** → Reorder results using multiple signals
8. **Generate** → Create natural language response
9. **Validate** → Check response quality
10. **Store** → Add to conversation memory
11. **Return** → Display response to user

## Key Technologies

- **Python 3.8+**: Primary language
- **PyMuPDF**: PDF parsing
- **scikit-learn**: TF-IDF vectorization
- **FAISS**: Vector similarity search (future)
- **numpy**: Numerical operations
- **pytest**: Testing framework

## Configuration & Customization

### Environment Variables
- `RPDA_LLM_API_KEY`: Enable LLM-based generation
- `RPDA_LLM_BASE_URL`: Custom LLM endpoint
- `RPDA_LLM_MODEL`: Model selection

### Adjustable Parameters
- **Chunk Size**: Control text segment length
- **Top-K**: Number of results to retrieve
- **Score Threshold**: Minimum relevance score
- **Context Window**: Maximum conversation history

## Error Handling

The system implements comprehensive error handling:

1. **Input Validation Errors**: Caught by input processor
2. **Document Loading Errors**: Handled gracefully with warnings
3. **Retrieval Errors**: Fall back to simpler search
4. **Generation Errors**: Provide abstention message
5. **System Errors**: Logged for debugging

Custom exception hierarchy:
- `RPDAError` (base)
  - `DocumentLoadError`
  - `PreprocessingError`
  - `RetrievalError`
  - `ValidationError`
  - `ResponseGenerationError`
  - `MemoryError`
  - `ContextError`

## Extension Points

The architecture supports several extensions:

1. **Alternative Retrievers**: Swap retrieval algorithm
2. **LLM Integration**: Use different LLM providers
3. **Ranking Strategies**: Add new ranking signals
4. **Storage Backends**: Replace JSON state with database
5. **New Intents**: Add custom user commands
6. **Multi-modal Support**: Handle images, tables, etc.

## Performance Considerations

- **Index Building**: O(n*m) where n=documents, m=average chunk size
- **Retrieval**: O(n*k) where n=chunks, k=top results
- **Memory**: Chunks stored in memory for speed
- **Latency**: <500ms for typical queries

## Future Enhancements

1. FAISS integration for faster similarity search
2. Multiple language support
3. Cross-document relationship tracking
4. Advanced query expansion
5. Semantic understanding improvements
6. User preference learning
7. Real-time document indexing
8. GraphDB for citation networks
