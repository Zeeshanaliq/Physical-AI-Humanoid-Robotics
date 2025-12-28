<!-- Sync Impact Report:
Version change: 1.0.0 → 1.1.0
Modified principles: Technical Accuracy and Verifiability → Faithfulness to Source Text; Clear and Structured Communication → Accuracy and Reliability; Spec-Driven Clarity → Reader-Friendly Explanations; Practical Applicability → Transparency in AI Behavior; Added new principle: Security and Privacy by Design
Added sections: Selected-Text Mode Constraint, RAG Pipeline Separation, API Standards Compliance, Technical Architecture Constraints, Quality Validation Standards, Documentation Standards
Removed sections: Old book creation principles
Templates requiring updates: ✅ .specify/templates/spec-template.md, ✅ .specify/templates/plan-template.md, ✅ .specify/templates/tasks-template.md
Follow-up TODOs: None
-->
# Integrated RAG Chatbot Development for a Published Book Constitution

## Core Principles

### Faithfulness to Source Text
All chatbot answers must be strictly grounded in the book content; Responses must be traceable to indexed book content; No hallucinations: if information is not present in the book, the chatbot must explicitly say so; All answers must be grounded in book content

### Accuracy and Reliability
AI-generated answers must be accurate and reliable; Every response must map to retrieved chunks; Retrieval accuracy must be tested using sample queries per chapter; Grounding checks ensure responses are properly sourced

### Reader-Friendly Explanations
Clear, reader-friendly explanations for a mixed technical audience; Writing style: professional, clear, and accessible to both technical and non-technical readers; Explanation depth: conceptual overview → practical example → detailed implementation; Avoid unnecessary jargon; explain new terms when introduced

### Transparency in AI Behavior and Limitations
Clear distinction between summaries, direct quotes, and inferred explanations; Chatbot must transparently indicate when information comes from book content versus inference; Selected-text queries must never leak information outside the selection; No external web knowledge injection

### Security and Privacy by Design
Security and privacy must be designed into all aspects of the system; All data handling must follow security best practices; User session data must be protected; System must implement appropriate access controls and audit trails

## Technical and Structural Constraints

### Technology Stack Requirements
Backend framework: FastAPI; Vector database: Qdrant Cloud (Free Tier); Metadata and session storage: Neon Serverless Postgres; LLM integration: OpenAI Agents / ChatKit SDKs; Architecture: modular, service-oriented, and scalable

### Performance Targets
Latency target: < 2 seconds for standard queries (excluding cold starts); System must be optimized for responsive user experience; Performance metrics must be monitored and maintained

### RAG Pipeline Architecture
RAG pipeline must separate retrieval, ranking, and generation clearly; Selected-text mode must restrict answers strictly to the user-highlighted text; Chatbot knowledge source limited to full book content and user-selected text (when selection mode is enabled)

### API and Integration Standards
APIs and SDK usage must follow official OpenAI Agents/ChatKit documentation; Database operations must be auditable and schema-documented; All integrations must follow established patterns and best practices

## Development Workflow and Quality Gates

### Content Constraint Validation
All chatbot answers must be traceable to indexed book content; Selected-text mode must strictly enforce content boundaries; Regular testing must validate that no external knowledge is injected

### Quality Validation Requirements
Retrieval accuracy testing using sample queries per chapter; Grounding checks to ensure every response maps to retrieved chunks; Negative testing for out-of-scope questions; Consistency testing between full-book mode and selected-text mode

### Documentation Standards
Architecture diagrams must be included; RAG workflow clearly explained step-by-step; Database schema and embedding strategy documented; API endpoints described with example requests and responses

## Governance
All implementations must comply with these principles; Amendments require documentation and approval; Content must be verifiable and properly sourced from book material; System must maintain strict adherence to content constraints and privacy requirements

**Version**: 1.1.0 | **Ratified**: 2025-12-11 | **Last Amended**: 2025-12-16