from __future__ import annotations

import json
from typing import Any

from config import REGULATORY_SOURCES
from core.llm_factory import initialize_model


DOSSIER_SECTIONS = [
    ("Administrative & governance", "Protocol identity, sponsor and contributors, version control, committees, funding, conflicts."),
    ("Scientific rationale", "Disease background, unmet need, prior evidence, benefit-risk rationale, hypothesis."),
    ("Objectives & estimands", "Primary, secondary and exploratory objectives; endpoint definitions and estimands."),
    ("Trial design", "Phase, framework, arms, randomisation, blinding, comparator, duration and stopping rules."),
    ("Population & sites", "Eligibility, recruitment, diversity/access considerations, countries/sites and retention."),
    ("Interventions", "Intervention/comparator, dosing or procedure, adherence, concomitant care, discontinuation."),
    ("Schedule of activities", "Screening, baseline, treatment visits, assessments, safety monitoring, end-of-study/follow-up."),
    ("Safety & risk", "AE/SAE processes, risk minimisation, data monitoring, emergency/unblinding pathways."),
    ("Statistics & data", "Sample-size assumptions, analysis populations, missing data, multiplicity, interim analysis, SAP."),
    ("Quality, ethics & operations", "Informed consent, privacy, monitoring, protocol deviations, data integrity, training."),
    ("Dissemination & records", "Registration, results reporting, publication, data sharing, retention and archiving."),
]


def compliance_checklist(study_type: str, selected: list[str]) -> list[dict[str, str]]:
    checks = [
        {"framework": "SPIRIT 2025", "check": "Complete the protocol checklist and schedule of enrolment, interventions and assessments.", "status": "REVIEW REQUIRED"},
        {"framework": "ICH E6(R3)", "check": "Identify critical-to-quality factors and proportionate controls before finalising the design.", "status": "REVIEW REQUIRED"},
        {"framework": "ICH M11", "check": "Map protocol content to a structured, version-controlled protocol format.", "status": "REVIEW REQUIRED"},
        {"framework": "Ethics", "check": "Obtain applicable ethics/IRB review and define informed-consent and participant-protection processes.", "status": "REVIEW REQUIRED"},
        {"framework": "Registration", "check": "Confirm prospective registration and results-reporting requirements for the selected jurisdictions.", "status": "REVIEW REQUIRED"},
    ]
    prompts = {
        "ICH E8(R1)": "Identify critical-to-quality factors and evidence that the design is feasible and participant-centred.",
        "ICH E9(R1)": "Align objective, estimand, estimator, intercurrent-event strategy and sensitivity analyses with the SAP.",
        "ICH E17": "Assess regional factors, pooled-data strategy and local requirements; do not infer country allocation from registry locations.",
        "FDA 21 CFR Part 11": "Assess Part 11 applicability only for regulated electronic records/signatures; define validation, access and audit-trail controls if applicable.",
        "EU GMP Annex 11": "Assess Annex 11 applicability for computerised systems in the relevant EU GMP context.",
        "ISO 14155": "Assess device-investigation applicability and use licensed/current standard content with specialist review.",
        "ISO 13485 (QMS context)": "Assess device-organisation quality-system context; this is not itself a clinical-protocol approval check.",
        "Declaration of Helsinki": "Confirm participant protections, scientific justification, informed consent and ethics oversight under applicable local requirements.",
        "ClinicalTrials.gov registration": "Confirm registry, results-reporting and public-disclosure obligations for the intended jurisdictions.",
    }
    for framework in selected:
        if framework in prompts and not any(item["framework"] == framework for item in checks):
            checks.append({"framework": framework, "check": prompts[framework], "status": "APPLICABILITY REVIEW"})
    return checks


