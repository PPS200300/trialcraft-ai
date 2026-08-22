from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from scipy.stats import norm


@dataclass(frozen=True)
class SurvivalAssumptions:
    alpha: float = 0.05
    target_power: float = 0.80
    hazard_ratio: float = 0.70
    allocation_ratio: float = 1.0
    expected_event_proportion: float = 0.50
    dropout_rate: float = 0.15


@dataclass(frozen=True)
class BinaryAssumptions:
    alpha: float = 0.05
    target_power: float = 0.80
    p_control: float = 0.30
    p_experimental: float = 0.50
    allocation_ratio: float = 1.0
    dropout_rate: float = 0.10
    is_non_inferiority: bool = False
    non_inferiority_margin: float = 0.10


@dataclass(frozen=True)
class ContinuousAssumptions:
    alpha: float = 0.05
    target_power: float = 0.80
    mean_difference: float = 0.50
    standard_deviation: float = 1.20
    allocation_ratio: float = 1.0
    dropout_rate: float = 0.10
    is_non_inferiority: bool = False
    non_inferiority_margin: float = 0.20


def compute_survival_feasibility(assumptions: SurvivalAssumptions) -> dict:
    """Approximate two-arm, two-sided log-rank planning calculation (Freedman/Schoenfeld)."""
    a = assumptions
    if not (0 < a.alpha < 1 and 0 < a.target_power < 1 and 0 < a.hazard_ratio < 1):
        raise ValueError("Check alpha, target power, and hazard ratio (0 < HR < 1).")
    if a.allocation_ratio <= 0 or not 0 < a.expected_event_proportion <= 1 or not 0 <= a.dropout_rate < 1:
        raise ValueError("Check allocation ratio, event proportion, and dropout assumptions.")

    allocation_fraction = a.allocation_ratio / (1 + a.allocation_ratio)
    information_fraction = allocation_fraction * (1 - allocation_fraction)
    z_alpha = norm.ppf(1 - a.alpha / 2)
    z_power = norm.ppf(a.target_power)
    required_events = math.ceil(((z_alpha + z_power) ** 2) / (information_fraction * (math.log(a.hazard_ratio) ** 2)))
    evaluable_n = math.ceil(required_events / a.expected_event_proportion)
    randomized_n = math.ceil(evaluable_n / (1 - a.dropout_rate))
    arm_exp = math.ceil(randomized_n * allocation_fraction)
    arm_ctrl = randomized_n - arm_exp

    sample_sizes = np.unique(np.linspace(max(30, randomized_n * 0.35), randomized_n * 1.5, 26).astype(int))
    powers = []
    for n in sample_sizes:
        events = n * (1 - a.dropout_rate) * a.expected_event_proportion
        z_effect = math.sqrt(events * information_fraction * (math.log(a.hazard_ratio) ** 2)) - z_alpha
        powers.append(float(np.clip(norm.cdf(z_effect), 0, 1)))

    return {
        "endpoint_type": "Time-to-Event (Survival)",
        "method": "Approximate Freedman/Schoenfeld log-rank planning calculation",
        "assumptions": asdict(a),
        "primary_metric": f"Hazard Ratio (HR) = {a.hazard_ratio:.2f}",
        "required_events": required_events,
        "evaluable_sample_size": evaluable_n,
        "recommended_sample_size": randomized_n,
        "arm_a_sample_size": arm_exp,
        "arm_b_sample_size": arm_ctrl,
        "power_curve": pd.DataFrame({"sample_size": sample_sizes, "calculated_power": powers}),
        "limitations": [
            "Assumes proportional hazards and a two-arm time-to-event log-rank comparison.",
            "Event proportion, dropout, recruitment, follow-up, and allocation are planning assumptions—not observed facts.",
            "A qualified biostatistician must design the final protocol-specific sample-size simulation and SAP.",
        ],
    }


