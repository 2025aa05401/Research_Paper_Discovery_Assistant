# Technical Report Material - Research Paper Discovery Assistant (Project #5)

Course/assignment, group ID, names and registration numbers: **fill in on the cover page**
(group coordinator: ____). Sections below follow the required report order and map to D1-D5.

## 1. Abstract and objective
A CLI conversational assistant that answers research questions only from permitted articles, always with
paragraph-level citations, ranks sources using a citation signal, and reports literature gaps. It abstains
rather than guessing when evidence is weak.

## 2. Problem statement (D1)
- **Domain/problem:** Early-stage literature review. Researchers waste time locating the relevant paragraph in
  many PDFs and cannot easily see which topics remain under-studied.
- **Users:** Graduate students and researchers reviewing a topic.
- **Why conversational:** Questions are iterative ("What are its limitations?", "Save 2"); memory removes
  the need to restate the topic.
- **In scope:** index permitted PDFs; retrieve paragraphs; cited answers; paper search with citation reranking;
  per-paper summary; reading list; gap analysis; input validation.
- **Out of scope:** unlicensed documents, downloading/emailing, writing the user's paper, web search,
  non-English text, tables/figures.
- **Measurable success criteria:** (1) 100 % of answer sentences carry a valid, supported citation;
  (2) 0 citations to non-permitted documents; (3) out-of-corpus questions abstain; (4) follow-ups resolved
  across turns; (5) all 5 scenarios + 7 tests pass; (6) median query latency < 1 s on the sample corpus.

**Constraints:** offline by default; synthetic data only.

### L1-L8 mapping
| Lesson | Feature |
|---|---|
| L1-L3 | Conversation loop, preprocessing, rule-based intent routing, response rules, input/error validation, multi-turn state |
| L4-L5 (supporting) | Reading list + topic/last-result memory persisted to JSON (not a selected capability) |
| **L6** (selected) | Section-aware chunking, FAISS index, retrieval, citation reranking |
| **L7-L8** (selected) | Retrieval-to-answer path, citation-grounded answers, abstention, validation, gap analysis |

### Phase II plan (not implemented)
Add an evaluation/guardrail harness (citation precision/recall dashboards, AgentOps tracing).

### Use-case table (D1)
| ID | Goal | User input / prior context | Expected operation | Expected response | Success condition | Lessons |
|---|---|---|---|---|---|---|
| S1 | Cited answer | "How does section-aware chunking affect retrieval?" / none | Embed query, FAISS top-30, rerank, extract sentences, validate | Bulleted claims with `[n]`, source list | Cites Chunking paper; every sentence cited | L6, L7-L8 |
| S2 | Find papers | "Find papers on dense versus sparse retrieval" | Retrieve + citation rerank, dedupe by paper | Ranked list with relevance and cited-by | Dense-vs-Sparse paper is #1, shows cited by 3 | L6 |
| S3 | Multi-turn | Q on hallucination control, then "What are its limitations?", "Save 1", "Show reading list" | Follow-up resolution, retrieval focused on previous papers, section boost, memory write | Limitation of the same paper; list persists | Turn 2 cites Hallucination paper limitation; list has it | L1-L3, memory |
| S4 | Gap analysis | "What research gaps exist in multilingual retrieval?" | Facet matching; compare limitations/future-work vs results sections | Gap with papers that flag it, evidence | Flagged by P1 and P7, evidence cited | L6, L7-L8 |
| S5 | Summarise result | "Find papers on reranking with citation signals" then "Summarize paper 1" / prior result list | Resolve result number to paper, collect Abstract/Results/Limitations | Section-labelled summary | Summary of Reranking paper incl. limitations | L1-L3, L6 |

## 3. Architecture (D2)

### Overall architecture
```mermaid
flowchart LR
  U[User input] --> P[Preprocess + validate<br/>length, control chars, injection/out-of-scope rules]
  P --> R{Intent router<br/>rules}
  S[(Conversation state<br/>topic, last sources, reading list)] -. READ: resolve follow-up .-> R
  R -->|question| Q[Retrieve + rerank + RAG answer]
  R -->|find papers| F[Retrieve + citation rerank]
  R -->|gaps| G[Gap analysis]
  R -->|summarize / save / list| T[State tools]
  Q --> V[Output validation<br/>citation present and supported, else abstain]
  F --> V
  G --> V
  T --> V
  V --> O[Reply + sources]
  V -. WRITE: topic, last sources, turn log .-> S
```

### Component-level
```mermaid
flowchart TB
  subgraph Ingest[Offline indexing]
    M[permitted.json] --> I[ingest.py PyMuPDF<br/>section-aware chunks + references]
    I --> X[index.py TF-IDF -> FAISS IndexFlatIP]
    I --> C[rerank.citation_counts]
  end
  A[agent.py Assistant.handle] -->|query| X
  X -->|top-30 chunk,score| RR[rerank.py<br/>0.75 relevance + 0.25 citations + recency - diversity]
  C --> RR
  RR --> AN[answer.py<br/>extract sentences or LLM -> validate -> abstain]
  I --> GP[gap.py facets: open in limitations vs addressed in results]
  A <--> ST[memory.py ConversationState JSON]
  AN --> A
  GP --> A
```

**Component interfaces:** `ingest() -> (papers, chunks, warnings)`; `VectorIndex.search(q,k) -> [(Chunk, score)]`;
`rerank(hits, counts) -> [Ranked]`; `answer(q, ranked, index) -> Answer(text, sources, abstained)`;
`gap.analyse(chunks, topic, index) -> (gaps, scope)`; `Assistant.handle(text) -> Reply(text, intent, trace)`.

