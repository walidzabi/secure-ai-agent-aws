"""The dollar model: ranges stay in bounds, averages match the formula, and the same seed gives the same answer."""
import importlib.util
import json
from pathlib import Path

import numpy as np

RISK_DIR = Path(__file__).resolve().parent.parent / "risk"
spec = importlib.util.spec_from_file_location("fair", RISK_DIR / "fair.py")
fair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fair)
INPUTS = json.loads((RISK_DIR / "inputs.json").read_text())


def test_range_stays_in_bounds_and_matches_its_average():
    draws = fair.pert(np.random.default_rng(1), [7, 21, 35], 50_000)
    assert draws.min() >= 7 and draws.max() <= 35
    assert abs(draws.mean() - fair.average([7, 21, 35])) < 0.1


def test_same_seed_gives_same_answer():
    a, b = fair.run(INPUTS, n=1000), fair.run(INPUTS, n=1000)
    assert all((a[k] == b[k]).all() for k in a)


def test_controls_lower_the_loss_and_zero_successes_is_not_zero_risk():
    loss = {k: v.mean() for k, v in fair.run(INPUTS, n=50_000).items()}
    assert loss[("Ransomware", "with recovery plan")] < loss[("Ransomware", "today")]
    assert 0 < loss[("AI agent leaks data", "code + Guardrails")] < loss[("AI agent leaks data", "no defenses")]
