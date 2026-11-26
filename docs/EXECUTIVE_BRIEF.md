# Executive brief: why a crosswalk, and who owns what

Large institutions rarely adopt one cloud under one framework. A bank may run Azure for productivity workloads, AWS for platforms and Google Cloud for analytics, and each vendor's advisors speak a different adoption vocabulary. The practical problems this repository addresses:

| Executive | Problem | What the engine produces |
|---|---|---|
| CEO / Board | Three vendors, three maturity stories, no comparable number | One sector-weighted readiness index (0-5) and the same scores in all three vocabularies |
| CIO / CTO | What to build first when everything is "foundational" | Dependency waves with maturity gates, priority = gap x sector weight x unblock factor, capacity-limited quarter schedule |
| CISO | Workshop scores that telemetry would not support | Attestation findings where self-assessment exceeds evidence by 2+ levels |
| CFO | Which capabilities fund the next wave | Gap and schedule per capability with a named Accountable executive |
| CRO / Audit | Obligations no vendor framework covers | Native-gap analysis; GOV-05 (concentration risk and exit strategy) flagged as a regulation-driven extension |

Ownership is explicit: `data/raci.json` names one Accountable executive per capability, the validator rejects anything else, and the load chart shows when one executive is carrying too much of the programme.

**Limits.** The three sample assessments are synthetic. Framework element lists are the curator's decomposition and must be verified against current vendor documentation before external use (the validator warns until `last_reviewed` is set). The engine has not been deployed against any real tenant.
