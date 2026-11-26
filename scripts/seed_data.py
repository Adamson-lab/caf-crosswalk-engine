"""Regenerates the curated JSON datasets in data/. The JSON files are the source of truth
once committed; this script exists so the curation is reviewable as one diff."""
import json, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"

def dump(path, obj):
    p = D / path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")

# ---------------------------------------------------------------- frameworks
azure = {
 "id": "azure", "name": "Microsoft Cloud Adoption Framework for Azure", "short": "Azure CAF",
 "source": "https://learn.microsoft.com/azure/cloud-adoption-framework/",
 "group_label": "Methodology", "last_reviewed": None,
 "note": "Elements are a curated decomposition of the published methodologies (Strategy, Plan, Ready, Adopt, Govern, Secure, Manage). Verify against the source before external publication.",
 "groups": {"strategy": "Strategy", "plan": "Plan", "ready": "Ready", "adopt": "Adopt", "govern": "Govern", "secure": "Secure", "manage": "Manage"},
 "elements": [
  ["strategy.motivations","Define motivations"],
  ["strategy.outcomes","Document business outcomes"],
  ["strategy.business-justification","Develop business justification"],
  ["plan.digital-estate","Understand the digital estate"],
  ["plan.organizational-alignment","Align organization"],
  ["plan.skills-readiness","Skills readiness plan"],
  ["plan.adoption-plan","Cloud adoption plan"],
  ["ready.operating-model","Cloud operating model and team structure"],
  ["ready.landing-zone","Landing zone"],
  ["adopt.migrate","Migrate"],
  ["adopt.innovate","Innovate and modernize"],
  ["govern.benchmark-and-foundation","Governance benchmark and foundation"],
  ["govern.cost-management","Cost management discipline"],
  ["govern.security-baseline","Security baseline discipline"],
  ["govern.resource-consistency","Resource consistency discipline"],
  ["govern.identity-baseline","Identity baseline discipline"],
  ["govern.deployment-acceleration","Deployment acceleration discipline"],
  ["secure.zero-trust","Security strategy and Zero Trust"],
  ["secure.protect-data","Protect data and assets"],
  ["secure.detect-respond","Detect and respond"],
  ["manage.operations-baseline","Operations baseline"],
  ["manage.business-commitments","Business commitments (SLA, continuity)"],
  ["manage.platform-operations","Platform operations"],
  ["manage.workload-operations","Workload operations"],
 ]}
aws_raw = {
 "business": ("Business", ["Strategy management","Portfolio management","Innovation management","Product management","Strategic partnership","Data monetization","Business insights","Data science"]),
 "people": ("People", ["Culture evolution","Transformational leadership","Cloud fluency","Workforce transformation","Change acceleration","Organization design"]),
 "governance": ("Governance", ["Program and project management","Benefits management","Risk management","Cloud financial management","Application portfolio management","Data governance","Data curation"]),
 "platform": ("Platform", ["Platform architecture","Data architecture","Platform engineering","Data engineering","Provisioning and orchestration","Modern application development","Continuous integration and continuous delivery"]),
 "security": ("Security", ["Security governance","Security assurance","Identity and access management","Threat detection","Vulnerability management","Infrastructure protection","Data protection","Application security","Incident response"]),
 "operations": ("Operations", ["Observability","Event management","Incident and problem management","Change and release management","Performance and capacity management","Configuration management","Patch management","Availability and continuity management","Application management"]),
}
slug = lambda s: s.lower().replace(" ", "-")
aws = {
 "id": "aws", "name": "AWS Cloud Adoption Framework", "short": "AWS CAF",
 "source": "https://aws.amazon.com/cloud-adoption-framework/",
 "group_label": "Perspective", "last_reviewed": None,
 "note": "Six perspectives and their capabilities as recorded by the curator; AWS revises the capability list between versions. Verify against the source.",
 "dimensions": {"phases": ["Envision","Align","Launch","Scale"], "transformation_domains": ["Technology","Process","Organization","Product"]},
 "groups": {k: v[0] for k, v in aws_raw.items()},
 "elements": [[f"{k}.{slug(c)}", c] for k, (_, caps) in aws_raw.items() for c in caps],
}
gcp = {
 "id": "gcp", "name": "Google Cloud Adoption Framework", "short": "Google CAF",
 "source": "https://cloud.google.com/adoption-framework",
 "group_label": "Theme", "last_reviewed": None,
 "note": "Google structures adoption as four themes (Learn, Lead, Scale, Secure) assessed across Tactical, Strategic and Transformational maturity phases. The sub-topics below are the curator's decomposition of each theme, not Google's official taxonomy.",
 "dimensions": {"maturity_phases": ["Tactical","Strategic","Transformational"]},
 "groups": {"learn": "Learn", "lead": "Lead", "scale": "Scale", "secure": "Secure"},
 "elements": [
  ["learn.skills-programs","Skills and training programs"],
  ["learn.partner-ecosystem","Partner ecosystem"],
  ["learn.hands-on-experimentation","Hands-on experimentation"],
  ["lead.executive-sponsorship","Executive sponsorship and mandate"],
  ["lead.cross-functional-teams","Cross-functional teams"],
  ["lead.team-autonomy","Team autonomy and self-service"],
  ["scale.automation-iac","Automation and infrastructure as code"],
  ["scale.managed-services","Managed, cloud-native services"],
  ["scale.reliability-sre","Reliability engineering"],
  ["scale.cost-optimization","Cost optimization"],
  ["secure.identity-least-privilege","Identity and least privilege"],
  ["secure.data-protection","Data protection"],
  ["secure.posture-detection-response","Posture, detection and response"],
 ]}
