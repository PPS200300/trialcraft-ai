import fs from "node:fs/promises";
import { SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const [inputPath, outputPath] = process.argv.slice(2);
if (!inputPath || !outputPath) throw new Error("Usage: node dossier_exporter.mjs input.json output.xlsx");
const data = JSON.parse(await fs.readFile(inputPath, "utf8"));
const wb = Workbook.create();

const colors = { ink: "#1B2521", forest: "#1F4438", moss: "#8FA58A", paper: "#F8F7F1", sand: "#E8E3D7", gold: "#B68A42", alert: "#FBE5D6" };
const titleFormat = { fill: colors.forest, font: { name: "Aptos Display", size: 18, bold: true, color: "#FFFFFF" }, horizontalAlignment: "left", verticalAlignment: "center" };
const sectionFormat = { fill: colors.sand, font: { name: "Aptos", size: 10, bold: true, color: colors.ink }, horizontalAlignment: "left", verticalAlignment: "center" };
const headerFormat = { fill: colors.forest, font: { name: "Aptos", size: 10, bold: true, color: "#FFFFFF" }, horizontalAlignment: "left", verticalAlignment: "center", wrapText: true };
const bodyFormat = { font: { name: "Aptos", size: 10, color: colors.ink }, verticalAlignment: "top", wrapText: true };

function setup(sheet, title, subtitle, widths) {
  sheet.showGridLines = false;
  sheet.getRange("A1:H1").merge(); sheet.getRange("A1").values = [[title]]; sheet.getRange("A1:H1").format = titleFormat; sheet.getRange("A1:H1").format.rowHeight = 30;
  sheet.getRange("A2:H2").merge(); sheet.getRange("A2").values = [[subtitle]]; sheet.getRange("A2:H2").format = { font: { name: "Aptos", size: 9, italic: true, color: "#5D6A63" }, wrapText: true }; sheet.getRange("A2:H2").format.rowHeight = 28;
  for (const [col, width] of Object.entries(widths)) sheet.getRange(`${col}:${col}`).format.columnWidth = width;
}
function table(sheet, startCell, headers, rows) {
  const startRow = Number(startCell.match(/\d+/)[0]); const startCol = startCell.match(/[A-Z]+/)[0];
  const colIndex = startCol.charCodeAt(0) - 64;
  const endCol = String.fromCharCode(64 + colIndex + headers.length - 1);
  sheet.getRange(`${startCol}${startRow}:${endCol}${startRow}`).values = [headers]; sheet.getRange(`${startCol}${startRow}:${endCol}${startRow}`).format = headerFormat; sheet.getRange(`${startCol}${startRow}:${endCol}${startRow}`).format.rowHeight = 26;
  if (rows.length) { sheet.getRange(`${startCol}${startRow + 1}:${endCol}${startRow + rows.length}`).values = rows; sheet.getRange(`${startCol}${startRow + 1}:${endCol}${startRow + rows.length}`).format = bodyFormat; sheet.getRange(`${startCol}${startRow + 1}:${endCol}${startRow + rows.length}`).format.borders = { preset: "insideHorizontal", style: "thin", color: "#D7DDD4" }; }
  return startRow + rows.length;
}

const executive = wb.worksheets.add("Read me");
setup(executive, "TrialCraft AI | Planning dossier", "Research/demo decision support. Use as a structured starting point, never as a final protocol or regulatory decision.", { A: 28, B: 22, C: 24, D: 28, E: 20, F: 20, G: 18, H: 18 });
executive.getRange("A4:H4").merge(); executive.getRange("A4").values = [[data.disclaimer]]; executive.getRange("A4:H4").format = { fill: colors.alert, font: { name: "Aptos", size: 10, bold: true, color: "#7A3E12" }, wrapText: true, verticalAlignment: "center" }; executive.getRange("A4:H4").format.rowHeight = 46;
table(executive, "A6", ["Planning signal", "Value"], [["Indication", data.inputs.indication], ["Phase", data.inputs.phase], ["Study type", data.inputs.study_type], ["Primary endpoint", data.inputs.primary_endpoint], ["Statistical planning N", data.stats.recommended_sample_size], ["Registry matches retrieved", data.benchmarks.summary.retrieved ?? 0], ["Records with posted results", data.benchmarks.summary.with_posted_results ?? 0]]);
table(executive, "A16", ["How to use this dossier", "Owner / next action"], [["Lock the clinical question", "Medical lead: confirm population, intervention, comparator and endpoint."], ["Challenge feasibility", "Biostatistician: validate all sample-size and operating-characteristic assumptions."], ["Set country/site strategy", "Feasibility lead: use epidemiology, site intelligence, access and local requirements—not registry footprint alone."], ["Complete governance", "Clinical operations/regulatory: complete protocol, ethics, safety and data-management review."], ["Retain provenance", "Keep source dates and registry records with every material decision."]]);

const inputs = wb.worksheets.add("Inputs & assumptions");
setup(inputs, "Inputs & planning assumptions", "Yellow cells indicate values supplied to this draft. Confirm before downstream use.", { A: 32, B: 28, C: 28, D: 24, E: 20, F: 20, G: 18, H: 18 });
const inputRows = [["Indication", data.inputs.indication], ["Phase", data.inputs.phase], ["Study type", data.inputs.study_type], ["Design framework", data.inputs.design_framework], ["Intervention", data.inputs.intervention], ["Comparator", data.inputs.comparator], ["Primary endpoint", data.inputs.primary_endpoint], ["User target sample size", data.inputs.target_sample_size], ["Two-sided alpha", data.stats.assumptions.alpha], ["Target power", data.stats.assumptions.target_power], ["Expected hazard ratio", data.stats.assumptions.hazard_ratio], ["Allocation ratio (experimental:comparator)", data.stats.assumptions.allocation_ratio], ["Expected event proportion", data.stats.assumptions.expected_event_proportion], ["Expected dropout rate", data.stats.assumptions.dropout_rate]];
table(inputs, "A4", ["Input", "Value"], inputRows); inputs.getRange("B5:B18").format.fill = "#FFF2CC"; inputs.getRange("B12:B13").format.numberFormat = [["0"], ["0.0%"]]; inputs.getRange("B14:B14").format.numberFormat = [["0.0%"]]; inputs.getRange("B17:B18").format.numberFormat = [["0.0%"], ["0.0%"]];

const protocol = wb.worksheets.add("Protocol map");
setup(protocol, "Protocol map", "Structured scope aligned to protocol-planning principles. Every field remains subject to expert review.", { A: 26, B: 58, C: 28, D: 20, E: 18, F: 18, G: 18, H: 18 });
table(protocol, "A4", ["Protocol component", "Planning content", "Review status"], data.blueprint.sections.map(([section, content]) => [section, content, "DEFINE / REVIEW"]));
table(protocol, "A18", ["Objective type", "Draft objective"], data.blueprint.objectives.map((x) => [x.type, x.objective]));
table(protocol, "D18", ["Arm", "Draft description", "Allocation"], data.blueprint.arms.map((x) => [x.arm, x.description, x.allocation]));
protocol.getRange("A24:C24").merge(); protocol.getRange("A24").values = [["Eligibility-design prompts"]]; protocol.getRange("A24:C24").format = headerFormat;
data.blueprint.eligibility_prompts.forEach((prompt, index) => { const row = 25 + index; protocol.getRange(`A${row}:C${row}`).merge(); protocol.getRange(`A${row}`).values = [[prompt]]; protocol.getRange(`A${row}:C${row}`).format = bodyFormat; protocol.getRange(`A${row}:C${row}`).format.rowHeight = 28; });

const soa = wb.worksheets.add("Schedule of activities");
setup(soa, "Schedule of activities | draft", "A planning skeleton; assessment names, visit windows, safety requirements and procedures must be finalised by the study team.", { A: 42, B: 18, C: 18, D: 22, E: 22, F: 18, G: 18, H: 18 });
table(soa, "A4", ["Activity", "Screening", "Baseline", "Treatment", "Follow-up"], data.blueprint.schedule_of_activities.map((x) => [x.activity, x.screening, x.baseline, x.treatment, x.follow_up]));

const statistics = wb.worksheets.add("Statistical planning");
setup(statistics, "Statistical planning | transparent assumptions", data.stats.method, { A: 38, B: 20, C: 22, D: 22, E: 18, F: 18, G: 18, H: 18 });
table(statistics, "A4", ["Metric", "Value"], [["Required events", data.stats.required_events], ["Evaluable sample size", data.stats.evaluable_sample_size], ["Recommended randomized sample size", data.stats.recommended_sample_size], ["Experimental arm planning N", data.stats.arm_a_sample_size], ["Comparator arm planning N", data.stats.arm_b_sample_size]]);
table(statistics, "D4", ["Limitation / review point"], data.stats.limitations.map((x) => [x]));
table(statistics, "A12", ["Sample size", "Calculated power"], data.stats.power_curve.map((x) => [x.sample_size, x.calculated_power])); statistics.getRange("B13:B38").format.numberFormat = Array.from({ length: 26 }, () => ["0.0%"]);

const registry = wb.worksheets.add("Registry benchmarks");
setup(registry, "ClinicalTrials.gov | registry benchmarks", data.benchmarks.caveat, { A: 15, B: 48, C: 18, D: 16, E: 14, F: 18, G: 42, H: 42 });
const trialRows = data.benchmarks.trials.map((x) => [x.nct_id, x.title, x.status, x.study_type, x.enrollment, x.has_results ? "Yes" : "No", x.countries.join(", "), x.url]);
if (!trialRows.length) trialRows.push(["—", "No registry records were retrieved for this run. Check the condition term or retry when the public API is reachable.", "—", "—", "—", "—", "—", data.benchmarks.summary.source_url || "—"]);
table(registry, "A4", ["NCT ID", "Brief title", "Status", "Type", "Enrollment", "Posted results", "Registry countries", "Record URL"], trialRows);
registry.freezePanes.freezeRows(4);
table(registry, `A${Math.max(7, trialRows.length + 7)}`, ["Registry footprint (country)", "Count of matching study records"], data.benchmarks.summary.top_registry_countries || []);

const compliance = wb.worksheets.add("Governance review");
setup(compliance, "Governance & regulatory review", "This is a review checklist, not a compliance determination or certification.", { A: 28, B: 72, C: 26, D: 18, E: 18, F: 18, G: 18, H: 18 });
table(compliance, "A4", ["Framework", "Review prompt", "Status"], data.compliance.map((x) => [x.framework, x.check, x.status]));
compliance.getRange(`C5:C${4 + data.compliance.length}`).conditionalFormats.add("containsText", { text: "REVIEW", format: { fill: "#FFF2CC", font: { bold: true, color: "#7F6000" } } });

const sources = wb.worksheets.add("Sources & provenance");
setup(sources, "Sources & provenance", "Accessed through public sources. Confirm current versions and jurisdiction-specific applicability during real protocol development.", { A: 24, B: 42, C: 28, D: 70, E: 18, F: 18, G: 18, H: 18 });
table(sources, "A4", ["Framework", "Source", "Planning focus", "URL"], data.sources.map((x) => [x.framework, x.source, x.focus, x.url]));
table(sources, `A${data.sources.length + 7}`, ["Data source", "Query / provenance"], [["ClinicalTrials.gov API v2", data.benchmarks.summary.source_url || "Registry query unavailable"], ["Dossier generation time", data.generated_at]]);

await fs.mkdir(outputPath.split("/").slice(0, -1).join("/"), { recursive: true });
const output = await SpreadsheetFile.exportXlsx(wb);
await output.save(outputPath);
