"""Read-only, parameterized SQL templates. No raw SQL accepted from users or LLMs."""
import sqlite3
from pathlib import Path
from .contracts import Plan

COLUMNS = {"diagnosis": "diagnosis", "insurance": "insurance", "facility": "facility",
           "age_group": "age_group", "risk_band": "risk_band", "month": "substr(discharge_date, 1, 7)"}
METRICS = {"overview", "encounters", "readmissions", "readmission_rate", "avg_risk", "avg_los"}

def query(db_path: Path, plan: Plan, min_cohort: int = 10):
    if min_cohort < 10:
        raise ValueError("Minimum cohort size must be at least 10.")
    if plan.group_by not in {*COLUMNS, None} or set(plan.filters) - COLUMNS.keys() or plan.metric not in METRICS:
        raise ValueError("Invalid analytics plan.")
    group = COLUMNS[plan.group_by] if plan.group_by else "'All encounters'"
    clauses = [f"{COLUMNS[key]} = ?" for key in plan.filters]
    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    grouping = f" GROUP BY {group}" if plan.group_by else ""
    sql = f"""SELECT {group} AS cohort, COUNT(*) AS encounters,
       COALESCE(SUM(readmitted_30d), 0) AS readmissions,
       ROUND(100.0 * AVG(readmitted_30d), 2) AS readmission_rate,
       ROUND(AVG(risk_score), 3) AS avg_risk,
       ROUND(AVG(length_of_stay), 2) AS avg_los,
       COALESCE(SUM(CASE WHEN risk_band = 'High' THEN 1 ELSE 0 END), 0) AS high_risk
       FROM encounters{where}{grouping}"""
    params = list(plan.filters.values())
    uri = db_path.resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only=ON")
        raw = [dict(row) for row in conn.execute(sql, params)]
    visible = [row for row in raw if row["encounters"] >= min_cohort]
    suppressed = len(raw) - len(visible)
    if plan.sort in {"asc","desc"} and plan.metric != "overview":
        visible.sort(key=lambda row: row[plan.metric], reverse=plan.sort=="desc")
    else:
        visible.sort(key=lambda row: row["cohort"])
    return visible, sql, params, suppressed
