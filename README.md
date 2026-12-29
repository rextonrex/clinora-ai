# Clinora AI
### Explainable agentic healthcare analytics

**Personal portfolio proof of concept · Niranjan Babu**

Clinora turns natural-language questions into traceable healthcare operations insights using synthetic encounter data, an explicit multi-agent workflow, SQLite analytics, and document-grounded retrieval. The goal is to make aggregate analytics accessible to a non-technical operations team without allowing a language model to invent figures or expose individual records.

> **Scope:** synthetic demonstration only. Not a clinical product, a real hospital dataset, a validated prediction model, or a reproduction of DoubleVerify's QE platform.

## What it does

- **Overview:** readmission rates, discharge volume, simulated risk and average length of stay, with diagnosis, insurer and monthly breakdowns.
- **Agent workspace:** ask questions, inspect the route and analysis plan, see verified aggregate results and source citations, export CSV or structured run evidence.
- **Knowledge base:** local Markdown retrieval with explainable keyword ranking and passage-level source IDs.
- **Evaluation:** run regression scenarios for routing, analytics, citation grounding, privacy and injection safeguards. See live test latency and export results.
- **Two execution modes:** offline deterministic mock by default; optional OpenAI evidence selection with contract validation and safe fallback.

## Quick start

Requirements: Python 3.11 or 3.12 (verified locally on 3.12), macOS/Linux/Windows, and internet for initial dependency installation. No API key is required.

Download and unzip the repository, open the `clinora-ai` folder in VS Code, then in its terminal:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m clinora.data
streamlit run app.py
```

Windows PowerShell: replace the activation command with `.\.venv\Scripts\Activate.ps1`. Open the URL printed by Streamlit, usually http://localhost:8501. Press Ctrl-C to stop the server.

The deterministic generator recreates the CSV and SQLite database. The application also initializes the database automatically if needed.

### Example questions

- Compare readmission rate by diagnosis
- Show high-risk encounters by facility
- Show monthly readmission trend
- Show average risk score by insurance
- Show readmission rate by facility for Medicare
- Show encounter volume by age group for 2025-06
- What is the readmission rate formula?
- Compare readmission rate by insurance and explain methodology

The parser supports a focused query grammar, not unrestricted natural language. Use one grouping dimension and one exact value per filter; unsupported requests are handled transparently.

## Architecture

```mermaid
flowchart LR
    A[User question] --> B[Guardrails]
    B --> C[Router]
    C --> D[Planner]
    D --> E[Read-only SQL]
    D --> F[Keyword RAG]
    E --> G[Critic]
    F --> G
    G --> H[LLM evidence selection]
    H --> I[Synthesizer]
    I --> J[Answer + trace + evidence]
```

| Layer | Stack |
| --- | --- |
| UI & visualizations | Streamlit, Pandas, Altair |
| Agent workflow | Python, custom router/planner/critic/synthesizer |
| LLM abstraction | Mock mode, optional OpenAI Python SDK, JSON response contract |
| Data & retrieval | SQLite, SQL, local CSV generation, document chunking, keyword RAG |
| Engineering | Git, GitHub Actions, unittest, environment configuration |

See [architecture](docs/architecture.md) and [data strategy](docs/data-strategy.md).

## Optional OpenAI mode

The core workflow does not require or send arbitrary prompts to an LLM. OpenAI mode is an optional, bounded evidence selector, not the source of facts. Configure it only with synthetic data.

```bash
cp .env.example .env
```

Edit the local `.env` with your own API key and a model available to your API account:

```dotenv
CLINORA_MODE=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Restart Streamlit after editing. Model access and billing are separate from ChatGPT subscriptions. No actual API key is included. If the SDK call fails or the evidence selection contract is invalid, Clinora uses deterministic mock synthesis and displays a warning. The live provider call requires your own credentials and was not verified against a live API; the contract and fallback were tested with mocked responses.

## Verified baseline

Local validation: 12 automated tests and 19 evaluation scenarios passed on Python 3.12. See the [sample evaluation report](docs/evaluation-report.json). Latency values are environment-specific, not production benchmarks.

## Run quality checks

```bash
python -m unittest discover -s tests -v
python -m scripts.evaluate --output evaluation-report.json
python -m scripts.demo "Compare readmission rate by diagnosis" --json
```

The CI workflow runs the same tests on Python 3.11 and 3.12 when pushed to GitHub. It is provided but has not yet run on GitHub.

## Repository layout

```
clinora-ai/
├── app.py                       # Streamlit workspace
├── clinora/                     # Backend and agent contracts
│   ├── analytics.py             # Allowlisted SQL
│   ├── config.py                # .env-based configuration
│   ├── contracts.py             # Structured plan/result/trace
│   ├── critic.py                # Evidence validation
│   ├── data.py                  # Synthetic CSV & SQLite loader
│   ├── evaluation.py            # Regression cases
│   ├── guardrails.py            # Input scope checks
│   ├── llm.py                   # Mock / OpenAI service
│   ├── orchestrator.py          # Execution orchestration
│   ├── planner.py               # Router and planner
│   ├── retrieval.py             # Local keyword RAG
│   └── synthesis.py             # Grounded response rendering
├── data/encounters.csv          # 2,400 synthetic discharge records
├── knowledge/                   # Local document corpus
├── tests/                       # Unit, integration, and UI tests
├── scripts/                     # CLI demo and evaluation
├── docs/                        # Architecture, data, interview guide
├── .github/workflows/ci.yml      # GitHub Actions
├── .env.example
└── requirements.txt
```

## Publish to your GitHub account

After reviewing source and running the tests, create a new empty repository named `clinora-ai` in your GitHub account (no autogenerated README). From the extracted folder:

```bash
git init -b main
git add .
git commit -m "feat: launch Clinora AI healthcare analytics POC"
git remote add origin https://github.com/YOUR_USERNAME/clinora-ai.git
git push -u origin main
```

If Git asks for authentication, use GitHub CLI (`gh auth login`) or your configured Git credential manager. Never share your password, personal access token or API key in chat. Settings, local DB, virtual environment and secrets are ignored by Git.

## Next steps

AWS deployment, authentication, managed database, richer semantic retrieval, production observability and privacy safeguards are planned enhancements, not implemented features. This version is local-first and requires independent review before any real healthcare use.

See [interview guide](docs/interview-guide.md) for a truthful description of the project and its implementation.