def compute_binary_feasibility(assumptions: BinaryAssumptions) -> dict:
    """Two-sample comparison of proportions (e.g. Objective Response Rate, PCR, Cure Rate)."""
    a = assumptions
    if not (0 < a.alpha < 1 and 0 < a.target_power < 1):
        raise ValueError("Alpha and target power must be between 0 and 1.")
    if not (0 < a.p_control < 1 and 0 < a.p_experimental < 1):
        raise ValueError("Response rates must be between 0 and 1.")

    k = a.allocation_ratio
    p1 = a.p_experimental
    p2 = a.p_control
    z_alpha = norm.ppf(1 - a.alpha if a.is_non_inferiority else 1 - a.alpha / 2)
    z_power = norm.ppf(a.target_power)

    diff = (p1 - p2) + (a.non_inferiority_margin if a.is_non_inferiority else 0.0)
    if abs(diff) < 1e-5:
        diff = 0.01

    p_bar = (p1 + k * p2) / (1 + k)
    q_bar = 1 - p_bar
    q1 = 1 - p1
    q2 = 1 - p2

    numerator = (z_alpha * math.sqrt((1 + 1 / k) * p_bar * q_bar) + z_power * math.sqrt(p1 * q1 + (p2 * q2) / k)) ** 2
    n_ctrl = math.ceil(numerator / (diff ** 2))
    n_exp = math.ceil(n_ctrl * k)
    evaluable_n = n_ctrl + n_exp
    randomized_n = math.ceil(evaluable_n / (1 - a.dropout_rate))
    arm_exp = math.ceil(randomized_n * (k / (1 + k)))
    arm_ctrl = randomized_n - arm_exp

    sample_sizes = np.unique(np.linspace(max(20, randomized_n * 0.35), randomized_n * 1.5, 26).astype(int))
    powers = []
    for n in sample_sizes:
        n_eff = n * (1 - a.dropout_rate)
        n_c = n_eff / (1 + k)
        n_e = n_eff * k / (1 + k)
        se_null = math.sqrt(p_bar * q_bar * (1 / max(1, n_c) + 1 / max(1, n_e)))
        se_alt = math.sqrt((p1 * q1) / max(1, n_e) + (p2 * q2) / max(1, n_c))
        z_eff = (abs(diff) - z_alpha * se_null) / max(1e-5, se_alt)
        powers.append(float(np.clip(norm.cdf(z_eff), 0, 1)))

    metric_desc = f"P_ctrl={a.p_control:.0%}, P_exp={a.p_experimental:.0%} (Risk Diff = {p1 - p2:+.0%})"
    if a.is_non_inferiority:
        metric_desc += f", Non-inf margin (\u0394) = {a.non_inferiority_margin:.0%}"

    return {
        "endpoint_type": "Binary (Proportions / Response Rate)",
        "method": "Two-sample proportion test with normal approximation",
        "assumptions": asdict(a),
        "primary_metric": metric_desc,
        "required_events": math.ceil(randomized_n * ((p1 + p2) / 2)),
        "evaluable_sample_size": evaluable_n,
        "recommended_sample_size": randomized_n,
        "arm_a_sample_size": arm_exp,
        "arm_b_sample_size": arm_ctrl,
        "power_curve": pd.DataFrame({"sample_size": sample_sizes, "calculated_power": powers}),
        "limitations": [
            "Assumes independent binomial distributions with asymptotic normal approximation.",
            "Continuity corrections, stratified randomization, or small-sample Fisher exact methods may adjust final N.",
            "A qualified biostatistician must confirm the analysis plan and multiplicity adjustments.",
        ],
    }


def compute_continuous_feasibility(assumptions: ContinuousAssumptions) -> dict:
    """Two-sample comparison of means (e.g. Change in Biomarker, Cognitive Score, Lab values)."""
    a = assumptions
    if not (0 < a.alpha < 1 and 0 < a.target_power < 1):
        raise ValueError("Alpha and target power must be between 0 and 1.")
    if a.standard_deviation <= 0:
        raise ValueError("Standard deviation must be strictly positive.")

    k = a.allocation_ratio
    z_alpha = norm.ppf(1 - a.alpha if a.is_non_inferiority else 1 - a.alpha / 2)
    z_power = norm.ppf(a.target_power)
    delta = a.mean_difference + (a.non_inferiority_margin if a.is_non_inferiority else 0.0)
    if abs(delta) < 1e-5:
        delta = 0.01

    cohens_d = abs(delta) / a.standard_deviation
    n_ctrl = math.ceil(((1 + 1 / k) * ((z_alpha + z_power) ** 2) * (a.standard_deviation ** 2)) / (delta ** 2))
    n_exp = math.ceil(n_ctrl * k)
    evaluable_n = n_ctrl + n_exp
    randomized_n = math.ceil(evaluable_n / (1 - a.dropout_rate))
    arm_exp = math.ceil(randomized_n * (k / (1 + k)))
    arm_ctrl = randomized_n - arm_exp

    sample_sizes = np.unique(np.linspace(max(20, randomized_n * 0.35), randomized_n * 1.5, 26).astype(int))
    powers = []
    for n in sample_sizes:
        n_eff = n * (1 - a.dropout_rate)
        n_c = n_eff / (1 + k)
        n_e = n_eff * k / (1 + k)
        se = a.standard_deviation * math.sqrt(1 / max(1, n_c) + 1 / max(1, n_e))
        z_eff = (abs(delta) / max(1e-5, se)) - z_alpha
        powers.append(float(np.clip(norm.cdf(z_eff), 0, 1)))

    metric_desc = f"Mean \u0394 = {a.mean_difference:.2f}, SD = {a.standard_deviation:.2f} (Effect size d = {cohens_d:.2f})"
    if a.is_non_inferiority:
        metric_desc += f", Non-inf margin (\u0394) = {a.non_inferiority_margin:.2f}"

    return {
        "endpoint_type": "Continuous (Means / Change from Baseline)",
        "method": "Two-sample t-test sample size planning model",
        "assumptions": asdict(a),
        "primary_metric": metric_desc,
        "required_events": "N/A (Continuous endpoint)",
        "evaluable_sample_size": evaluable_n,
        "recommended_sample_size": randomized_n,
        "arm_a_sample_size": arm_exp,
        "arm_b_sample_size": arm_ctrl,
        "power_curve": pd.DataFrame({"sample_size": sample_sizes, "calculated_power": powers}),
        "limitations": [
            "Assumes normally distributed endpoint variables with homogeneous variance across arms.",
            "Repeated-measures (MMRM), baseline-adjusted ANCOVA, or non-parametric tests may yield greater statistical efficiency.",
            "A qualified biostatistician must confirm the final SAP.",
        ],
    }
