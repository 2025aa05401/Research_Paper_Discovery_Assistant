# Quick Start Guide - Research Paper Discovery Assistant

## 🚀 Getting Started (5 minutes)

### 1. Installation

```bash
# Navigate to project directory
cd C:\Users\asadangi\Projects\research-paper-assistant

# Install dependencies
pip install -r requirements.txt
```

### 2. Run the Application

```bash
# Start interactive session
python -m src.main
```

You should see:
```
============================================================
Research Paper Discovery Assistant
============================================================

Type 'help' for available commands, or 'quit' to exit.

You: 
```

### 3. Try Example Commands

```bash
# Get help
You: help

# Ask a question
You: What is information retrieval?

# Find papers on a topic
You: Find papers on machine learning

# Ask a follow-up
You: What are its limitations?

# View available papers
You: List papers

# Save to reading list
You: Save 1 to my reading list

# View your reading list
You: Show reading list

# Reset conversation
You: reset

# Exit
You: quit
```

## 📁 Project Structure

```
src/                          ← All application code
├── main.py                   ← Run the app: python -m src.main
├── orchestrator.py           ← Core logic
├── app_interface.py          ← User interaction
├── input_processor.py        ← Input validation
├── document_loader.py        ← Load papers
├── preprocessing.py          ← Chunk documents
├── retrieval.py              ← Search papers
├── ranking.py                ← Rank results
├── conversation_memory.py    ← Remember context
├── response_generator.py     ← Generate answers
└── ...

tests/                        ← Test suite (36 tests passing ✓)
├── test_memory.py
├── test_retrieval.py
└── test_edge_cases.py

docs/                         ← Documentation
├── architecture.md           ← System design
├── use_cases.md              ← How to use
└── problem_statement.md      ← Requirements

data/papers/                  ← Research papers (PDF/TXT)
└── P1.pdf through P8.pdf
```

## 🔧 Configuration

### Environment Variables (Optional)

Create a `.env` file:
```bash
RPDA_LOG_LEVEL=INFO
RPDA_TOP_K=5
RPDA_CHUNK_SIZE=300
```

### Python Configuration

```python
from src.app_interface import AppInterface
from pathlib import Path

# Custom configuration
app = AppInterface(
    docs_dir=Path("./data/papers"),
    state_file=Path("./state.json"),  # Persist conversation
    use_llm=False,  # Set True for LLM-based generation
)

response = app.process_query("What is machine learning?")
print(response)
```

## 🧪 Testing

### Run All Tests
```bash
python -m pytest tests/ -v
```

### Run Specific Tests
```bash
python -m pytest tests/test_memory.py -v        # Memory tests
python -m pytest tests/test_retrieval.py -v     # Retrieval tests
python -m pytest tests/test_edge_cases.py -v    # Edge cases
```

### Coverage Report
```bash
python -m pytest tests/ --cov=src --cov-report=html
# Open htmlcov/index.html to view coverage
```

## 📚 Available Commands

| Command | Example | Purpose |
|---------|---------|---------|
| **Question** | "How does vector search work?" | Ask about paper contents |
| **Find Papers** | "Find papers on deep learning" | Search for papers |
| **Follow-up** | "What are its limitations?" | Ask follow-up question |
| **Summarize** | "Summarize paper 2" | Get paper summary |
| **Save** | "Save 3 to my reading list" | Add to reading list |
| **Reading List** | "Show reading list" | View saved papers |
| **Gap Analysis** | "What gaps exist in NLP?" | Literature gap analysis |
| **List All** | "List papers" | Show all papers |
| **Help** | "help" or "?" | Show available commands |
| **Reset** | "reset" | Clear conversation history |

## 💡 Usage Examples

### Example 1: Discover Papers
```
You: Find papers on information retrieval
Assistant: Papers on 'information retrieval':
- Paper 1: Relevance-based retrieval...
- Paper 2: Vector search approaches...
- Paper 3: Neural information retrieval...

You: Summarize paper 1
Assistant: Paper 1 covers:
- Main topic: Information retrieval basics
- Key findings: Document ranking methods
...

You: Save 1 to my reading list
Assistant: Paper 1 added to your reading list.
```

