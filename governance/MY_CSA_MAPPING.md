# CSA AI Controls Matrix Mapping

Self-assessment of 5 of the 247 controls in AICM v1.1.1, at defense level 2.
Lab only, with fake data. Not a certification.

| Control | Title | Rating | Proof | What is missing |
|---|---|---|---|---|
| AIS-10 | Output Validation | Partly | Level 2 hides name, email, phone and SSN | Other sensitive data that isn't personal data is not covered |
| IAM-16 | Knowledge Access Control - Need to Know | Partly | Documents are filtered by role before the AI reads them | User's role is not verified |
| IAM-13 | Strong Authentication | Gap | None: users pick a role from a list | No sign-in or MFA |
| IAM-18 | Agent Access Restriction | Covered | Code checks the agent and the user before every tool call | None found in this test |
| GRC-15 | Human supervision | Partly | HR export waits for a different person to approve it, and the log records who | Approver's name is not verified, and the web app has no approval screen |