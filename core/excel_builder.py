from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from config import DISCLAIMER


PALETTE = {"forest": "245443", "ink": "17231E", "ivory": "FFFDF4", "sage": "E4EAE2", "sand": "F3F1E8", "alert": "FBE5D6", "line": "B8C4B9"}
THIN_LINE = Side(style="thin", color=PALETTE["line"])


def _setup_sheet(ws, title: str, subtitle: str, widths: list[int]) -> None:
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:H1")
    cell = ws["A1"]
    cell.value = title
    cell.font = Font(name="Aptos Display", size=18, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor=PALETTE["forest"])
    cell.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 30
    ws.merge_cells("A2:H2")
    cell = ws["A2"]
    cell.value = subtitle
    cell.font = Font(name="Aptos", size=9, italic=True, color="5D6A63")
    cell.alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[2].height = 28
    for index, width in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(index)].width = width


def _table(ws, start_row: int, start_col: int, headers: list[str], rows: list[list]) -> int:
    for offset, header in enumerate(headers):
        cell = ws.cell(start_row, start_col + offset, header)
        cell.font = Font(name="Aptos", size=10, bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=PALETTE["forest"])
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[start_row].height = 26
    for row_offset, row in enumerate(rows, 1):
        for col_offset, value in enumerate(row):
            cell = ws.cell(start_row + row_offset, start_col + col_offset, value)
            cell.font = Font(name="Aptos", size=10, color=PALETTE["ink"])
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(bottom=THIN_LINE)
        ws.row_dimensions[start_row + row_offset].height = 28
    return start_row + len(rows)


