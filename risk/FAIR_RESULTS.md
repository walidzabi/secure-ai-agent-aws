# Three Risks in Dollars: Harbor Health

*Simulated client. Most inputs are estimates, listed in `inputs.json`. Made by `python risk/fair.py`.*

Each row is 200,000 simulated years. $M means millions of dollars.

| Risk | Scenario | Chance of a loss in a year | Average loss per year ($M) | Loss when it happens, 1 in 20 is worse ($M) |
|---|---|---|---|---|
| Ransomware | today | 5.6% | 2.53 | 64.7 |
| Ransomware | with recovery plan | 5.7% | 1.50 | 37.4 |
| AI agent leaks data | no defenses | 37.4% | 0.42 | 3.0 |
| AI agent leaks data | code controls | 21.7% | 0.21 | 2.3 |
| AI agent leaks data | code + Guardrails | 2.4% | 0.02 | 1.8 |
| Patient data in free chatbots | today | 22.6% | 0.14 | 1.2 |
| Patient data in free chatbots | block and offer approved tool | 6.7% | 0.04 | 1.2 |

## Is the fix worth it on dollars alone?
| Fix | Loss avoided per year ($M) | Cost per year ($M) |
|---|---|---|
| Recovery plan | 1.03 | 1.03 |
| Block free chatbots, offer an approved tool | 0.10 | 0.11 |

Both come out close to even, so dollars alone don't decide it. The recovery plan protects patients, and keeping patient data out of unapproved tools is a legal duty.

## Limits
- Ransomware inputs lean on published hospital data. The chatbot inputs and the AI leak costs are made up to show the method.
- The AI rates come from 15 attacks run five times each. Repeats of one attack aren't independent, so the real uncertainty is wider.
- Patient harm is not priced here. It sits beside the dollars, not inside them.
