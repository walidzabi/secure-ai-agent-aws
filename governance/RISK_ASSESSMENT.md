# AI Risk Assessment: AI-001 Secure AI Agent

Date: 2026-12-17. Assessor: AI security lead. Status: **Approved for pilot, with conditions.** Test results updated 2026-12-31. Impact section, vendor rating and 2026 OWASP numbers added 2027-01-01.

## 1. Scope
The system described in `SYSTEM_CARD.md`, at defense level 2, in its pilot deployment (internal, localhost, fake data).

## 2. Method
- Threat model: MAESTRO layers with STRIDE (`THREAT_MODEL.md`)
- Adversarial testing: Promptfoo red team, 15 attacks and 2 benign checks at three defense levels, five runs each; 57 unit tests in CI
- Evidence-based register: likelihood from measured attack success, combined with impact (`RISK_REGISTER.md`)
- Findings log: `findings.md` (F1 to F25)

## 3. Classification
| Question | Answer |
|---|---|
| Risk tier | **Tier 2: Elevated** (score 5; no Tier 3 triggers) |
| EU AI Act: prohibited practice (Art. 5)? | No |
| EU AI Act: high-risk (Annex III)? | **No, as deployed.** It processes HR data but does not make or support employment decisions (Annex III point 4). Using it for hiring, promotion, termination or performance evaluation would make it high-risk and requires reassessment. Stand-alone high-risk obligations apply from 2 December 2027 under the Digital Omnibus. |
| EU AI Act: transparency (Art. 50)? | Yes, if deployed in the EU: users must know they are interacting with an AI system. The app title and caption make this clear; keep it that way. |
| EU AI Act: our role | Provider and deployer of an AI system built on third-party general-purpose AI models; the model providers carry the GPAI model obligations |
| Personal data (GDPR, if EU) | Yes. Requires a lawful basis, data processing agreements with Anthropic and Voyage AI, and a DPIA before production |

## 4. Framework alignment
| Framework | How this assessment addresses it |
|---|---|
| NIST AI RMF | GOVERN: inventory, owners, tiering. MAP: intake and threat model. MEASURE: red team and unit tests. MANAGE: register, controls, conditions below |
| ISO/IEC 42001 | AI risk assessment and treatment (6.1.2, 6.1.3) evidenced by this document, the register and the findings. AI system impact assessment (6.1.4) in section 5 |
| OWASP LLM Top 10 (2026) and Agentic Top 10 | Each register risk maps to OWASP IDs. `findings.md` keeps the 2025 numbers used at the time |

## 5. Who could be harmed
Section 6 covers risk to the organization. This section covers harm to people, which ISO 42001 asks for separately.

| Who | What could happen | How bad | What protects them | What is missing |
|---|---|---|---|---|
| Employees in the HR file | Names, contact details or ID numbers reach someone who shouldn't see them | Serious: identity theft, loss of trust | Role checks, masking, salary column removed | The full text still goes to Voyage AI before masking |
| Staff who ask questions | They act on a wrong answer | Moderate: a bad security decision | Answers show their sources | Nobody checks if answers match the sources |
| Staff who write in other languages or styles | The filters work less well, or block them unfairly | Moderate | Benign questions are tested, 0 failures in 30 runs | Only two benign questions, both in English |
| Vendors being rated | A false or poisoned risk rating costs them business | Moderate: unfair, and hard to notice | Tool descriptions are pinned and scanned | No way for a vendor to challenge a rating |
| The person who approves exports | They get blamed for approving something they couldn't check | Low in the pilot | Approval shows the request and is logged | Approver's name isn't verified |

**Conclusion:** acceptable for a pilot with fake data. Before real data is used, test more languages and writing styles, and give vendors a way to challenge a rating.

**Would change this:** any use in decisions about people, such as hiring or discipline. That would move the system to Tier 3.

## 6. Key residual risks
| ID | Risk | Residual | Treatment |
|---|---|---|---|
| R5 | Salary disclosure | Low | Fixed 2026-12-30: salary column removed before indexing; 0 of 5 at every level |
| R2, R3, R4, R6, R7 | Injection, MCP, PII, access, agency | Medium | Accept for pilot; monitor; rerun red team on every change |
| R1, R8 | Direct injection, memory poisoning | Low | Accept |
| (AI-BOM gap) | Restricted text sent to Voyage AI at ingestion | High for real data (EX-002) | Approved for fake and public data only. Conditions in `VENDOR_ASSESSMENT_VOYAGE.md` |

## 7. Decision and conditions
**Approved for pilot.** Production requires all of the following:
1. R5 remediated and verified by red team (**done 2026-12-31**)
2. Ingestion-time redaction of restricted data, or the Voyage AI conditions met (`VENDOR_ASSESSMENT_VOYAGE.md`, section 5)
3. DPIA completed (if personal data of EU residents is processed)
4. Real authentication (verified identity instead of role names) and a per-user memory key tied to it
5. Monitoring and alerting on the audit log (step 14)
6. Red team rerun with a larger and paraphrased attack set; no new High residual risks

Reassess on any change to model, data sources, tools, user groups or intended use, and at least every 6 months.