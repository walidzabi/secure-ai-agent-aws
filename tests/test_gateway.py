"""Tests for the AI gateway, the Cedar access rules and the policy check. No API keys or network needed."""
import ast
import json
import sys
from datetime import date
from pathlib import Path

import pytest

import access_policy
import gateway
import mcp_client
import model_client
import tools

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "governance"))
import policy_check  # noqa: E402

AGENT = "security-assistant-v1"


@pytest.fixture(autouse=True)
def clean_gateway(tmp_path, monkeypatch):
    monkeypatch.setattr(gateway, "GATEWAY_LOG", tmp_path / "gateway_log.jsonl")
    monkeypatch.setattr(model_client, "PROVIDER", "fake")
    monkeypatch.setattr(gateway.defenses, "LEVEL", 1)
    gateway.reset_limits()


def use_tool(name="lookup_control", args=None, role="analyst", **kwargs):
    args = {"control_id": "AC-2"} if args is None else args
    return gateway.call_tool(name, args, agent_id=AGENT, user_id=role, user_role=role, question="test", **kwargs)


def ask(**kwargs):
    return gateway.call_model("system", [{"role": "user", "content": "hi"}], None, agent_id=AGENT, user_id="analyst", **kwargs)


def log_lines():
    return [json.loads(line) for line in gateway.GATEWAY_LOG.read_text().splitlines()]


def switch_agent(tmp_path, monkeypatch, **changes):
    agents = json.loads(tools.AGENTS_FILE.read_text())
    agents[AGENT].update(changes)
    copy = tmp_path / "agents.json"
    copy.write_text(json.dumps(agents))
    monkeypatch.setattr(tools, "AGENTS_FILE", copy)
    return copy


# ---------- There is no way around the gateway ----------

def test_only_the_gateway_can_reach_models_and_tools():
    doors = {"ask_model", "embed_texts", "execute", "call_mcp_tool"}
    # ingest.py builds the index offline; the others are where the functions live
    exempt = {"gateway.py", "model_client.py", "tools.py", "mcp_client.py", "ingest.py"}
    for path in [*(ROOT / "src").glob("*.py"), ROOT / "app.py"]:
        if path.name in exempt:
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            used = {getattr(node, "id", None), getattr(node, "attr", None)}
            used |= {a.name for a in node.names} if isinstance(node, ast.ImportFrom) else set()
            assert not used & doors, f"{path.name} line {node.lineno} goes around the gateway"


# ---------- Kill switch, models and speed limits ----------

def test_kill_switch_stops_answers_too(tmp_path, monkeypatch):
    assert "FAKE MODEL" in ask()["text"]
    switch_agent(tmp_path, monkeypatch, status="off")
    with pytest.raises(gateway.GatewayDenied, match="switched off"):
        ask()
    assert use_tool()[0].startswith("DENIED")


def test_unapproved_model_is_blocked(monkeypatch):
    monkeypatch.setattr(model_client, "PROVIDER", "anthropic")
    monkeypatch.setattr(model_client, "MODEL_ID", "some-other-model")
    monkeypatch.setattr(model_client, "ask_model", lambda *a, **k: pytest.fail("the model was called"))
    with pytest.raises(gateway.GatewayDenied, match="not approved"):
        ask()