for fw in (azure, aws, gcp):
    fw["elements"] = [{"id": f"{fw['id']}.{i}", "name": n, "group": i.split(".")[0]} for i, n in fw["elements"]]
    dump(f"frameworks/{fw['id']}_caf.json", fw)

# ---------------------------------------------------------------- UCM
domains = {"STR":"Strategy & Value","ORG":"Organization & People","GOV":"Governance & Risk","FIN":"Financial Management",
           "PLT":"Platform & Engineering","SEC":"Security","OPS":"Operations & Resilience"}
# id, name, deps, origin, azure(full,partial), aws(full,partial), gcp(full,partial)
U = [
 ("STR-01","Business case and outcomes",[],"framework",(["strategy.motivations","strategy.outcomes","strategy.business-justification"],[]),(["business.strategy-management"],[]),([],["lead.executive-sponsorship"])),
 ("STR-02","Portfolio rationalization and migration strategy",["STR-01"],"framework",(["plan.digital-estate","plan.adoption-plan"],[]),(["business.portfolio-management","governance.application-portfolio-management"],[]),([],[])),
 ("STR-03","Innovation and product management",["STR-01"],"framework",(["adopt.innovate"],[]),(["business.innovation-management","business.product-management"],[]),([],["learn.hands-on-experimentation"])),
 ("STR-04","Data and AI value realization",["STR-01","PLT-04"],"framework",([],[]),(["business.data-monetization","business.business-insights","business.data-science"],[]),([],[])),
 ("ORG-01","Executive sponsorship and transformational leadership",[],"framework",([],["plan.organizational-alignment"]),(["people.transformational-leadership"],[]),(["lead.executive-sponsorship"],[])),
 ("ORG-02","Cloud operating model and organization design",["ORG-01"],"framework",(["ready.operating-model","plan.organizational-alignment"],[]),(["people.organization-design"],[]),(["lead.cross-functional-teams"],["lead.team-autonomy"])),
 ("ORG-03","Skills and cloud fluency",["ORG-01"],"framework",(["plan.skills-readiness"],[]),(["people.cloud-fluency","people.workforce-transformation"],[]),(["learn.skills-programs"],[])),
 ("ORG-04","Change management and culture",["ORG-01"],"framework",([],["plan.organizational-alignment"]),(["people.culture-evolution","people.change-acceleration"],[]),([],["lead.team-autonomy"])),
 ("ORG-05","Partner and vendor strategy",["STR-01"],"framework",([],[]),(["business.strategic-partnership"],[]),(["learn.partner-ecosystem"],[])),
 ("GOV-01","Cloud governance and policy framework",["ORG-01"],"framework",(["govern.benchmark-and-foundation","govern.resource-consistency"],[]),([],["platform.platform-architecture"]),([],[])),
 ("GOV-02","Risk and compliance management",["GOV-01"],"framework",([],["govern.benchmark-and-foundation","govern.security-baseline"]),(["governance.risk-management","security.security-assurance"],[]),([],["secure.posture-detection-response"])),
 ("GOV-03","Program and benefits management",["STR-01"],"framework",([],["plan.adoption-plan"]),(["governance.program-and-project-management","governance.benefits-management"],[]),([],[])),
 ("GOV-04","Data governance and curation",["GOV-01"],"framework",([],[]),(["governance.data-governance","governance.data-curation"],[]),([],["secure.data-protection"])),
 ("GOV-05","Third-party concentration risk and exit strategy",["GOV-02","ORG-05"],"regulatory-extension",([],[]),([],[]),([],[])),
 ("FIN-01","Cloud financial management (FinOps)",["GOV-01"],"framework",(["govern.cost-management"],["manage.business-commitments"]),(["governance.cloud-financial-management"],[]),(["scale.cost-optimization"],[])),
 ("FIN-02","Cost allocation, tagging and showback",["PLT-01"],"framework",([],["govern.resource-consistency","govern.cost-management"]),([],["governance.cloud-financial-management"]),([],["scale.cost-optimization"])),
 ("PLT-01","Landing zone and platform architecture",["GOV-01","SEC-01"],"framework",(["ready.landing-zone"],[]),(["platform.platform-architecture"],[]),([],["scale.automation-iac"])),
 ("PLT-02","Network and connectivity foundation",["PLT-01"],"framework",([],["ready.landing-zone"]),([],["platform.platform-architecture"]),([],[])),
 ("PLT-03","Provisioning, IaC and account vending",["PLT-01"],"framework",(["govern.deployment-acceleration"],[]),(["platform.provisioning-and-orchestration","platform.platform-engineering"],[]),(["scale.automation-iac"],[])),
 ("PLT-04","Data platform and engineering",["PLT-01","GOV-04"],"framework",([],["adopt.innovate"]),(["platform.data-architecture","platform.data-engineering"],[]),([],[])),
 ("PLT-05","CI/CD and modern application development",["PLT-03"],"framework",([],["adopt.innovate"]),(["platform.modern-application-development","platform.continuous-integration-and-continuous-delivery"],[]),([],["scale.managed-services"])),
 ("PLT-06","Migration and modernization factory",["PLT-01","STR-02"],"framework",(["adopt.migrate"],[]),([],["platform.modern-application-development"]),([],["scale.managed-services"])),
 ("SEC-01","Security governance and architecture",["GOV-01"],"framework",(["secure.zero-trust"],[]),(["security.security-governance"],[]),([],["secure.identity-least-privilege"])),
 ("SEC-02","Identity and access management",["SEC-01"],"framework",(["govern.identity-baseline"],[]),(["security.identity-and-access-management"],[]),(["secure.identity-least-privilege"],[])),
 ("SEC-03","Data protection and key management",["SEC-01"],"framework",(["secure.protect-data"],[]),(["security.data-protection"],[]),(["secure.data-protection"],[])),
 ("SEC-04","Threat detection and incident response",["SEC-02"],"framework",(["secure.detect-respond"],[]),(["security.threat-detection","security.incident-response"],[]),(["secure.posture-detection-response"],[])),
 ("SEC-05","Vulnerability and posture management",["SEC-01"],"framework",(["govern.security-baseline"],[]),(["security.vulnerability-management","security.infrastructure-protection"],[]),([],["secure.posture-detection-response"])),
 ("SEC-06","Application and supply-chain security",["PLT-05"],"framework",([],["secure.zero-trust"]),(["security.application-security"],[]),([],[])),
 ("OPS-01","Observability and event management",["PLT-01"],"framework",(["manage.operations-baseline"],[]),(["operations.observability","operations.event-management"],[]),([],["scale.reliability-sre"])),
 ("OPS-02","Incident, problem and change management",["OPS-01"],"framework",([],["manage.platform-operations"]),(["operations.incident-and-problem-management","operations.change-and-release-management"],[]),([],["scale.reliability-sre"])),
 ("OPS-03","Resilience, disaster recovery and continuity",["PLT-01"],"framework",(["manage.business-commitments"],[]),(["operations.availability-and-continuity-management"],[]),(["scale.reliability-sre"],[])),
 ("OPS-04","Configuration, patch and drift management",["PLT-03"],"framework",(["manage.platform-operations"],[]),(["operations.configuration-management","operations.patch-management"],[]),([],["scale.automation-iac"])),
 ("OPS-05","Performance, capacity and quota management",["OPS-01"],"framework",(["manage.workload-operations"],[]),(["operations.performance-and-capacity-management","operations.application-management"],[]),([],["scale.managed-services"])),
]
caps = []
for cid, name, deps, origin, az, aw, gc in U:
    maps = {}
    for fw, (full, part) in zip(("azure","aws","gcp"), (az, aw, gc)):
        maps[fw] = {"full": [f"{fw}.{x}" for x in full], "partial": [f"{fw}.{x}" for x in part]}
    caps.append({"id": cid, "name": name, "domain": cid[:3], "deps": deps, "origin": origin, "maps": maps})
