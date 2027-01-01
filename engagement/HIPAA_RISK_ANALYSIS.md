# HIPAA Security Risk Analysis: Harbor Health

*Simulated client for a practice engagement. The organization, people and figures are fictional. This is not legal advice.*

**Date:** January 1, 2027 | **Rule:** 45 CFR 164.308(a)(1)(ii)(A) | **Related:** [NIST CSF gap assessment](CSF_GAP_ASSESSMENT.md)

## Why this is separate from the gap assessment
A gap assessment shows which controls are missing. HIPAA asks for a risk analysis: what could go wrong with electronic patient data, how likely it is, and how much harm it would do. The HHS guidance treats these as two different things.

## Where electronic patient data lives
| Place | What we know | What we still need |
|---|---|---|
| Health record system | Main record for all four hospitals | How long a full restore takes |
| Nightly backups | Run every night; full restore never tested | Where they are kept, and whether an attacker could reach them |
| Older clinical systems | Some have no multi-factor sign-in | The full list |
| Health plan claims | Held by the health plan | Which systems and vendors handle them |
| Vendors | Two have no multi-factor sign-in | Which ones can reach clinical systems |
| AI tools | About 20 to 30, no complete list | Which ones hold patient data |
| Free chatbots | Some doctors paste in patient details | How often, and how many patients |

## How we scored
Risk = likelihood (1 to 5) x harm (1 to 5). Low is 1 to 7, medium is 8 to 14, high is 15 to 25. Scores are judgments based on interviews with the CEO, CISO and Chief Medical Officer.

- **Likelihood:** 1 rare, 3 could happen in the next few years, 5 already happening
- **Harm:** 1 minor, 3 a privacy breach for some patients, 5 a patient could be seriously hurt

## Risks
| # | What could go wrong | Weakness | In place today | L | H | Risk | HIPAA safeguard |
|---|---|---|---|---|---|---|---|
| R1 | Someone steals a vendor's password and gets into Harbor's systems | Two vendors have no multi-factor sign-in | Multi-factor for office staff only | 4 | 5 | **20 High** | 164.312(d), 164.308(b) |
| R2 | Ransomware locks the health record system and care slows or stops | Full restore never tested; newer nurses have not practiced paper procedures | Nightly backups, recovery funding | 3 | 5 | **15 High** | 164.308(a)(7) |
| R3 | An attack at night goes unnoticed until morning | Nobody watches alerts at night | Alerts reviewed in the day | 3 | 5 | **15 High** | 164.308(a)(1)(ii)(D), 164.308(a)(6) |
| R4 | A doctor pastes patient details into a free chatbot | No approved tool, no AI policy, no agreement with the chatbot company | General security policy | 5 | 3 | **15 High** | 164.308(a)(5), 164.308(b) |
| R5 | A stolen staff password opens an older clinical system | No multi-factor sign-in on some older systems | Passwords | 3 | 4 | **12 Medium** | 164.312(d) |
| R6 | A newly bought AI tool keeps patient data with no security check | The CISO hears about tools after purchase | None before buying | 4 | 3 | **12 Medium** | 164.308(b) |

R1 and R3 both make R2 more likely: a stolen password is a way in, and an unwatched night gives the attacker time.

## What we recommend
| Risk | Action | Accountable | By | Expected after |
|---|---|---|---|---|
| R1 | Turn on multi-factor for both vendors and cut access they do not need | CISO | 30 days | 2 x 5 = 10 Medium |
| R2 | Run a full restore, time it, and practice paper procedures on every shift | CIO | 90 days | 3 x 3 = 9 Medium |
| R3 | Arrange night coverage for urgent alerts | CISO | 90 days | 2 x 5 = 10 Medium |
| R4 | Block free chatbots; offer one approved tool under a signed HIPAA agreement | Compliance officer | 30 days | 2 x 3 = 6 Low |
| R5 | Put older systems behind a sign-in gateway with multi-factor | CISO | 180 days | 2 x 4 = 8 Medium |
| R6 | Require security approval before any AI purchase | CISO | 60 days | 2 x 3 = 6 Low |

"Expected after" is an estimate. Each score should be checked again once the action is done.

## Limits
- Based on three interviews. No systems were tested and no documents were reviewed.
- We have not covered encryption, physical security, or how access is removed when staff leave. A full risk analysis must cover all electronic patient data.
- Update this when something big changes, such as a new system, a new vendor or an incident, and review it every year.
