# Governance, guardrails and limitations

Clinora supports read-only aggregated analytics. A minimum cohort size of 10 is applied before results are returned. Small cohorts are suppressed, and no individual patient rows are exposed. This threshold is a demonstration safeguard, not formal anonymization or certification.

The workflow routes questions to analytics, knowledge retrieval, or both. It builds an allowlisted SQL plan with parameterized filters; the critic validates output structure and numerical consistency. Source-grounded responses cite SQL evidence and relevant local knowledge passages.

The mock LLM mode operates offline and generates deterministic responses from evidence. Optional OpenAI mode sends only aggregate row labels and local document headings to select presentation highlights. If the provider is unavailable or returns an invalid contract, Clinora falls back to deterministic synthesis. No live healthcare system, electronic health record, or clinical decision service is connected.
