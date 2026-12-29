"""Evidence validation before synthesis."""
import math
from .contracts import Source

def validate(rows: list[dict], sources: list[Source], minimum: int) -> None:
    if len({row["cohort"] for row in rows}) != len(rows):
        raise ValueError("Duplicate cohort labels.")
    for row in rows:
        n, r, high = row["encounters"], row["readmissions"], row["high_risk"]
        if not all(isinstance(i, int) for i in (n,r,high)) or not (n >= minimum and 0 <= r <= n and 0 <= high <= n):
            raise ValueError("Invalid aggregate counts.")
        for key in ("readmission_rate", "avg_risk", "avg_los"):
            if not isinstance(row[key],(int,float)) or not math.isfinite(row[key]):
                raise ValueError(f"Invalid numeric evidence: {key}.")
        if not (0 <= row["avg_risk"] <= 1 and row["avg_los"] >= 1):
            raise ValueError("Evidence outside allowed range.")
        if abs(row["readmission_rate"] - (100*r/n)) > 0.011:
            raise ValueError("Readmission rate inconsistent with aggregate counts.")
    ids = [source.id for source in sources]
    if len(ids) != len(set(ids)) or any(not s.excerpt or s.score <= 0 for s in sources):
        raise ValueError("Invalid source-grounding metadata.")
