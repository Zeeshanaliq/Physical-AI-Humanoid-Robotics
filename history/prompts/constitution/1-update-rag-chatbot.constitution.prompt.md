---
id: 1
title: "Update RAG Chatbot Constitution"
stage: constitution
date_iso: "2025-12-16"
surface: "agent"
model: "Claude Sonnet 4.5"
feature: "none"
branch: "update-project-constitution"
user: "user"
command: "/sp.constitution"
labels: ["constitution", "rag", "chatbot", "governance"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - ".specify/memory/constitution.md"
tests_yaml: []
---

# Prompt Text
```text
Project: Integrated RAG Chatbot Development for a Published Book

Core principles:
- Faithfulness to source text (responses grounded strictly in book content)
- Accuracy and reliability in AI-generated answers
- Clear, reader-friendly explanations for a mixed technical audience
- Transparency in AI behavior and limitations
- Security and privacy by design

Key standards:
- All chatbot answers must be traceable to indexed book content
- No hallucinations: if information is not present in the book, the chatbot must explicitly say so
- Selected-text mode must restrict answers strictly to the user-highlighted text
- RAG pipeline must separate retrieval, ranking, and generation clearly
- APIs and SDK usage must follow official OpenAI Agents/ChatKit documentation
- Database operations must be auditable and schema-documented

Technical constraints:
- Backend framework: FastAPI
- Vector database: Qdrant Cloud (Free Tier)
- Metadata and session storage: Neon Serverless Postgres
- LLM integration: OpenAI Agents / ChatKit SDKs
- Architecture: modular, service-oriented, and scalable
- Latency target: < 2 seconds for standard queries (excluding cold starts)

Content constraints:
- Chatbot knowledge source limited to:
  - Full book content
  - User-selected text (when selection mode is enabled)
- No external web knowledge injection
- Clear distinction between summaries, direct quotes, and inferred explanations

Quality validation:
- Retrieval accuracy testing using sample queries per chapter
- Grounding checks to ensure every response maps to retrieved chunks
- Negative testing for out-of-scope questions
- Consistency testing between full-book mode and selected-text mode

Documentation standards:
- Architecture diagrams included
- RAG workflow clearly explained step-by-step
- Database schema and embedding strategy documented
- API endpoints described with example requests and responses

Success criteria:
- Chatbot answers are fully grounded in book content
- Selected-text queries never leak information outside the selection
-
```

# Response Text
Updated the project constitution to reflect the requirements for the Integrated RAG Chatbot Development project. The new constitution includes core principles of faithfulness to source text, accuracy and reliability, reader-friendly explanations, transparency in AI behavior, and security by design. It also incorporates technical constraints around the technology stack, performance targets, RAG pipeline architecture, and quality validation requirements.

# Outcome
The constitution file at `.specify/memory/constitution.md` has been updated from version 1.0.0 to 1.1.0, replacing the previous book creation principles with those specific to the RAG chatbot project. The updated constitution ensures all future development will adhere to the specified principles of grounding responses in book content, maintaining accuracy, providing transparency, and implementing security by design.

# Evaluation
The updated constitution successfully captures all the specified requirements and constraints from the user input, providing a solid foundation for the RAG chatbot development project. The version has been incremented appropriately, and the document structure follows the expected format.