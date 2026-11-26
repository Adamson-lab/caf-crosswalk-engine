import argparse, json, sys
from .loader import Model
from .validate import validate, coverage, uncovered_by_all
from .scoring import build as score
from .roadmap import plan, exec_load
from .evidence import variance_findings
from . import build as B, report as R


def main(argv=None):
    ap = argparse.ArgumentParser(prog="caf_crosswalk", description="Azure CAF / AWS CAF / Google CAF crosswalk engine")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate", help="structural validation (CI gate)")
    sub.add_parser("coverage", help="coverage of the unified spine per framework")
    for n in ("score", "roadmap", "findings"):
        p = sub.add_parser(n); p.add_argument("assessment")
    sub.add_parser("diagrams", help="regenerate every SVG, scorecard and roadmap")
    sub.add_parser("docs", help="regenerate docs/CROSSWALK.md")
    sub.add_parser("report", help="build HTML reports")
    s = sub.add_parser("serve"); s.add_argument("--host", default="127.0.0.1"); s.add_argument("--port", type=int, default=8080)
    a = ap.parse_args(argv); m = Model()
    if a.cmd == "validate":
        errs, warns = validate(m)
        for w in warns: print("WARN ", w)
        for x in errs: print("ERROR", x)
        print(f"{len(m.caps)} capabilities, {sum(len(m.elements[f]) for f in m.elements)} framework elements, {len(errs)} errors, {len(warns)} warnings")
        return 1 if errs else 0
    if a.cmd == "coverage":
        print(json.dumps({"coverage": coverage(m), "regulatory_extensions": uncovered_by_all(m)}, indent=2)); return 0
    if a.cmd in ("score", "roadmap", "findings"):
        sc = score(m, a.assessment)
        if a.cmd == "score": print(json.dumps({k: sc[k] for k in ("org", "sector", "readiness_index", "evidence_ratio", "domains", "groups")}, indent=2))
        elif a.cmd == "roadmap":
            rm = plan(m, sc)
            for i in rm["items"]: print(f"W{i['wave']} Q{i['start_q']:>2}-{i['end_q']:<2} {i['id']} L{i['current']}->L{i['target']} prio {i['priority']:<5} A={m.raci['assignments'][i['id']]['A']:<4} {i['name']}" + ("  [GATE: " + ",".join(i['gated_by']) + "]" if i["gated_by"] else ""))
        else:
            for c, s_, e_ in variance_findings(sc["capabilities"]): print(f"{c}: self-assessed {s_}, evidence {e_}: overstated by {s_-e_}")
        return 0
    if a.cmd == "diagrams": made, summ = B.all(m); print(json.dumps(summ, indent=2)); return 0
    if a.cmd == "docs":
        from .loader import ROOT; B.write(ROOT / "docs/CROSSWALK.md", B.crosswalk_md(m)); return 0
    if a.cmd == "report": R.build_all(m); return 0
    if a.cmd == "serve":
        from .api import serve; serve(a.host, a.port); return 0


if __name__ == "__main__": sys.exit(main())