def generate_excel_dossier(state: dict, output_dir: str | Path = "outputs") -> Path:
    """Build an industry-standard styled clinical trial planning dossier."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_indication = "".join(ch if ch.isalnum() else "_" for ch in state["inputs"]["indication"])[:40].strip("_") or "trial"
    output_path = output_dir / f"TrialCraft_{safe_indication}_dossier.xlsx"
    data = state["inputs"]
    stats = state["stats_data"]
    benchmarks = state["benchmark_data"]
    blueprint = state.get("blueprint") or {}
    workbook = Workbook()
    workbook.remove(workbook.active)

    # 1. Read me / Executive Summary
    ws = workbook.create_sheet("Read me")
    _setup_sheet(ws, "TrialCraft AI | Clinical Planning Dossier", "Evidence-based protocol planning foundation. Requires expert clinical, biostatistical, regulatory, and ethics review before finalization.", [28, 26, 8, 28, 42, 18, 18, 18])
    ws.merge_cells("A4:H4")
    ws["A4"] = DISCLAIMER
    ws["A4"].font = Font(name="Aptos", size=10, bold=True, color="7A3E12")
    ws["A4"].fill = PatternFill("solid", fgColor=PALETTE["alert"])
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[4].height = 48
    _table(ws, 6, 1, ["Planning signal", "Value"], [
        ["Indication", data["indication"]],
        ["Phase", data["phase"]],
        ["Study type", data["study_type"]],
        ["Endpoint type", data.get("endpoint_type", "Time-to-Event (Survival)")],
        ["Primary endpoint", data["primary_endpoint"]],
        ["AI provider / model", f"{data.get('provider', '—')} / {data.get('model_name', '—')}"],
        ["Statistical planning N", stats.get("recommended_sample_size", "—")],
        ["Registry matches retrieved", benchmarks.get("summary", {}).get("retrieved", 0)],
        ["Records with posted results", benchmarks.get("summary", {}).get("with_posted_results", 0)],
    ])
    _table(ws, 18, 1, ["Protocol Pillar", "Action / Owner"], [
        ["ICH M11 Structure", "Medical Writing: verify harmonized protocol headers and machine-readable data fields."],
        ["ICH E9(R1) Estimands", "Biostatistics: confirm target population, endpoint variable, and 5 intercurrent event strategies."],
        ["Population & Biomarkers", "Clinical Science: validate histology, ECOG cutoffs, organ function criteria, and companion diagnostics."],
        ["Schedule of Activities", "Clinical Operations: confirm visit windows, procedure burden, and ePRO/eCOA feasibility."],
        ["Adaptive Safety & DSMB", "Pharmacovigilance & Safety: finalize DLT observation rules and IDMC interim review charter."],
        ["Public Provenance", "Regulatory Affairs: link ClinicalTrials.gov query timestamps and regional registration filings."],
    ])

    # 2. Inputs & Assumptions
    ws = workbook.create_sheet("Inputs & assumptions")
    _setup_sheet(ws, "Inputs & planning assumptions", "User-supplied planning assumptions used to generate this dossier.", [34, 32, 18, 18, 18, 18, 18, 18])
    inputs_rows = [
        ["Indication", data["indication"]],
        ["Phase", data["phase"]],
        ["Study type", data["study_type"]],
        ["Endpoint type", data.get("endpoint_type", "Time-to-Event (Survival)")],
        ["Design framework", data["design_framework"]],
        ["Intervention", data.get("intervention", "—")],
        ["Comparator", data.get("comparator", "—")],
        ["Target biomarkers", data.get("biomarkers", "—")],
        ["Primary endpoint", data["primary_endpoint"]],
        ["User target enrolment", data["target_sample_size"]],
        ["Statistical method", stats.get("method", "—")],
        ["Primary effect metric", stats.get("primary_metric", "—")],
    ]
    _table(ws, 4, 1, ["Input", "Value"], inputs_rows)

    # 3. ICH E9(R1) Estimands
    ws = workbook.create_sheet("ICH E9(R1) Estimands")
    _setup_sheet(ws, "ICH E9(R1) Estimand Framework", "Formal alignment between clinical trial objectives, endpoints, and intercurrent event handling.", [34, 60, 18, 18, 18, 18, 18, 18])
    estimand = blueprint.get("estimand", {})
    _table(ws, 4, 1, ["Estimand Attribute", "Specification"], [
        ["Target Population", estimand.get("target_population", "All randomized eligible patients")],
        ["Variable (Endpoint)", estimand.get("variable_endpoint", data["primary_endpoint"])],
        ["Summary Measure", estimand.get("summary_measure", stats.get("primary_metric", "Treatment effect difference"))],
    ])
    ice_rows = [[item.get("event", ""), item.get("strategy", "")] for item in estimand.get("intercurrent_events", [])]
    _table(ws, 9, 1, ["Intercurrent Event", "Handling Strategy (Treatment Policy / Composite / Hypothetical / While on Tx)"], ice_rows)

    # 4. Protocol Map (ICH M11)
    ws = workbook.create_sheet("Protocol map")
    _setup_sheet(ws, "Protocol map | ICH M11 Structure", "Structured scope aligned to ICH M11 / SPIRIT 2025 planning concepts.", [30, 68, 22, 18, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Protocol component", "Planning content", "Review status"], [[section, content, "DEFINE / REVIEW"] for section, content in blueprint.get("sections", [])])
    _table(ws, 18, 1, ["Objective type", "Draft objective"], [[item.get("type", ""), item.get("objective", "")] for item in blueprint.get("objectives", [])])
    _table(ws, 18, 4, ["Arm", "Draft description", "Allocation"], [[item.get("arm", ""), item.get("description", ""), item.get("allocation", "")] for item in blueprint.get("arms", [])])

    # 5. Eligibility & Biomarkers
    ws = workbook.create_sheet("Eligibility & Biomarkers")
    _setup_sheet(ws, "Target Population & Structured Eligibility", "Structured inclusion/exclusion criteria, performance status, and molecular biomarker profiles.", [42, 54, 18, 18, 18, 18, 18, 18])
    elig = blueprint.get("eligibility", {})
    inc_rows = [[f"INC-{idx}", item] for idx, item in enumerate(elig.get("key_inclusion_criteria", []), 1)]
    exc_rows = [[f"EXC-{idx}", item] for idx, item in enumerate(elig.get("key_exclusion_criteria", []), 1)]
    _table(ws, 4, 1, ["Criterion ID", "Key Inclusion Criteria"], inc_rows)
    _table(ws, 4 + len(inc_rows) + 2, 1, ["Criterion ID", "Key Exclusion Criteria"], exc_rows)
    _table(ws, 4 + len(inc_rows) + len(exc_rows) + 4, 1, ["Biomarker Profile", "Specification"], [["Genomic / Biomarker Requirements", elig.get("biomarker_profile", "—")]])

    # 6. Schedule of Activities
    ws = workbook.create_sheet("Schedule of activities")
    _setup_sheet(ws, "Schedule of activities (SoA) | draft", "Detailed planning skeleton for study visits, clinical procedures, and bio-sampling.", [44, 20, 20, 24, 24, 18, 18, 18])
    _table(ws, 4, 1, ["Activity", "Screening", "Baseline", "Treatment", "Follow-up"], [[item.get("activity", ""), item.get("screening", ""), item.get("baseline", ""), item.get("treatment", ""), item.get("follow_up", "")] for item in blueprint.get("schedule_of_activities", [])])

    # 7. Adaptive Safety & DSMB Governance
    ws = workbook.create_sheet("Safety & DSMB Governance")
    _setup_sheet(ws, "Adaptive Safety & DSMB Charter", "Safety monitoring protocols, stopping boundaries, and IDMC review charter.", [32, 64, 18, 18, 18, 18, 18, 18])
    safety = blueprint.get("safety_governance", {})
    _table(ws, 4, 1, ["Safety Governance Component", "Specification"], [
        ["Early Stopping & Futility Boundaries", safety.get("stopping_rules", "—")],
        ["Dose-Limiting Toxicity (DLT) Criteria", safety.get("dlt_definition", "—")],
        ["IDMC / DSMB Charter Mandate", safety.get("dsmb_charter", "—")],
    ])

    # 8. AI Design Review
    ws = workbook.create_sheet("AI design review")
    _setup_sheet(ws, "AI design review | expert review required", "Source-bounded AI critique, registry synthesis, and methodological considerations.", [30, 48, 52, 52, 18, 18, 18, 18])
    synthesis = blueprint.get("registry_evidence_synthesis", {})
    _table(ws, 4, 1, ["Registry synthesis"], [[synthesis.get("summary", "No AI registry synthesis available.")]])
    _table(ws, 8, 1, ["Registry patterns to review"], [[item] for item in synthesis.get("patterns_to_review", [])])
    _table(ws, 8, 3, ["Registry caveat"], [[synthesis.get("caveat", "Review the registry evidence directly.")]])
    _table(ws, 15, 1, ["Design consideration", "Why it matters", "Question for the study team"], [[item.get("consideration", ""), item.get("why_it_matters", ""), item.get("question_for_team", "")] for item in blueprint.get("design_considerations", [])])
    review_start = 17 + len(blueprint.get("design_considerations", []))
    _table(ws, review_start, 1, ["Review lens", "AI question"], [[item.get("review_lens", ""), item.get("question", "")] for item in blueprint.get("ai_review_questions", [])])

    # 9. Statistical Planning
    ws = workbook.create_sheet("Statistical planning")
    _setup_sheet(ws, "Statistical planning | transparent assumptions", stats.get("method", "Sample Size Feasibility"), [42, 22, 22, 58, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Metric", "Value"], [
        ["Endpoint type", stats.get("endpoint_type", "—")],
        ["Primary metric", stats.get("primary_metric", "—")],
        ["Required events", str(stats.get("required_events", "—"))],
        ["Evaluable sample size", stats.get("evaluable_sample_size", "—")],
        ["Recommended randomized sample size", stats.get("recommended_sample_size", "—")],
        ["Experimental arm planning N", stats.get("arm_a_sample_size", "—")],
        ["Comparator arm planning N", stats.get("arm_b_sample_size", "—")],
    ])
    _table(ws, 4, 4, ["Limitation / review point"], [[item] for item in stats.get("limitations", [])])
    if "power_curve" in stats and hasattr(stats["power_curve"], "to_dict"):
        curve = stats["power_curve"].to_dict(orient="records")
        _table(ws, 14, 1, ["Sample size", "Calculated power"], [[item["sample_size"], item["calculated_power"]] for item in curve])
        for row in range(15, 15 + len(curve)):
            ws.cell(row, 2).number_format = "0.0%"

    # 10. Registry Benchmarks (Ct.gov)
    ws = workbook.create_sheet("Registry benchmarks")
    _setup_sheet(ws, "ClinicalTrials.gov | registry benchmarks", benchmarks.get("caveat", "Registry records"), [16, 54, 20, 18, 14, 16, 44, 54])
    trial_rows = [[item["nct_id"], item["title"], item["status"], item["study_type"], item["enrollment"], "Yes" if item["has_results"] else "No", ", ".join(item["countries"]), item["url"]] for item in benchmarks.get("trials", [])]
    if not trial_rows:
        trial_rows = [["—", "No registry records were retrieved for this run. Check the condition term or retry when the public API is reachable.", "—", "—", "—", "—", "—", benchmarks.get("summary", {}).get("source_url", "—")]]
    last_trial_row = _table(ws, 4, 1, ["NCT ID", "Brief title", "Status", "Type", "Enrollment", "Posted results", "Registry countries", "Record URL"], trial_rows)
    ws.freeze_panes = "A5"
    _table(ws, last_trial_row + 3, 1, ["Registry footprint (country)", "Count of matching study records"], benchmarks.get("summary", {}).get("top_registry_countries", []))

    # 11. Governance & Sources
    ws = workbook.create_sheet("Governance & Sources")
    _setup_sheet(ws, "Governance review & reference catalog", "Checklist of applicable global standards, ICH guidelines, and provenance dates.", [28, 70, 24, 18, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Framework", "Review prompt", "Status"], [[item["framework"], item["check"], item["status"]] for item in state.get("compliance", [])])
    _table(ws, 4 + len(state.get("compliance", [])) + 3, 1, ["Framework", "Source", "Planning focus", "URL"], [[item["framework"], item["source"], item["focus"], item["url"]] for item in state.get("sources", [])])
    _table(ws, 4 + len(state.get("compliance", [])) + len(state.get("sources", [])) + 6, 1, ["Data source", "Query / provenance"], [
        ["ClinicalTrials.gov API v2", benchmarks.get("summary", {}).get("source_url", "Registry query unavailable")],
        ["Dossier generation timestamp", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")],
    ])

    for worksheet in workbook.worksheets:
        worksheet.sheet_properties.pageSetUpPr.fitToPage = True
        worksheet.page_setup.fitToWidth = 1
        worksheet.page_setup.fitToHeight = 0
        worksheet.sheet_view.zoomScale = 90
    workbook.save(output_path)
    return output_path

