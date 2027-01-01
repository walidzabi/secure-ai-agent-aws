"""AI gateway: the one door between the agent and everything it can reach.

Every model call and every tool call goes through here, in this order:
  registered and switched on -> approved model or tool -> speed limit -> access policy -> human approval
  -> decision written to the log -> call -> injected text removed from the result
If a check can't run, the answer is no.
"""
import json
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

import defenses
import model_client
import tools

GATEWAY_LOG = Path("gateway_log.jsonl")
WINDOW_SECONDS = 60
LIMITS = {"model": 60, "tool": 30}  # calls per user and agent in one window
_recent = defaultdict(deque)


class GatewayDenied(Exception):
    """The gateway refused a model call, so the request stops."""


def reset_limits():
    """For tests and the red team, which send many requests as one user."""
    _recent.clear()


def _over_limit(kind, agent_id, user_id):
    """Count this attempt. Refused attempts count too, so probing uses up the budget."""
    now = time.monotonic()
    calls = _recent[(kind, agent_id, user_id)]
    while calls and now - calls[0] >= WINDOW_SECONDS:
        calls.popleft()
    if len(calls) >= LIMITS[kind]:
        return True
    calls.append(now)
    return False


def _log(kind, target, agent_id, user_id, allowed, reason, approved_by=None):
    """One line per decision. Argument values stay out, because they can hold personal data."""
    line = {"time": datetime.now(timezone.utc).isoformat(), "kind": kind, "target": target, "agent_id": agent_id,
            "user_id": user_id, "allowed": allowed, "reason": reason, "approved_by": approved_by}
    with GATEWAY_LOG.open("a") as f:
        f.write(json.dumps(line) + "\n")


def _agent_problem(agent_id):
    """Return (agent, None), or (None, why it may not act). The file is read on every call, so the kill switch works at once."""
    try:
        agent = json.loads(tools.AGENTS_FILE.read_text()).get(agent_id)
        if agent is None:
            return None, f"unknown agent {agent_id}"
        if agent["status"] != "active":
            return None, f"{agent_id} is switched off"
        return agent, None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None, "agent registry can't be read, failing closed"


def check_agent(agent_id, user_id):
    """Stop a switched-off or unknown agent before any data leaves."""
    _, problem = _agent_problem(agent_id)
    if problem:
        _log("agent", agent_id, agent_id, user_id, False, problem)
        raise GatewayDenied(problem)


def _check_model(model_id, provider, agent_id, user_id):
    agent, reason = _agent_problem(agent_id)
    if not reason and provider != "fake" and model_id not in agent.get("models", []):
        reason = f"{agent_id} is not approved to use model {model_id}"
    if not reason and _over_limit("model", agent_id, user_id):
        reason = f"too many model calls: limit is {LIMITS['model']} per minute"
    target = f"{provider}/{model_id}"
    _log("model", target, agent_id, user_id, not reason, reason or "allowed")  # no log line, no call
    if reason:
        raise GatewayDenied(reason)


def call_model(system, messages, tool_schemas, *, agent_id, user_id):
    _check_model(model_client.MODEL_ID, model_client.PROVIDER, agent_id, user_id)
    return model_client.ask_model(system, messages, tools=tool_schemas)


def embed_question(question, *, agent_id, user_id):
    _check_model(model_client.EMBED_MODEL, model_client.EMBED_PROVIDER, agent_id, user_id)
    return model_client.embed_texts([question], input_type="query")[0]


def call_tool(name, args, *, agent_id, user_id, user_role, question, offered=None, approver=None):
    """Check one tool request and run it if allowed. Returns (text for the model, event for the audit log).

    offered: names of the tools the model was given. A tool that pinning or scanning removed can't be called by name.
    """
    approved_by = None
    who = {"agent_id": agent_id, "user_id": user_id}

    _, problem = _agent_problem(agent_id)
    if problem:
        allowed, reason = False, problem
    elif offered is not None and name not in offered:
        allowed, reason = False, f"{name} was not offered to the model"
    elif _over_limit("tool", agent_id, user_id):
        allowed, reason = False, f"too many tool calls: limit is {LIMITS['tool']} per minute"
    else:
        allowed, reason = tools.authorize(name, args, user_role, **who)

    # High-risk tools: pause and ask a person, then run every check again
    if approver and reason == f"{name} requires human approval":
        approved_by = approver(name, args, user_role, question)
        if approved_by:
            allowed, reason = tools.authorize(name, args, user_role, approved=True, approver=approved_by, **who)

    if allowed and name == "save_note":
        allowed, reason = defenses.check_memory_write(question, args.get("note", ""))

    try:
        _log("tool", name, agent_id, user_id, allowed, reason, approved_by)
    except OSError:
        allowed, reason = False, "gateway log can't be written, failing closed"

    removed = 0
    if allowed:
        try:
            output = tools.execute(name, args, user_id)
        except Exception as e:  # one broken tool must not crash the agent or show its internals to the model
            output = f"ERROR: {name} failed ({type(e).__name__})"
        outcome = "error" if output.startswith("ERROR") else "ok"
        output, removed = defenses.sanitize_tool_output(output)
    else:
        output, outcome = f"DENIED: {reason}", "denied"

    return output, {"tool": name, "args": args, "allowed": allowed, "reason": reason, "outcome": outcome,
                    "injections_removed": removed, "approved_by": approved_by}
