from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from config import APP_NAME, APP_TAGLINE, DISCLAIMER, PROVIDER_CONFIG, REVIEW_LENSES
from core.excel_builder import generate_excel_dossier
from graph.workflow import build_trialcraft_graph


st.set_page_config(page_title=f"{APP_NAME} | {APP_TAGLINE}", page_icon="✦", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=Fraunces:opsz,wght@9..144,500;9..144,600&display=swap');
:root { --ink:#17231e; --forest:#245443; --moss:#8fa58a; --paper:#fffdfc; --sidebar:#d9ded5; --sand:#e8e3d7; --gold:#a8792b; --line:#aeb8ad; }
.stApp { background: var(--paper); color: var(--ink); font-family:'DM Sans',sans-serif; }
h1,h2,h3 { font-family:'Fraunces',serif !important; color:var(--ink) !important; letter-spacing:-.025em; }
[data-testid="stHeader"], header { background:var(--sidebar) !important; border-bottom:1px solid var(--line) !important; }
[data-testid="stAppViewContainer"], [data-testid="stAppViewContainer"] > .main { background:var(--paper) !important; }
[data-testid="stToolbar"] { color:var(--forest) !important; }
[data-testid="stSidebar"] { background:var(--sidebar); border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:var(--ink); }
.hero { border-top: 2px solid var(--forest); padding:1.35rem 0 1.5rem 0; margin-bottom:.75rem; }
.eyebrow { font-family:'DM Mono',monospace; text-transform:uppercase; letter-spacing:.13em; color:#507062; font-size:.75rem; font-weight:500; }
.hero h1 { font-size:3.2rem; margin:.16rem 0 .25rem; line-height:1; }
.hero p { max-width:780px; color:#526058; margin:0; font-size:1.03rem; }
.label { font-family:'DM Mono',monospace; text-transform:uppercase; letter-spacing:.1em; color:#64746a; font-size:.68rem; }
.metric-card { background:#fffefa; border:1px solid #d8ded5; border-radius:0; padding:1rem 1.1rem; min-height:108px; }
.metric-value { font-family:'Fraunces',serif; font-size:2rem; color:var(--forest); margin:.2rem 0; }
.metric-note { color:#64746a; font-size:.8rem; }
.source-note { background:#f3f1e8; border-left:3px solid var(--gold); padding:.8rem 1rem; font-size:.88rem; color:#445148; }
button[kind="primary"] { background:var(--forest) !important; color:#fffdf4 !important; border-radius:3px !important; border:1px solid var(--forest) !important; font-weight:600 !important; }
[data-testid="stSidebar"] button[kind="primary"] *, button[kind="primary"] * { color:#fffdf4 !important; -webkit-text-fill-color:#fffdf4 !important; }
div[data-testid="stDownloadButton"] { margin-top: 1rem; }
div[data-testid="stDownloadButton"] button { background:var(--forest) !important; color:#fffdf4 !important; border-radius:10px !important; border:1px solid var(--forest) !important; font-weight:700 !important; font-size:1rem !important; padding:0.9rem 1.2rem !important; width:100% !important; display:inline-flex !important; align-items:center !important; justify-content:center !important; box-shadow:none !important; }
div[data-testid="stDownloadButton"] button:hover { background:#173e34 !important; border-color:#173e34 !important; }
div[data-testid="stDownloadButton"] button * { color:#fffdf4 !important; -webkit-text-fill-color:#fffdf4 !important; }
div[data-testid="stTextInputRootElement"], div[data-testid="stNumberInput"] [data-testid="stNumberInputRootElement"], div[data-testid="stSelectbox"] [data-rac][role="group"], div[data-testid="stTextInput"] input, div[data-testid="stNumberInput"] input, div[data-testid="stSelectbox"] input[role="combobox"], .stTextInput input, .stNumberInput input { background:#fffdf4 !important; color:var(--ink) !important; border:1px solid var(--line) !important; border-radius:3px !important; }
div[data-baseweb="select"] span, div[data-baseweb="select"] input, .stTextInput input::placeholder { color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; }
.stNumberInput button { background:#fffdf4 !important; color:var(--forest) !important; border-color:var(--line) !important; }
div[data-baseweb="select"] > div:hover, .stTextInput input:hover, .stNumberInput input:hover { border-color:var(--forest) !important; }
div[data-baseweb="menu"], div[role="listbox"] { background:#fffdf4 !important; color:var(--ink) !important; border:1px solid var(--line) !important; }
div[data-baseweb="menu"] li, div[role="option"] { background:#fffdf4 !important; color:var(--ink) !important; }
div[data-testid="stMultiSelectTagsContainer"] [data-tag], div[data-testid="stMultiSelectTagsContainer"] [data-tag] *, [data-baseweb="tag"], [data-baseweb="tag"] * { background:var(--forest) !important; color:#fffdf4 !important; fill:#fffdf4 !important; -webkit-text-fill-color:#fffdf4 !important; }
div[data-baseweb="tab-list"], div[role="tablist"] { gap:1.25rem; border-bottom:1px solid var(--line); }
button[data-baseweb="tab"], button[role="tab"] { color:#245443 !important; font-weight:700 !important; padding:0.6rem 0.1rem !important; opacity:1 !important; }
button[data-baseweb="tab"][aria-selected="true"], button[role="tab"][aria-selected="true"] { color:#17231e !important; border-bottom:3px solid var(--forest) !important; }
button[data-baseweb="tab"]:hover, button[role="tab"]:hover { color:#17231e !important; }
label, [data-testid="stWidgetLabel"] p { color:var(--ink) !important; }
div[data-testid="stExpander"], div[data-testid="stMultiSelect"] [role="group"] { border:1px solid var(--line) !important; background:#fffdf4 !important; border-radius:3px !important; }
</style>
""", unsafe_allow_html=True)


def sidebar_inputs() -> dict:
    with st.sidebar:
        st.markdown("<div class='eyebrow'>TrialCraft AI</div>", unsafe_allow_html=True)
        st.header("Design brief")
        indication = st.text_input("Condition / indication", "Non-small cell lung cancer")
        c1, c2 = st.columns(2)
        phase = c1.selectbox("Phase", ["PHASE1", "PHASE2", "PHASE3", "PHASE4"], index=1, format_func=lambda x: x.replace("PHASE", "Phase "))
        study_type = c2.selectbox("Study type", ["Drug / biologic", "Medical device", "Behavioural / other"], index=0)
        primary_endpoint = st.text_input("Primary endpoint", "Progression-free survival")
        design_framework = st.selectbox("Design framework", ["Randomised, parallel-group, superiority", "Single-arm exploratory", "Randomised, non-inferiority", "Observational planning"], index=0)
        intervention = st.text_input("Intervention", "")
        comparator = st.text_input("Comparator", "")
        target_sample_size = st.number_input("Your planning enrolment target", min_value=10, max_value=10000, value=150, step=10)
        st.divider()
        st.header("Statistical assumptions")
        st.caption("Used only for the approximate two-arm time-to-event planning calculation.")
        alpha = st.number_input("Two-sided alpha", 0.01, 0.20, 0.05, 0.01)
        target_power = st.slider("Target power", 0.60, 0.95, 0.80, 0.01)
        hazard_ratio = st.slider("Expected hazard ratio", 0.40, 0.95, 0.70, 0.01)
        event_proportion = st.slider("Expected event proportion", 0.10, 0.95, 0.50, 0.05)
        dropout_rate = st.slider("Expected dropout", 0.00, 0.40, 0.15, 0.01)
        allocation_ratio = st.select_slider("Experimental : comparator allocation", options=[0.5, 0.67, 1.0, 1.5, 2.0], value=1.0)
        st.divider()
        st.header("Review lenses")
        st.caption("Add or remove lenses freely. They create review prompts, never a compliance verdict.")
        core_lenses = st.multiselect("Core protocol & ethics", REVIEW_LENSES["Core protocol"], default=REVIEW_LENSES["Core protocol"], help="Recommended for a first draft of an interventional clinical-study protocol. This is broader than regulation: it includes protocol standards and research-ethics guidance.")
        multi_region_lenses = st.multiselect("Multi-region", REVIEW_LENSES["Multi-region"], default=[])
        electronic_lenses = st.multiselect("Electronic systems", REVIEW_LENSES["Electronic systems"], default=[])
        device_lenses = st.multiselect("Medical device", REVIEW_LENSES["Medical device"], default=["ISO 14155"] if study_type == "Medical device" else [])
        frameworks = core_lenses + multi_region_lenses + electronic_lenses + device_lenses
        with st.expander("AI-assisted design review", expanded=False):
            provider = st.selectbox("AI provider", list(PROVIDER_CONFIG))
            provider_models = PROVIDER_CONFIG[provider]["models"]
            if isinstance(provider_models, dict):
                model_labels = list(provider_models.keys())
                selected_model_label = st.selectbox("Model", model_labels)
                model_name = provider_models[selected_model_label]
            else:
                model_name = st.selectbox("Model", provider_models)
            st.caption(PROVIDER_CONFIG[provider]["help"])
            st.link_button("Get an API key", PROVIDER_CONFIG[provider]["key_url"], use_container_width=True)
            api_key = st.text_input(PROVIDER_CONFIG[provider]["key_label"], type="password", help="Used only for this browser session. It is not written to the Excel dossier.")
        run = st.button("Generate planning dossier", type="primary", use_container_width=True)
    return {"indication": indication, "phase": phase, "study_type": study_type, "primary_endpoint": primary_endpoint, "design_framework": design_framework, "intervention": intervention, "comparator": comparator, "target_sample_size": target_sample_size, "alpha": alpha, "target_power": target_power, "hazard_ratio": hazard_ratio, "event_proportion": event_proportion, "dropout_rate": dropout_rate, "allocation_ratio": allocation_ratio, "frameworks": frameworks, "api_key": api_key, "provider": provider, "model_name": model_name, "run": run}


def show_dashboard(state: dict) -> None:
    inputs, stats, benchmarks, blueprint = state["inputs"], state["stats_data"], state["benchmark_data"], state.get("blueprint")
    ai_status = state.get("ai_status", {"status": "not_configured", "message": "AI-assisted drafting is unavailable."})
    hero_text = blueprint["rationale"] if blueprint else "Deterministic planning statistics and live public-registry evidence are available. Add an AI provider key to generate an AI design review and downloadable dossier."
    st.markdown(f"""<div class='hero'><div class='eyebrow'>Clinical design workbench · draft 01</div><h1>{inputs['indication']}</h1><p>{hero_text}</p></div>""", unsafe_allow_html=True)
    if ai_status["status"] == "applied":
        st.success(ai_status["message"])
    else:
        st.info(ai_status["message"])
    a, b, c, d = st.columns(4)
    for col, label, value, note in [(a, "Planning N", f"{stats['recommended_sample_size']}", "Approximate randomised sample size"), (b, "Required events", f"{stats['required_events']}", "Under stated assumptions"), (c, "Registry records", f"{benchmarks['summary'].get('retrieved', 0)}", "Matching ClinicalTrials.gov studies"), (d, "Posted results", f"{benchmarks['summary'].get('with_posted_results', 0)}", "Registry records with results")]:
        col.markdown(f"<div class='metric-card'><div class='label'>{label}</div><div class='metric-value'>{value}</div><div class='metric-note'>{note}</div></div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    tab_names = ["Feasibility", "Registry evidence"]
    if blueprint:
        tab_names = ["AI design review", *tab_names, "Governance", "Export"]
    tabs = dict(zip(tab_names, st.tabs(tab_names)))
    if blueprint:
        with tabs["AI design review"]:
            st.subheader("AI-generated design narrative")
            st.write(blueprint["rationale"])
            left, right = st.columns([1.15, .85])
            with left:
                st.subheader("Protocol architecture")
                st.dataframe(pd.DataFrame(blueprint["sections"], columns=["Component", "Planning scope"]), hide_index=True, use_container_width=True)
            with right:
                st.subheader("Objectives")
                st.dataframe(pd.DataFrame(blueprint["objectives"]), hide_index=True, use_container_width=True)
                st.subheader("Draft arms")
                st.dataframe(pd.DataFrame(blueprint["arms"]), hide_index=True, use_container_width=True)
            st.subheader("AI synthesis of comparable registry records")
            synthesis = blueprint["registry_evidence_synthesis"]
            st.write(synthesis["summary"])
            st.dataframe(pd.DataFrame({"Patterns to review": synthesis["patterns_to_review"]}), hide_index=True, use_container_width=True)
            st.caption(synthesis["caveat"])
            st.subheader("Design considerations for expert review")
            st.dataframe(pd.DataFrame(blueprint["design_considerations"]), hide_index=True, use_container_width=True)
            st.subheader("Schedule of activities · AI planning skeleton")
            st.dataframe(pd.DataFrame(blueprint["schedule_of_activities"]), hide_index=True, use_container_width=True)
    with tabs["Feasibility"]:
        st.subheader("Transparent planning calculation")
        curve = stats["power_curve"]
        fig = px.line(curve, x="sample_size", y="calculated_power", markers=True, color_discrete_sequence=["#1f4438"])
        fig.add_hline(y=stats["assumptions"]["target_power"], line_dash="dot", line_color="#b68a42", annotation_text="target power")
        fig.update_layout(template="simple_white", height=380, margin=dict(l=0, r=0, t=20, b=0), xaxis_title="Randomised sample size", yaxis_title="Calculated power", yaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("<div class='source-note'>" + "<br>".join(stats["limitations"]) + "</div>", unsafe_allow_html=True)
    with tabs["Registry evidence"]:
        st.subheader("Comparable registered studies")
        st.markdown(f"<div class='source-note'>{benchmarks['caveat']}</div>", unsafe_allow_html=True)
        trials = pd.DataFrame(benchmarks["trials"])
        if not trials.empty:
            shown = trials[["nct_id", "title", "status", "enrollment", "has_results", "countries", "url"]].copy()
            shown["countries"] = shown["countries"].apply(lambda x: ", ".join(x))
            st.dataframe(shown, hide_index=True, use_container_width=True, column_config={"url": st.column_config.LinkColumn("Registry record")})
            countries = pd.DataFrame(benchmarks["summary"].get("top_registry_countries", []), columns=["Country", "Matching registry records"])
            if not countries.empty:
                st.subheader("Registry footprint by country")
                st.bar_chart(countries.set_index("Country"))
        else:
            st.info("No matching registry records were retrieved. Try a broader condition name or run again later.")
    if blueprint:
        with tabs["Governance"]:
            st.subheader("AI review questions and governance gates")
            st.dataframe(pd.DataFrame(blueprint["ai_review_questions"]), hide_index=True, use_container_width=True)
            st.subheader("Review gates, not a compliance result")
            st.dataframe(pd.DataFrame(state["compliance"]), hide_index=True, use_container_width=True)
            st.subheader("Reference set")
            st.dataframe(pd.DataFrame(state["sources"]), hide_index=True, use_container_width=True, column_config={"url": st.column_config.LinkColumn("Source")})
        with tabs["Export"]:
            st.subheader("Your multi-sheet AI planning dossier")
            st.write("The workbook is prepared when the AI design review finishes. It includes AI-generated planning content, transparent statistics, registry evidence, governance prompts, and source provenance.")
            st.download_button("Build & download Excel dossier (.xlsx)", data=st.session_state["dossier_bytes"], file_name=st.session_state["dossier_name"], mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", type="primary", use_container_width=True)


inputs = sidebar_inputs()
if inputs.pop("run"):
    with st.spinner("Tracing assumptions, registry evidence and AI design review..."):
        st.session_state["trial_state"] = build_trialcraft_graph().invoke({"inputs": inputs})
    state = st.session_state["trial_state"]
    if state.get("blueprint"):
        with st.spinner("Preparing your Excel dossier..."):
            path = generate_excel_dossier(state)
            st.session_state["dossier_bytes"] = path.read_bytes()
            st.session_state["dossier_name"] = path.name

if "trial_state" in st.session_state:
    show_dashboard(st.session_state["trial_state"])
else:
    st.markdown("<div class='hero'><div class='eyebrow'>Research / education demo</div><h1>Make the hidden choices visible.</h1><p>Turn an early study idea into a traceable planning dossier—without pretending the draft is a protocol approval.</p></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='source-note'>{DISCLAIMER}</div>", unsafe_allow_html=True)
    st.info("Start from the design brief in the left panel. Without an AI API key, TrialCraft shows deterministic planning statistics and public registry benchmarks. Add a supported provider key to create an AI design review and Excel dossier.")
