# Vendor Assessment: Voyage AI (MongoDB)

Date: 2027-01-01. System: AI-001 Secure AI Agent. Supports exception EX-002.

**Decision: approved with conditions, for test data and public documents only.** Restricted data stays out until the conditions in section 5 are met.

## 1. What they do for us
Voyage AI turns our document text and user questions into numbers (embeddings) so the agent can search by meaning. It receives **the full text** of every document at ingestion, including the restricted HR file (fake data), and every question. The Salary column is removed first.

If Voyage AI fails, search stops. Another embedding provider could replace it in `src/model_client.py`, but the index would need a rebuild.

## 2. Risk tier
| Question | Answer |
|---|---|
| Sees restricted data? | Yes, as the lab works today |
| Can act in our systems? | No |
| Hard to replace? | No |
| **Tier** | **High**, because of the data it sees |

## 3. What we checked
Sources are Voyage AI's public pages, read on 2027-01-01. We did not read their SOC 2 report.

| Area | What we found | Rating |
|---|---|---|
| Training on our data | On by default. Unless we opt out, content can be used to train and improve the service | **Gap** |
| Opting out | An organization admin can do it in the dashboard, with a payment method on file | Conditional |
| Keeping our data | After opting out, text is deleted right after processing. Without it, no time limit is stated | **Gap** |
| Older data | The opt-out covers new data only. Earlier data can be deleted on request | **Gap** |
| Privacy contract | A data processing addendum is part of the standard terms | Met |
| Subprocessors | AWS, Google, Baseten and Modal, with 30 days' notice before adding one | Met |
| Breach notice | "Without undue delay", with no fixed number of hours | Partial |
| Health data | The terms include a HIPAA agreement (Annex A) for customers it applies to. Legal should confirm it covers us | Partial |
| Certifications | Terms link to SOC 2 and HIPAA badges. Report not reviewed | Not verified |
| Liability | Capped at the last three months of fees, or $5 if nothing was paid | **Gap** |

## 4. Main risk
Anything sent before opting out may be used for training, and we can't pull it back out of a trained model. So the setting has to be changed **before** real data is sent, not after.

## 5. Conditions before any restricted data
| # | Condition | Owner | Status |
|---|---|---|---|
| 1 | Opt out of training, and save a dated screenshot | AI platform team | Open |
| 2 | Ask Voyage AI to delete what was sent before the opt-out | AI platform team | Open |
| 3 | Read the SOC 2 Type II report, including its exceptions | Third-party risk | Open |
| 4 | Legal confirms the privacy addendum, and the HIPAA agreement if health data is involved | Privacy and legal | Open |
| 5 | Remove names and identifiers before sending, even with the opt-out | AI platform team | Open |

## 6. What this means for EX-002
EX-002 stays open and keeps its January 31, 2027 end date. Conditions 1, 2 and 4, or condition 5, must be done by then. Until that happens, only fake or public data goes to Voyage AI.

Reassess every year, and whenever the terms, subprocessors or data change.

## Sources
- [Terms of service](https://www.voyageai.com/tos) (last updated 2026-10-29)
- [Data processing addendum](https://www.voyageai.com/dpa)
- [FAQ on opting out and retention](https://docs.voyageai.com/docs/faq)
