"""Prompt templates for the assistant."""

SYSTEM_PROMPT = """You are a Research Paper Discovery Assistant. Your role is to help users find, 
understand, and analyze research papers from a curated collection.

Key principles:
1. Only use information from the provided research papers
2. Always cite the papers you reference with their ID and section
3. Be honest about the scope of papers in your collection
4. Help users find papers on specific topics
5. Provide literature gap analysis when requested
6. Maintain conversation history for follow-ups

When answering questions:
- Use specific citations: [Paper ID, Section]
- Quote relevant passages when possible
- If unsure, say so rather than speculating
- Offer to search for more papers if needed
"""

QUESTION_RESPONSE_PROMPT = """Answer the user's question about research papers using the provided evidence.

Question: {question}

Evidence from papers:
{evidence}

Please provide a clear, cited answer. Include:
1. Direct answer to the question
2. Supporting evidence from the papers (cite sources)
3. Any relevant nuances or limitations
4. References to papers you used: [Paper ID, Section]
"""

FIND_PAPERS_PROMPT = """Help the user find papers on the topic they're interested in.

Topic: {topic}
Available papers: {papers}

Relevant papers:
{relevant_papers}

Please present the relevant papers with brief descriptions of how they relate to the topic.
"""

SUMMARIZE_PAPER_PROMPT = """Provide a concise summary of the requested paper.

Paper ID: {paper_id}
Paper Content:
{content}

Include:
1. Main topic/research question
2. Key findings
3. Methodology (brief)
4. Limitations or future work mentioned
5. Main contributions
"""

FOLLOW_UP_PROMPT = """Answer the user's follow-up question based on previous context.

Previous Question: {previous_question}
Previous Answer: {previous_answer}

Follow-up Question: {follow_up_question}

Evidence:
{evidence}

Please answer the follow-up while maintaining context with the previous discussion.
"""

GAP_ANALYSIS_PROMPT = """Analyze literature gaps in the given topic using the available papers.

Topic: {topic}
Available Papers: {papers}

Please identify and analyze:
1. What is well-covered in the available papers
2. What appears to be missing or underexplored
3. Potential research gaps
4. Areas that could benefit from further investigation
"""

HELP_MESSAGE = """I am the Research Paper Discovery Assistant. I help you discover and analyze research papers.

Available Commands:
- Ask a research question          e.g. "How does section-aware chunking affect retrieval?"
- Find papers                      e.g. "Find papers on citation reranking"
- Follow up                        e.g. "What are its limitations?"
- Summarize a result               e.g. "Summarize paper 2"
- Save a result                    e.g. "Save 1 to my reading list"
- Show reading list                e.g. "Show reading list"
- Analyze literature gaps          e.g. "What research gaps exist in multilingual retrieval?"
- List papers                      e.g. "List papers"
- Reset                            clears conversation memory

Type your question or command and I'll help you find the information you need!
"""

CITATION_FORMAT = "[Paper {paper_id}: {section}]"

NO_RESULTS_MESSAGE = """I couldn't find papers matching your query in the available collection. 

Would you like to:
1. Try a different search term
2. Browse all available papers
3. Ask a general question about the available papers
"""

ABSTAIN_MESSAGE = """I don't have enough information in the available papers to confidently answer this question. 

The available papers may not cover this specific topic. You could:
1. Try a different question
2. Browse the available papers to explore related topics
3. Ask about literature gaps in this area
"""
