"""Clinora AI Streamlit workspace. Run: streamlit run app.py"""
import json
import statistics
import altair as alt
import pandas as pd
import streamlit as st
from clinora.config import Settings
from clinora.orchestrator import ClinoraAgent
from clinora.analytics import query
from clinora.contracts import Plan
from clinora.evaluation import evaluate

st.set_page_config(page_title="Clinora AI | Healthcare intelligence", page_icon="✚", layout="wide")
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {background:#f7f9fa;}
[data-testid="stHeader"] {background:rgba(247,249,250,.94);}
[data-testid="stSidebar"] {background:#102b34;}
[data-testid="stSidebar"] * {color:#e6f3f4;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#b8d0d3;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:7px 6px;}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#bdd0d2;}
[data-testid="stMainBlockContainer"] {max-width:1440px; padding-top:2rem; padding-bottom:3rem;}
h1,h2,h3 {letter-spacing:-.035em;}
[data-testid="stMetric"] {background:white;border:1px solid #dfe9ea;border-radius:14px;padding:16px 18px;min-height:122px;}
[data-testid="stMetricValue"] {color:#0d4149;font-weight:650;}
div[data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px;}
div[data-testid="stDataFrame"] {border:1px solid #e1e8e9;border-radius:9px;overflow:hidden;}
.stButton button {border-radius:8px;font-weight:550;}
.clinora-hero {border-radius:16px;padding:26px 30px;background:linear-gradient(109deg,#102f38,#13545a);color:white;margin-bottom:16px; }
.clinora-hero h1 {margin:0 0 8px;color:white;font-size:2.1rem;}
.clinora-hero p {color:#d0e6e5;margin:0;font-size:1rem;max-width:750px;}
.clinora-meta {font-size:.77rem;text-transform:uppercase;color:#8bdad4;letter-spacing:.14em;font-weight:700;margin-bottom:12px;}
.brand {font-size:1.55rem;font-weight:720;letter-spacing:-.045em;color:#fff;}
.brand-emblem {display:inline-flex;width:34px;height:34px;border-radius:9px;background:#1b807d;align-items:center;justify-content:center;margin-right:7px;color:white;font-size:23px;}
.subtle {color:#6e838a;font-size:.9rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def get_agent():
    return ClinoraAgent(Settings.from_env())

agent = get_agent()
settings = agent.settings

def aggregate(group=None):
    rows, *_ = query(settings.database, Plan("analytics", group_by=group), settings.min_cohort)
    return pd.DataFrame(rows)

@st.cache_data(show_spinner=False)
def snapshot(db_revision):
    return aggregate(), aggregate("diagnosis"), aggregate("month"), aggregate("risk_band"), aggregate("insurance")

overview, diagnosis, months, risk, insurers = snapshot(settings.database.stat().st_mtime_ns)
total = overview.iloc[0]

with st.sidebar:
    st.markdown('<div class="brand"><span class="brand-emblem">+</span> Clinora AI</div>',unsafe_allow_html=True)
    st.caption("Healthcare intelligence workspace")
    st.divider()
    section = st.radio("Workspace", ["Overview", "Agent workspace", "Evaluation", "Knowledge base"], label_visibility="collapsed")
    st.divider()
    st.markdown("**Environment**")
    st.caption("● Offline mock mode" if settings.mode=="mock" else "● OpenAI configured")
    st.caption("2025 · Synthetic data · SQLite")
    st.caption("Designed by Niranjan Babu")
    st.divider()
    st.caption("For demonstration and portfolio use only. Not a clinical decision system.")

def hero(title, subtitle, eyebrow):
    st.markdown(f'<div class="clinora-hero"><div class="clinora-meta">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>',unsafe_allow_html=True)

def bar(frame, x, y, title, fmt=".2f", color="#168780", ytitle=None):
    chart = alt.Chart(frame).mark_bar(color=color, cornerRadiusEnd=5, size=24).encode(
        x=alt.X(x, title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y(y, title=ytitle or title),
        tooltip=[alt.Tooltip(x),alt.Tooltip(y,format=fmt)]
    ).properties(height=285)
    st.altair_chart(chart, width="stretch", theme="streamlit")

def show_overview():
    hero("Healthcare operations overview", "Explore cohort performance, identify simulated readmission patterns and ask the agent for explainable insights.", "OPERATIONS INTELLIGENCE  /  JAN–DEC 2025")
    columns = st.columns(4)
    columns[0].metric("Discharge encounters", f"{int(total.encounters):,}", help="Synthetic encounter rows, not unique patients")
    columns[1].metric("30-day readmission rate", f"{total.readmission_rate:.2f}%", help="Flagged readmissions / discharge encounters")
    columns[2].metric("High-risk encounters", f"{int(total.high_risk):,}", help="Simulated risk score ≥ 0.65")
    columns[3].metric("Average stay", f"{total.avg_los:.2f} days")
    left,right=st.columns([1.15,1])
    with left:
        with st.container(border=True):
            st.subheader("Monthly readmission trend")
            st.caption("Observed 30-day readmissions as a share of discharged encounters")
            trend=alt.Chart(months).mark_line(color="#168780",point=alt.OverlayMarkDef(filled=True,size=48),strokeWidth=3).encode(
                x=alt.X("cohort:N",title=None,axis=alt.Axis(labelAngle=-40)),
                y=alt.Y("readmission_rate:Q",title="Rate (%)",scale=alt.Scale(zero=True)),
                tooltip=[alt.Tooltip("cohort",title="Month"),alt.Tooltip("readmission_rate",title="Rate (%)",format=".2f"),alt.Tooltip("encounters")]
            ).properties(height=285)
            st.altair_chart(trend,width="stretch")
    with right:
        with st.container(border=True):
            st.subheader("Readmissions by diagnosis")
            st.caption("Cohort size is available in tooltips")
            chart=alt.Chart(diagnosis).mark_bar(color="#168780",cornerRadiusEnd=5).encode(
                y=alt.Y("cohort:N",sort="-x",title=None),
                x=alt.X("readmission_rate:Q",title="Rate (%)"),
                tooltip=[alt.Tooltip("cohort",title="Diagnosis"),alt.Tooltip("readmission_rate",format=".2f"),alt.Tooltip("encounters")]
            ).properties(height=285)
            st.altair_chart(chart,width="stretch")
    left,right=st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("Risk distribution")
            bar(risk,"cohort:N","encounters:Q","Encounters",fmt=",d")
    with right:
        with st.container(border=True):
            st.subheader("Insurance mix")
            bar(insurers,"cohort:N","encounters:Q","Encounters",fmt=",d",color="#376e80")
    st.caption("Source: deterministic synthetic encounter dataset · 2,400 records · no real patient data.")

EXAMPLES = [
    "Compare readmission rate by diagnosis",
    "Show high-risk encounters by facility",
    "Show monthly readmission trend",
    "Compare readmission rate by insurance and explain methodology",
    "What is the readmission rate formula?",
    "Show average length of stay by age group",
]

def ask(question):
    if not question.strip():
        return
    with st.spinner("Routing, gathering evidence and validating results…"):
        result = agent.run(question)
    # Avoid displaying or retaining potentially sensitive input if blocked.
    if result.status == "blocked":
        result.question = "Blocked request"
    st.session_state["runs"] = [result, *st.session_state.get("runs",[])][:15]

def show_run(result):
    st.markdown(f"#### {result.question}")
    st.caption(f"Run {result.run_id} · {result.status.replace('_',' ').title()} · {result.mode} · {result.elapsed_ms:.2f} ms")
    for warning in result.warnings:
        st.warning(warning)
    if result.status=="blocked":
        st.warning(result.answer)
    elif result.status in {"unsupported","no_evidence"}:
        st.info(result.answer)
    elif result.status=="error":
        st.error(result.answer)
    else:
        st.markdown(result.answer)
    answer_tab, trace_tab, evidence_tab = st.tabs(["Data & chart", "Agent execution trace", "Evidence & sources"])
    with answer_tab:
        if result.rows:
            frame=pd.DataFrame(result.rows).rename(columns={"cohort":"Cohort","encounters":"Encounters","readmissions":"Readmissions","readmission_rate":"Readmission rate (%)","avg_risk":"Mean risk","avg_los":"Avg stay (days)","high_risk":"High risk"})
            if len(frame)>1:
                metric = {"overview":"Readmission rate (%)","readmission_rate":"Readmission rate (%)","encounters":"Encounters","readmissions":"Readmissions","avg_risk":"Mean risk","avg_los":"Avg stay (days)"}[result.plan.metric]
                chart=alt.Chart(frame).mark_bar(color="#168780",cornerRadiusEnd=5).encode(
                    x=alt.X(metric+":Q",title=metric),y=alt.Y("Cohort:N",sort=None,title=None),
                    tooltip=[alt.Tooltip("Cohort:N"),alt.Tooltip(metric+":Q"),alt.Tooltip("Encounters:Q")]).properties(height=max(180,min(460,35*len(frame))))
                st.altair_chart(chart,width="stretch")
            st.dataframe(frame,hide_index=True,width="stretch")
            st.download_button("Export aggregate CSV",frame.to_csv(index=False),"clinora_aggregate.csv","text/csv",key=f"csv_{result.run_id}")
        else:
            st.caption("No numerical evidence was released for this run.")
    with trace_tab:
        for i, step in enumerate(result.trace,1):
            status = {"ok":"✓","blocked":"⛔","error":"!"}.get(step.status,"·")
            with st.container(border=True):
                a,b=st.columns([4,1])
                a.markdown(f"**{i:02d} · {status} {step.stage}**")
                a.caption(step.detail)
                b.metric("Latency",f"{step.duration_ms:.2f} ms",label_visibility="collapsed")
        if result.plan:
            with st.expander("Structured plan"):
                st.json(result.to_dict()["plan"])
    with evidence_tab:
        if result.sql:
            st.markdown("**[SQL-1] · SQLite aggregate evidence**")
            st.caption("Read-only allowlisted statement; filter values bound separately.")
            st.code(result.sql,language="sql")
            st.json({"parameters":result.parameters, "released_cohorts":len(result.rows), "suppressed_cohorts":result.suppressed_groups})
        for source in result.sources:
            with st.container(border=True):
                st.markdown(f"**[{source.id}] {source.title}**")
                st.caption(f"{source.path} · relevance {source.score:.3f}")
                st.write(source.excerpt)
        if not result.sql and not result.sources:
            st.caption("No source evidence available.")
        # Guardrail-blocked requests are not exported, to avoid retaining sensitive user input.
        if result.status=="success":
            # The export deliberately omits raw question text.
            export=result.to_dict()
            export.pop("question",None)
            st.download_button("Export run evidence (JSON)",json.dumps(export,indent=2),"clinora_run.json","application/json",key=f"json_{result.run_id}")

def show_agent():
    hero("Ask Clinora", "Natural-language analytics powered by an inspectable router, planner, tools, critic and evidence-grounded synthesizer.", "AGENT WORKSPACE")
    st.caption("Use synthetic cohort questions only; never enter personal or clinical information.")
    st.caption("Suggested questions")
    for offset in (0,3):
        for column,question in zip(st.columns(3),EXAMPLES[offset:offset+3]):
            with column:
                if st.button(question,width="stretch",key=question):
                    ask(question)
    with st.form("question_form",clear_on_submit=True):
        question=st.text_area("Ask a healthcare operations question",placeholder="e.g. Show readmission rate by facility",max_chars=600,height=90)
        submitted=st.form_submit_button("Run agent",type="primary")
        if submitted:
            ask(question)
    runs=st.session_state.get("runs",[])
    if runs:
        show_run(runs[0])
        if len(runs)>1:
            with st.expander("Recent run history"):
                st.dataframe(pd.DataFrame([{"Question":r.question,"Status":r.status,"Mode":r.mode,"Latency (ms)":r.elapsed_ms} for r in runs[1:]]),hide_index=True)
            if st.button("Clear session history"):
                st.session_state["runs"]=[]
                st.rerun()
    else:
        st.info("Choose a suggested question or enter your own to inspect the agent's full execution and evidence.")

def show_evaluation():
    hero("Evaluation & safety", "Run deterministic regression checks for routing, analytics, citation grounding, guardrails and unsupported requests.", "QUALITY ASSURANCE")
    st.caption("These are POC regression tests, not healthcare accuracy or production readiness certifications.")
    if st.button("Run evaluation suite",type="primary"):
        with st.spinner("Running offline test scenarios…"):
            st.session_state["eval_results"]=evaluate(ClinoraAgent(Settings(mode="mock",database=settings.database,csv_path=settings.csv_path,knowledge_path=settings.knowledge_path)))
    results=st.session_state.get("eval_results")
    if results:
        n=sum(r["passed"] for r in results)
        a,b,c=st.columns(3)
        a.metric("Passed",f"{n}/{len(results)}")
        b.metric("Pass rate",f"{100*n/len(results):.1f}%")
        c.metric("Median latency",f"{statistics.median(r['latency_ms'] for r in results):.2f} ms")
        st.dataframe(pd.DataFrame(results),hide_index=True,width="stretch")
        st.download_button("Export evaluation report",json.dumps(results,indent=2),"clinora_eval.json","application/json")
    else:
        st.info("Run the suite to measure this environment's execution behavior.")

def show_knowledge():
    hero("Knowledge base", "Review the local documents that support grounded answers and describe the synthetic dataset, metric definitions and limitations.", "RETRIEVAL & GOVERNANCE")
    for path in sorted(settings.knowledge_path.glob("*.md")):
        raw=path.read_text(encoding="utf-8")
        title,_,body=raw.partition("\n")
        with st.expander(title.lstrip("# "),expanded=path.name.startswith("01")):
            st.caption(path.name)
            st.markdown(body)

if section=="Overview": show_overview()
elif section=="Agent workspace": show_agent()
elif section=="Evaluation": show_evaluation()
else: show_knowledge()