dump("ucm.json", {"version": "1.0.0",
  "description": "Unified Capability Model: the neutral spine that the three vendor frameworks are mapped onto. Mapping strength: full = element substantially covers the capability; partial = element touches it.",
  "domains": domains, "capabilities": caps})

# ---------------------------------------------------------------- RACI (default, override per organisation)
R = """STR-01 CEO CIO CFO,CTO CRO
STR-02 CIO CTO COO,CFO CEO
STR-03 CTO CIO CEO CFO
STR-04 CDO CTO CFO,CRO CEO
ORG-01 CEO CIO CHRO CFO
ORG-02 CIO CTO,CHRO COO CEO
ORG-03 CHRO CIO,CTO COO CEO
ORG-04 CHRO CIO COO CEO
ORG-05 COO CIO CFO,CRO CEO
GOV-01 CIO CTO,CISO CRO,CFO CEO
GOV-02 CRO CISO,CIO CDO CEO
GOV-03 COO CIO CFO CEO
GOV-04 CDO CTO CRO,CISO CIO
GOV-05 CRO COO,CIO CFO,CISO CEO
FIN-01 CFO CIO,CTO COO CEO
FIN-02 CFO CTO CIO COO
PLT-01 CTO CIO,CISO CRO CFO
PLT-02 CTO CISO CIO COO
PLT-03 CTO CIO CISO COO
PLT-04 CDO CTO CISO CIO
PLT-05 CTO CIO CISO COO
PLT-06 CIO CTO,COO CFO CEO
SEC-01 CISO CTO CRO,CIO CEO
SEC-02 CISO CTO CHRO,CIO CRO
SEC-03 CISO CTO,CDO CRO CIO
SEC-04 CISO COO CRO,CIO CEO
SEC-05 CISO CTO CIO CRO
SEC-06 CISO CTO CIO CRO
OPS-01 COO CTO CISO CIO
OPS-02 COO CTO,CIO CISO CRO
OPS-03 COO CTO,CIO CRO CEO
OPS-04 COO CTO CISO CIO
OPS-05 COO CTO CFO CIO"""
raci = {}
for line in R.splitlines():
    cid, a, r, c, i = line.split()
    raci[cid] = {"A": a, "R": r.split(","), "C": c.split(","), "I": i.split(",")}
