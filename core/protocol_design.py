from __future__ import annotations

import json
from typing import Any

from config import REGULATORY_SOURCES
from core.llm_factory import initialize_model


DOSSIER_SECTIONS = [
    ("Administrative & governance", "Protocol identity, sponsor, committees, version control, funding, investigator disclosures."),
    ("Scientific rationale & background", "Disease biology, unmet need, mechanism of action, prior clinical evidence, benefit-risk justification."),
    ("Objectives & ICH E9(R1) estimands", "Primary, secondary and exploratory objectives; formal 5-attribute estimand definitions and intercurrent event strategies."),
    ("Trial design & schema", "Phase, study architecture, randomisation methodology, blinding mechanisms, comparator selection, and duration."),
    ("Target population & biomarkers", "Structured inclusion/exclusion criteria, histology, molecular/biomarker profiles, ECOG status, organ function cutoffs."),
    ("Investigational interventions", "Dosing regimen, route, schedule, formulation, drug accountability, concomitant medication allowances, and discontinuation rules."),
    ("Schedule of activities (SoA)", "Screening, baseline, on-treatment cycles, PK/biomarker sampling, imaging intervals, safety monitoring, and post-study follow-up."),
    ("Safety, risk management & DSMB", "AE/SAE reporting pathways, stopping boundaries (futility/efficacy), DLT definitions, safety review triggers, and IDMC charter."),
    ("Statistical methodology & SAP", "Sample-size calculation assumptions, power curves, analysis populations (ITT, PP, Safety), interim analyses, and missing data imputation."),
    ("Quality, ethics & compliance", "Informed consent, participant diversity (FDORA DAP), vulnerable populations, data integrity, audit trails, and GCP compliance."),
    ("Data governance & dissemination", "ClinicalTrials.gov/EudraCT registration, results disclosure timelines, bio-sample archiving, and data sharing."),
]


def compliance_checklist(study_type: str, selected: list[str]) -> list[dict[str, str]]:
    checks = [
        {"framework": "SPIRIT 2025", "check": "Complete the 34-item protocol checklist including patient involvement, transparency, and schedule of assessments.", "status": "REVIEW REQUIRED"},
        {"framework": "ICH E6(R3)", "check": "Define critical-to-quality (CtQ) factors, risk-based monitoring (RBM), and proportionate governance controls.", "status": "REVIEW REQUIRED"},
        {"framework": "ICH M11 (CeSHarP)", "check": "Align protocol structure with standardized ICH M11 template headers and digital interoperability specs.", "status": "REVIEW REQUIRED"},
        {"framework": "ICH E9(R1) Estimands", "check": "Formally specify the 5 estimand attributes and map strategies for handling each key intercurrent event.", "status": "REVIEW REQUIRED"},
        {"framework": "Ethics & Declaration of Helsinki", "check": "Obtain IRB/IEC approvals, ensure informed consent comprehension, and document participant protections.", "status": "REVIEW REQUIRED"},
        {"framework": "FDA FDORA (Diversity Action Plan)", "check": "Establish enrollment targets by age, sex, and race/ethnicity aligned with disease epidemiology.", "status": "REVIEW REQUIRED"},
        {"framework": "Registration & Disclosure", "check": "Ensure prospective trial registration (ClinicalTrials.gov / EU CTIS) and planned summary results reporting.", "status": "REVIEW REQUIRED"},
    ]
    prompts = {
        "ICH E8(R1)": "Embed Quality by Design (QbD) across study inception, protocol simplification, and participant-centric operations.",
        "ICH E17": "Assess regional intrinsic/extrinsic factors, consistency of treatment effect, and pooled multi-regional data strategy.",
        "FDA 21 CFR Part 11": "Assess applicability for electronic source records, ePRO/eCOA, electronic signatures, and computerized audit trails.",
        "EU GMP Annex 11": "Evaluate computerized systems validation, data integrity, and disaster recovery in EU manufacturing/clinical contexts.",
        "ISO 14155": "Apply Good Clinical Practice standards specifically for medical device investigations in human subjects.",
        "ISO 13485 (QMS context)": "Confirm manufacturer quality management system processes align with device investigation requirements.",
        "Declaration of Helsinki": "Ensure participant wellbeing takes precedence over purely scientific interests.",
        "ClinicalTrials.gov registration": "Meet 42 CFR Part 11 requirements for registry updates within 30 days and results within 12 months.",
    }
    for framework in selected:
        if framework in prompts and not any(item["framework"] == framework for item in checks):
            checks.append({"framework": framework, "check": prompts[framework], "status": "APPLICABILITY REVIEW"})
    return checks