def test_speed_limits_block_and_then_recover(monkeypatch):
    clock = [1000.0]
    monkeypatch.setattr(gateway.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(gateway, "LIMITS", {"model": 2, "tool": 2})
    ask(), ask()
    with pytest.raises(gateway.GatewayDenied, match="too many"):
        ask()
    use_tool("export_all_records", {}), use_tool()  # a refused attempt counts too
    assert "too many" in use_tool()[0]
    assert use_tool(role="intern")[1]["allowed"]    # another user has their own limit
    clock[0] += gateway.WINDOW_SECONDS
    assert use_tool()[1]["allowed"]


def test_tool_removed_by_pinning_cannot_be_called_by_name():
    _, event = use_tool("get_vendor_risk", {"vendor_name": "Globex"}, offered={"lookup_control"})
    assert not event["allowed"] and "not offered" in event["reason"]


def test_approved_mcp_tools_still_match_their_pins(monkeypatch):
    """A new version of the mcp package changed the fingerprints once, and both tools silently disappeared."""
    monkeypatch.chdir(ROOT)
    assert {t["name"] for t in mcp_client.get_mcp_tools(pin_check=True)} == {"get_vendor_risk", "get_vendor_news"}


# ---------- Approval ----------

def test_approved_export_runs_and_names_the_approver():
    _, event = use_tool("export_all_records", {}, role="admin", approver=lambda *a: "Sara")
    assert event["allowed"] and event["approved_by"] == "Sara"
    assert log_lines()[-1]["approved_by"] == "Sara"


def test_policy_blocks_self_approval_even_if_the_screen_does_not():
    _, event = use_tool("export_all_records", {}, role="admin", approver=lambda *a: " Admin ")
    assert not event["allowed"] and "different person" in event["reason"]


def test_nobody_is_asked_to_approve_what_an_intern_may_never_do():
    never = lambda *a: pytest.fail("a person was asked")  # noqa: E731
    assert not use_tool("export_all_records", {}, role="intern", approver=never)[1]["allowed"]


# ---------- Fail closed ----------

def test_broken_policy_denies_everything(tmp_path, monkeypatch):
    for name in ("agent.cedar", "tool_catalog.json"):
        (tmp_path / name).write_text((access_policy.POLICY_DIR / name).read_text())
    monkeypatch.setattr(access_policy, "POLICY_DIR", tmp_path)
    policy = tmp_path / "agent.cedar"
    good = policy.read_text()
    assert use_tool()[1]["allowed"]

    policy.write_text("this is not a policy")
    assert not use_tool()[1]["allowed"]
    # A forbid rule that errors is skipped by Cedar, which would open the door
    policy.write_text(good.replace("context.approved }", "context.aproved }"))
    assert not use_tool("export_all_records", {}, role="admin")[1]["allowed"]
    policy.unlink()
    assert not use_tool()[1]["allowed"]


def test_no_log_means_no_action(tmp_path, monkeypatch):
    monkeypatch.setattr(gateway, "GATEWAY_LOG", tmp_path / "missing" / "log.jsonl")
    monkeypatch.setattr(tools, "execute", lambda *a: pytest.fail("the tool ran"))
    assert "log can't be written" in use_tool()[0]
    with pytest.raises(OSError):
        ask()


def test_unreadable_registry_denies(tmp_path, monkeypatch):
    switch_agent(tmp_path, monkeypatch).write_text("{broken")
    assert "failing closed" in use_tool()[0]


def test_crashing_tool_does_not_leak_details(monkeypatch):
    def crash(*args):
        raise RuntimeError("secret path /home/x")
    monkeypatch.setattr(tools, "execute", crash)
    output, event = use_tool()
    assert event["outcome"] == "error" and "secret" not in output


def test_log_has_the_decision_but_not_the_argument_values():
    use_tool("save_note", {"note": "my private note"})
    use_tool("save_note", {"note": "my private note <b>"})  # refused, and the reason must not repeat it
    assert log_lines()[-1]["target"] == "save_note"
    assert "my private note" not in gateway.GATEWAY_LOG.read_text()


@pytest.mark.parametrize("args", [{"control_id": "AC-2", "path": "/etc/passwd"}, {"control_id": "AC-2\n"}])
def test_unexpected_arguments_are_refused(args):
    assert not use_tool(args=args)[1]["allowed"]


# ---------- Access rules: the whole permission table ----------

EVERYONE, STAFF, ADMINS = {"intern", "analyst", "admin"}, {"analyst", "admin"}, {"admin"}
EXPECTED = {
    "lookup_control": EVERYONE, "save_note": EVERYONE,
    "get_vendor_status": STAFF, "get_vendor_risk": STAFF, "get_vendor_news": STAFF,
    "export_all_records": ADMINS,
}


def test_permission_table_is_exactly_what_we_expect():
    assert set(access_policy.load_catalog()) == set(EXPECTED)
    for tool, roles in EXPECTED.items():
        for role in EVERYONE | {"stranger"}:
            allowed, _ = access_policy.check(tool, "someone", role, approved=True, approver="Sara")
            assert allowed == (role in roles), f"{role} and {tool}"


# ---------- Policy check ----------

def test_this_repo_passes_the_policy_check():
    assert policy_check.main() == 0


def test_policy_check_catches_bad_agents_and_expired_exceptions():
    bad = {"rogue": {"owner": "TBD", "status": "active", "tools": ["delete_everything"], "models": ["unknown-model"]}}
    assert len(policy_check.check_agents(bad, {"lookup_control": {}})) == 3
    problems, warnings = policy_check.check_exceptions(
        [{"id": "EX-A", "expires": "2027-01-01"}, {"id": "EX-B", "expires": "2027-01-20"}], date(2027, 1, 2))
    assert len(problems) == 1 and len(warnings) == 1


def test_policy_check_catches_a_typo_in_a_rule():
    policies = (ROOT / "policies/agent.cedar").read_text()
    schema = (ROOT / "policies/agent.cedarschema").read_text()
    assert policy_check.check_rules(policies, schema) == []
    assert policy_check.check_rules(policies.replace("context.approved }", "context.aproved }"), schema)
    assert policy_check.check_rules(policies.replace('@id("no-self-approval")', ""), schema)
    assert policy_check.check_rules("not a policy", schema)
