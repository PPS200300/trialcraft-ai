from __future__ import annotations

from typing import Any

from langgraph.graph import END, START, StateGraph

from core.benchmarks_api import fetch_benchmark_trials
from core.protocol_design import ai_refine_blueprint, compliance_checklist, deterministic_blueprint, source_catalog
from core.stats_engine import (
    BinaryAssumptions,
    ContinuousAssumptions,
    SurvivalAssumptions,
    compute_binary_feasibility,
    compute_continuous_feasibility,
    compute_survival_feasibility,
)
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
    endpoint_type = d.get("endpoint_type", "Time-to-Event (Survival)")
    
    if endpoint_type == "Binary (Proportions / Response Rate)":
        assumptions = BinaryAssumptions(
            alpha=float(d.get("alpha", 0.05)),
            target_power=float(d.get("target_power", 0.80)),
            p_control=float(d.get("p_control", 0.30)),
            p_experimental=float(d.get("p_experimental", 0.50)),
            allocation_ratio=float(d.get("allocation_ratio", 1.0)),
            dropout_rate=float(d.get("dropout_rate", 0.10)),
            is_non_inferiority=bool(d.get("is_non_inferiority", False)),
            non_inferiority_margin=float(d.get("non_inferiority_margin", 0.10)),
        )
        return {"stats_data": compute_binary_feasibility(assumptions)}
    elif endpoint_type == "Continuous (Means / Change from Baseline)":
        assumptions = ContinuousAssumptions(
            alpha=float(d.get("alpha", 0.05)),
            target_power=float(d.get("target_power", 0.80)),
            mean_difference=float(d.get("mean_difference", 0.50)),
            standard_deviation=float(d.get("standard_deviation", 1.20)),
            allocation_ratio=float(d.get("allocation_ratio", 1.0)),
            dropout_rate=float(d.get("dropout_rate", 0.10)),
            is_non_inferiority=bool(d.get("is_non_inferiority", False)),
            non_inferiority_margin=float(d.get("non_inferiority_margin", 0.20)),
        )
        return {"stats_data": compute_continuous_feasibility(assumptions)}
    else:
        # Default Time-to-Event (Survival)
        assumptions = SurvivalAssumptions(
            alpha=float(d.get("alpha", 0.05)),
            target_power=float(d.get("target_power", 0.80)),
            hazard_ratio=float(d.get("hazard_ratio", 0.70)),
            allocation_ratio=float(d.get("allocation_ratio", 1.0)),
            expected_event_proportion=float(d.get("event_proportion", 0.50)),
            dropout_rate=float(d.get("dropout_rate", 0.15)),
        )
        return {"stats_data": compute_survival_feasibility(assumptions)}


def _benchmarks(state: TrialDesignState) -> dict[str, Any]:
    d = state["inputs"]
    try:
        return {
            "benchmark_data": fetch_benchmark_trials(
                condition=d["indication"],
                phase=d["phase"],
                max_results=30,
                status_filter=d.get("status_filter", "ALL"),
                study_type_filter=d.get("study_type_filter", "ALL"),
                results_only=bool(d.get("results_only", False)),
            )
        }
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
