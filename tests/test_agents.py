"""Tests for the agent controls: identity, kill switch and human approval."""
import json

import tools
from approval import ask_human
from tools import authorize


def test_agent_can_use_its_own_tool():
    allowed, reason = authorize("get_vendor_status", {"vendor_name": "Globex"}, "admin", agent_id="vendor-checker-v1")
    assert allowed is True


def test_agent_cannot_use_another_agents_tool():
    allowed, reason = authorize("export_all_records", {}, "admin", approved=True, agent_id="vendor-checker-v1")
    assert allowed is False


def test_unknown_agent_is_blocked():
    allowed, reason = authorize("lookup_control", {"control_id": "AC-2"}, "admin", agent_id="mystery-agent")
    assert allowed is False


def test_kill_switch_works_without_a_restart(tmp_path, monkeypatch):
    agents = json.loads(tools.AGENTS_FILE.read_text())
    practice_file = tmp_path / "agents.json"
    practice_file.write_text(json.dumps(agents))
    monkeypatch.setattr(tools, "AGENTS_FILE", practice_file)  # use a practice copy, never the real file

    # 1. Before the switch is flipped
    allowed, reason = authorize("lookup_control", {"control_id": "AC-2"}, "admin")
    assert allowed is True

    # 2. Flip the kill switch while everything is still running
    agents["security-assistant-v1"]["status"] = "off"
    practice_file.write_text(json.dumps(agents))

    # 3. After the switch is flipped
    allowed, reason = authorize("lookup_control", {"control_id": "AC-2"}, "admin")
    assert allowed is False


def type_answers(monkeypatch, *answers):
    """Pretend a person typed these answers, in order."""
    typed = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt: next(typed))


def test_you_cannot_approve_your_own_request(monkeypatch):
    type_answers(monkeypatch, "admin", "yes")
    assert ask_human("export_all_records", {}, "admin", "Export the HR records") == None


def test_a_different_person_can_approve(monkeypatch):
    type_answers(monkeypatch, "Sara", "yes")
    assert ask_human("export_all_records", {}, "admin", "Export the HR records") == "Sara"


def test_saying_no_blocks_it(monkeypatch):
    type_answers(monkeypatch, "Sara", "no")
    assert ask_human("export_all_records", {}, "admin", "Export the HR records") == None