dump("raci.json", {"roles": ["CEO","CIO","CTO","CISO","CFO","CRO","CHRO","CDO","COO"],
  "note": "Default executive RACI. One Accountable per capability. Override per organisation; the validator enforces the one-A rule.",
  "max_accountable_per_role": 8, "assignments": raci})

# ---------------------------------------------------------------- sector profiles (importance weights, default 1.0)
dump("profiles.json", {"default": 1.0, "profiles": {
 "bank": {"label": "Bank / financial institution", "weights": {"GOV-02":2.0,"GOV-05":2.0,"SEC-01":1.6,"SEC-02":1.6,"SEC-03":1.6,"SEC-04":1.8,"SEC-05":1.4,"OPS-03":2.0,"OPS-02":1.4,"FIN-01":1.2,"PLT-01":1.4,"OPS-04":1.3}},
 "federal": {"label": "Federal / government agency", "weights": {"GOV-01":1.6,"GOV-02":2.0,"GOV-04":1.5,"SEC-01":1.8,"SEC-02":1.8,"SEC-03":1.6,"SEC-04":1.8,"SEC-05":1.8,"OPS-04":1.5,"OPS-03":1.5,"GOV-03":1.3,"ORG-03":1.3}},
 "parastatal": {"label": "Parastatal / state-owned enterprise", "weights": {"FIN-01":1.8,"FIN-02":1.5,"GOV-03":1.8,"ORG-03":1.8,"ORG-04":1.5,"ORG-05":1.5,"GOV-01":1.4,"STR-02":1.4,"OPS-01":1.3,"SEC-02":1.3}},
 "enterprise": {"label": "Fortune-class global enterprise", "weights": {"STR-02":1.4,"STR-04":1.4,"PLT-03":1.4,"PLT-05":1.3,"FIN-01":1.5,"ORG-02":1.4,"GOV-05":1.3,"OPS-05":1.2}}}})

