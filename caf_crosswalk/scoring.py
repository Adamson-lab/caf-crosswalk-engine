from statistics import mean
from .loader import FRAMEWORKS
from .evidence import resolve


def build(m, slug=None, assessment=None, metrics=None):
    a = assessment or m.assessment(slug)
    mt = metrics if metrics is not None else (m.metrics(a.get("slug", slug)) if (slug or a.get("slug")) else {})
    res = resolve(m, a, mt)
    sector = a["sector"]
    elems, groups = {}, {}
    for fw in FRAMEWORKS:
        idx = m.reverse_index(fw)
        elems[fw] = {}
        for eid, links in idx.items():
            wsum = sum(w for _, w in links)
            cur = sum(res[c]["current"] * w for c, w in links) / wsum
            tgt = sum(res[c]["target"] * w for c, w in links) / wsum
            direct = any(w == 1.0 for _, w in links)
            elems[fw][eid] = {"name": m.elements[fw][eid]["name"], "group": m.elements[fw][eid]["group"],
                              "current": round(cur, 2), "target": round(tgt, 2), "direct": direct,
                              "caps": [c for c, _ in links]}
        groups[fw] = {}
        for g, label in m.frameworks[fw]["groups"].items():
            es = [e for e in elems[fw].values() if e["group"] == g]
            groups[fw][g] = {"label": label, "current": round(mean(e["current"] for e in es), 2),
                             "target": round(mean(e["target"] for e in es), 2), "n": len(es)}
    dom = {}
    for d, label in m.domains.items():
        cs = [c for c in m.caps if m.caps[c]["domain"] == d]
        dom[d] = {"label": label, "current": round(mean(res[c]["current"] for c in cs), 2),
                  "target": round(mean(res[c]["target"] for c in cs), 2), "n": len(cs)}
    wts = {c: m.weight(sector, c) for c in m.caps}
    wsum = sum(wts.values())
    index = {"current": round(sum(res[c]["current"] * wts[c] for c in m.caps) / wsum, 2),
             "target": round(sum(res[c]["target"] * wts[c] for c in m.caps) / wsum, 2)}
    ev_n = sum(1 for r in res.values() if r["source"] == "evidence")
    return {"org": a["org"], "slug": a.get("slug", slug), "sector": sector, "synthetic": a.get("synthetic", False),
            "capabilities": res, "weights": wts, "elements": elems, "groups": groups, "domains": dom,
            "readiness_index": index, "evidence_ratio": round(ev_n / len(m.caps), 3), "evidence_n": ev_n}
