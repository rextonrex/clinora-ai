# Explaining Clinora in interviews

## 30-second overview

Clinora AI is a personal agentic AI proof of concept for healthcare operations analytics. I wanted to make a structured database accessible to non-technical users without exposing individual records or relying on a model to make up numbers. The system routes a natural-language question, constructs a constrained analysis plan, runs SQLite or local document retrieval, validates the evidence, and returns a readable answer with traceability. I built it using synthetic data so it can be demonstrated safely and reproduced locally.

## Technical talking points

- Why agents? Each stage has a narrow responsibility, typed contracts and observable execution, making failures and decisions easier to debug than one monolithic prompt.
- Why SQLite? It is a lightweight reproducible POC backend. SQL remains the source of numerical truth; the model cannot invent metrics or generate SQL.
- What is RAG? The application chunks local Markdown documents, ranks chunks by keyword overlap with inverse-frequency weighting, and cites the retrieved passages. It uses no embeddings or vector database.
- What does the critic do? Validates counts, numeric bounds, the readmission formula, minimum cohort size and source IDs before release. It is a deterministic evidence critic, not a trained medical model.
- Why mock mode? It enables offline demonstrations, automated regression tests and predictable outputs without API cost. The optional OpenAI service selects valid evidence IDs; invalid responses fall back safely.
- How do you test it? Compare aggregates with independent SQL, test CSV reproducibility, verify route/plan contracts, check guardrail blocks, inject invalid model selections, and smoke-test Streamlit interaction. Evaluation scenarios track expected status, route, metric and evidence citation.
- How would it scale? Replace SQLite with managed PostgreSQL, add authentication and audit logging, stronger privacy controls, robust semantic routing, private retrieval, observability, and deploy after security and domain validation.

## Résumé bullets (only claim what you understand and can demonstrate)

- Built a modular agentic AI healthcare operations proof of concept integrating Python, SQLite, RAG and Streamlit to deliver source-grounded cohort analytics over 2,400 synthetic encounter records.
- Implemented a structured routing, planning, tool-execution, critic and synthesis pipeline with parameterized SQL, cohort suppression, optional OpenAI evidence selection and execution tracing.
- Developed deterministic evaluation and automated tests covering routing, data integrity, source grounding, input guardrails and UI workflows; prepared GitHub Actions CI for reproducible testing.

This is a personal portfolio POC, not a shipped hospital product or work performed for DoubleVerify, Amazon or GXO. Do not present simulated outcomes, unexecuted cloud deployment, or prospective productivity gains as real measured business impact.
