"""Policy check: fails the build when an agent, tool, model, exception or access rule breaks our own rules.

Usage: python governance/policy_check.py
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import cedarpy

ROOT = Path(__file__).resolve().parent.parent
APPROVED_MODELS = {"claude-haiku-5-5", "voyage-4-lite"}  # each one is listed in AI_BOM.md
NOT_AN_OWNER = {"", "tbd", "todo", "none", "unknown", "n/a"}
WARN_DAYS = 30


def check_agents(agents, catalog, models=APPROVED_MODELS):
    problems = []
    for name, agent in agents.items():
        if str(agent.get("owner") or "").strip().lower() in NOT_AN_OWNER:
            problems.append(f"{name}: no owner")
        if agent.get("status") not in {"active", "off"}:
            problems.append(f"{name}: status must be active or off")
        problems += [f"{name}: tool {t} is not in the approved catalog" for t in agent.get("tools", []) if t not in catalog]
        problems += [f"{name}: model {m} is not approved" for m in agent.get("models", []) if m not in models]
    return problems


def check_exceptions(exceptions, today):
    """Return (problems, warnings)."""
    problems, warnings = [], []
    for exc in exceptions:
        expires = date.fromisoformat(exc["expires"])
        if expires < today:
            problems.append(f"{exc['id']}: expired on {expires}")
        elif expires <= today + timedelta(days=WARN_DAYS):
            warnings.append(f"{exc['id']}: expires on {expires}, {(expires - today).days} days left")
    return problems, warnings


def check_rules(policies, schema):
    """Typos in a rule, and rules without a name the log can use."""
    result = cedarpy.validate_policies(policies, schema)
    problems = [f"access rule error: {e.error}" for e in result.errors]
    if not result.validation_passed and not problems:
        problems.append("access rules failed validation")
    if result.validation_passed:
        static = json.loads(cedarpy.policies_to_json_str(policies))["staticPolicies"]
        names = [rule.get("annotations", {}).get("id") for rule in static.values()]
        if None in names or len(set(names)) != len(names):
            problems.append("every access rule needs its own @id")
    return problems


def main():
    def load(path):
        return json.loads((ROOT / path).read_text())

    problems = check_agents(load("agents.json"), load("policies/tool_catalog.json"))
    expired, warnings = check_exceptions(load("governance/exceptions.json"), date.today())
    problems += expired
    problems += check_rules((ROOT / "policies/agent.cedar").read_text(), (ROOT / "policies/agent.cedarschema").read_text())

    for w in warnings:
        print(f"WARNING  {w}")
    for p in problems:
        print(f"FAIL     {p}")
    print("Policy check failed." if problems else "Policy check passed.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
