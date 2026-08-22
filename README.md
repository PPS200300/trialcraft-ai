# TrialCraft AI · Clinical Trial Design Workbench

TrialCraft AI is a structured protocol planning workbench for early clinical trial design and feasibility assessment. It provides explainable statistical planning, live public-registry benchmarking, integrated governance checklists, and AI-assisted design narrative generation—all organized in a portable Excel dossier suitable for sponsor, investigator, and regulatory team review.

## Overview

**Five Core Design Pillars**

1. **Statistical Foundation** — Time-to-event, binary proportion, and continuous endpoint calculations with transparent power curves, non-inferiority margins, interim analysis boundaries, and dropout assumptions.

2. **Clinical & Protocol Design** — Structured objectives using ICH E9(R1) estimands, biomarker-driven eligibility criteria, adaptive and comparative design frameworks, and realistic schedule of activities.

3. **Regulatory & Compliance** — Point-in-time review against SPIRIT 2025, ICH E6(R3), M11, E8(R1), E17, FDA FDORA diversity action plans, and device-specific ISO standards.

4. **Safety & Ethics** — Formal DLT definitions, stopping rules, DSMB charter guidance, informed consent, participant diversity frameworks, and GCP alignment validation.

5. **Real Evidence** — Live ClinicalTrials.gov API queries (v2) for comparable registered studies, enrollment patterns, endpoints, and country-level feasibility signals.

---

## Key Features

- **Deterministic Statistical Engine** — Calculates required events, sample size, and power curves for three endpoint modalities (survival, binary, continuous). Supports 1:1 through N:1 randomization ratios, explicit dropout assumptions, and non-inferiority testing.

- **AI-Assisted Design Review** — Optional LLM integration (Google AI, OpenAI, Anthropic) for protocol rationale synthesis, registry pattern extraction, design trade-off summaries, and governance guidance—all source-bounded and marked as advisory.

- **Regulatory Checklist** — Auto-generated compliance review prompts mapped to SPIRIT 2025, ICH guidelines, FDA frameworks, and ethics/privacy requirements. Identifies which standards apply based on study type (drug, device, gene therapy, observational).

- **Public Registry Benchmarking** — Queries live ClinicalTrials.gov index for matching indications, phases, and designs. Shows comparable enrollment volume, countries, results posting, and subgroup patterns—no proprietary data.

- **Multi-Sheet Excel Dossier** — Portable workbook (*.xlsx) with 9 structured tabs: protocol map, schedule of activities, statistical planning, governance review, design rationale, registry evidence, assumptions audit trail, sources, and provenance timestamps.

---

## Quick Start

### Option 1: Run Locally

```bash
git clone https://github.com/PPS200300/trialcraft-ai.git
cd "TrialCraft AI"
python -m venv .venv
source .venv/bin/activate  # or `\.venv\Scripts\activate` on Windows
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL (typically `http://localhost:8501`). The design workbench will be ready to use.

