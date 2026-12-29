from dataclasses import dataclass, field, asdict
from typing import Any

@dataclass(frozen=True)
class Plan:
    route: str
    group_by: str | None = None
    filters: dict[str, str] = field(default_factory=dict)
    metric: str = "overview"
    sort: str = "label"
    explanation: str = ""

@dataclass(frozen=True)
class Source:
    id: str
    title: str
    excerpt: str
    path: str
    score: float

@dataclass
class Trace:
    stage: str
    status: str
    duration_ms: float
    detail: str

@dataclass
class Result:
    question: str
    run_id: str
    status: str
    answer: str
    mode: str
    plan: Plan | None = None
    rows: list[dict[str, Any]] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    trace: list[Trace] = field(default_factory=list)
    sql: str | None = None
    parameters: list[str] = field(default_factory=list)
    suppressed_groups: int = 0
    warnings: list[str] = field(default_factory=list)
    elapsed_ms: float = 0

    def to_dict(self) -> dict:
        return asdict(self)
