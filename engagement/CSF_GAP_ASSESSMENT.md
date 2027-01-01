# NIST CSF 2.0 Gap Assessment: Harbor Health

*Simulated client for a practice engagement. The organization, people and figures are fictional.*

**Date:** January 1, 2027 | **Tool:** CISO Assistant (community edition) | **Scope:** enterprise security program

## Result
Harbor Health averages **1.75 out of 4** today, against a target of **3** within 12 months.

We scored 16 of the 106 NIST CSF 2.0 outcomes, across all six functions. Each score rests on interviews with the CEO, CISO and Chief Medical Officer. No documents or systems were tested, so these scores are a starting point, not an audit opinion.

## Scale
| Score | Name | Meaning |
|---|---|---|
| 1 | Partial | Done by chance, or not at all |
| 2 | Risk informed | Done in some places, with no company-wide rule |
| 3 | Repeatable | A written rule that everyone follows |
| 4 | Adaptive | Measured and always improving |

## Fix these three first
We ranked the gaps by three questions: could it harm a patient, does it expose patient data, and is it happening now?

| Order | Gap | Patient safety | Patient data | Why now | First step | Accountable |
|---|---|---|---|---|---|---|
| 1 | Recovery is unproven (RC.RP-01, PR.DS-11) | Yes: care slows or stops without the health record | Yes: records could be lost | The board relies on a recovery nobody has tested | Run one full restore of the health record system and time it | CIO |
| 2 | Multi-factor sign-in is missing on older clinical systems and two vendors (PR.AA-03) | Yes: one stolen password could start an outage | Yes | Attackers can use this gap today | Turn it on for both vendors, then put the older systems behind a sign-in gateway | CISO |
| 3 | Patient details go into free chatbots (GV.OC-03) | Indirect | Yes | It is already happening | Block free chatbots and offer one approved tool under a signed HIPAA agreement | Compliance officer |

**Next in line:** night alerts that wait until morning (DE.AE-02), then a full list of AI tools (ID.AM-02) and a security check before buying (GV.SC-06).

## All scores
Every target is 3.

| Outcome | Today | Evidence | Accountable | Priority |
|---|---|---|---|---|
| GV.OC-03 Legal duties | 2 | Knows HIPAA applies; some doctors paste patient details into free chatbots | Compliance officer | High |
| GV.RM-02 Risk limits | 2 | Board set one limit for AI in clinical systems; none stated for other risks | CEO | Medium |
| GV.RR-02 Roles | 2 | CISO leads nine people; nobody owns AI tools | CEO | High |
| GV.PO-01 Policy | 2 | General policy signed at hiring; says nothing about AI | CISO | Medium |
| GV.OV-03 Oversight | 2 | Board asks every quarter; the answer has no test behind it | CISO | High |
| GV.SC-06 Checks before buying | 1 | CISO hears about AI tools after purchase | CISO | High |
| ID.AM-02 Inventory | 1 | About 20 to 30 AI tools, no complete list | CISO | High |
| ID.RA-05 Risk assessment | 2 | Ransomware is known and funded; AI tools are not assessed | CISO | Medium |
| ID.IM-02 Learning from tests | 1 | No restore test, and newer nurses have not practiced paper procedures | CISO | Medium |
| PR.AA-03 Sign-in | 2 | Office staff use multi-factor; some older clinical systems and two vendors do not | CISO | High |
| PR.AT-01 Training | 2 | Policy signed at hiring; some doctors still use free chatbots | CISO | Medium |
| PR.DS-11 Backups | 2 | Nightly backups; full restore never tested | CIO | High |
| DE.CM-09 Monitoring | 2 | Systems raise alerts; nobody watches at night | CISO | Medium |
| DE.AE-02 Alert review | 2 | Day alerts are reviewed; night alerts wait until morning | CISO | High |
| RS.MA-02 Incident triage | 2 | Working hours only; response plan not reviewed | CISO | Medium |
| RC.RP-01 Recovery | 1 | No full restore; paper procedures not practiced by newer nurses | CIO | High |

## Not scored yet
The interviews gave no evidence for these areas. We left them open instead of guessing.

| Outcome | What we need to ask |
|---|---|
| PR.PS-01 | CIO: how are systems configured and patched? |
| PR.IR-01 | CIO: how are networks separated, and which vendors can reach clinical systems? |
| RS.AN-03 | CISO: how were past incidents investigated? |
| RS.CO-02 | CISO and legal: who gets told during an incident, and when? |
| RS.MI-01 | CISO and CIO: how is an infected system isolated? |
| RC.CO-03 | CEO and CIO: how is recovery progress shared with staff and patients? |
