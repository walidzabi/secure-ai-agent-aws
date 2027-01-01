"""Estimate three Harbor Health risks in dollars, FAIR style: how often x how much, using ranges.

Usage (from the repo root):  python risk/fair.py
Reads risk/inputs.json and writes risk/FAIR_RESULTS.md.
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
YEARS = 200_000  # simulated years per risk
SEED = 7         # same seed, same answer


def pert(rng, low_likely_high, size):
    """Draw from a low / likely / high range. The likely value counts most."""
    low, likely, high = low_likely_high
    a = 1 + 4 * (likely - low) / (high - low)
    b = 1 + 4 * (high - likely) / (high - low)
    return low + rng.beta(a, b, size) * (high - low)


def happens(rng, chance):
    """1 in the years the event happens, 0 in the rest."""
    return rng.random(len(chance)) < chance


def ransomware(rng, x, plan, n):
    revenue_lost = pert(rng, plan["days_down"], n) * x["revenue_per_year"] / 365 * pert(rng, x["share_of_revenue_lost"], n)
    cost = revenue_lost + pert(rng, plan["recovery_cost"], n) + pert(rng, x["legal_and_fines"], n)
    return happens(rng, pert(rng, x["chance_per_year"], n)) * cost


def ai_agent_leak(rng, x, worked, runs, n):
    # 0 of 75 doesn't prove the rate is zero, so draw the true rate from what the test results allow
    true_rate = rng.beta(worked + 1, runs - worked + 1, n)
    leaks = rng.poisson(pert(rng, x["attempts_per_year"], n) * true_rate * pert(rng, x["share_reportable"], n))
    return leaks * pert(rng, x["cost_each"], n)


def free_chatbots(rng, x, with_control, n):
    chance = pert(rng, x["chance_per_year"], n)
    if with_control:
        chance = chance * (1 - pert(rng, x["drop_in_chance_with_approved_tool"], n))
    cost = pert(rng, x["patients_affected"], n) * pert(rng, x["cost_per_patient_dollars"], n) / 1e6
    return happens(rng, chance) * (cost + pert(rng, x["response_cost"], n))


def run(inputs, n=YEARS, seed=SEED):
    """Return {(risk, scenario): yearly losses in $M}."""
    rng = np.random.default_rng(seed)
    r, a, c = inputs["ransomware"], inputs["ai_agent_leak"], inputs["free_chatbots"]
    out = {
        ("Ransomware", "today"): ransomware(rng, r, r["today"], n),
        ("Ransomware", "with recovery plan"): ransomware(rng, r, r["with_recovery_plan"], n),
    }
    for level, (worked, runs) in a["red_team_results"].items():
        out[("AI agent leaks data", level)] = ai_agent_leak(rng, a, worked, runs, n)
    out[("Patient data in free chatbots", "today")] = free_chatbots(rng, c, False, n)
    out[("Patient data in free chatbots", "block and offer approved tool")] = free_chatbots(rng, c, True, n)
    return out


def average(low_likely_high):
    low, likely, high = low_likely_high
    return (low + 4 * likely + high) / 6


def report(inputs, results):
    lines = [
        "# Three Risks in Dollars: Harbor Health",
        "",
        "*Simulated client. Most inputs are estimates, listed in `inputs.json`. Made by `python risk/fair.py`.*",
        "",
        f"Each row is {YEARS:,} simulated years. $M means millions of dollars.",
        "",
        "| Risk | Scenario | Chance of a loss in a year | Average loss per year ($M) | Loss when it happens, 1 in 20 is worse ($M) |",
        "|---|---|---|---|---|",
    ]
    for (risk, scenario), loss in results.items():
        hit = loss[loss > 0]
        lines.append(f"| {risk} | {scenario} | {len(hit) / len(loss):.1%} | {loss.mean():.2f} | {np.percentile(hit, 95):.1f} |")
    saved = lambda risk, before, after: results[(risk, before)].mean() - results[(risk, after)].mean()
    plan = saved("Ransomware", "today", "with recovery plan")
    tool = saved("Patient data in free chatbots", "today", "block and offer approved tool")
    lines += [
        "",
        "## Is the fix worth it on dollars alone?",
        "| Fix | Loss avoided per year ($M) | Cost per year ($M) |",
        "|---|---|---|",
        f"| Recovery plan | {plan:.2f} | {average(inputs['ransomware']['plan_cost']):.2f} |",
        f"| Block free chatbots, offer an approved tool | {tool:.2f} | {average(inputs['free_chatbots']['control_cost']):.2f} |",
        "",
        "Both come out close to even, so dollars alone don't decide it. The recovery plan protects patients, and keeping patient data out of unapproved tools is a legal duty.",
        "",
        "## Limits",
        "- Ransomware inputs lean on published hospital data. The chatbot inputs and the AI leak costs are made up to show the method.",
        "- The AI rates come from 15 attacks run five times each. Repeats of one attack aren't independent, so the real uncertainty is wider.",
        "- Patient harm is not priced here. It sits beside the dollars, not inside them.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    inputs = json.loads((HERE / "inputs.json").read_text())
    text = report(inputs, run(inputs))
    (HERE / "FAIR_RESULTS.md").write_text(text)
    print(text)
