# Enterprise Risk Register: Harbor Health

*Simulated client for a practice engagement. The organization, people and figures are fictional.*

**Date:** January 1, 2027 | **Review:** monthly by the CISO, every quarter by the board

One list for all of Harbor's main cyber and AI risks, so leaders can compare them. Details stay in the source documents.

**Scoring:** likelihood (1 to 5) x harm (1 to 5). Low is 1 to 7, medium is 8 to 14, high is 15 to 25. Any risk with a harm of 5 gets treated, whatever its total.

| # | Risk | L | H | Today | Owner | Response | Due | Expected after | NIST CSF |
|---|---|---|---|---|---|---|---|---|---|
| 1 | A doctor signs an AI-written visit note without really checking it, and an error harms a patient | 5 | 5 | **25 High** | Chief Medical Officer | Hold the wider launch; start at one hospital, with conditions | Before launch | See source A | GV.RR-02 |
| 2 | Someone steals a vendor's password and gets in | 4 | 5 | **20 High** | CISO | Multi-factor for both vendors; cut access they don't need | 30 days | 10 Medium | PR.AA-03 |
| 3 | Ransomware locks the health record system | 3 | 5 | **15 High** | CIO | Full restore test; practice paper procedures | 90 days | 9 Medium | RC.RP-01, PR.DS-11 |
| 4 | A night attack goes unnoticed until morning | 3 | 5 | **15 High** | CISO | Night coverage for urgent alerts | 90 days | 10 Medium | DE.AE-02 |
| 5 | Patient details are pasted into free chatbots | 5 | 3 | **15 High** | Compliance officer | Block them; offer one approved tool | 30 days | 6 Low | GV.OC-03 |
| 6 | A stolen staff password opens an older clinical system | 3 | 4 | 12 Medium | CISO | Sign-in gateway with multi-factor | 180 days | 8 Medium | PR.AA-03 |
| 7 | A new AI tool keeps patient data with no security check | 4 | 3 | 12 Medium | CISO | Security approval before any AI purchase | 60 days | 6 Low | GV.SC-06 |
| 8 | An AI vendor trains its model on restricted text we sent | 3 | 3 | 9 Medium | AI platform team | Opt out, ask for deletion, remove identifiers first | Jan 31, 2027 | 3 Low | GV.SC-06 |
| 9 | The AI assistant is tricked by a poisoned document or tool | 2 | 4 | 8 Medium | AI platform team | Keep the three defense levels; retest every week | Ongoing | 8 Medium, accepted for the pilot | ID.RA-05 |
| 10 | The AI assistant reveals staff personal data | 2 | 3 | 6 Low | AI platform team | Masking and role checks; retest every week | Ongoing | 6 Low, accepted for the pilot | GV.OC-03 |

Risks 8 to 10 are scored as if the pilot held real data. Today it holds only fake data.

## In dollars
| Risk | Average loss per year | A bad event, 1 in 20 is worse |
|---|---|---|
| 3. Ransomware | $2.5M today, $1.5M with a tested recovery plan | $65M today, $37M with the plan |
| 5. Free chatbots | $0.14M today, $0.04M with an approved tool | $1.2M |
| 10. AI assistant leak | $0.42M with no defenses, $0.02M with all three levels | $3.0M with no defenses, $1.8M with all |

These come from `risk/fair.py`. Most inputs are estimates.

## What we'd tell the board
1. **Fix sign-in and prove recovery first.** Risks 2, 3 and 4 are one chain: a stolen password lets ransomware in, and nobody is watching at night.
2. **Don't launch the AI note tool across all four hospitals yet.** It carries the highest score.
3. **Stop patient data going into free chatbots this month.** It is cheap to fix and already happening.

## Sources
- A. Practice AI risk assessment of the doctors' notes tool, December 30, 2026 (kept outside this repo)
- B. [HIPAA risk analysis](HIPAA_RISK_ANALYSIS.md): risks 2 to 7
- C. [Voyage AI vendor assessment](../governance/VENDOR_ASSESSMENT_VOYAGE.md): risk 8
- D. [AI agent risk register](../governance/RISK_REGISTER.md), from red team results: risks 9 and 10
