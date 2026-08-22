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
    """Build a portable styled workbook suitable for local and Streamlit Cloud execution."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_indication = "".join(ch if ch.isalnum() else "_" for ch in state["inputs"]["indication"])[:40].strip("_") or "trial"
    output_path = output_dir / f"TrialCraft_{safe_indication}_dossier.xlsx"
    data, stats, benchmarks, blueprint = state["inputs"], state["stats_data"], state["benchmark_data"], state["blueprint"]
    workbook = Workbook()
    workbook.remove(workbook.active)

    ws = workbook.create_sheet("Read me")
    _setup_sheet(ws, "TrialCraft AI | Planning dossier", "Research/demo decision support. Use as a structured starting point, never as a final protocol or regulatory decision.", [28, 22, 8, 28, 42, 18, 18, 18])
    ws.merge_cells("A4:H4")
    ws["A4"] = DISCLAIMER
    ws["A4"].font = Font(name="Aptos", size=10, bold=True, color="7A3E12")
    ws["A4"].fill = PatternFill("solid", fgColor=PALETTE["alert"])
    ws["A4"].alignment = Alignment(wrap_text=True, vertical="center")
    ws.row_dimensions[4].height = 48
    _table(ws, 6, 1, ["Planning signal", "Value"], [["Indication", data["indication"]], ["Phase", data["phase"]], ["Study type", data["study_type"]], ["Primary endpoint", data["primary_endpoint"]], ["AI provider / model", f"{data.get('provider', '—')} / {data.get('model_name', '—')}"], ["Statistical planning N", stats["recommended_sample_size"]], ["Registry matches retrieved", benchmarks["summary"].get("retrieved", 0)], ["Records with posted results", benchmarks["summary"].get("with_posted_results", 0)]])
    _table(ws, 16, 1, ["How to use this dossier", "Owner / next action"], [["Lock the clinical question", "Medical lead: confirm population, intervention, comparator and endpoint."], ["Challenge feasibility", "Biostatistician: validate all sample-size and operating-characteristic assumptions."], ["Set country/site strategy", "Feasibility lead: use epidemiology, site intelligence, access and local requirements—not registry footprint alone."], ["Complete governance", "Clinical operations/regulatory: complete protocol, ethics, safety and data-management review."], ["Retain provenance", "Keep source dates and registry records with every material decision."]])

    ws = workbook.create_sheet("Inputs & assumptions")
    _setup_sheet(ws, "Inputs & planning assumptions", "Ivory cells are user-supplied planning inputs. Confirm before downstream use.", [34, 32, 18, 18, 18, 18, 18, 18])
    inputs_rows = [["Indication", data["indication"]], ["Phase", data["phase"]], ["Study type", data["study_type"]], ["Design framework", data["design_framework"]], ["Intervention", data["intervention"]], ["Comparator", data["comparator"]], ["Primary endpoint", data["primary_endpoint"]], ["User target sample size", data["target_sample_size"]], ["Two-sided alpha", stats["assumptions"]["alpha"]], ["Target power", stats["assumptions"]["target_power"]], ["Expected hazard ratio", stats["assumptions"]["hazard_ratio"]], ["Allocation ratio", stats["assumptions"]["allocation_ratio"]], ["Expected event proportion", stats["assumptions"]["expected_event_proportion"]], ["Expected dropout rate", stats["assumptions"]["dropout_rate"]]]
    _table(ws, 4, 1, ["Input", "Value"], inputs_rows)
    for row in range(5, 19):
        ws.cell(row, 2).fill = PatternFill("solid", fgColor=PALETTE["ivory"])
    for row in (13, 14, 17, 18):
        ws.cell(row, 2).number_format = "0.0%"

    ws = workbook.create_sheet("Protocol map")
    _setup_sheet(ws, "Protocol map", "Structured scope aligned to protocol-planning principles. Every field remains subject to expert review.", [28, 66, 24, 18, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Protocol component", "Planning content", "Review status"], [[section, content, "DEFINE / REVIEW"] for section, content in blueprint["sections"]])
    _table(ws, 18, 1, ["Objective type", "Draft objective"], [[item["type"], item["objective"]] for item in blueprint["objectives"]])
    _table(ws, 18, 4, ["Arm", "Draft description", "Allocation"], [[item["arm"], item["description"], item["allocation"]] for item in blueprint["arms"]])
    _table(ws, 24, 1, ["Eligibility-design prompts"], [[item] for item in blueprint["eligibility_prompts"]])

    ws = workbook.create_sheet("Schedule of activities")
    _setup_sheet(ws, "Schedule of activities | draft", "A planning skeleton; assessment names, visit windows and procedures require study-team finalisation.", [46, 18, 18, 24, 24, 18, 18, 18])
    _table(ws, 4, 1, ["Activity", "Screening", "Baseline", "Treatment", "Follow-up"], [[item["activity"], item["screening"], item["baseline"], item["treatment"], item["follow_up"]] for item in blueprint["schedule_of_activities"]])

    ws = workbook.create_sheet("AI design review")
    _setup_sheet(ws, "AI design review | expert review required", "AI-generated, source-bounded planning prompts. Do not use this sheet as a clinical, statistical, ethical, or regulatory decision.", [30, 48, 52, 52, 18, 18, 18, 18])
    synthesis = blueprint.get("registry_evidence_synthesis", {})
    _table(ws, 4, 1, ["Registry synthesis"], [[synthesis.get("summary", "No AI registry synthesis available.")]])
    _table(ws, 8, 1, ["Registry patterns to review"], [[item] for item in synthesis.get("patterns_to_review", [])])
    _table(ws, 8, 3, ["Registry caveat"], [[synthesis.get("caveat", "Review the registry evidence directly.")]])
    _table(ws, 15, 1, ["Design consideration", "Why it matters", "Question for the study team"], [[item.get("consideration", ""), item.get("why_it_matters", ""), item.get("question_for_team", "")] for item in blueprint.get("design_considerations", [])])
    review_start = 17 + len(blueprint.get("design_considerations", []))
    _table(ws, review_start, 1, ["Review lens", "AI question"], [[item.get("review_lens", ""), item.get("question", "")] for item in blueprint.get("ai_review_questions", [])])

    ws = workbook.create_sheet("Statistical planning")
    _setup_sheet(ws, "Statistical planning | transparent assumptions", stats["method"], [42, 20, 22, 58, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Metric", "Value"], [["Required events", stats["required_events"]], ["Evaluable sample size", stats["evaluable_sample_size"]], ["Recommended randomized sample size", stats["recommended_sample_size"]], ["Experimental arm planning N", stats["arm_a_sample_size"]], ["Comparator arm planning N", stats["arm_b_sample_size"]]])
    _table(ws, 4, 4, ["Limitation / review point"], [[item] for item in stats["limitations"]])
    curve = stats["power_curve"].to_dict(orient="records")
    _table(ws, 12, 1, ["Sample size", "Calculated power"], [[item["sample_size"], item["calculated_power"]] for item in curve])
    for row in range(13, 13 + len(curve)):
        ws.cell(row, 2).number_format = "0.0%"

    ws = workbook.create_sheet("Registry benchmarks")
    _setup_sheet(ws, "ClinicalTrials.gov | registry benchmarks", benchmarks["caveat"], [16, 54, 20, 18, 14, 16, 44, 54])
    trial_rows = [[item["nct_id"], item["title"], item["status"], item["study_type"], item["enrollment"], "Yes" if item["has_results"] else "No", ", ".join(item["countries"]), item["url"]] for item in benchmarks["trials"]]
    if not trial_rows:
        trial_rows = [["—", "No registry records were retrieved for this run. Check the condition term or retry when the public API is reachable.", "—", "—", "—", "—", "—", benchmarks["summary"].get("source_url", "—")]]
    last_trial_row = _table(ws, 4, 1, ["NCT ID", "Brief title", "Status", "Type", "Enrollment", "Posted results", "Registry countries", "Record URL"], trial_rows)
    ws.freeze_panes = "A5"
    _table(ws, last_trial_row + 3, 1, ["Registry footprint (country)", "Count of matching study records"], benchmarks["summary"].get("top_registry_countries", []))

    ws = workbook.create_sheet("Governance review")
    _setup_sheet(ws, "Governance & regulatory review", "This is a review checklist, not a compliance determination or certification.", [28, 82, 26, 18, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Framework", "Review prompt", "Status"], [[item["framework"], item["check"], item["status"]] for item in state["compliance"]])
    ws.conditional_formatting.add(f"C5:C{4 + len(state['compliance'])}", CellIsRule(operator="equal", formula=['"REVIEW REQUIRED"'], fill=PatternFill("solid", fgColor="FFF2CC")))

    ws = workbook.create_sheet("Sources & provenance")
    _setup_sheet(ws, "Sources & provenance", "Confirm current versions and jurisdiction-specific applicability during real protocol development.", [28, 44, 46, 78, 18, 18, 18, 18])
    _table(ws, 4, 1, ["Framework", "Source", "Planning focus", "URL"], [[item["framework"], item["source"], item["focus"], item["url"]] for item in state["sources"]])
    _table(ws, 4 + len(state["sources"]) + 3, 1, ["Data source", "Query / provenance"], [["ClinicalTrials.gov API v2", benchmarks["summary"].get("source_url", "Registry query unavailable")], ["Dossier generation time", datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")]])

    for worksheet in workbook.worksheets:
        worksheet.sheet_properties.pageSetUpPr.fitToPage = True
        worksheet.page_setup.fitToWidth = 1
        worksheet.page_setup.fitToHeight = 0
        worksheet.sheet_view.zoomScale = 90
    workbook.save(output_path)
    return output_path