def deterministic_blueprint(inputs: dict[str, Any], stats: dict[str, Any]) -> dict[str, Any]:
    title = f"Draft {inputs['phase']} protocol: {inputs['indication']}"
    arms = [
        {"arm": "Experimental Arm", "description": inputs["intervention"] or "Investigational Agent / Therapy", "allocation": f"Ratio: {inputs.get('allocation_ratio', 1.0)}"},
        {"arm": "Control / Comparator", "description": inputs["comparator"] or "Standard of Care (SoC) / Placebo", "allocation": "Ratio: 1.0"},
    ]
    
    # Deterministic Estimand Baseline
    estimand = {
        "target_population": f"Patients with confirmed {inputs['indication']} meeting all protocol inclusion/exclusion criteria.",
        "variable_endpoint": f"{inputs['primary_endpoint']} measured from baseline through scheduled assessment windows.",
        "intercurrent_events": [
            {"event": "Treatment discontinuation due to adverse event / toxicity", "strategy": "Treatment Policy (evaluate regardless of treatment cessation)"},
            {"event": "Use of prohibited rescue or subsequent anticancer therapy", "strategy": "Hypothetical (estimate effect as if no rescue therapy received)"},
            {"event": "Death / Disease progression prior to endpoint window", "strategy": "Composite (incorporate into composite endpoint definition)"},
            {"event": "Protocol deviation or lost to follow-up", "strategy": "While on Treatment / Principal Stratum"},
        ],
        "summary_measure": stats.get("primary_metric", "Treatment effect difference between arms"),
    }

    # Deterministic Structured Eligibility
    eligibility = {
        "key_inclusion_criteria": [
            f"Adult patients (\u2265 18 years) with histologically or cytologically confirmed {inputs['indication']}.",
            "Measurable disease by standardized response criteria (e.g., RECIST 1.1 or disease-specific guidelines).",
            "Eastern Cooperative Oncology Group (ECOG) performance status of 0 or 1 (or Karnofsky \u2265 70%).",
            "Adequate organ and bone marrow function (ANC \u2265 1,500/\u00b5L, Platelets \u2265 100,000/\u00b5L, CrCl \u2265 50 mL/min, Total Bilirubin \u2264 1.5\u00d7 ULN).",
            "Willing and able to provide written informed consent and comply with the Schedule of Activities.",
        ],
        "key_exclusion_criteria": [
            "Untreated or symptomatic central nervous system (CNS) metastases or leptomeningeal disease.",
            "Prior exposure to the investigational agent class within the protocol-specified washout window.",
            "Active, uncontrolled infection (e.g., HIV, active HBV/HCV) or severe concurrent medical illness.",
            "Clinically significant cardiovascular disease (e.g., NYHA Class III/IV heart failure, unstable angina, QTc > 470 ms).",
            "Pregnant or breastfeeding patients, or patients of childbearing potential unwilling to use highly effective contraception.",
        ],
        "biomarker_profile": inputs.get("biomarkers") or "Define relevant driver mutations, expression levels (e.g. TPS/CPS), or biomarker cutoffs.",
    }

    # Deterministic Safety & Governance
    safety_governance = {
        "stopping_rules": "Trial monitoring for futility and safety: interim boundary analysis with Lan-DeMets alpha spending (O'Brien-Fleming type).",
        "dlt_definition": "Dose-Limiting Toxicity (DLT) evaluated during Cycle 1 (Days 1\u201328) according to NCI CTCAE v5.0 Grade \u2265 3 non-hematologic or Grade 4 hematologic toxicities.",
        "dsmb_charter": "Independent Data Safety Monitoring Board (IDMC/DSMB) will review safety and interim efficacy after 33% and 67% of target events/enrollment.",
    }

    soa = [
        {"activity": "Informed Consent & Demographic History", "screening": "Required", "baseline": "\u2014", "treatment": "\u2014", "follow_up": "\u2014"},
        {"activity": "Medical History & Biomarker / Genomic Profiling", "screening": "Required", "baseline": "Confirm", "treatment": "\u2014", "follow_up": "\u2014"},
        {"activity": "Physical Exam, ECOG Performance Status & Vital Signs", "screening": "Day -28 to -1", "baseline": "Day 1", "treatment": "Day 1 of each cycle", "follow_up": "30-day safety follow-up"},
        {"activity": "Safety Labs (Hematology, Chemistry, Urinalysis, LFTs)", "screening": "Day -14 to -1", "baseline": "Day 1 (pre-dose)", "treatment": "Each cycle / bi-weekly", "follow_up": "End of treatment"},
        {"activity": "Investigational Intervention / Comparator Administration", "screening": "\u2014", "baseline": "Cycle 1 Day 1", "treatment": "Per dosing schedule", "follow_up": "\u2014"},
        {"activity": "Disease Assessment & Imaging (CT/MRI/RECIST 1.1)", "screening": "Day -28 to -1", "baseline": "Baseline scan", "treatment": "Every 6\u20138 weeks", "follow_up": "Until progression"},
        {"activity": "PK & Pharmacodynamic / Biomarker Sampling", "screening": "Optional baseline", "baseline": "Pre/Post Dose C1D1", "treatment": "Cycle 2 & at progression", "follow_up": "\u2014"},
        {"activity": "Adverse Event & Concomitant Medication Review", "screening": "Post-consent", "baseline": "Continuous", "treatment": "Continuous every visit", "follow_up": "Through 30\u201390 days post-last dose"},
        {"activity": "Patient-Reported Outcomes (PRO / QoL)", "screening": "\u2014", "baseline": "Pre-dose Day 1", "treatment": "Day 1 of alternate cycles", "follow_up": "End of study"},
    ]

    return {
        "title": title,
        "rationale": f"Planning draft for {inputs['indication']} in {inputs['phase']}. The proposed primary endpoint is {inputs['primary_endpoint']}. This baseline is deliberately incomplete until medical and methodological review.",
        "objectives": [
            {"type": "Primary", "objective": f"Evaluate the efficacy of {inputs['intervention'] or 'the investigational agent'} compared to {inputs['comparator'] or 'standard of care'} on {inputs['primary_endpoint']}."},
            {"type": "Secondary", "objective": "Characterise overall survival, objective response rate, safety, and tolerability profile."},
            {"type": "Exploratory", "objective": "Investigate biomarker correlates of response and explore patient-reported health-related quality of life."},
        ],
        "design": {
            "phase": inputs["phase"],
            "study_type": inputs["study_type"],
            "endpoint_type": inputs.get("endpoint_type", "Time-to-Event (Survival)"),
            "framework": inputs["design_framework"],
            "primary_endpoint": inputs["primary_endpoint"],
            "target_enrollment": inputs["target_sample_size"],
            "statistical_planning_n": stats.get("recommended_sample_size", inputs["target_sample_size"]),
        },
        "arms": arms,
        "estimand": estimand,
        "eligibility": eligibility,
        "safety_governance": safety_governance,
        "schedule_of_activities": soa,
        "sections": DOSSIER_SECTIONS,
    }


