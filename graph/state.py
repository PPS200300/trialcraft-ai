from __future__ import annotations

from typing import Any, TypedDict


class TrialDesignState(TypedDict, total=False):
    inputs: dict[str, Any]
    stats_data: dict[str, Any]
    benchmark_data: dict[str, Any]
    blueprint: dict[str, Any]
    compliance: list[dict[str, str]]
    sources: list[dict[str, str]]
    warnings: list[str]
    ai_status: dict[str, str]