### Example 2: Answer Questions
```
You: What is machine learning?
Assistant: Machine learning is... [Paper 2: Introduction]
This approach enables... [Paper 3: Methods section]

You: How does it differ from deep learning?
Assistant: Machine learning is broader... [Papers 2, 3]
Deep learning specifically... [Papers 1, 4]

You: What research gaps exist?
Assistant: Based on the papers:
Well-covered: Traditional ML approaches
Gaps: Emerging applications in...
```

### Example 3: Build Reading List
```
You: Find papers on natural language processing
You: Save 1 to my reading list
You: Save 2 to my reading list
You: Show reading list
Assistant: Your reading list:
- P1
- P2

You: Save 5 to my reading list
You: Show reading list
Assistant: Your reading list:
- P1
- P2
- P5
```

## 🐛 Troubleshooting

### "No documents found" error
```bash
# Check if papers exist
dir data\papers\
# Should show P1.pdf, P2.pdf, etc.
```

### "Module not found" error
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Tests failing
```bash
# Run with verbose output
python -m pytest tests/ -v --tb=short

# Check specific test file
python -m pytest tests/test_memory.py::TestConversationMemory -v
```

### Application crashes
```bash
# Check logs directory
dir logs\
cat logs\rpda.log
```

## 📖 Documentation

For more detailed information, see:

1. **BUILD_GUIDE.md** - Comprehensive build documentation
2. **docs/architecture.md** - System architecture and design
3. **docs/use_cases.md** - Detailed use case examples
4. **docs/problem_statement.md** - Requirements and analysis

## 🔗 Module Relationships

```
App Interface (CLI)
         ↓
   Orchestrator (Coordinator)
    ↙  ↓  ↘  ↙
Input  Doc  Retrieval  Response  Memory
Proc   Load  & Rank    Gen       & State
         ↓
    User Interaction
```

## ⚙️ Advanced Usage

### Programmatic Query Processing
```python
from src.orchestrator import Orchestrator
from pathlib import Path

orch = Orchestrator(Path("./data/papers"))
success, response = orch.process_query("What is NLP?")

if success:
    print(response)
    # Access conversation state
    print(orch.conversation_state.get_reading_list())
else:
    print(f"Error: {response}")
```

### Custom Configuration
```python
from src.orchestrator import Orchestrator
from src.preprocessing import Preprocessor
from pathlib import Path

# Custom preprocessor
preprocessor = Preprocessor(chunk_size=500, overlap=100)

# Initialize with custom settings
orch = Orchestrator(Path("./data/papers"), state_file=Path("./my_state.json"))
```

### Direct Component Access
```python
# Access retriever directly
results = orch.retriever.retrieve("machine learning", top_k=10)

# Access conversation state
orch.conversation_state.add_to_reading_list("paper1")
orch.conversation_state.save(Path("./state.json"))

# Access response generator
answer, citations = orch.response_generator.generate_answer(
    "What is IR?",
    [chunk.content for chunk in results],
)
```

## 🚨 Important Notes

### Security
- All inputs are validated for injection attacks
- Out-of-scope requests are rejected
- Maximum input size is 500 characters

### Limitations
- Only searches indexed papers
- No real-time web access
- LLM generation is optional (disabled by default)
- English language support only (initially)

### Citation Accuracy
- All answers must be traceable to source documents
- Citations include paper ID and section
- Hallucinations are prevented through evidence validation

## 📞 Support

For issues:
1. Check the BUILD_GUIDE.md
2. Review test examples in tests/
3. Check logs/ directory for error details
4. Run tests to verify system health

## ✅ Verification Checklist

After installation, verify:
- [ ] `python -m src.main` starts the application
- [ ] Can type commands and get responses
- [ ] `python -m pytest tests/ -v` passes all tests
- [ ] Help command displays available options
- [ ] Papers are loaded from data/papers/

## 🎯 Next Steps

1. **Explore Commands**: Try different commands
2. **Build Reading List**: Save papers you're interested in
3. **Review Documentation**: Read docs/architecture.md
4. **Understand Tests**: Review tests/ to understand components
5. **Customize**: Adjust configuration for your needs

---

**Happy Researching! 🎓**

For more detailed information, see **BUILD_GUIDE.md** and the comprehensive documentation in the **docs/** directory.
