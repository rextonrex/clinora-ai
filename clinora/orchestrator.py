"""Router -> planner -> tools -> critic -> synthesizer, with auditable stage timing."""
from time import perf_counter
from uuid import uuid4
from .config import Settings
from .contracts import Result, Trace
from .data import ensure_data
from .guardrails import check_question
from .planner import route, make_plan
from .analytics import query
from .retrieval import retrieve
from .critic import validate
from .llm import LLMService
from .synthesis import synthesize

class ClinoraAgent:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings.from_env()
        ensure_data(self.settings)

    def run(self, question: str) -> Result:
        started = perf_counter()
        result = Result(question, uuid4().hex[:12], "running", "", self.settings.mode)
        def stage(name, callback, detail=lambda _: "Completed"):
            t = perf_counter()
            try:
                value = callback()
                result.trace.append(Trace(name, "ok", round((perf_counter()-t)*1000,2), detail(value)))
                return value
            except Exception:
                result.trace.append(Trace(name, "error", round((perf_counter()-t)*1000,2), "Stage failed safely."))
                raise
        def finish(status, message):
            result.status, result.answer = status, message
            result.elapsed_ms = round((perf_counter()-started)*1000,2)
            return result
        try:
            safe, reason = stage("Guardrails", lambda: check_question(question), lambda x: "Approved aggregate scope" if x[0] else "Request blocked")
            if not safe:
                result.trace[-1].status = "blocked"
                return finish("blocked", reason)
            chosen = stage("Router agent", lambda: route(question), lambda x: f"Route: {x}")
            if chosen == "unsupported":
                return finish("unsupported", "I can answer questions about synthetic readmissions, risk scores, encounter volume, length of stay, and project methodology. Try one of the example questions.")
            result.plan = stage("Planner agent", lambda: make_plan(question, chosen), lambda x: x.explanation)
            if chosen in {"analytics","hybrid"}:
                result.rows, result.sql, result.parameters, result.suppressed_groups = stage(
                    "SQL analytics tool", lambda: query(self.settings.database, result.plan, self.settings.min_cohort),
                    lambda x: f"{len(x[0])} released cohort(s); {x[3]} suppressed")
            if chosen in {"knowledge","hybrid"}:
                result.sources = stage("RAG retrieval tool", lambda: retrieve(question, self.settings.knowledge_path),
                                       lambda x: f"{len(x)} grounded passages")
            stage("Critic / reflection agent", lambda: validate(result.rows, result.sources, self.settings.min_cohort),
                  lambda _: "Count, rate, source and cohort threshold checks passed")
            indices, ids, result.mode, warning = stage("LLM service", lambda: LLMService(self.settings).select(result.plan.metric, result.rows, result.sources),
                                                       lambda x: f"Evidence selection: {x[2]}")
            if warning:
                result.warnings.append(warning)
            answer = stage("Synthesizer agent", lambda: synthesize(result.plan, result.rows, result.sources, indices, ids, result.suppressed_groups),
                           lambda _: "Rendered exclusively from validated evidence and citations")
            return finish("success" if result.rows or result.sources else "no_evidence", answer)
        except ValueError as exc:
            # Planner validation is actionable; all other ValueErrors are internal.
            if result.trace and result.trace[-1].stage == "Planner agent":
                return finish("unsupported", str(exc))
            result.rows, result.sources, result.sql, result.parameters = [], [], None, []
            return finish("error", "The evidence could not be validated; no results were released.")
        except Exception:
            result.rows, result.sources, result.sql, result.parameters = [], [], None, []
            return finish("error", "The workflow could not complete safely. Check the local setup and try again.")
