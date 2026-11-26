"""Self-contained HTML board report: scorecards, findings, roadmap table and the generated diagrams inline."""
import pathlib
from html import escape as e
from .loader import Model, ROOT, FRAMEWORKS
from .scoring import build as score
from .roadmap import plan, exec_load
from .evidence import variance_findings
from .validate import coverage, uncovered_by_all
from . import diagrams as D

CSS = """body{font:15px/1.55 Inter,Segoe UI,Arial,sans-serif;color:#0f172a;background:#f8fafc;margin:0}main{max-width:1180px;margin:0 auto;padding:32px 24px 80px}
h1{font-size:28px;margin:0 0 4px}h2{margin:40px 0 8px;font-size:20px;border-bottom:2px solid #e2e8f0;padding-bottom:6px}.sub{color:#64748b}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:20px 0}.kpi{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px}.kpi b{display:block;font-size:26px}
table{border-collapse:collapse;width:100%;background:#fff;font-size:13px}th,td{border:1px solid #e2e8f0;padding:6px 8px;text-align:left}th{background:#f1f5f9}
.warn{background:#fef2f2;border:1px solid #fecaca;border-radius:10px;padding:10px 14px;margin:10px 0}.fig{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:8px;margin:14px 0;overflow-x:auto}
.syn{background:#fffbeb;border:1px solid #fcd34d;border-radius:10px;padding:8px 12px}"""


def render(slug, m=None):
    m = m or Model(); sc = score(m, slug); rm = plan(m, sc); load = exec_load(m, rm); mt = m.metrics(slug)
    var = variance_findings(sc["capabilities"]); cov = coverage(m)
    top = sorted(rm["items"], key=lambda i: -i["priority"])[:10]
    h = [f"<!doctype html><meta charset=utf-8><title>{e(sc['org'])} · CAF crosswalk</title><style>{CSS}</style><main>",
         f"<h1>{e(sc['org'])}</h1><div class=sub>Cloud adoption maturity across Azure CAF, AWS CAF and Google CAF · sector profile: {e(sc['sector'])}</div>"]
    if sc["synthetic"]: h.append("<p class=syn><b>Synthetic data.</b> This assessment is a fixture for demonstration. It describes no real institution.</p>")
    h.append(f"<div class=kpis><div class=kpi><b>{sc['readiness_index']['current']} → {sc['readiness_index']['target']}</b>sector-weighted readiness (0-5)</div>"
             f"<div class=kpi><b>{round(sc['evidence_ratio']*100)}%</b>of scores backed by telemetry</div>"
             f"<div class=kpi><b>{rm['waves']} waves / {rm['quarters']} quarters</b>dependency-aware programme</div>"
             f"<div class=kpi><b>{len(var)}</b>capabilities where attestation exceeds evidence by 2+</div></div>")
    if var:
        h.append("<div class=warn><b>Attestation findings.</b> " + "; ".join(f"{c} self-assessed {a}, evidence says {b}" for c, a, b in var) + ".</div>")
    h.append("<h2>One assessment, three framework views</h2>")
    for fw in FRAMEWORKS:
        h.append(f"<h3>{e(m.frameworks[fw]['name'])} <small class=sub>(spine coverage {cov[fw]['coverage_pct']}%)</small></h3><table><tr><th>{m.frameworks[fw]['group_label']}</th><th>Current</th><th>Target</th></tr>")
        h += [f"<tr><td>{e(g['label'])}</td><td>{g['current']}</td><td>{g['target']}</td></tr>" for g in sc["groups"][fw].values()]
        h.append("</table>")
    h.append("<h2>Top priorities</h2><table><tr><th>Capability</th><th>Level</th><th>Wave</th><th>Quarters</th><th>Accountable</th><th>Evidence</th><th>Flags</th></tr>")
    for i in top:
        fl = ("maturity gate: " + ", ".join(i["gated_by"])) if i["gated_by"] else ""
        h.append(f"<tr><td><b>{i['id']}</b> {e(i['name'])}</td><td>L{i['current']}→L{i['target']}</td><td>{i['wave']}</td><td>Q{i['start_q']}-Q{i['end_q']}</td>"
                 f"<td>{m.raci['assignments'][i['id']]['A']}</td><td>{i['source']}</td><td>{e(fl)}</td></tr>")
    h.append("</table>")
    h.append(f"<h2>Gaps no vendor framework covers</h2><p>{e(', '.join(uncovered_by_all(m)))}: regulation-driven extensions to the spine (concentration risk, exit strategy). "
             f"Native gaps per framework: " + "; ".join(f"{m.frameworks[f]['short']} {len(cov[f]['gaps'])}" for f in FRAMEWORKS) + ".</p>")
    figs = [("Four lenses", D.radars(m, sc)), ("Dependency waves", D.dag(m, sc, rm)), ("Roadmap", D.gantt(m, sc, rm)), ("Priority gaps", D.gaps(m, sc, rm)),
            ("Attestation vs evidence", D.evidence_dumbbell(m, sc, mt)), ("Executive load", D.exec_load_chart(m, rm, load, sc)),
            ("Crosswalk flow", D.sankey(m)), ("Crosswalk matrix", D.matrix(m)), ("Executive accountability", D.raci(m)), ("System architecture", D.architecture(m))]
    for t, svg in figs: h.append(f"<h2>{t}</h2><div class=fig>{svg}</div>")
    return "".join(h) + "</main>"


def build_all(m=None, out=None):
    m = m or Model(); out = pathlib.Path(out or ROOT) / "out"
    for slug in m.assessment_slugs():
        p = out / slug / "report.html"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(render(slug, m))
