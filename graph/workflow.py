from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from core.benchmarks_api import fetch_benchmark_trials
from core.protocol_design import ai_refine_blueprint, compliance_checklist, deterministic_blueprint, source_catalog
from core.stats_engine import SurvivalAssumptions, compute_survival_feasibility
from graph.state import TrialDesignState


def _validate(state: TrialDesignState) -> dict[str, Any]:
    data = state["inputs"]
    required = ["indication", "phase", "study_type", "primary_endpoint", "design_framework"]
    missing = [name.replace("_", " ") for name in required if not str(data.get(name, "")).strip()]
    if missing:
        raise ValueError(f"Complete these required planning inputs: {', '.join(missing)}.")
    return {"warnings": []}


def _stats(state: TrialDesignState) -> dict[str, Any]:
    d = state["inputs"]
    assumptions = SurvivalAssumptions(
        alpha=float(d["alpha"]), target_power=float(d["target_power"]), hazard_ratio=float(d["hazard_ratio"]),
        allocation_ratio=float(d["allocation_ratio"]), expected_event_proportion=float(d["event_proportion"]), dropout_rate=float(d["dropout_rate"]),
    )
    return {"stats_data": compute_survival_feasibility(assumptions)}


def _benchmarks(state: TrialDesignState) -> dict[str, Any]:
    d = state["inputs"]
    try:
        return {"benchmark_data": fetch_benchmark_trials(d["indication"], d["phase"], 25)}
    except Exception as exc:
        return {"benchmark_data": {"trials": [], "summary": {}, "caveat": "Registry search unavailable."}, "warnings": [f"ClinicalTrials.gov search failed: {exc}"]}


def _draft(state: TrialDesignState) -> dict[str, Any]:
    d = state["inputs"]
    blueprint = deterministic_blueprint(d, state["stats_data"])
    refined, ai_status = ai_refine_blueprint(
        blueprint=blueprint,
        inputs=d,
        benchmarks=state["benchmark_data"],
        api_key=d.get("api_key", ""),
        provider=d.get("provider", "Google AI"),
        model_name=d.get("model_name", "gemini-3.6-flash"),
    )
    return {"blueprint": refined, "ai_status": ai_status}


def _governance(state: TrialDesignState) -> dict[str, Any]:
    d = state["inputs"]
    return {"compliance": compliance_checklist(d["study_type"], d.get("frameworks", [])), "sources": source_catalog(d.get("frameworks", []))}


def build_trialcraft_graph():
    graph = StateGraph(TrialDesignState)
    graph.add_node("validate", _validate)
    graph.add_node("statistics", _stats)
    graph.add_node("registry_benchmarks", _benchmarks)
    graph.add_node("draft_protocol", _draft)
    graph.add_node("governance_checks", _governance)
    graph.add_edge(START, "validate")
    graph.add_edge("validate", "statistics")
    graph.add_edge("statistics", "registry_benchmarks")
    graph.add_edge("registry_benchmarks", "draft_protocol")
    graph.add_edge("draft_protocol", "governance_checks")
    graph.add_edge("governance_checks", END)
    return graph.compile()
