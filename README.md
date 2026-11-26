# CAF Crosswalk Engine

**One cloud-adoption assessment, three vendor vocabularies, one executive roadmap.**

Large institutions (banks, federal agencies, parastatals, Fortune-class enterprises) end up with Azure, AWS and Google Cloud, each arriving with its own adoption framework: the Microsoft Cloud Adoption Framework (Strategy, Plan, Ready, Adopt, Govern, Secure, Manage), the AWS CAF (six perspectives and their capabilities) and the Google Cloud Adoption Framework (Learn, Lead, Scale, Secure). This repository maps all three onto a neutral **Unified Capability Model** of 33 capabilities, scores an organisation once, and re-expresses that score in every vendor's terms.

It is a working system, not a slide set: validated data, a scoring and roadmap engine, a live JSON API, an HTML board report, 29 generated diagrams, 23 passing tests and CI.

## Run it

```bash
python -m caf_crosswalk validate            # CI gate: orphans, cycles, RACI, references
python -m unittest discover -s tests -v     # 23 tests
python -m caf_crosswalk diagrams            # regenerate every SVG, scorecard, roadmap
python -m caf_crosswalk report              # out/<assessment>/report.html
python -m caf_crosswalk roadmap sample-bank # sequenced programme in the terminal
python -m caf_crosswalk findings sample-federal   # where attestation exceeds evidence
python -m caf_crosswalk serve               # API on :8080  (or: docker build -t caf . && docker run -p 8080:8080 caf)
```
No runtime dependencies (standard-library Python 3.11+).

API: `GET /health /crosswalk /assessments /score/<slug> /roadmap/<slug>` and `POST /score` (validated body: all 33 capabilities, scores 0-5).

## What it actually computes

| Mechanism | Where | Behaviour |
|---|---|---|
| Crosswalk | `data/ucm.json` | Every vendor element maps to the spine as `full` or `partial`. The validator fails CI if any vendor element is orphaned. |
| Coverage | `validate.py` | Spine coverage: AWS 90.9%, Azure 72.7%, Google 53.0%. GOV-05 (third-party concentration risk and exit strategy) is covered by none, flagged as a regulation-driven extension. |
| Evidence | `evidence.py` | 9 capabilities are scored from exported telemetry (tagging, drift, MFA, vuln MTTR, DR age, IaC share, guardrails, quota headroom, MTTD). Telemetry overrides self-assessment; a 2+ level overstatement is a finding. |
| Scoring | `scoring.py` | Element score = weighted mean of mapped capability scores (full 1.0, partial 0.5), aggregated per methodology, perspective and theme. |
| Roadmap | `roadmap.py` | Longest-path waves over the dependency DAG, priority = gap × sector weight × unblock factor, maturity gates (prerequisite below level 2), capacity-limited quarter schedule. |
| Ownership | `data/raci.json` | Exactly one Accountable executive per capability (enforced), plus an executive-load chart. |

## Diagrams (all generated from data)

`docs/diagrams/`: 01 crosswalk flow (Sankey), 02 crosswalk matrix with native gaps, 03 executive RACI, 04 system architecture, 05 sector priority weights.
Per assessment (`docs/diagrams/<slug>/`, four sample organisations): 10 four-lens radar, 11 dependency waves with maturity gates, 12 roadmap Gantt, 13 priority gaps, 14 attestation vs evidence, 15 executive load.

## Read this before you publish it

- **Framework content is curated, not verified.** The element lists were written from the curator's knowledge of the three frameworks, with no live check against current vendor pages. Google's sub-topics are explicitly a decomposition, not Google's taxonomy. `last_reviewed` is `null` in all three files, so `validate` warns on every run until a person checks each `source` URL and sets the date.
- **The sample assessments are synthetic.** The four organisations and their metrics are fixtures; they describe no real institution, and the figures in the diagrams are illustrations.
- **No collector is implemented.** `docs/COLLECTORS.md` is a design reference; its queries have not been run against live tenants. The engine reads JSON files and holds no cloud credentials.
- **The spine, mappings, thresholds, sector weights and default RACI are judgement.** They live in data files so that disagreement shows up as a reviewable pull request. Not a standard, not legal or regulatory advice.
- Nothing here has been deployed.

## Layout

```
caf_crosswalk/   loader validate evidence scoring roadmap diagrams svg report api cli build
data/            frameworks/*.json  ucm.json  raci.json  profiles.json  assessments/  evidence/
docs/            diagrams/  CROSSWALK.md (generated)  EXECUTIVE_BRIEF.md  COLLECTORS.md  adr/
out/             generated scorecards, roadmaps, HTML reports
tests/           23 tests incl. negative cases (orphan, cycle, bad RACI, bad API input)
```
Architecture decisions: `docs/adr/`. Executive framing: `docs/EXECUTIVE_BRIEF.md`.