**To enable AI features:** Obtain an API key from [Google AI Studio](https://aistudio.google.com/app/apikey), [OpenAI Platform](https://platform.openai.com/api-keys), or [Anthropic Console](https://console.anthropic.com/settings/keys). Keys are session-only and not saved.

### Option 2: Hosted (Streamlit Cloud)

**Live demo available at:** https://trialcraftai.streamlit.app/

Open the link directly in your browser. Session-only API key handling applies. See *Security & Compliance* below.

---

## Workflow Architecture

The tool follows a transparent, linear pipeline orchestrated via LangGraph:

```
Clinical Design Brief (Sidebar)
  ↓
Input Validation
  ↓
├─→ Deterministic Statistics Engine
│   ├─ Power curves (endpoint-specific)
│   ├─ Required events & sample size
│   ├─ Interim stopping boundaries
│   └─ Dropout-adjusted estimates
  ├─→ Registry API Query (ClinicalTrials.gov v2)
│   └─ Comparable trials, enrollment, countries
  └─→ AI Design Refinement (Optional, with API key)
      ├─ Protocol narrative & rationale
      ├─ Design considerations & trade-offs
      └─ Governance guidance
  ↓
Governance & Compliance Checklist
  ↓
Excel Dossier Generation (9 sheets)
  ↓
Interactive Dashboard + Download
```

**No autonomous agents.** Each step is auditable; inputs are transparent; assumptions are explicit.

---

## Dossier Contents (11 Sheets)

1. **Read me** — Executive summary, planning signal, protocol pillars, and owner action items.
2. **Inputs & Assumptions** — Complete parameter audit trail for all user-supplied inputs.
3. **ICH E9(R1) Estimands** — Formal 5-attribute estimand framework and intercurrent event strategies.
4. **Protocol Map** — Structured scope aligned to ICH M11 & SPIRIT 2025 objectives, arms, and components.
5. **Eligibility & Biomarkers** — Structured inclusion/exclusion criteria, ECOG/organ function, and companion diagnostic profiles.
6. **Schedule of Activities** — Realistic visit windows, assessments, lab intervals, imaging schedule, and follow-up windows.
7. **Safety & DSMB Governance** — Stopping rules, DLT definitions, IDMC/DSMB charter, and safety monitoring protocols.
8. **AI Design Review** — Protocol narrative, registry evidence synthesis, design trade-offs, and governance questions.
9. **Statistical Planning** — Method, assumptions, required events, power curves, and methodological limitations.
10. **Registry Benchmarks** — Live ClinicalTrials.gov comparable studies, enrollment, countries, and posted results.
11. **Governance & Sources** — Compliance checklist (SPIRIT/ICH/FDA), framework URLs, provenance, and query timestamps.

---

## Statistical Methods

### Time-to-Event (Survival)
- **Calculation:** Approximate Freedman-Schoenfeld log-rank.
- **Inputs:** Hazard ratio, event proportion, alpha, power, allocation, dropout.
- **Output:** Required events, evaluable N, randomized N, power curves.

### Binary Outcome (Response Rate, Proportions)
- **Calculation:** Two-sample binomial proportion test.
- **Inputs:** Control & experimental rates, alpha, power, NI margin, allocation, dropout.
- **Output:** Events, evaluable N, randomized N.

### Continuous Outcome (Means, Change from Baseline)
- **Calculation:** Two-sample t-test for difference in means.
- **Inputs:** Mean difference, SD, alpha, power, NI margin, allocation, dropout.
- **Output:** Subjects required, power curves.

### Interim Analyses & Stopping Rules
- Lan-DeMets alpha spending (O'Brien-Fleming) for Type I error control.
- Futility boundaries for early termination if conditional power falls below threshold.

---

## Regulatory Frameworks Integrated

| Framework | Applicability | Coverage |
|-----------|---------------|----------|
| **SPIRIT 2025** | All trials | 34-item protocol checklist |
| **ICH E6(R3)** | All trials | Risk-based monitoring, CtQ factors |
| **ICH M11** | All trials | Harmonised protocol structure |
| **ICH E9(R1)** | All trials | Estimand definitions, intercurrent events |
| **ICH E8(R1)** | All trials | QbD, participant-centric ops |
| **ICH E17** | Multi-regional | Regional factors, pooled effects |
| **FDA FDORA** | US trials | Diversity action plan templates |
| **FDA 21 CFR Part 11** | E-systems | ePRO/eCOA, audit trails |
| **EU GMP Annex 11** | EU context | Systems validation, data integrity |
| **ISO 14155** | Device trials | Medical device GCP |
| **Declaration of Helsinki** | All trials | Ethical principles, participant welfare |
| **ClinicalTrials.gov** | Registration | 42 CFR Part 11 compliance |

---

## Use Cases

**Sponsor / Biotech** — Rapid feasibility exploration, comparable trial benchmarks, governance checklist for protocol kickoff.

**Clinical Operations** — Registry footprint analysis, enrollment estimates, site strategy validation.

**Biostatistician** — Power validation, sensitivity analysis, assumption documentation.

**Medical Monitor / Safety** — DLT definitions, stopping rules, DSMB charter scaffolding.

**Regulatory Affairs** — SPIRIT/ICH compliance readiness, pre-lock gap identification.

---

## Evidence Boundaries

**What it shows:**  
Real ClinicalTrials.gov records, actual study enrollment, public results posting patterns, transparent statistical assumptions.

**What it is NOT:**  
- **Disease prevalence data** — Registry footprint reflects where trials were registered, not epidemiology.
- **Site recruitment forecasts** — Country counts do not predict recruitment success.
- **Efficacy/safety conclusions** — "Posted results" is a registry flag, not an outcome inference.
- **Final protocol** — Dossier is a structured planning artifact requiring expert review.

---

## Security & Compliance

**On Your Computer** — Entire app runs locally. API keys are session-only (not saved). Excel dossier saved to `outputs/`.

**On Streamlit Cloud** — Add privacy notice, usage agreement, rate limiting, and authentication before production use.

---

## Supported AI Providers

| Provider | Models | Key Setup |
|----------|--------|-----------|
| **Google AI** | Gemini 3.6 Flash, Gemini 3.5 Flash-Lite | [Google AI Studio](https://aistudio.google.com/app/apikey) |
| **OpenAI** | 5.6 Luna, 5.6 Terra | [OpenAI Platform](https://platform.openai.com/api-keys) |
| **Anthropic** | Claude Sonnet 5, Claude Haiku 4.5 | [Anthropic Console](https://console.anthropic.com/settings/keys) |

All keys are session-only and never persisted to files or workbook.

---

## Installation

### Prerequisites
- Python 3.10+
- Git

### Install Steps

```bash
git clone https://github.com/PPS200300/trialcraft-ai.git
cd "TrialCraft AI"
python -m venv .venv
source .venv/bin/activate  # macOS/Linux or .\.venv\Scripts\activate on Windows
pip install -r requirements.txt
streamlit run app.py
```

---

## Project Structure

```
TrialCraft AI/
├── app.py                      # Streamlit UI & dashboard
├── config.py                   # Providers, regulatory sources, review lenses
├── requirements.txt
├── README.md
├── core/
│   ├── stats_engine.py         # Statistical calculations
│   ├── benchmarks_api.py       # ClinicalTrials.gov API
│   ├── protocol_design.py      # Protocol design & governance
│   ├── llm_factory.py          # AI provider clients
│   └── excel_builder.py        # Excel dossier generation
├── graph/
│   ├── state.py                # LangGraph state schema
│   └── workflow.py             # Workflow orchestration
└── outputs/                    # Generated Excel dossiers
```

---

## References

### Core Methods
- Freedman & Schoenfeld (1989). *Communications in Statistics*.
- Schoenfeld (1981). *Biometrika*, 68(1).

### Standards
- [SPIRIT 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12128891/)
- [ICH E9(R1) Estimands](https://database.ich.org/sites/default/files/E9-R1_Step4_Guideline_2019_1203.pdf)
- [ICH M11 Protocol Format](https://database.ich.org/sites/default/files/ICH_Step4_M11_Final_Guideline_2025_1119.pdf)
- [ICH E6(R3) GCP](https://database.ich.org/sites/default/files/ICH_E6-R3_Guideline_Step4_2025_0106.pdf)
- [ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api)

---

## Disclaimer

TrialCraft AI is a **structured protocol planning foundation** built on transparent statistical methodology, live public registry evidence, and integrated regulatory frameworks. It provides a comprehensive, evidence-based scaffold for early protocol development and cross-functional team alignment.

**Before finalization or regulatory submission:** All content must undergo expert clinical, biostatistical, regulatory, and ethics review to ensure compliance with jurisdiction-specific requirements, institutional governance, and applicable regulatory pathways.

This tool does not replace:
- Study-specific statistical analysis plans (SAP) prepared by a qualified biostatistician
- Expert regulatory guidance on design and analysis for your jurisdiction
- Clinical, ethical, and operational review by qualified professionals
- Formal regulatory submissions to competent authorities

Registry benchmarks reflect registration patterns, not disease prevalence or recruitment feasibility for your trial.

---

## Contributing & Support

- **Issues:** [GitHub Issues](https://github.com/PPS200300/trialcraft-ai/issues)
- **Discussion:** [GitHub Discussions](https://github.com/PPS200300/trialcraft-ai/discussions)

---

## License

Open source. See LICENSE file.
