from .contracts import Plan, Source

LABELS = {"overview": "cohort overview", "encounters": "encounter volume", "readmissions": "readmission count", "readmission_rate": "30-day readmission rate",
          "avg_risk": "mean synthetic risk score", "avg_los": "average length of stay"}

def line(row: dict, metric: str) -> str:
    name = row["cohort"]
    n = row["encounters"]
    if metric == "encounters":
        return f"**{name}:** {n:,} discharge encounters."
    if metric == "readmissions":
        return f"**{name}:** {row['readmissions']:,} readmissions across {n:,} encounters."
    if metric == "avg_risk":
        return f"**{name}:** mean simulated risk score {row['avg_risk']:.3f} across {n:,} encounters."
    if metric == "avg_los":
        return f"**{name}:** average stay {row['avg_los']:.2f} days across {n:,} encounters."
    if metric == "readmission_rate":
        return f"**{name}:** {row['readmission_rate']:.2f}% ({row['readmissions']:,} of {n:,} encounters)."
    return (f"**{name}:** {n:,} encounters; {row['readmission_rate']:.2f}% readmission rate "
            f"({row['readmissions']:,} readmissions); mean simulated risk {row['avg_risk']:.3f}; "
            f"average stay {row['avg_los']:.2f} days; {row['high_risk']:,} high-risk encounters.")

def synthesize(plan: Plan, rows: list[dict], sources: list[Source], indices: list[int],
               ids: list[str], suppressed: int) -> str:
    sections = []
    if plan.route in {"analytics","hybrid"}:
        scope = ", ".join(f"{k.replace('_',' ')}: {v}" for k,v in plan.filters.items()) or "all 2025 encounters"
        sections.append(f"### {LABELS[plan.metric].capitalize()}\nScope: {scope}.")
        if rows:
            sections.append("\n".join("- "+line(rows[i], plan.metric)+" [SQL-1]" for i in indices))
            if len(rows)>len(indices):
                sections.append(f"The evidence table contains all {len(rows)} released cohorts.")
        else:
            sections.append("No cohort meets the minimum release threshold. No numerical results disclosed.")
        if suppressed:
            sections.append(f"{suppressed} cohort(s) suppressed because their size was below the release threshold.")
    if plan.route in {"knowledge","hybrid"}:
        sections.append("### Knowledge base")
        chosen = [next(s for s in sources if s.id == source_id) for source_id in ids]
        sections.extend(f"{s.excerpt} [{s.id}]" for s in chosen)
        if not chosen:
            sections.append("No sufficiently relevant local source was retrieved. Try a question about metric definitions, data provenance, risk bands or guardrails.")
    sections.append("_Synthetic demonstration data only. Not clinical advice or evidence about real hospitals._")
    return "\n\n".join(sections)