def deterministic_blueprint(inputs: dict[str, Any], stats: dict[str, Any]) -> dict[str, Any]:
    title = f"Draft {inputs['phase']} protocol: {inputs['indication']}"
    arms = [
        {"arm": "Experimental", "description": inputs["intervention"] or "Define investigational intervention", "allocation": "Per protocol"},
        {"arm": "Comparator", "description": inputs["comparator"] or "Define comparator / standard of care", "allocation": "Per protocol"},
    ]
    soa = [
        {"activity": "Informed consent & eligibility", "screening": "Required", "baseline": "—", "treatment": "—", "follow_up": "—"},
        {"activity": "Demographics, disease history & baseline assessments", "screening": "—", "baseline": "Required", "treatment": "As specified", "follow_up": "—"},
        {"activity": "Intervention / comparator administration", "screening": "—", "baseline": "Start", "treatment": "Each cycle/visit", "follow_up": "—"},
        {"activity": "Primary endpoint assessment", "screening": "—", "baseline": "Define baseline", "treatment": "Per assessment window", "follow_up": "Final assessment"},
        {"activity": "Adverse-event and concomitant-medication review", "screening": "—", "baseline": "Baseline", "treatment": "Every contact", "follow_up": "As applicable"},
        {"activity": "End-of-treatment / follow-up", "screening": "—", "baseline": "—", "treatment": "At discontinuation", "follow_up": "Per protocol"},
    ]
    return {
        "title": title,
        "rationale": f"Planning draft for {inputs['indication']} in {inputs['phase']}. The proposed primary endpoint is {inputs['primary_endpoint']}. This baseline is deliberately incomplete until medical and methodological review.",
        "objectives": [
            {"type": "Primary", "objective": f"Evaluate the effect of the intervention on {inputs['primary_endpoint']}."},
            {"type": "Secondary", "objective": "Characterise safety, tolerability, and clinically relevant secondary outcomes."},
            {"type": "Exploratory", "objective": "Explore response heterogeneity and feasibility assumptions where appropriate."},
        ],
        "design": {"phase": inputs["phase"], "study_type": inputs["study_type"], "framework": inputs["design_framework"], "primary_endpoint": inputs["primary_endpoint"], "target_enrollment": inputs["target_sample_size"], "statistical_planning_n": stats["recommended_sample_size"]},
        "arms": arms,
        "eligibility_prompts": ["Specify diagnosis/stage and objective confirmation method.", "Set clinically justified inclusion/exclusion criteria and screening windows.", "Define contraception, pregnancy, organ-function, prior-treatment and comorbidity criteria where relevant.", "Check burdens and access barriers with patient/public input."],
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
    """Create a visibly distinct, source-bounded AI design review.

    There is intentionally no deterministic protocol fallback: an absent or failed
    AI call must remain visible rather than masquerading as AI-generated content.
    """
    if not api_key or not api_key.strip():
        return None, {
            "status": "not_configured",
            "message": "AI-assisted drafting is unavailable because no API key was supplied. Deterministic statistics and public-registry evidence are shown below.",
        }
    prompt = f"""You are TrialCraft AI, an early clinical-trial design copilot for research and education. Return ONLY valid JSON; no markdown and no text outside the JSON object.

Use the study inputs and public registry evidence below to create a helpful, visibly AI-generated planning review. This is not a protocol, statistical analysis plan, regulatory conclusion, country/site allocation recommendation, clinical care advice, or feasibility commitment.

Hard safety and evidence rules:
- Do not invent efficacy, safety, results, recruitment performance, disease prevalence, regulatory approval, site capability, or country recommendations.
- Treat registry locations as registry footprint only. State this limitation in registry_evidence_synthesis.caveat.
- Keep all claims conditional and label unknown details as questions for the study team.
- Do not change supplied values in design. Keep the supplied deterministic structure and revise only draft language.
- Give 4 to 6 concise design_considerations and 4 to 6 ai_review_questions.

Study inputs:\n{json.dumps(inputs)}\n
Deterministic planning structure:\n{json.dumps(blueprint)}\n
Public registry evidence:\n{json.dumps(_registry_context(benchmarks))}\n
Return this exact top-level JSON shape:
{{
  "title": "...",
  "rationale": "...",
  "objectives": [{{"type": "Primary|Secondary|Exploratory", "objective": "..."}}],
  "design": {json.dumps(blueprint["design"])},
  "arms": [{{"arm": "...", "description": "...", "allocation": "..."}}],
  "eligibility_prompts": ["..."],
  "schedule_of_activities": [{{"activity": "...", "screening": "...", "baseline": "...", "treatment": "...", "follow_up": "..."}}],
  "sections": {json.dumps(DOSSIER_SECTIONS)},
  "registry_evidence_synthesis": {{"summary": "...", "patterns_to_review": ["..."], "caveat": "..."}},
  "design_considerations": [{{"consideration": "...", "why_it_matters": "...", "question_for_team": "..."}}],
  "ai_review_questions": [{{"review_lens": "...", "question": "..."}}]
}}"""
    try:
        response = initialize_model(provider, model_name, api_key).invoke(prompt)
        content = response.content if isinstance(response.content, str) else "".join(
            block.get("text", "") for block in response.content if isinstance(block, dict)
        )
        refined = json.loads(content)
        required = {"title", "rationale", "objectives", "design", "arms", "eligibility_prompts", "schedule_of_activities", "sections", "registry_evidence_synthesis", "design_considerations", "ai_review_questions"}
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
    keys = ["ICH E6(R3)", "ICH M11", "SPIRIT 2025"] + [item for item in selected if item in REGULATORY_SOURCES]
    unique = list(dict.fromkeys(keys))
    return [{"framework": key, **REGULATORY_SOURCES[key]} for key in unique]
