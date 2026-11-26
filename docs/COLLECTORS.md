# Evidence collectors (reference, untested)

The engine never holds cloud credentials. Collectors run inside each tenant under that tenant's own identity and export one JSON file per assessment: `data/evidence/<slug>.metrics.json`.

```json
{"collected_by": "tenant-collector v1", "metrics": {"tag_coverage_pct": 71, "drift_resource_pct": 6.2, "mfa_coverage_pct": 96,
 "crit_vuln_mttr_days": 19, "dr_test_age_days": 210, "iac_managed_pct": 58, "guardrail_compliance_pct": 83,
 "quota_headroom_min_pct": 22, "mttd_hours": 14}}
```

| Metric | Azure source | AWS source | Google Cloud source |
|---|---|---|---|
| tag_coverage_pct | Resource Graph over `resources`, share with the mandatory tag | Resource Groups Tagging API / Config | Cloud Asset Inventory labels |
| guardrail_compliance_pct | Azure Policy compliance states | Config conformance packs / Control Tower controls | Organization Policy and Security Command Center findings |
| crit_vuln_mttr_days | Defender for Cloud recommendations | Inspector / Security Hub findings | Security Command Center vulnerability findings |
| mfa_coverage_pct | Entra ID authentication methods report | IAM Identity Center / IAM credential report | Cloud Identity 2-step verification enforcement report |

Example Resource Graph query for tag coverage (replace `cost-center` with your mandatory tag):

```kusto
resources
| summarize total = count(), tagged = countif(isnotempty(tags['cost-center']))
| extend tag_coverage_pct = round(100.0 * tagged / total, 1)
```

**Status:** these mappings are a design reference. The collectors are not implemented in this repository and the queries above have not been run against live tenants. The shipped metrics files are synthetic fixtures.
