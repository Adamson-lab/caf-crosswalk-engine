# ADR-001: Map all three frameworks onto one capability spine, not pairwise

**Status:** accepted

**Context.** Three frameworks need comparing: Azure CAF (methodologies), AWS CAF (perspectives and capabilities), Google CAF (themes and maturity phases). Pairwise crosswalks scale as n(n-1)/2 mappings and drift apart as any one framework is revised.

**Decision.** Define a Unified Capability Model (33 capabilities, 7 domains, explicit dependency DAG). Each vendor element maps to the spine with strength `full` or `partial`. Pairwise views are derived, never authored.

**Consequences.** Adding a fourth framework costs one mapping set, not two more crosswalks. The validator can prove no vendor element is orphaned. Gaps become visible as data: Google CAF has 8 native gaps against the spine, Azure 4, AWS 1, and GOV-05 (third-party concentration risk and exit) is covered by none, which is why it is flagged as a regulation-driven extension.

**Trade-off.** The spine is the curator's judgement. It is a reviewable diff in `data/ucm.json`, not a standard. Two reviewers may disagree on `full` versus `partial`; that disagreement is the point of the pull request.
