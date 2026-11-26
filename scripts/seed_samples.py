"""Generates the three SYNTHETIC sample assessments. Illustrative only: no real institution."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
ucm = json.loads((D/"ucm.json").read_text())
ids = [c["id"] for c in ucm["capabilities"]]

# (current baseline per domain, target baseline per domain, per-capability current overrides, per-capability target overrides)
samples = {
 "sample-bank": dict(org="Sample Bank (synthetic)", sector="bank",
   cur=dict(STR=3,ORG=2,GOV=3,FIN=2,PLT=3,SEC=4,OPS=3), tgt=dict(STR=4,ORG=4,GOV=5,FIN=4,PLT=4,SEC=5,OPS=5),
   cur_o={"GOV-05":1,"STR-04":2,"ORG-04":1,"ORG-03":2,"PLT-04":2,"OPS-03":3,"FIN-02":3,"SEC-06":3},
   tgt_o={"STR-04":4,"GOV-05":4,"OPS-03":5,"SEC-04":5},
   metrics=dict(tag_coverage_pct=71,drift_resource_pct=6.2,mfa_coverage_pct=96,crit_vuln_mttr_days=19,dr_test_age_days=210,iac_managed_pct=58,guardrail_compliance_pct=83,quota_headroom_min_pct=22,mttd_hours=14)),
 "sample-federal": dict(org="Sample Federal Agency (synthetic)", sector="federal",
   cur=dict(STR=2,ORG=2,GOV=3,FIN=2,PLT=2,SEC=3,OPS=2), tgt=dict(STR=3,ORG=3,GOV=4,FIN=3,PLT=4,SEC=5,OPS=4),
   cur_o={"GOV-02":4,"GOV-04":2,"ORG-03":1,"PLT-03":2,"OPS-04":2,"SEC-05":3,"STR-04":1,"ORG-05":1,"GOV-05":1,"FIN-02":1},
   tgt_o={"GOV-02":5,"STR-04":2,"ORG-05":3,"GOV-05":3,"FIN-02":3},
   metrics=dict(tag_coverage_pct=48,drift_resource_pct=19,mfa_coverage_pct=99,crit_vuln_mttr_days=26,dr_test_age_days=400,iac_managed_pct=31,guardrail_compliance_pct=71,quota_headroom_min_pct=12,mttd_hours=60)),
 "sample-parastatal": dict(org="Sample State Parastatal (synthetic)", sector="parastatal",
   cur=dict(STR=2,ORG=1,GOV=2,FIN=1,PLT=2,SEC=2,OPS=2), tgt=dict(STR=4,ORG=3,GOV=4,FIN=4,PLT=3,SEC=4,OPS=3),
   cur_o={"ORG-03":1,"ORG-04":1,"GOV-03":2,"FIN-01":1,"FIN-02":1,"SEC-04":1,"OPS-03":1,"PLT-06":3,"STR-02":3,"PLT-04":1,"STR-04":1,"GOV-05":0,"ORG-05":1},
   tgt_o={"STR-04":2,"PLT-04":2,"GOV-05":2,"SEC-04":3,"OPS-03":3},
   metrics=dict(tag_coverage_pct=22,drift_resource_pct=31,mfa_coverage_pct=64,crit_vuln_mttr_days=74,dr_test_age_days=900,iac_managed_pct=12,guardrail_compliance_pct=52,quota_headroom_min_pct=8,mttd_hours=200)),
 "sample-enterprise": dict(org="Sample Global Enterprise (synthetic)", sector="enterprise",
   cur=dict(STR=4,ORG=3,GOV=3,FIN=3,PLT=4,SEC=3,OPS=3), tgt=dict(STR=5,ORG=4,GOV=4,FIN=5,PLT=5,SEC=4,OPS=4),
   cur_o={"STR-04":3,"ORG-04":2,"GOV-05":2,"PLT-03":4,"PLT-05":4,"OPS-05":2,"SEC-06":2,"FIN-02":2,"PLT-02":4},
   tgt_o={"GOV-05":4,"SEC-06":4,"STR-04":5},
   metrics=dict(tag_coverage_pct=84,drift_resource_pct=9,mfa_coverage_pct=94,crit_vuln_mttr_days=11,dr_test_age_days=130,iac_managed_pct=79,guardrail_compliance_pct=90,quota_headroom_min_pct=16,mttd_hours=9)),
}
for slug, s in samples.items():
    scores = {}
    for i in ids:
        d = i[:3]
        cur = s["cur_o"].get(i, s["cur"][d]); tgt = max(cur, s["tgt_o"].get(i, s["tgt"][d]))
        scores[i] = {"current": cur, "target": tgt}
    (D/"assessments"/f"{slug}.json").write_text(json.dumps(
        {"org": s["org"], "slug": slug, "sector": s["sector"], "synthetic": True,
         "scale": "0 none, 1 ad hoc, 2 repeatable, 3 defined, 4 managed, 5 optimizing", "scores": scores}, indent=2) + "\n")
    (D/"evidence"/f"{slug}.metrics.json").write_text(json.dumps({"collected_by": "synthetic-fixture", "metrics": s["metrics"]}, indent=2) + "\n")
print("ok")
