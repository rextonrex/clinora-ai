"""Transparent deterministic router and planner. No arbitrary model-generated SQL."""
import re
from .contracts import Plan
from .data import DIAGNOSES, INSURANCES, FACILITIES, AGE_GROUPS, RISK_BANDS

DIMENSIONS = {
    "diagnosis": ("diagnosis", "diagnoses", "condition", "conditions", "diagnosis category"),
    "insurance": ("insurance", "payer", "payers", "insurance segment"),
    "facility": ("facility", "facilities", "campus", "hospital", "site"),
    "age_group": ("age", "age group", "age band"),
    "risk_band": ("risk", "risk band", "risk group", "risk category"),
    "month": ("month", "monthly", "months", "time"),
}
VALUES = {"diagnosis": DIAGNOSES, "insurance": INSURANCES, "facility": FACILITIES,
          "age_group": AGE_GROUPS, "risk_band": RISK_BANDS}

ANALYTICS = r"\b(?:readmission|readmissions|readmitted|readmit|risk|cohort|discharges?|encounters?|patients?|length of stay|los|diagnos(?:is|es)|insurance|payer|facility|campus|monthly|trend|rate|metrics|overview|kpi|volume)\b"
KNOWLEDGE = r"\b(?:define|definition|what (?:is|are|does)|explain|how (?:is|are|does|do)|mean|meaning|methodology|limitations?|policy|data source|synthetic|privacy|documentation|guardrails?|knowledge base|threshold|formula|calculated)\b"

def route(question: str) -> str:
    q = question.lower()
    analytic = bool(re.search(ANALYTICS, q))
    knowledge = bool(re.search(KNOWLEDGE, q))
    # Definitions and methods should not be mistaken for requests to query data.
    if knowledge and not re.search(r"\b(?:show|compare|breakdown|rank|highest|lowest|total|actual|calculate|report|analyze|analyse|give|list)\b|\bby\s+(?:diagnosis|insurance|facility|risk|age|month)", q):
        return "knowledge"
    if analytic and knowledge:
        return "hybrid"
    if analytic:
        return "analytics"
    if knowledge:
        return "knowledge"
    return "unsupported"

def make_plan(question: str, chosen_route: str) -> Plan:
    q = question.lower().replace("–", "-").replace("—", "-")
    if chosen_route not in {"analytics", "hybrid"}:
        return Plan(chosen_route, explanation="Retrieve project documentation." if chosen_route=="knowledge" else "Outside supported analytics scope.")
    groups = []
    for key, aliases in DIMENSIONS.items():
        if any(re.search(r"\b(?:by|per|across|among|each|compare)\s+(?:the\s+)?"+re.escape(alias)+r"\b", q) for alias in aliases):
            groups.append(key)
    if len(groups) > 1:
        raise ValueError("Use one grouping dimension per query.")
    group = groups[0] if groups else None
    if not group and re.search(r"\b(?:by|per|across|among|each)\s+\w+", q):
        raise ValueError("That grouping is not supported. Use diagnosis, insurance, facility, age group, risk band, or month.")
    if not group and re.search(r"\b(monthly|trend|over time)\b", q):
        group = "month"
    if not group and re.search(r"\b(highest|lowest|rank|top|bottom)\b", q):
        for key, aliases in DIMENSIONS.items():
            if key == "risk_band":
                continue
            if any(re.search(r"\b"+re.escape(alias)+r"\b", q) for alias in aliases):
                group = key
                break
    if re.search(r"\b(?:gender|sex|race|ethnicity|postcode|zip code|doctor|physician|surgeon|mortality|death|cost|billing|revenue)\b", q):
        raise ValueError("That metric or dimension is not in the synthetic schema.")
    if re.search(r"\b(?:exclude|excluding|except|not|without|other than|greater than|less than|between|above|below)\b", q):
        raise ValueError("Only exact single-value cohort filters are supported; use a grouped breakdown for comparison.")
    filters = {}
    for key, values in VALUES.items():
        matches = [val for val in values if re.search(r"(?<!\w)"+re.escape(val.lower().replace("–","-"))+r"(?!\w)", q)]
        if key == "risk_band":
            matches = [val for val in matches if re.search(r"\b"+val.lower()+r"[-\s]+risk\b|\brisk\s+(?:band\s+)?"+val.lower()+r"\b", q)]
        if len(matches) > 1:
            raise ValueError("Multi-value filters are not supported. Ask for a breakdown by that dimension or specify one value.")
        if matches:
            filters[key] = matches[0]
    months = re.findall(r"\b2025-(?:0[1-9]|1[0-2])\b", q)
    if len(set(months)) > 1:
        raise ValueError("Specify one month, or request a monthly trend.")
    if months:
        filters["month"] = months[0]
    if re.search(r"\b20(?:2[0-46-9]|[3-9]\d)\b", q):
        raise ValueError("Synthetic data covers 2025 only.")
    if re.search(r"\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b", q):
        # Avoid silently ignoring dates in analytics requests.
        raise ValueError("Use YYYY-MM for a specific month, e.g. 2025-06.")
    metric = "overview"
    if re.search(r"\b(length of stay|los|stay duration)\b", q): metric = "avg_los"
    elif re.search(r"\brisk score\b", q) and "readmission rate" not in q: metric = "avg_risk"
    elif re.search(r"\b(readmission|readmissions|readmitted|readmit)\b", q):
        metric = "readmissions" if re.search(r"\b(how many|number of|count of|total)\b", q) and "rate" not in q else "readmission_rate"
    elif re.search(r"\b(high[- ]risk)\b", q): metric = "encounters"
    elif re.search(r"\b(count|volume|number|total|how many)\b", q): metric = "encounters"
    sort = "desc" if re.search(r"\b(highest|top|rank|most)\b", q) else "asc" if re.search(r"\b(lowest|bottom|least)\b", q) else "label"
    return Plan(chosen_route, group, filters, metric, sort, "Allowlisted aggregate query with bound filters and minimum cohort threshold.")
