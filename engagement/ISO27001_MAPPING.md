# ISO 27001 View of the NIST CSF Assessment: Harbor Health

*Simulated client for a practice engagement. The organization, people and figures are fictional.*

**Date:** January 1, 2027 | **Source:** [NIST CSF 2.0 gap assessment](CSF_GAP_ASSESSMENT.md) | **Tool:** CISO Assistant

## Why map
NIST CSF and ISO 27001 ask many of the same questions. We assessed Harbor once against NIST CSF, then mapped the answers to ISO 27001:2022, so nobody had to be interviewed twice.

## Result
- The mapping filled in **28 of ISO 27001's 123 items**.
- We then reviewed all 28 against the interview notes. **22 hold up. We set 6 back to "not assessed"** because nobody had told us about them.
- Of the 22: **16 partially compliant, 6 non compliant, 0 compliant.**

This is a mapping, not an ISO 27001 audit. It does not show that Harbor is, or is close to being, certified.

## Items the evidence supports
ISO items are described in our own words.

| ISO item | What it covers | From NIST CSF | Result |
|---|---|---|---|
| 4.2 | What outside parties expect | GV.OC-03 | Partial |
| 5.2, A.5.1 | Security policy | GV.PO-01 | Partial |
| 5.3, A.5.2 | Who is responsible | GV.RR-02 | Partial |
| 6.1.2, 8.2 | Assessing risk | GV.RM-02, ID.RA-05 | Partial |
| 7.3, A.6.3 | Staff awareness and training | PR.AT-01 | Partial |
| 9.1 | Measuring how security performs | GV.OV-03 | Partial |
| A.5.25 | Deciding if an event is an incident | DE.AE-02, RS.MA-02 | Partial |
| A.5.31 | Legal duties | GV.OC-03 | Partial |
| A.5.34 | Protecting personal information | GV.OC-03 | Partial |
| A.8.5 | Secure sign-in | PR.AA-03 | Partial |
| A.8.13 | Backups | PR.DS-11 | Partial |
| A.8.16 | Monitoring | DE.CM-09 | Partial |
| 10.1 | Improving over time | ID.IM-02 | Non compliant |
| A.5.9 | List of assets | ID.AM-02 | Non compliant |
| A.5.19, A.5.21 | Supplier security | GV.SC-06 | Non compliant |
| A.5.29, A.5.30 | Keeping going during disruption | RC.RP-01 | Non compliant |

## Items we set back to "not assessed"
The tool copied a result for these, but the interviews did not cover them.

| ISO item | What it covers | Question for the CISO |
|---|---|---|
| A.5.17 | Passwords and sign-in secrets | How are they issued, stored and reset? |
| A.5.26 | Responding to incidents | Is there a written plan, and when was it last used? |
| A.6.4 | Breaking the security policy | What happens when staff break it? |
| A.6.8 | Reporting suspicious events | How do staff report something? |
| A.8.1 | Laptops and phones | How are they secured? |
| A.8.7 | Malware | What protects computers from malware? |
