# Architecture

Clinora is a modular, sequential, agentic workflow with deterministic control flow. Each agent has a separate responsibility and an explicit evidence contract. The implementation uses custom Python orchestration rather than LangGraph or autonomous, open-ended model reasoning.

```mermaid
flowchart TD
    U[Streamlit / CLI] --> G[Input guardrails]
    G -->|Approved| R[Router agent]
    G -->|Blocked| B[Safe response]
    R --> P[Planner agent]
    P -->|Analytics / hybrid| Q[SQL tool]
    P -->|Knowledge / hybrid| K[Keyword RAG tool]
    Q --> S[(Read-only SQLite)]
    K --> D[Local Markdown documents]
    Q --> C[Critic / reflection agent]
    K --> C
    C -->|Validated| L[LLM service: mock / OpenAI]
    C -->|Failure| B
    L --> Y[Synthesizer agent]
    Y --> H[Answer + data + source citations]
    H --> U
```

## Responsibilities

| Stage | Implementation | Responsibility |
| --- | --- | --- |
| Guardrails | `guardrails.py` | Block explicit identifiers, clinical advice and injection patterns; enforce input length. |
| Router | `planner.route` | Choose analytics, knowledge, hybrid or unsupported. |
| Planner | `planner.make_plan` | Resolve allowed dimension, one exact value per filter, metric and sort. |
| Tools | `analytics.py`, `retrieval.py` | Parameterized SQLite aggregation / chunked keyword retrieval. |
| Critic | `critic.py` | Validate counts, rates, ranges, cohort minimum and source metadata. |
| LLM service | `llm.py` | Select evidence IDs; schema checks and deterministic fallback. |
| Synthesizer | `synthesis.py` | Render factual templates directly from validated evidence, with citations. |
| Orchestrator | `orchestrator.py` | Execute the DAG-like branch workflow, record durations, handle failures and return a typed result. |

## Contracts

`Plan` stores the route, group dimension, exact-match filters, primary metric and order. A plan cannot carry raw SQL. `Result` stores run ID, status, answer, effective LLM mode, plan, aggregate rows, source chunks, safe SQL template and bound parameters, suppressed-cohort count, stage trace, warnings and elapsed time.

The mock mode is deterministic (apart from latency and run ID). OpenAI mode selects up to three validated row indices and document IDs using JSON; model-generated numerical or clinical prose is never rendered. Only the primary metric identifier, aggregate cohort labels and source headings are sent. All data queries and knowledge retrieval remain local. There is no persistent conversation memory or uploaded document ingestion.

## Design trade-offs

- Keyword routing and retrieval are transparent and testable but limited to supported phrasing and vocabulary. No semantic embeddings, vector store, trained model, or arbitrary SQL generation are claimed.
- One grouping dimension and exact single-value filters per dimension are supported; multi-dimension cross-tabs, numeric range filters and arbitrary dates are deliberately excluded.
- The critic is deterministic validation, not a separate LLM-based clinical reviewer.
- No production-grade differential privacy, access control, multi-tenant isolation, audit storage, HIPAA/GDPR certification, or live EHR integration. Small-cohort suppression is illustrative only and does not prevent differencing across repeated queries.
- Cloud deployment, managed database, authentication, PII detection and formal model evaluations are future work.
