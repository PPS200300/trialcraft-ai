from __future__ import annotations

APP_NAME = "TrialCraft AI"
APP_TAGLINE = "Protocol design workbench"
CLINICALTRIALS_API_URL = "https://clinicaltrials.gov/api/v2/studies"

PROVIDER_CONFIG = {
    "Google AI": {
        "models": {"gemini-3.6-flash": "gemini-3.6-flash", "gemini-3.5-flash-lite": "gemini-3.5-flash-lite"},
        "key_url": "https://aistudio.google.com/app/apikey",
        "help": "Create an API key in Google AI Studio. The key is used only for this browser session.",
        "key_label": "Google AI API key",
    },
    "OpenAI": {
        "models": {"5.6 Luna": "gpt-5.6-luna", "5.6 Terra": "gpt-5.6-terra"},
        "key_url": "https://platform.openai.com/api-keys",
        "help": "Create an OpenAI Platform API key. A Codex subscription or Codex model name is not an API key.",
        "key_label": "OpenAI API key",
    },
    "Anthropic": {
        "models": {"Sonnet 5": "claude-sonnet-4-20250514", "Haiku 4.5": "claude-haiku-4-20250514"},
        "key_url": "https://console.anthropic.com/settings/keys",
        "help": "Create an Anthropic Console API key. The key is used only for this browser session.",
        "key_label": "Anthropic API key",
    },
}

REGULATORY_SOURCES = {
    "ICH E6(R3)": {
        "source": "ICH Good Clinical Practice",
        "url": "https://database.ich.org/sites/default/files/ICH_E6-R3_Guideline_Step4_2025_0106.pdf",
        "focus": "Quality by design, participant protection, proportionality, critical-to-quality factors.",
    },
    "ICH M11": {
        "source": "ICH Clinical Electronic Structured Harmonised Protocol",
        "url": "https://database.ich.org/sites/default/files/ICH_Step4_M11_Final_Guideline_2025_1119.pdf",
        "focus": "Structured protocol content and interoperable protocol exchange.",
    },
    "ICH E8(R1)": {
        "source": "ICH General Considerations for Clinical Studies",
        "url": "https://database.ich.org/sites/default/files/E8-R1_Guideline_Step4_2022_0204%20%281%29.pdf",
        "focus": "Quality by design, critical-to-quality factors and stakeholder engagement.",
    },
    "ICH E9(R1)": {
        "source": "ICH Statistical Principles for Clinical Trials",
        "url": "https://database.ich.org/sites/default/files/E9-R1_Step4_Guideline_2019_1203.pdf",
        "focus": "Estimands, estimators, sensitivity analysis and statistical alignment.",
    },
    "ICH E17": {
        "source": "ICH Multi-Regional Clinical Trials",
        "url": "https://database.ich.org/sites/default/files/E17_Guideline.pdf",
        "focus": "Planning and design considerations for multi-regional clinical trials.",
    },
    "SPIRIT 2025": {
        "source": "SPIRIT protocol checklist",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12128891/",
        "focus": "Minimum recommended items for a randomized-trial protocol.",
    },
    "FDA 21 CFR Part 11": {
        "source": "Electronic records and signatures",
        "url": "https://www.ecfr.gov/current/title-21/chapter-I/subchapter-A/part-11",
        "focus": "Relevant only if the proposed system creates or manages regulated electronic records/signatures.",
    },
    "ISO 14155": {
        "source": "Medical-device clinical investigation GCP",
        "url": "https://www.iso.org/standard/71690.html",
        "focus": "Apply only for medical-device investigations; licensed standard text is not bundled.",
    },
    "ISO 13485 (QMS context)": {
        "source": "ISO medical-device quality management systems",
        "url": "https://www.iso.org/standard/59752.html",
        "focus": "Quality-system context for device organisations; not a universal clinical-protocol requirement.",
    },
    "EU GMP Annex 11": {
        "source": "European Commission EudraLex Volume 4",
        "url": "https://health.ec.europa.eu/medicinal-products/eudralex/eudralex-volume-4_en",
        "focus": "Computerised systems applicability review in an EU GMP context.",
    },
    "Declaration of Helsinki": {
        "source": "World Medical Association ethical principles",
        "url": "https://www.wma.net/policies-post/wma-declaration-of-helsinki/",
        "focus": "Ethical principles for medical research involving human participants.",
    },
    "ClinicalTrials.gov registration": {
        "source": "ClinicalTrials.gov data and API",
        "url": "https://clinicaltrials.gov/data-api",
        "focus": "Registry record, public reporting and provenance considerations.",
    },
}

REVIEW_LENSES = {
    "Core protocol": ["ICH E6(R3)", "ICH E8(R1)", "ICH E9(R1)", "ICH M11", "SPIRIT 2025", "Declaration of Helsinki", "ClinicalTrials.gov registration"],
    "Multi-region": ["ICH E17"],
    "Electronic systems": ["FDA 21 CFR Part 11", "EU GMP Annex 11"],
    "Medical device": ["ISO 14155", "ISO 13485 (QMS context)"],
}

DISCLAIMER = (
    "This dossier is a scientifically-grounded protocol planning scaffold built on deterministic statistical calculations, "
    "live ClinicalTrials.gov registry evidence, and structured regulatory framework guidance. It provides a comprehensive, "
    "evidence-based foundation for early protocol development and cross-functional team alignment. All content must undergo "
    "expert clinical, biostatistical, regulatory, and ethics review before protocol finalization or submission to ensure compliance "
    "with jurisdiction-specific requirements, institutional standards, and applicable regulatory pathways."
)
