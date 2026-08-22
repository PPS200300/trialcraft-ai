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
label, [data-testid="stWidgetLabel"] p { color:var(--ink) !important; font-size: 0.88rem !important; }
div[data-testid="stExpander"], div[data-testid="stMultiSelect"] [role="group"] { border:1px solid var(--line) !important; background:#fffdf4 !important; border-radius:3px !important; }
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] { width: 100% !important; display: flex !important; justify-content: space-between !important; align-items: center !important; }
[data-testid="stSidebar"] [data-testid="stTooltipIcon"], [data-testid="stSidebar"] [data-testid="stTooltipHoverTarget"], [data-testid="stSidebar"] [data-testid="stWidgetLabel"] button { background: transparent !important; background-color: transparent !important; border: none !important; box-shadow: none !important; padding: 0 !important; margin: 0 !important; display: inline-flex !important; align-items: center !important; }
[data-testid="stSidebar"] [data-testid="stTooltipIcon"] svg, [data-testid="stSidebar"] [data-testid="stTooltipHoverTarget"] svg, [data-testid="stSidebar"] [data-testid="stWidgetLabel"] button svg { width: 14px !important; height: 14px !important; fill: none !important; stroke: #8a9688 !important; color: #8a9688 !important; opacity: 0.85 !important; }
[data-testid="stSidebar"] [data-testid="stTooltipIcon"]:hover svg, [data-testid="stSidebar"] [data-testid="stTooltipHoverTarget"]:hover svg, [data-testid="stSidebar"] [data-testid="stWidgetLabel"] button:hover svg { stroke: var(--forest) !important; fill: none !important; opacity: 1 !important; }
div[data-testid="stExpander"] [data-testid="stTooltipIcon"], div[data-testid="stExpander"] [data-testid="stTooltipHoverTarget"], div[data-testid="stExpander"] [data-testid="stWidgetLabel"] button { background: #fffdf4 !important; background-color: #fffdf4 !important; }
div[data-baseweb="popover"], div[data-baseweb="tooltip"], [data-testid="stTooltipContent"] { background: var(--sidebar) !important; color: #17231e !important; border: 1.5px solid #ffffff !important; box-shadow: 0 4px 18px rgba(255, 255, 255, 0.45), 0 2px 8px rgba(23, 35, 30, 0.18) !important; border-radius: 6px !important; font-size: 0.82rem !important; }
div[data-baseweb="popover"] *, div[data-baseweb="tooltip"] *, [data-testid="stTooltipContent"] * { color: #17231e !important; }
</style>
""", unsafe_allow_html=True)


def sidebar_inputs() -> dict:
    with st.sidebar:
        st.markdown("<div class='eyebrow'>TrialCraft AI · Workbench</div>", unsafe_allow_html=True)
        st.header("1. Clinical design brief")
        indication = st.text_input(
            "Condition / indication",
            "Non-small cell lung cancer",
            help="The primary disease, condition, or therapeutic target being investigated."
        )
        c1, c2 = st.columns(2)
        phase = c1.selectbox(
            "Phase",
            ["PHASE1", "PHASE2", "PHASE3", "PHASE4"],
            index=1,
            format_func=lambda x: x.replace("PHASE", "Phase "),
            help="Clinical development stage: Phase 1 (Safety/Dose), Phase 2 (Efficacy/Proof of Concept), Phase 3 (Confirmatory), Phase 4 (Post-Marketing)."
        )
        study_type = c2.selectbox(
            "Study type",
            ["Drug / biologic", "Medical device", "Cell / Gene therapy", "Behavioural / other"],
            index=0,
            help="Regulated intervention modality governing standard GCP, ISO, or GCTP compliance pathways."
        )
        
        endpoint_type = st.selectbox(
            "Endpoint data type",
            ["Time-to-Event (Survival)", "Binary (Proportions / Response Rate)", "Continuous (Means / Change from Baseline)"],
            index=0,
            help="Statistical nature of the primary measurement: Survival (Log-rank/HR), Binary (ORR/Risk Diff), or Continuous (Mean difference/t-test)."
        )
        
        default_endpoints = {
            "Time-to-Event (Survival)": "Progression-free survival (PFS)",
            "Binary (Proportions / Response Rate)": "Objective Response Rate (ORR, RECIST 1.1)",
            "Continuous (Means / Change from Baseline)": "Change from baseline in tumor lesion sum (mm)",
        }
        primary_endpoint = st.text_input(
            "Primary endpoint",
            default_endpoints.get(endpoint_type, "Overall Survival"),
            help="The principal variable used to assess the primary trial objective and power the sample size."
        )
        
        design_framework = st.selectbox(
            "Design framework",
            ["Randomised, parallel-group, superiority", "Single-arm exploratory", "Randomised, non-inferiority", "Adaptive dose-expansion", "Observational / Registry planning"],
            index=0,
            help="Core trial architecture: Superiority tests if experimental is better; Non-inferiority tests if it is not unacceptably worse by margin (\u0394)."
        )
        is_non_inf = "non-inferiority" in design_framework.lower()

        c_int, c_comp = st.columns(2)
        intervention = c_int.text_input(
            "Intervention",
            "Investigational Monoclonal Antibody",
            help="The investigational medicinal product (IMP), device, or therapeutic regimen."
        )
        comparator = c_comp.text_input(
            "Comparator",
            "Standard of Care Chemotherapy",
            help="Active control, standard of care (SoC), or placebo control arm."
        )
        biomarkers = st.text_input(
            "Target biomarkers / subpopulation",
            "EGFR Exon 19 del / L858R positive; PD-L1 TPS \u2265 1%",
            help="Specific molecular alterations, genomic mutations, or histological subsets required for eligibility."
        )
        target_sample_size = st.number_input(
            "Your planning enrolment target",
            min_value=10,
            max_value=10000,
            value=180,
            step=10,
            help="Sponsor target recruitment goal to compare against the statistical required sample size."
        )
        
        st.divider()
        st.header("2. Statistical engine & power")
        st.caption(f"Configuring statistical assumptions for {endpoint_type}.")
        
        c_al, c_pow = st.columns(2)
        alpha = c_al.number_input(
            "Alpha (\u03b1)",
            0.001,
            0.20,
            0.05,
            0.01,
            help="Type I error rate (false positive threshold), typically 0.05 two-sided or 0.025 one-sided."
        )
        target_power = c_pow.slider(
            "Target power (1-\u03b2)",
            0.60,
            0.99,
            0.80,
            0.01,
            help="Probability of detecting a true treatment effect (1 - Type II error rate), typically 80% or 90%."
        )
        allocation_ratio = st.select_slider(
            "Allocation ratio (Exp : Ctrl)",
            options=[0.5, 0.67, 1.0, 1.5, 2.0],
            value=1.0,
            help="Randomization ratio: 1.0 (1:1 balanced), 2.0 (2:1 favoring experimental), 0.5 (1:2 favoring control)."
        )
        dropout_rate = st.slider(
            "Anticipated dropout / non-evaluable",
            0.00,
            0.40,
            0.10,
            0.01,
            help="Expected proportion of enrolled patients who discontinue or are lost to follow-up before endpoint evaluation."
        )

        # Dynamic Endpoint inputs
        hazard_ratio = 0.70
        event_proportion = 0.50
        p_control = 0.30
        p_experimental = 0.50
        non_inferiority_margin = 0.10
        mean_difference = 0.50
        standard_deviation = 1.20

        if endpoint_type == "Time-to-Event (Survival)":
            hazard_ratio = st.slider(
                "Expected hazard ratio (HR)",
                0.30,
                0.95,
                0.70,
                0.01,
                help="Relative hazard rate between experimental and comparator (< 1.0 indicates reduced risk of event/death)."
            )
            event_proportion = st.slider(
                "Expected event maturity / proportion",
                0.10,
                0.95,
                0.55,
                0.05,
                help="Proportion of patients expected to experience the event (e.g. progression or death) by final analysis cut-off."
            )
        elif endpoint_type == "Binary (Proportions / Response Rate)":
            c_p1, c_p2 = st.columns(2)
            p_control = c_p1.slider(
                "Control response (P_ctrl)",
                0.05,
                0.90,
                0.30,
                0.05,
                help="Historical or expected response rate / cure rate in the control group."
            )
            p_experimental = c_p2.slider(
                "Exp response (P_exp)",
                0.05,
                0.95,
                0.50,
                0.05,
                help="Target anticipated response rate in the experimental intervention group."
            )
            if is_non_inf:
                non_inferiority_margin = st.slider(
                    "Non-inferiority margin (\u0394)",
                    0.01,
                    0.25,
                    0.10,
                    0.01,
                    help="Maximum acceptable clinical loss in efficacy that still demonstrates non-inferiority."
                )
        elif endpoint_type == "Continuous (Means / Change from Baseline)":
            c_m, c_sd = st.columns(2)
            mean_difference = c_m.number_input(
                "Expected mean \u0394",
                value=0.60,
                step=0.10,
                help="Expected difference in mean change from baseline between the two study arms (\u03bc_exp - \u03bc_ctrl)."
            )
            standard_deviation = c_sd.number_input(
                "Assumed SD (\u03c3)",
                value=1.20,
                step=0.10,
                help="Pooled standard deviation of the continuous variable across the study population."
            )
            if is_non_inf:
                non_inferiority_margin = st.number_input(
                    "Non-inf margin (\u0394)",
                    value=0.20,
                    step=0.05,
                    help="Maximum acceptable difference in mean outcome deemed clinically non-inferior."
                )

        st.divider()
        st.header("3. Regulatory review lenses")
        st.caption("Customizable audit prompts for trial governance and ICH/FDA alignment.")
        core_lenses = st.multiselect(
            "Core protocol & ethics",
            REVIEW_LENSES["Core protocol"],
            default=REVIEW_LENSES["Core protocol"],
            help="Global benchmark standards (ICH E6 GCP, ICH M11, ICH E9 Estimands, SPIRIT 2025, Declaration of Helsinki)."
        )
        multi_region_lenses = st.multiselect(
            "Multi-region (ICH E17)",
            REVIEW_LENSES["Multi-region"],
            default=["ICH E17"],
            help="Planning multi-regional trials, regional pooled analysis, and ethnicity/intrinsic factors."
        )
        electronic_lenses = st.multiselect(
            "Electronic systems (21 CFR Part 11)",
            REVIEW_LENSES["Electronic systems"],
            default=[],
            help="Regulations for electronic records, ePRO, computerized systems validation, and audit trails."
        )
        device_lenses = st.multiselect(
            "Medical device",
            REVIEW_LENSES["Medical device"],
            default=["ISO 14155"] if study_type == "Medical device" else [],
            help="ISO 14155 GCP standards for human medical device investigations and ISO 13485 QMS."
        )
        frameworks = core_lenses + multi_region_lenses + electronic_lenses + device_lenses

        # Registry search filters
        with st.expander("Registry Search Filters (ClinicalTrials.gov)", expanded=False):
            status_filter = st.selectbox(
                "Study status",
                ["ALL", "RECRUITING", "ACTIVE_NOT_RECRUITING", "COMPLETED", "TERMINATED"],
                index=0,
                help="Filter ClinicalTrials.gov studies by recruitment lifecycle status."
            )
            study_type_filter = st.selectbox(
                "Study modality filter",
                ["ALL", "INTERVENTIONAL", "OBSERVATIONAL"],
                index=0,
                help="Filter study records by interventional trials vs observational registries."
            )
            results_only = st.checkbox(
                "Only studies with posted results",
                value=False,
                help="Filter for registered studies that have submitted results data to ClinicalTrials.gov."
            )

        with st.expander("AI Co-Pilot & Provider Keys", expanded=False):
            provider = st.selectbox(
                "AI provider",
                list(PROVIDER_CONFIG),
                help="Select your preferred LLM provider for the clinical design synthesis."
            )
            provider_models = PROVIDER_CONFIG[provider]["models"]
            if isinstance(provider_models, dict):
                model_labels = list(provider_models.keys())
                selected_model_label = st.selectbox("Model", model_labels, help="Specific model version.")
                model_name = provider_models[selected_model_label]
            else:
                model_name = st.selectbox("Model", provider_models, help="Specific model version.")
            st.caption(PROVIDER_CONFIG[provider]["help"])
            st.link_button("Get an API key", PROVIDER_CONFIG[provider]["key_url"], use_container_width=True)
            api_key = st.text_input(
                PROVIDER_CONFIG[provider]["key_label"],
                type="password",
                help="Used only for this browser session. It is never saved to disk or exported in dossiers."
            )

        run = st.button("Generate planning dossier", type="primary", use_container_width=True)

    return {
        "indication": indication, "phase": phase, "study_type": study_type, "endpoint_type": endpoint_type,
        "primary_endpoint": primary_endpoint, "design_framework": design_framework, "is_non_inferiority": is_non_inf,
        "intervention": intervention, "comparator": comparator, "biomarkers": biomarkers,
        "target_sample_size": target_sample_size, "alpha": alpha, "target_power": target_power,
        "hazard_ratio": hazard_ratio, "event_proportion": event_proportion, "p_control": p_control,
        "p_experimental": p_experimental, "non_inferiority_margin": non_inferiority_margin,
        "mean_difference": mean_difference, "standard_deviation": standard_deviation,
        "dropout_rate": dropout_rate, "allocation_ratio": allocation_ratio,
        "status_filter": status_filter, "study_type_filter": study_type_filter, "results_only": results_only,
        "frameworks": frameworks, "api_key": api_key, "provider": provider, "model_name": model_name, "run": run
    }


def show_dashboard(state: dict) -> None:
    inputs, stats, benchmarks, blueprint = state["inputs"], state["stats_data"], state["benchmark_data"], state.get("blueprint")
    ai_status = state.get("ai_status", {"status": "not_configured", "message": "AI-assisted drafting is unavailable."})
    
    hero_text = blueprint["rationale"] if blueprint else "Deterministic multi-endpoint statistics and public-registry evidence ready. Add an AI provider key to generate a full AI clinical design review and downloadable Excel dossier."
    st.markdown(f"""<div class='hero'><div class='eyebrow'>Clinical design workbench · {inputs['phase']}</div><h1>{inputs['indication']}</h1><p>{hero_text}</p></div>""", unsafe_allow_html=True)
    
    if ai_status["status"] == "applied":
        st.success(f"✦ {ai_status['message']}")
    else:
        st.info(ai_status["message"])
        
    a, b, c, d = st.columns(4)
    req_events = stats.get("required_events", "N/A")
    primary_metric_val = stats.get("primary_metric", "—")
    for col, label, value, note in [
        (a, "Planning Sample Size", f"{stats['recommended_sample_size']}", f"Target: {inputs['target_sample_size']}"),
        (b, "Required Events / Info", f"{req_events}", primary_metric_val[:30] if len(primary_metric_val) > 30 else primary_metric_val),
        (c, "Registry Benchmarks", f"{benchmarks['summary'].get('retrieved', 0)}", "Matching Ct.gov records"),
        (d, "Posted Results Flag", f"{benchmarks['summary'].get('with_posted_results', 0)}", "Records with posted data")
    ]:
        col.markdown(f"<div class='metric-card'><div class='label'>{label}</div><div class='metric-value'>{value}</div><div class='metric-note'>{note}</div></div>", unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    
    tab_names = ["Feasibility & Power", "Registry Benchmarks"]
    if blueprint:
        tab_names = ["AI Design Narrative", "ICH E9(R1) Estimands", "Eligibility & Biomarkers", "Schedule of Activities", "Safety & DSMB Governance", *tab_names, "Regulatory Review", "Export Dossier"]
    tabs = dict(zip(tab_names, st.tabs(tab_names)))

    if blueprint:
        with tabs["AI Design Narrative"]:
            st.subheader("Scientific Protocol Rationale & Unmet Need")
            st.write(blueprint["rationale"])
            
            c_arch, c_obj = st.columns([1.1, 0.9])
            with c_arch:
                st.subheader("ICH M11 Protocol Architecture")
                st.dataframe(pd.DataFrame(blueprint["sections"], columns=["Component", "Planning Scope"]), hide_index=True, use_container_width=True)
            with c_obj:
                st.subheader("Trial Objectives")
                st.dataframe(pd.DataFrame(blueprint["objectives"]), hide_index=True, use_container_width=True)
                st.subheader("Study Arms & Regimens")
                st.dataframe(pd.DataFrame(blueprint["arms"]), hide_index=True, use_container_width=True)

            st.subheader("Competitive Registry Synthesis")
            synthesis = blueprint.get("registry_evidence_synthesis", {})
            st.write(synthesis.get("summary", ""))
            st.dataframe(pd.DataFrame({"Key Landscape Patterns to Review": synthesis.get("patterns_to_review", [])}), hide_index=True, use_container_width=True)
            st.caption(synthesis.get("caveat", ""))

            st.subheader("Critical Clinical Design Considerations")
            st.dataframe(pd.DataFrame(blueprint.get("design_considerations", [])), hide_index=True, use_container_width=True)

        with tabs["ICH E9(R1) Estimands"]:
            st.subheader("ICH E9(R1) Estimand Specification")
            st.caption("Aligns clinical study objectives with primary estimators and intercurrent event management strategies.")
            estimand = blueprint.get("estimand", {})
            
            c_est1, c_est2 = st.columns(2)
            c_est1.info(f"**Target Population:**\n\n{estimand.get('target_population', '—')}")
            c_est2.info(f"**Variable & Summary Measure:**\n\n**Variable:** {estimand.get('variable_endpoint', inputs['primary_endpoint'])}\n\n**Measure:** {estimand.get('summary_measure', stats.get('primary_metric', '—'))}")
            
            st.subheader("Intercurrent Events & Strategy Mapping")
            ice_df = pd.DataFrame(estimand.get("intercurrent_events", []))
            if not ice_df.empty:
                st.dataframe(ice_df.rename(columns={"event": "Intercurrent Event", "strategy": "Regulatory Handling Strategy"}), hide_index=True, use_container_width=True)

        with tabs["Eligibility & Biomarkers"]:
            st.subheader("Target Population & Precision Eligibility Criteria")
            elig = blueprint.get("eligibility", {})
            
            if elig.get("biomarker_profile"):
                st.markdown(f"<div class='source-note'><b>Target Biomarker Profile:</b> {elig['biomarker_profile']}</div><br>", unsafe_allow_html=True)
                
            c_inc, c_exc = st.columns(2)
            with c_inc:
                st.subheader("Key Inclusion Criteria")
                for item in elig.get("key_inclusion_criteria", []):
                    st.markdown(f"- {item}")
            with c_exc:
                st.subheader("Key Exclusion Criteria")
                for item in elig.get("key_exclusion_criteria", []):
                    st.markdown(f"- {item}")

        with tabs["Schedule of Activities"]:
            st.subheader("Schedule of Activities (SoA) · Assessment Skeleton")
            st.caption("SPIRIT 2025 and ICH M11 harmonized visit window and procedural schedule.")
            st.dataframe(pd.DataFrame(blueprint["schedule_of_activities"]), hide_index=True, use_container_width=True)

        with tabs["Safety & DSMB Governance"]:
            st.subheader("Adaptive Safety Management & Stopping Boundaries")
            safety = blueprint.get("safety_governance", {})
            
            st.markdown(f"**Early Stopping & Interim Boundaries:**\n{safety.get('stopping_rules', '—')}")
            st.markdown(f"**Dose-Limiting Toxicity (DLT) Criteria:**\n{safety.get('dlt_definition', '—')}")
            st.markdown(f"**IDMC / DSMB Charter Mandate:**\n{safety.get('dsmb_charter', '—')}")

    with tabs["Feasibility & Power"]:
        st.subheader(f"Statistical Feasibility: {stats.get('endpoint_type', 'Time-to-Event')}")
        st.caption(f"Method: {stats.get('method', 'Sample size calculation')} | {stats.get('primary_metric', '')}")
        
        # Core Power Curve
        curve = stats["power_curve"]
        fig = px.line(curve, x="sample_size", y="calculated_power", markers=True, color_discrete_sequence=["#1f4438"])
        fig.add_hline(y=stats["assumptions"]["target_power"], line_dash="dot", line_color="#b68a42", annotation_text="Target Power")
        fig.update_layout(template="simple_white", height=350, margin=dict(l=0, r=0, t=20, b=0), xaxis_title="Randomised Sample Size", yaxis_title="Calculated Power", yaxis_tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

        # Statistical Parameters Breakdown Table
        st.subheader("Statistical Analysis Plan (SAP) Parameters")
        sap_rows = [
            {"Parameter": "Primary Endpoint Type", "Value": str(stats.get("endpoint_type", "—")), "Role in Planning": "Governs statistical distribution & test statistic"},
            {"Parameter": "Primary Effect Size Metric", "Value": str(stats.get("primary_metric", "—")), "Role in Planning": "Assumed treatment effect magnitude"},
            {"Parameter": "Two-sided Alpha (\u03b1)", "Value": f"{stats['assumptions'].get('alpha', 0.05):.3f}", "Role in Planning": "Type I error rate threshold"},
            {"Parameter": "Target Power (1-\u03b2)", "Value": f"{stats['assumptions'].get('target_power', 0.80):.0%}", "Role in Planning": "Probability of rejecting null when effect is true"},
            {"Parameter": "Allocation Ratio (k = N_exp / N_ctrl)", "Value": f"{stats['assumptions'].get('allocation_ratio', 1.0):.2f}", "Role in Planning": "Randomization balance"},
            {"Parameter": "Anticipated Dropout / Non-evaluable", "Value": f"{stats['assumptions'].get('dropout_rate', 0.10):.0%}", "Role in Planning": "Inflation factor from evaluable N to randomized N"},
            {"Parameter": "Required Information / Events", "Value": str(stats.get("required_events", "N/A")), "Role in Planning": "Target events required for statistical maturity"},
            {"Parameter": "Evaluable Sample Size", "Value": str(stats.get("evaluable_sample_size", "—")), "Role in Planning": "Patients completing primary endpoint evaluation"},
            {"Parameter": "Recommended Randomized Sample Size", "Value": str(stats.get("recommended_sample_size", "—")), "Role in Planning": "Total study enrollment target (Arms: " + str(stats.get("arm_a_sample_size", "—")) + " vs " + str(stats.get("arm_b_sample_size", "—")) + ")"},
        ]
        st.dataframe(pd.DataFrame(sap_rows), hide_index=True, use_container_width=True)

        # Interactive What-If Sensitivity Simulator
        with st.expander("⚡ Live Sensitivity & What-If Simulator", expanded=True):
            st.caption("Interactively test power variations across different effect sizes and dropout assumptions without re-running the full graph.")
            c_sens1, c_sens2 = st.columns(2)
            
            from core.stats_engine import SurvivalAssumptions, BinaryAssumptions, ContinuousAssumptions, compute_survival_feasibility, compute_binary_feasibility, compute_continuous_feasibility
            
            endpoint_name = stats.get("endpoint_type", "Time-to-Event (Survival)")
            if "Survival" in endpoint_name:
                sim_hr = c_sens1.slider("What-If Hazard Ratio", 0.35, 0.95, float(stats["assumptions"].get("hazard_ratio", 0.70)), 0.02)
                sim_drop = c_sens2.slider("What-If Dropout Rate", 0.00, 0.35, float(stats["assumptions"].get("dropout_rate", 0.15)), 0.01)
                sim_res = compute_survival_feasibility(SurvivalAssumptions(
                    alpha=stats["assumptions"]["alpha"], target_power=stats["assumptions"]["target_power"],
                    hazard_ratio=sim_hr, allocation_ratio=stats["assumptions"]["allocation_ratio"],
                    expected_event_proportion=stats["assumptions"]["expected_event_proportion"], dropout_rate=sim_drop
                ))
            elif "Binary" in endpoint_name:
                sim_p_exp = c_sens1.slider("What-If Exp Response Rate (P_exp)", 0.10, 0.95, float(stats["assumptions"].get("p_experimental", 0.50)), 0.02)
                sim_drop = c_sens2.slider("What-If Dropout Rate", 0.00, 0.35, float(stats["assumptions"].get("dropout_rate", 0.10)), 0.01)
                sim_res = compute_binary_feasibility(BinaryAssumptions(
                    alpha=stats["assumptions"]["alpha"], target_power=stats["assumptions"]["target_power"],
                    p_control=stats["assumptions"]["p_control"], p_experimental=sim_p_exp,
                    allocation_ratio=stats["assumptions"]["allocation_ratio"], dropout_rate=sim_drop,
                    is_non_inferiority=stats["assumptions"].get("is_non_inferiority", False),
                    non_inferiority_margin=stats["assumptions"].get("non_inferiority_margin", 0.10)
                ))
            else:
                sim_diff = c_sens1.slider("What-If Mean \u0394", 0.10, 3.00, float(stats["assumptions"].get("mean_difference", 0.50)), 0.05)
                sim_drop = c_sens2.slider("What-If Dropout Rate", 0.00, 0.35, float(stats["assumptions"].get("dropout_rate", 0.10)), 0.01)
                sim_res = compute_continuous_feasibility(ContinuousAssumptions(
                    alpha=stats["assumptions"]["alpha"], target_power=stats["assumptions"]["target_power"],
                    mean_difference=sim_diff, standard_deviation=stats["assumptions"]["standard_deviation"],
                    allocation_ratio=stats["assumptions"]["allocation_ratio"], dropout_rate=sim_drop,
                    is_non_inferiority=stats["assumptions"].get("is_non_inferiority", False),
                    non_inferiority_margin=stats["assumptions"].get("non_inferiority_margin", 0.20)
                ))
                
            c_res1, c_res2, c_res3 = st.columns(3)
            c_res1.metric("Simulated Required N", f"{sim_res['recommended_sample_size']}", delta=f"{sim_res['recommended_sample_size'] - stats['recommended_sample_size']} vs baseline", delta_color="inverse")
            c_res2.metric("Simulated Evaluable N", f"{sim_res['evaluable_sample_size']}")
            c_res3.metric("Simulated Events / Info", f"{sim_res['required_events']}")
            
        st.markdown("<div class='source-note'>" + "<br>".join(stats["limitations"]) + "</div>", unsafe_allow_html=True)

    with tabs["Registry Benchmarks"]:
        st.subheader("Comparable Registered Studies (ClinicalTrials.gov API v2)")
        st.markdown(f"<div class='source-note'>{benchmarks['caveat']}</div>", unsafe_allow_html=True)
        trials = pd.DataFrame(benchmarks.get("trials", []))
        if not trials.empty:
            shown = trials[["nct_id", "title", "status", "enrollment", "has_results", "countries", "url"]].copy()
            shown["countries"] = shown["countries"].apply(lambda x: ", ".join(x))
            st.dataframe(shown, hide_index=True, use_container_width=True, column_config={"url": st.column_config.LinkColumn("Registry Record")})
            
            countries = pd.DataFrame(benchmarks["summary"].get("top_registry_countries", []), columns=["Country", "Matching Registry Records"])
            if not countries.empty:
                st.subheader("Registry Footprint by Country")
                st.bar_chart(countries.set_index("Country"))
        else:
            st.info("No matching registry records were retrieved. Check condition spelling or search filters.")

    if blueprint:
        with tabs["Regulatory Review"]:
            st.subheader("AI Methodological Review Questions")
            st.dataframe(pd.DataFrame(blueprint.get("ai_review_questions", [])), hide_index=True, use_container_width=True)
            st.subheader("Regulatory Applicability Checklist")
            st.dataframe(pd.DataFrame(state["compliance"]), hide_index=True, use_container_width=True)
            st.subheader("Reference & Standards Catalog")
            st.dataframe(pd.DataFrame(state["sources"]), hide_index=True, use_container_width=True, column_config={"url": st.column_config.LinkColumn("Source")})

        with tabs["Export Dossier"]:
            st.subheader("Industry-Standard Multi-Sheet Excel Planning Dossier")
            st.write("Contains all 10 structured sections including ICH E9(R1) estimands, eligibility criteria, schedule of activities, power curves, and registry evidence.")
            st.download_button(
                "📥 Download Complete Clinical Planning Dossier (.xlsx)",
                data=st.session_state["dossier_bytes"],
                file_name=st.session_state["dossier_name"],
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                use_container_width=True
            )


inputs = sidebar_inputs()
if inputs.pop("run"):
    with st.spinner("Executing statistical calculations, ClinicalTrials.gov query and AI clinical review..."):
        st.session_state["trial_state"] = build_trialcraft_graph().invoke({"inputs": inputs})
    state = st.session_state["trial_state"]
    if state.get("blueprint"):
        with st.spinner("Compiling professional Excel dossier..."):
            path = generate_excel_dossier(state)
            st.session_state["dossier_bytes"] = path.read_bytes()
            st.session_state["dossier_name"] = path.name

if "trial_state" in st.session_state:
    show_dashboard(st.session_state["trial_state"])
else:
    st.markdown("<div class='hero'><div class='eyebrow'>AI-First Clinical Design Workbench</div><h1>Design Clinical Protocols with Regulatory Rigor.</h1><p>Generate traceable, multi-pillar clinical study dossiers aligned with ICH M11, ICH E9(R1) Estimands, and SPIRIT 2025.</p></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='source-note'>{DISCLAIMER}</div>", unsafe_allow_html=True)
    st.info("👈 Configure your study parameters in the left panel. Without an API key, TrialCraft provides transparent multi-endpoint statistical calculations and live ClinicalTrials.gov evidence. Add an AI API key to generate a full AI clinical design review and downloadable Excel dossier.")
