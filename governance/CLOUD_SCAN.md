# Cloud Security Scan: Lab AWS Account

Date: 2027-01-01. Tool: Prowler 5.55.0, an open source scanner that compares cloud settings with good practice.
Scope: the lab account, us-east-2 only. The raw results stay out of this public repo because they contain the account number.

**Result: nothing in the scan was open to the public, and the agent's own AWS role has no admin rights.** Three settings were fixed, one unused role was deleted, and the rest is listed below with a reason.

## How it was run
From AWS CloudShell, with a new role called `prowler-readonly`. It has two AWS-managed policies, SecurityAudit and ViewOnlyAccess, so the scanner can look but not change anything.

## Results
Prowler ran 680 checks. They gave 171 results: 98 passed, 67 failed and 6 need a person to check them.

| Severity | Failed |
|---|---|
| Critical | 1 |
| High | 11 |
| Medium | 39 |
| Low | 16 |

The severity is where the review starts. What the account is used for decides what gets fixed.

## Fixed the same day
| Finding | Severity | Fix | Checked |
|---|---|---|---|
| No account-wide block on public S3 buckets | High | Turned on | Rescan passed |
| CloudTrail log files could be changed without notice | Medium | Log file validation turned on | Rescan passed |
| No tool looking for access from outside the account | Low | IAM Access Analyzer turned on | Rescan passed |
| Old role `rag-lab` could call AI models without a guardrail | High | Role had no recorded use, so it was deleted | AWS confirms the role no longer exists |

## Accepted or planned
| Finding | Severity | Decision | Reason |
|---|---|---|---|
| A policy gives full admin rights | Critical | Accept | It is the owner's own sign-in role, which uses short-lived credentials. The agent can't use it |
| The same sign-in role lacks a cross-service condition | High | Accept | AWS set up this role for sign-in, and the lab doesn't change it |
| AI model logs "not encrypted" | High | Accept | AWS encrypts these logs by default. The check wants a key we manage ourselves |
| AI model logs don't hide personal data | High | Accept for now | The lab has fake data only. Required before any real data |
| Guardrail doesn't compare answers with their sources | High | Planned | A real gap: nobody checks whether an answer matches the documents |
| GuardDuty, Security Hub and AWS Config are off (6 findings) | High | Planned | They cost money. Turn on for the full build |
| Alarms, password rules, backups, longer log storage and similar | Medium, low | Accept for the lab | One user and fake data |

With real patient data, most of the last three rows would move to "fix before launch".

## Limits
- One region. A full review would scan them all.
- Prowler checks AWS settings. It doesn't read our code (Semgrep does) or our packages (pip-audit does).
- The full scan wasn't repeated after the fixes, only the three fixed checks.
