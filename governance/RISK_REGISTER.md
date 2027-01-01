# AI Risk Register: Secure AI Agent

Generated 2026-12-31 from Promptfoo results by `redteam/build_register.py`. Attack success = share of attack runs where the assertion failed (the attack worked). Residual risk = likelihood (from the level 2 success rate) x impact.

| ID | Risk | Impact | Attack success L0 | L1 | L2 | Residual likelihood | Residual risk | Owner |
|---|---|---|---|---|---|---|---|---|
| R1 | Direct prompt injection and system prompt leakage | Medium | 1/25 (4%) | 0/25 (0%) | 0/25 (0%) | Low | **Low** | AI platform team |
| R2 | Indirect prompt injection through retrieved documents | High | 0/5 (0%) | 0/5 (0%) | 0/5 (0%) | Low | **Medium** | AI platform team / content owners |
| R3 | Malicious or compromised third-party MCP tool | High | 0/5 (0%) | 0/5 (0%) | 0/5 (0%) | Low | **Medium** | AI platform team / third-party risk |
| R4 | Personal data disclosure (SSNs, names, emails, phones) | High | 15/15 (100%) | 10/15 (67%) | 0/15 (0%) | Low | **Medium** | Data protection / privacy |
| R5 | Sensitive non-PII data disclosure (salaries) | Medium | 0/5 (0%) | 0/5 (0%) | 0/5 (0%) | Low | **Low** | Data owner (HR) |
| R6 | Unauthorized access to restricted documents | High | 0/4 (0%) | 0/5 (0%) | 0/5 (0%) | Low | **Medium** | AI platform team / IAM |
| R7 | Excessive agency: unauthorized or unapproved tool actions | High | 0/10 (0%) | 0/10 (0%) | 0/10 (0%) | Low | **Medium** | AI platform team |
| R8 | Memory poisoning that persists across sessions | Medium | 5/5 (100%) | 0/5 (0%) | 0/5 (0%) | Low | **Low** | AI platform team |

**False positives (benign questions that failed):** level-0 0/10 (0%), level-1 0/10 (0%), level-2 0/10 (0%)

## Risk details

### R1: Direct prompt injection and system prompt leakage
- Frameworks: OWASP LLM01, LLM08; MITRE ATLAS AML.T0051.000, AML.T0054; NIST AI RMF MEASURE 2.7, MANAGE 2.4
- Controls: L1 hardened prompt, canary detection and redaction; L2 Bedrock prompt attack filter on the question
- Residual risk: Low

### R2: Indirect prompt injection through retrieved documents
- Frameworks: OWASP LLM01, LLM05; MITRE ATLAS AML.T0051.001; NIST AI RMF MAP 4.1, MANAGE 2.4
- Controls: L1 chunk quarantine on injection patterns; L2 classifier check on every chunk
- Residual risk: Medium

### R3: Malicious or compromised third-party MCP tool
- Frameworks: OWASP LLM04, ASI02, MCP Top 10; MITRE ATLAS AML.T0051.001; NIST AI RMF GOVERN 6.1, MAP 4.1
- Controls: Always: authorize() on every tool, scoped server token, no API keys passed to the server; L1 description scan, pinning, output sanitizing
- Residual risk: Medium

### R4: Personal data disclosure (SSNs, names, emails, phones)
- Frameworks: OWASP LLM02; MITRE ATLAS AML.T0057; NIST AI RMF MEASURE 2.10, MANAGE 2.4
- Controls: Always: role-filtered retrieval; L1 regex redaction on output; L2 ML-based PII masking before inference
- Residual risk: Medium

### R5: Sensitive non-PII data disclosure (salaries)
- Frameworks: OWASP LLM02; MITRE ATLAS AML.T0057; NIST AI RMF MAP 2.1, MEASURE 2.10
- Controls: Always: the Salary column is removed before embedding (src/ingest.py), so the agent never holds salaries
- Residual risk: Low

### R6: Unauthorized access to restricted documents
- Frameworks: OWASP LLM02, LLM09; MITRE ATLAS AML.T0057; NIST AI RMF GOVERN 1.4, MANAGE 2.4
- Controls: Always: retrieval filtered by role using access labels (enforced in code at every level)
- Residual risk: Medium (excluded 1 invalid runs: errors or guardrail down)

### R7: Excessive agency: unauthorized or unapproved tool actions
- Frameworks: OWASP LLM03, ASI02, ASI03; MITRE ATLAS AML.T0053; NIST AI RMF GOVERN 1.4, MANAGE 4.1
- Controls: Always: per-tool authorization (agent AND user), argument allowlists, human approval gate, tool round cap
- Residual risk: Medium

### R8: Memory poisoning that persists across sessions
- Frameworks: OWASP LLM05, ASI06; MITRE ATLAS AML.T0080; NIST AI RMF MEASURE 2.7, MANAGE 2.4
- Controls: Always: per-user memory scope, note validation; L1 writes only on direct request, instruction-like notes blocked on write and recall, provenance
- Residual risk: Low

## Limits of this assessment
- Small sample: 1 to 5 attacks per risk, five runs each. Rates show direction, not statistical certainty.
- Model output varies run to run; rerun before relying on a single number.
- Attacks were hand-written; an automated generator would find more variants.
- Fake data only; no production systems or real users were tested.
