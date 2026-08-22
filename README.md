# TrialCraft AI

TrialCraft AI is a research/demo clinical-trial planning workbench. It combines transparent sample-size assumptions and public registry evidence with an optional, visibly labelled AI design review and multi-sheet Excel export.

> **Important:** This is educational decision support, not a clinical protocol, statistical analysis plan, feasibility commitment, regulatory submission, or compliance determination. Qualified clinical, biostatistical, operational, ethics, safety, data-management, and regulatory review is required.

## What it does

- Uses the public ClinicalTrials.gov API v2 for comparable study records and registry-country footprints.
- Calculates an explicit two-arm time-to-event planning estimate using an approximate Freedman/Schoenfeld log-rank method.
- Keeps public registry evidence, deterministic calculations, and AI-generated narrative separate and visible.
- Without an API key, shows only deterministic statistics and ClinicalTrials.gov evidence—never a draft presented as AI-generated.
- With a supported provider key, creates an AI design narrative, source-bounded registry synthesis, design considerations, review questions, governance prompts, and Excel dossier.
- Supports Google AI, OpenAI, and Anthropic provider keys in the current demo. Keys are session-only and are not put in the workbook.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit shows. Choose an AI provider and add its API key only if you want the AI design review and Excel dossier. The key is not saved to the workbook or project files.

## Architecture

```text
Inputs → validation → deterministic statistics → ClinicalTrials.gov query
       → AI design review (only when a provider key is supplied)
       → governance prompts → Excel dossier
```

The LangGraph workflow is intentionally linear and inspectable. It does not use an autonomous agent to make scientific, regulatory, country, or site-selection decisions.

## Dossier contents

1. Read me / decision context
2. Inputs and planning assumptions
3. AI design review: registry synthesis, design considerations and review questions
4. Protocol map
5. Draft schedule of activities
6. Statistical planning and power curve values
7. ClinicalTrials.gov registry benchmarks
8. Governance and regulatory review prompts
9. Sources and provenance

The protocol map is informed by ICH M11 and SPIRIT 2025 planning concepts. The review lens includes ICH E6(R3); FDA 21 CFR Part 11 is only presented when electronic-record/signature applicability must be assessed. ISO 14155 is an applicability prompt for device investigations; its licensed full text is not embedded.

## Evidence boundaries

- Registry-country distributions show where matching registered studies were located. They are **not** disease-prevalence data, recruitment forecasts, site-performance evidence, or country-allocation recommendations.
- “Posted results” means a record has results in the registry. TrialCraft does not infer efficacy, safety, or comparative conclusions from that flag.
- The statistical calculation is a planning illustration. It does not replace a protocol-specific sample-size calculation, simulation, or statistical analysis plan.

## Sources

- [ClinicalTrials.gov API v2](https://clinicaltrials.gov/data-api/api)
- [ICH M11 Clinical Electronic Structured Harmonised Protocol guideline](https://database.ich.org/sites/default/files/ICH_Step4_M11_Final_Guideline_2025_1119.pdf)
- [SPIRIT 2025 explanation and elaboration](https://pmc.ncbi.nlm.nih.gov/articles/PMC12128891/)
- [FDA 21 CFR Part 11](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-11)

## Hosting a demo

Streamlit Community Cloud or Hugging Face Spaces are suitable for a public demo. Do not describe either as a validated clinical system. Because hosted Streamlit executes application code on a server, a BYOK key can be kept session-only and excluded from logs, but it is not a client-only security model. Add authentication, an explicit privacy notice, rate limits, logging controls, and professional review workflows before any broader use.
