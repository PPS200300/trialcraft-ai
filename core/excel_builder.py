from __future__ import annotations

import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from config import DISCLAIMER


def _json_ready(value):
    if hasattr(value, "to_dict"):
        return value.to_dict(orient="records")
    return value


def generate_excel_dossier(state: dict, output_dir: str | Path = "outputs") -> Path:
    """Build a styled, source-aware .xlsx using the approved spreadsheet runtime."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_indication = "".join(ch if ch.isalnum() else "_" for ch in state["inputs"]["indication"])[:40].strip("_") or "trial"
    output_path = output_dir / f"TrialCraft_{safe_indication}_dossier.xlsx"
    payload = {
        "inputs": state["inputs"], "stats": {**state["stats_data"], "power_curve": _json_ready(state["stats_data"]["power_curve"])},
        "benchmarks": state["benchmark_data"], "blueprint": state["blueprint"], "compliance": state["compliance"],
        "sources": state["sources"], "disclaimer": DISCLAIMER, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    }
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False) as file:
        json.dump(payload, file, default=str)
        input_path = Path(file.name)
    try:
        subprocess.run(["node", str(Path(__file__).with_name("dossier_exporter.mjs")), str(input_path), str(output_path)], check=True, capture_output=True, text=True)
    finally:
        input_path.unlink(missing_ok=True)
    return output_path
