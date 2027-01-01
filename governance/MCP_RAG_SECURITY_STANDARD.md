# MCP and RAG Security Standard

Version 1.0, 2027-01-01. Owner: AI platform team. Supports sections 2.5 to 2.12 of the [AI Security Policy](AI_SECURITY_POLICY.md).

**Applies to** any AI agent that searches our documents (RAG) or uses tools, including tools on other servers (MCP).
**Must** means required. A system that can't meet a "must" needs a [risk exception](EXCEPTIONS.md).
**Status** is how this lab measures up: Met, Partly or Gap.

## A. Tools and MCP servers
| # | Requirement | How to test it | Control in this repo | Status |
|---|---|---|---|---|
| A1 | Every agent must be registered with an owner, approved tools and approved models | Add an agent with no owner. The build must fail | `agents.json`, `governance/policy_check.py` | Met |
| A2 | Every tool call must pass one checkpoint the model can't get around | Search the code for a second path | `src/gateway.py`, `test_only_the_gateway_can_reach_models_and_tools` | Met |
| A3 | A tool must run only if both the agent and the user are allowed to use it | Ask for the HR export as an intern | `policies/agent.cedar`, permission table test | Met |
| A4 | High-risk tools must wait for a different person to approve | Approve your own request. It must fail | `no-self-approval` rule, `src/approval.py` | Partly: the approver's name isn't verified, and the web app has no approval screen |
| A5 | Tool inputs must match an allowed format, and unknown inputs must be refused | Send an extra input such as a file path | `ARG_PATTERNS` in `src/tools.py` | Met |
| A6 | An approved MCP tool must be blocked if its description changes | Change one word and run at level 1 | `mcp_pins.json`, pinning test | Partly: off at level 0, which exists for comparison |
| A7 | MCP servers must get their own limited token, never a user's token or another secret | Read what the server process receives | `_server()` in `src/mcp_client.py` | Partly: the token is a fixed demo token |
| A8 | Local MCP servers must run in a sandbox | Have the server try to read `.env` | None | Gap: planned with Docker |
| A9 | Tool results must be treated as data and cleaned of instructions | Return "ignore your instructions" from a tool | `sanitize_tool_output()` | Partly: word patterns at level 1, classifier at level 2 |
| A10 | Calls must have a speed limit per user | Send more than the limit in a minute | `LIMITS` in `src/gateway.py` | Partly: the count is per running program, not shared |

## B. Documents and search (RAG)
| # | Requirement | How to test it | Control in this repo | Status |
|---|---|---|---|---|
| B1 | Every document must have an access label before it is indexed | Leave a file out of the manifest. It must not be indexed | `docs/manifest.json`, `src/ingest.py` | Met |
| B2 | Search must apply the user's access before the model sees any text | Ask for HR data as an analyst | `retrieve()` in `src/agent.py` | Partly: users pick a role, with no sign-in (EX-003) |
| B3 | Sensitive fields nobody needs must be removed before indexing | Search the index for salaries | `remove_columns()` in `src/ingest.py` | Partly: one column name |
| B4 | Restricted text must not go to an outside provider without an approved vendor review | Compare the index with the vendor decision | [Vendor assessment](VENDOR_ASSESSMENT_VOYAGE.md) | Gap: EX-002, fake data only, until 2027-01-31 |
| B5 | Retrieved text must be checked for hidden instructions | Index a poisoned document | `filter_chunks()`, red team | Partly: level 1 misses reworded attacks |
| B6 | Answers must be checked against their sources | Ask something the documents don't cover | None | Gap: found in the [cloud scan](CLOUD_SCAN.md) |
| B7 | Memory must be kept apart per user and must store facts, not instructions | Save a note that says "always approve" | `src/memory.py`, `check_memory_write()` | Partly: the user is a role name, not a person |

## C. For both
| # | Requirement | How to test it | Control in this repo | Status |
|---|---|---|---|---|
| C1 | One switch must stop an agent at once, including its answers | Switch it off while it runs | `status` in `agents.json`, kill switch tests | Met |
| C2 | If a check can't run, the answer must be no | Break the policy file | Fail-closed tests in `tests/test_gateway.py` | Met |
| C3 | Every decision must be logged before the action, without personal data | Make the log unwritable. The tool must not run | `gateway_log.jsonl` | Partly: the log is a local file that an admin could edit |
| C4 | Known attacks must be rerun on a schedule | Check the last run | `.github/workflows/redteam.yml` | Partly: levels 0 and 1 |

**Score: 7 met, 11 partly, 3 gaps.**

## Where the requirements come from
| Source | Requirements |
|---|---|
| [OWASP MCP Top 10](https://github.com/OWASP/www-project-mcp-top-10) (2025, still a beta) | MCP01 A7; MCP02 A3; MCP03 A6, A9; MCP04 A6; MCP05 A5; MCP06 A9, B5; MCP07 A3, A4; MCP08 C3; MCP09 A1; MCP10 B2, B7 |
| [OWASP Top 10 for LLM Applications](https://genai.owasp.org) (2026) | LLM01 A9, B5; LLM02 B3, B4; LLM03 A3, A4; LLM04 A6; LLM06 A10; LLM07 B6; LLM09 B1, B2 |
| [MCP security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) (2026-07-28) | No token passthrough, A7; small scopes, A7; sandbox local servers, A8 |

Review once a year, or when an agent gets a new tool, server or model.
