from __future__ import annotations

from collections import Counter
from typing import Any

import requests

from config import CLINICALTRIALS_API_URL


def _get(module: dict[str, Any], key: str, default: Any = "—") -> Any:
    return module.get(key, default) if module else default


def fetch_benchmark_trials(
    condition: str,
    phase: str,
    max_results: int = 25,
    status_filter: str = "ALL",
    study_type_filter: str = "ALL",
    results_only: bool = False,
) -> dict[str, Any]:
    """Fetch public registry records with advanced filters and retain provenance."""
    phase_code = phase.upper().replace(" ", "")
    adv_filters = [f"AREA[Phase]{phase_code}"]
    if status_filter and status_filter != "ALL":
        adv_filters.append(f"AREA[OverallStatus]{status_filter}")
    if study_type_filter and study_type_filter != "ALL":
        adv_filters.append(f"AREA[StudyType]{study_type_filter}")

    params = {
        "query.cond": condition,
        "filter.advanced": " AND ".join(adv_filters),
        "pageSize": min(max(max_results, 1), 100),
        "format": "json",
    }
    if results_only:
        params["filter.hasResults"] = "true"

    response = requests.get(CLINICALTRIALS_API_URL, params=params, timeout=20)
    response.raise_for_status()
    payload = response.json()
    trials: list[dict[str, Any]] = []
    countries: Counter[str] = Counter()
    result_count = 0

    for study in payload.get("studies", []):
        p = study.get("protocolSection", {})
        ident = p.get("identificationModule", {})
        status = p.get("statusModule", {})
        design = p.get("designModule", {})
        outcomes = p.get("outcomesModule", {})
        contacts = p.get("contactsLocationsModule", {})
        results = study.get("resultsSection", {})
        locations = contacts.get("locations", [])
        study_countries = sorted({loc.get("country") for loc in locations if loc.get("country")})
        countries.update(study_countries)
        has_results = bool(results) or study.get("hasResults", False)
        result_count += int(has_results)
        trials.append({
            "nct_id": _get(ident, "nctId"),
            "title": _get(ident, "briefTitle"),
            "status": _get(status, "overallStatus"),
            "study_type": _get(design, "studyType"),
            "enrollment": _get(design.get("enrollmentInfo", {}), "count"),
            "allocation": _get(design, "designInfo", {}).get("allocation", "—"),
            "masking": _get(design, "designInfo", {}).get("maskingInfo", {}).get("masking", "—"),
            "primary_outcomes": [x.get("measure", "—") for x in outcomes.get("primaryOutcomes", [])],
            "countries": study_countries,
            "has_results": has_results,
            "url": f"https://clinicaltrials.gov/study/{_get(ident, 'nctId', '')}",
        })

    return {
        "trials": trials,
        "summary": {
            "retrieved": len(trials),
            "with_posted_results": result_count,
            "top_registry_countries": countries.most_common(12),
            "source_url": response.url,
            "data_timestamp": payload.get("dataTimestamp"),
        },
        "caveat": (
            "Registry site distribution indicates the footprint of matching registered studies, not disease prevalence, "
            "site performance, patient access, or a recommended country allocation."
        ),
    }