# ---------------------------------------------------------------- evidence rules (metric -> maturity 0..5)
dump("evidence/rules.json", {"description": "Converts exported cloud metrics into maturity levels for machine-measurable capabilities. direction=higher: level = highest score whose bound <= value. direction=lower: level = highest score whose bound >= value.",
 "rules": {
  "FIN-02": {"metric":"tag_coverage_pct","direction":"higher","unit":"% resources carrying mandatory cost tags","thresholds":[[0,0],[50,1],[70,2],[85,3],[95,4],[99,5]]},
  "OPS-04": {"metric":"drift_resource_pct","direction":"lower","unit":"% resources drifted from IaC state","thresholds":[[100,0],[25,1],[15,2],[8,3],[3,4],[1,5]]},
  "SEC-02": {"metric":"mfa_coverage_pct","direction":"higher","unit":"% human identities with phishing-resistant or standard MFA","thresholds":[[0,0],[60,1],[80,2],[92,3],[98,4],[100,5]]},
  "SEC-05": {"metric":"crit_vuln_mttr_days","direction":"lower","unit":"mean days to remediate critical vulnerabilities","thresholds":[[365,0],[60,1],[30,2],[15,3],[7,4],[3,5]]},
  "OPS-03": {"metric":"dr_test_age_days","direction":"lower","unit":"days since last successful DR test of tier-1 workloads","thresholds":[[10000,0],[540,1],[365,2],[180,3],[90,4],[30,5]]},
  "PLT-03": {"metric":"iac_managed_pct","direction":"higher","unit":"% resources under IaC management","thresholds":[[0,0],[20,1],[40,2],[65,3],[85,4],[95,5]]},
  "PLT-01": {"metric":"guardrail_compliance_pct","direction":"higher","unit":"% accounts/subscriptions/projects compliant with baseline guardrails","thresholds":[[0,0],[60,1],[75,2],[88,3],[95,4],[99,5]]},
  "OPS-05": {"metric":"quota_headroom_min_pct","direction":"higher","unit":"minimum quota headroom % across tier-1 services","thresholds":[[0,0],[5,1],[10,2],[20,3],[30,4],[40,5]]},
  "SEC-04": {"metric":"mttd_hours","direction":"lower","unit":"mean hours to detect a confirmed security event","thresholds":[[720,0],[168,1],[72,2],[24,3],[4,4],[1,5]]}}})
print("seeded")
