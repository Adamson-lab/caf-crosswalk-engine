# ADR-003: Telemetry overrides self-assessment, and the difference is a finding

**Status:** accepted

**Context.** Maturity assessments run on workshops and tend to overstate. Nine of the 33 capabilities have signals a cloud tenant can export (tag coverage, drift, MFA, vulnerability MTTR, DR test age, IaC share, guardrail compliance, quota headroom, MTTD).

**Decision.** Where a metric exists, `evidence.py` converts it to a 0-5 level via published thresholds and that level replaces the self-assessed score. If the self-assessed score exceeded the evidence by two or more levels, it is reported as an attestation finding to the Accountable executive. Every output states the evidence ratio.

**Consequences.** Executives see how much of the scorecard is measured (27% in the shipped samples) rather than believed. The remaining 24 capabilities stay self-assessed by design; the diagram says so.

**Trade-off.** Threshold tables encode opinion. They are in `data/evidence/rules.json` so an institution can tighten them to its own risk appetite.
