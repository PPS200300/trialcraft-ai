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


def _validate(a: SurvivalAssumptions) -> None:
    if not 0 < a.alpha < 1 or not 0 < a.target_power < 1:
        raise ValueError("Alpha and target power must be between 0 and 1.")
    if not 0 < a.hazard_ratio < 1:
        raise ValueError("This MVP supports an expected hazard ratio between 0 and 1.")
    if a.allocation_ratio <= 0 or not 0 < a.expected_event_proportion <= 1 or not 0 <= a.dropout_rate < 1:
        raise ValueError("Check allocation ratio, event proportion, and dropout assumptions.")


def compute_survival_feasibility(assumptions: SurvivalAssumptions) -> dict:
    """Approximate two-arm, two-sided log-rank planning calculation.

    This is intentionally transparent rather than a substitute for a full SAP.
    """
    _validate(assumptions)
    a = assumptions
    allocation_fraction = a.allocation_ratio / (1 + a.allocation_ratio)
    information_fraction = allocation_fraction * (1 - allocation_fraction)
    z_alpha = norm.ppf(1 - a.alpha / 2)
    z_power = norm.ppf(a.target_power)
    required_events = math.ceil(((z_alpha + z_power) ** 2) / (information_fraction * math.log(a.hazard_ratio) ** 2))
    evaluable_n = math.ceil(required_events / a.expected_event_proportion)
    randomized_n = math.ceil(evaluable_n / (1 - a.dropout_rate))
    arm_a = math.ceil(randomized_n * allocation_fraction)
    arm_b = randomized_n - arm_a

    sample_sizes = np.unique(np.linspace(max(30, randomized_n * 0.35), randomized_n * 1.5, 26).astype(int))
    powers = []
    for n in sample_sizes:
        events = n * (1 - a.dropout_rate) * a.expected_event_proportion
        z_effect = math.sqrt(events * information_fraction * math.log(a.hazard_ratio) ** 2) - z_alpha
        powers.append(float(np.clip(norm.cdf(z_effect), 0, 1)))

    return {
        "method": "Approximate Freedman/Schoenfeld log-rank planning calculation",
        "assumptions": asdict(a),
        "required_events": required_events,
        "evaluable_sample_size": evaluable_n,
        "recommended_sample_size": randomized_n,
        "arm_a_sample_size": arm_a,
        "arm_b_sample_size": arm_b,
        "power_curve": pd.DataFrame({"sample_size": sample_sizes, "calculated_power": powers}),
        "limitations": [
            "Assumes proportional hazards and a two-arm time-to-event comparison.",
            "Event proportion, dropout, recruitment, follow-up, and allocation are planning assumptions—not observed facts.",
            "A qualified biostatistician must design the final sample-size calculation and statistical analysis plan.",
        ],
    }