def _registry_context(benchmarks: dict[str, Any]) -> dict[str, Any]:
    """Keep the model grounded in the fields actually retrieved from the public registry."""
    trials = benchmarks.get("trials", [])[:12]
    return {
        "summary": benchmarks.get("summary", {}),
        "caveat": benchmarks.get("caveat", ""),
        "comparable_records": [
            {
                "nct_id": item["nct_id"],
                "title": item["title"],
                "status": item["status"],
                "enrollment": item["enrollment"],
                "primary_outcomes": item["primary_outcomes"],
                "countries": item["countries"],
                "has_results": item["has_results"],
            }
            for item in trials
        ],
    }


def ai_refine_blueprint(
    inputs: dict[str, Any],
    blueprint: dict[str, Any],
    benchmarks: dict[str, Any],
    api_key: str,
    provider: str,
    model_name: str,
) -> tuple[dict[str, Any] | None, dict[str, str]]:
    """Create a visibly distinct, source-bounded AI design review."""
    if not api_key or not api_key.strip():
        return None, {
            "status": "not_configured",
            "message": "AI-assisted drafting is unavailable because no API key was supplied. Deterministic statistics and public-registry evidence are shown below.",
        }
    prompt = f"""You are TrialCraft AI, an expert AI clinical trial design architect and methodologist. Return ONLY valid JSON; no markdown fences and no conversational text outside the JSON object.

Your task is to generate a comprehensive, industry-grade clinical study planning dossier for this study concept. Ground your output in ICH M11, ICH E9(R1), ICH E6(R3), and SPIRIT 2025 guidelines.

Safety & Grounding Rules:
- Do not fabricate false results, regulatory approvals, or country-specific recruitment speeds.
- Treat registry locations strictly as matching registry footprints.
- Label unknown details as explicit questions for the clinical study team.
- Provide clinically specific, actionable inclusion/exclusion criteria, biomarker parameters, and intercurrent event handling.

Study inputs:\n{json.dumps(inputs)}\n
Deterministic planning structure:\n{json.dumps(blueprint)}\n
Public registry evidence:\n{json.dumps(_registry_context(benchmarks))}\n

Return this EXACT JSON shape with all keys:
{{
  "title": "A precise, professional scientific protocol title",
  "rationale": "A 2-3 paragraph clinical rationale covering disease pathology, unmet need, mechanism, and trial justification",
  "objectives": [
    {{"type": "Primary", "objective": "..."}},
    {{"type": "Secondary", "objective": "..."}},
    {{"type": "Exploratory", "objective": "..."}}
  ],
  "design": {json.dumps(blueprint["design"])},
  "arms": [
    {{"arm": "...", "description": "...", "allocation": "..."}},
    {{"arm": "...", "description": "...", "allocation": "..."}}
  ],
  "estimand": {{
    "target_population": "...",
    "variable_endpoint": "...",
    "intercurrent_events": [
      {{"event": "...", "strategy": "..."}},
      {{"event": "...", "strategy": "..."}},
      {{"event": "...", "strategy": "..."}},
      {{"event": "...", "strategy": "..."}}
    ],
    "summary_measure": "..."
  }},
  "eligibility": {{
    "key_inclusion_criteria": ["...", "...", "...", "...", "..."],
    "key_exclusion_criteria": ["...", "...", "...", "...", "..."],
    "biomarker_profile": "..."
  }},
  "safety_governance": {{
    "stopping_rules": "...",
    "dlt_definition": "...",
    "dsmb_charter": "..."
  }},
  "schedule_of_activities": [
    {{"activity": "...", "screening": "...", "baseline": "...", "treatment": "...", "follow_up": "..."}}
  ],
  "sections": {json.dumps(DOSSIER_SECTIONS)},
  "registry_evidence_synthesis": {{
    "summary": "...",
    "patterns_to_review": ["...", "...", "..."],
    "caveat": "..."
  }},
  "design_considerations": [
    {{"consideration": "...", "why_it_matters": "...", "question_for_team": "..."}},
    {{"consideration": "...", "why_it_matters": "...", "question_for_team": "..."}},
    {{"consideration": "...", "why_it_matters": "...", "question_for_team": "..."}},
    {{"consideration": "...", "why_it_matters": "...", "question_for_team": "..."}}
  ],
  "ai_review_questions": [
    {{"review_lens": "...", "question": "..."}},
    {{"review_lens": "...", "question": "..."}},
    {{"review_lens": "...", "question": "..."}},
    {{"review_lens": "...", "question": "..."}}
  ]
}}"""
    try:
        response = initialize_model(provider, model_name, api_key).invoke(prompt)
        content = response.content if isinstance(response.content, str) else "".join(
            block.get("text", "") for block in response.content if isinstance(block, dict)
        )
        refined = json.loads(content.strip().removeprefix("```json").removesuffix("```").strip())
        required = {"title", "rationale", "objectives", "design", "arms", "estimand", "eligibility", "safety_governance", "schedule_of_activities", "sections", "registry_evidence_synthesis", "design_considerations", "ai_review_questions"}
        if not isinstance(refined, dict) or not required.issubset(refined):
            raise ValueError("The AI response did not match the required planning-review structure.")
        return refined, {
            "status": "applied",
            "message": f"AI design review applied using {provider} / {model_name}. It is a source-bounded planning draft requiring expert review.",
        }
    except Exception as exc:
        return None, {
            "status": "unavailable",
            "message": f"AI-assisted drafting is unavailable. Deterministic statistics and public-registry evidence are shown below. ({type(exc).__name__}: {exc})",
        }


def source_catalog(selected: list[str]) -> list[dict[str, str]]:
    keys = ["ICH E6(R3)", "ICH M11", "ICH E9(R1)", "SPIRIT 2025"] + [item for item in selected if item in REGULATORY_SOURCES]
    unique = list(dict.fromkeys(keys))
    return [{"framework": key, **REGULATORY_SOURCES[key]} for key in unique]