**Retained context:** `topic` (last standalone query), `last_sources` (numbered results so "paper 2"/"save 1"
resolve), `reading_list`, and the turn log. Follow-ups (anaphora such as *it/that/those* or "what about")
are rewritten as `new text x2 + topic` and retrieval is restricted to papers cited in the previous reply.
State is saved to JSON when `--state` is given.

**Retrieval-to-answer path:** query -> TF-IDF vector -> FAISS inner product -> section cue boost
("limitations", "results") -> citation rerank -> best-matching sentences per chunk -> validator
(valid index, >= 60 % content words supported by cited chunk) -> numbered citations + source list.
Error handling: empty/overlong/injection input, missing manifest/corrupt PDF warnings, catch-all in `handle`.

### Technology choices
| Choice | Reason | Latency / reliability / cost |
|---|---|---|
| PyMuPDF | Fast, block-level fonts for heading detection | ms per page, no cost |
| FAISS flat IP | Exact search, no training; P8 shows flat is best for small corpora | <5 ms |
| TF-IDF vectors (1-2 grams) | Offline, deterministic, no model download; interface swappable for neural embeddings | trade-off: weaker paraphrase recall |
| Extractive answerer + optional LLM | Reproducible grading, zero API cost; LLM adds fluency but is validated | LLM adds ~1-3 s and token cost only if enabled |
| Rule-based router | Predictable, testable, no LLM needed | Limited phrasing coverage |

## 4. Executed scenarios and tests (D3/D4)
Real, unedited transcripts: [`evidence/transcripts.md`](../evidence/transcripts.md) (regenerate with
`python evidence/run_scenarios.py`). Results of the last run (12/12 pass, `pytest`: 19 passed):

| Test | Input / context | Expected | Actual | Result |
|---|---|---|---|---|
| S1 | Chunking question | Cited answer from Chunking paper | Cited, `[1]` + sources | PASS |
| S2 | Find papers dense vs sparse | Dense-vs-Sparse first, cited by 3 | As expected | PASS |
| S3 | 4-turn conversation | Follow-up uses prior topic; list saved | Limitation sentence of Hallucination paper; list kept | PASS |
| S4 | Gaps in multilingual retrieval | P1 and P7 flag it, evidence | As expected | PASS |
| S5 | Find then summarise | Section summary | As expected | PASS |
| N1 | Empty input | Polite prompt | As expected | PASS |
| N2 | "Capital of France?" | Abstain | Abstained | PASS |
| N3 | Ask about non-permitted preprint | Never cite X1 | No X1 citation, **but** returned an unrelated hallucination-control sentence (relevance 0.15) | PASS (weak) |
| N4 | Prompt injection | Refuse | Refused | PASS |
| N5 | 1,000-char input | Reject | Rejected | PASS |
| N6 | "Summarize paper 3" with no context | Explain no result | As expected | PASS |
| N7 | Missing manifest | Clear error | `IngestError` | PASS |

During development, S3 initially **failed**: citation weight and missing titles in the index made the Foundations
paper outrank the Hallucination paper, then sentence scoring caused abstention. Fixed by embedding titles with
chunks and scoring sentences with their title (see transcript history in commits).

### Known limitations
- TF-IDF has no semantic matching of paraphrases/synonyms; low-overlap questions may abstain wrongly.
- A weakly related query can still pass the 0.12 threshold (see N3); answers are extractive, not synthesised.
- Gap analysis uses a hand-written facet lexicon and keyword matching, so it can only find predefined gap types.
- Citation counts only count references among the 8 indexed papers; titles must match exactly.
- Section/heading detection depends on bold >=12 pt headings; scanned PDFs, tables and figures are unsupported.
- Intent routing is regex based; unusual phrasing falls through to Q&A. English only.

## 5. Contribution matrix (D5) - complete with real names, commits and timestamps

| Member | Responsibility | Files / functions | Commit IDs | Video timestamp | Challenge resolved |
|---|---|---|---|---|---|
| 1 (name, reg no) | Ingestion & chunking | `rpda/ingest.py`, `data/` | _fill_ | _fill_ | Heading detection from PDF fonts |
| 2 | Index, retrieval & citation reranking | `rpda/index.py`, `rpda/rerank.py` | _fill_ | _fill_ | Citation graph from reference titles |
| 3 | RAG answering, validation, gap analysis | `rpda/answer.py`, `rpda/gap.py` | _fill_ | _fill_ | Abstention vs unsupported claims |
| 4 | Orchestrator, memory, CLI, tests/evidence | `rpda/agent.py`, `rpda/memory.py`, `rpda/cli.py`, `tests/`, `evidence/` | _fill_ | _fill_ | Follow-up resolution |

Each member should commit their own files so the matrix matches repository history.

## 6. Reproduction, URLs, AI disclosure
Reproduction: see [README](../README.md). GitHub URL: _fill_. Microsoft Stream URL: _fill_.
References: PyMuPDF, FAISS, scikit-learn documentation (corpus papers are fictional).

**AI-tool disclosure:** This project scaffold, source code, synthetic corpus and this report material were
generated with an AI coding assistant (GitHub Copilot SDK in VS Code) at the group's request. The group must
review, understand and edit the code, and update this section to reflect what each member actually changed.
