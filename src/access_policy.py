"""Asks the Cedar policy in policies/agent.cedar whether a user may use a tool.

Fails closed: a missing file, a broken rule or an engine error means "no".
"""
import json
from pathlib import Path

import cedarpy

POLICY_DIR = Path(__file__).resolve().parent.parent / "policies"
ROLE_PARENTS = {"intern": [], "analyst": ["intern"], "admin": ["analyst"]}  # admin includes analyst, which includes intern


def load_catalog():
    """The approved tools and the groups each one belongs to."""
    return json.loads((POLICY_DIR / "tool_catalog.json").read_text())


def rule_ids(policies):
    """Cedar names rules policy0, policy1 and so on. Map those to our own @id names."""
    static = json.loads(cedarpy.policies_to_json_str(policies))["staticPolicies"]
    return {key: rule.get("annotations", {}).get("id", key) for key, rule in static.items()}


def _uid(kind, name):
    return {"type": kind, "id": name}


def _person(name):
    return name.strip().lower()  # "Admin" and "admin" are the same person


def _entities(user, role, catalog):
    entities = [{"uid": _uid("User", user), "attrs": {}, "parents": [_uid("Role", role)]}]
    entities += [{"uid": _uid("Role", r), "attrs": {}, "parents": [_uid("Role", p) for p in parents]}
                 for r, parents in ROLE_PARENTS.items()]
    entities += [{"uid": _uid("Tool", t), "attrs": {}, "parents": [_uid("ToolGroup", g) for g in info["groups"]]}
                 for t, info in catalog.items()]
    return entities


def _ask(policies, catalog, user, role, tool, approved, approver):
    context = {"approved": approved}
    if approver:
        context["approver"] = {"__entity": _uid("User", _person(approver))}
    user = _person(user)
    result = cedarpy.is_authorized(
        # json.dumps quotes the names, so a strange name can't change the request
        {"principal": f"User::{json.dumps(user)}", "action": 'Action::"call_tool"',
         "resource": f"Tool::{json.dumps(tool)}", "context": context},
        policies, _entities(user, role, catalog))
    if result.diagnostics.errors:  # Cedar skips a rule that errors, so a broken "forbid" would forbid nothing
        raise ValueError("a policy rule failed")
    names = rule_ids(policies)
    return result.allowed, {names[r] for r in result.diagnostics.reasons}


def check(tool, user, role, approved=False, approver=None):
    """Return (allowed, reason)."""
    try:
        policies = (POLICY_DIR / "agent.cedar").read_text()
        catalog = load_catalog()
        allowed, rules = _ask(policies, catalog, user, role, tool, approved, approver)
        if allowed:
            return True, "allowed"
        if "no-self-approval" in rules:
            return False, "the approver must be a different person"
        # Would an approval help? If not, don't bother a person with the request.
        if "high-risk-needs-approval" in rules and _ask(policies, catalog, user, role, tool, True, None)[0]:
            return False, f"{tool} requires human approval"
        return False, f"role '{role}' is not permitted to use {tool}"  # confused deputy defense
    except Exception as e:
        return False, f"access policy error, failing closed ({type(e).__name__})"
