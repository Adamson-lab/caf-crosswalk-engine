# ADR-002: Framework definitions are versioned data; the engine is standard-library Python

**Status:** accepted

**Context.** Vendors revise their frameworks. Regulated buyers (banks, federal, parastatals) restrict third-party dependencies in tooling that touches governance evidence.

**Decision.** Framework content lives in JSON with a `source` URL and `last_reviewed` date. The engine has zero runtime dependencies. The validator warns when `last_reviewed` is empty.

**Consequences.** Supply-chain surface is nil. A framework revision is a data pull request that CI validates and that regenerates every diagram. The shipped data has `last_reviewed: null`, so the validator warns on every run until a human verifies each source.
