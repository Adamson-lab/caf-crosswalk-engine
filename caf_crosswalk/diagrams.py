"""All diagrams are generated from the data model, never hand-drawn: change the data, re-run, diagrams follow."""
import math
from collections import defaultdict
from .loader import FRAMEWORKS
from .svg import (Canvas, FW_COLOR, FW_LABEL, DOMAIN_COLOR, INK, MUTED, GRID, esc, mat, trunc, polar)
from .validate import coverage


# ------------------------------------------------------------------ static diagrams
def sankey(m):
    """Framework groups -> UCM domains. Ribbon thickness = number of mappings (partial counts half)."""
    flow = defaultdict(float)
    left = []
    for fw in FRAMEWORKS:
        for g, label in m.frameworks[fw]["groups"].items(): left.append((fw, g, label))
    for cid, c in m.caps.items():
        for fw in FRAMEWORKS:
            for strength, w in (("full", 1.0), ("partial", 0.5)):
                for e in c["maps"][fw][strength]:
                    flow[(fw, m.elements[fw][e]["group"], c["domain"])] += w
    doms = list(m.domains)
    total = sum(flow.values())
    W, H, top, bot = 1280, 960, 100, 910
    cv = Canvas(W, H, "Crosswalk flow: three vendor frameworks onto one capability spine",
                "Ribbon thickness = mapping weight (full = 1, partial = 0.5). Left: vendor groups. Right: Unified Capability Model domains.")
    gap_l = 9
    scale = (bot - top - gap_l * (len(left) - 1)) / total
    lout = {(fw, g): sum(flow[(fw, g, d)] for d in doms) for fw, g, _ in left}
    rin = {d: sum(flow[(fw, g, d)] for fw, g, _ in left) for d in doms}
    gap_r = ((bot - top) - sum(rin.values()) * scale) / (len(doms) - 1)
    xl, xr, nw = 260, 1020, 16
    ly, y = {}, top
    for fw, g, label in left:
        ly[(fw, g)] = y; h = lout[(fw, g)] * scale
        cv.rect(xl, y, nw, h, FW_COLOR[fw]); 
        cv.text(xl - 10, y + h / 2 + 4, f"{FW_LABEL[fw].split()[0]} · {label}", 11.5, INK, "end", 600)
        y += h + gap_l
    ry, y = {}, top
    for d in doms:
        ry[d] = y; h = rin[d] * scale
        cv.rect(xr, y, nw, h, DOMAIN_COLOR[d])
        cv.text(xr + nw + 10, y + h / 2 - 2, m.domains[d], 13, INK, "start", 700)
        n = sum(1 for c in m.caps.values() if c["domain"] == d)
        cv.text(xr + nw + 10, y + h / 2 + 14, f"{n} capabilities · {rin[d]:.0f} weighted links", 10.5, MUTED)
        y += h + gap_r
    loff, roff = dict(ly), dict(ry)
    for fw, g, _ in left:
        for d in doms:
            f = flow[(fw, g, d)]
            if not f: continue
            t = f * scale; y0, y1 = loff[(fw, g)], roff[d]
            loff[(fw, g)] += t; roff[d] += t
            xm = (xl + nw + xr) / 2
            cv.path(f"M{xl+nw},{y0:.1f} C{xm},{y0:.1f} {xm},{y1:.1f} {xr},{y1:.1f} L{xr},{y1+t:.1f} "
                    f"C{xm},{y1+t:.1f} {xm},{y0+t:.1f} {xl+nw},{y0+t:.1f} Z", FW_COLOR[fw], op=0.42)
    cov = coverage(m)
    cv.text(28, H - 14, "  ·  ".join(f"{FW_LABEL[f]} coverage of the spine: {cov[f]['coverage_pct']}%" for f in FRAMEWORKS), 11.5, MUTED)
    return cv.render()


def matrix(m):
    cov = coverage(m)
    rowh, top = 21, 118
    W, H = 1130, top + rowh * len(m.caps) + 150
    cv = Canvas(W, H, "Crosswalk matrix: where each framework speaks, and where it is silent",
                "Solid = at least one full mapping · pale = partial only · hatched = native gap (framework has no concept) · F = full, P = partial element count")
    cv.hatch()
    cols = {"azure": 500, "aws": 670, "gcp": 840}; cw = 160
    for fw, x in cols.items():
        cv.rect(x, 84, cw - 6, 26, FW_COLOR[fw], rx=4); cv.text(x + cw / 2 - 3, 102, FW_LABEL[fw], 13, "#fff", "middle", 700)
    cv.text(28, 102, "Unified capability", 12, MUTED, weight=700); cv.text(1012, 102, "Origin", 12, MUTED, weight=700)
    y = top; last = None
    for cid, c in m.caps.items():
        if last and c["domain"] != last: cv.line(28, y - 1, W - 28, y - 1, "#CBD5E1", 1)
        last = c["domain"]
        cv.rect(28, y + 2, 5, rowh - 4, DOMAIN_COLOR[c["domain"]])
        cv.text(42, y + 15, cid, 11, INK, weight=700); cv.text(100, y + 15, trunc(c["name"], 52), 11, INK)
        for fw, x in cols.items():
            mp = c["maps"][fw]; nf, np_ = len(mp["full"]), len(mp["partial"])
            if nf: cv.rect(x, y + 2, cw - 6, rowh - 4, FW_COLOR[fw], rx=3, op=0.85); fill = "#fff"
            elif np_: cv.rect(x, y + 2, cw - 6, rowh - 4, FW_COLOR[fw], rx=3, op=0.28); fill = INK
            else: cv.rect(x, y + 2, cw - 6, rowh - 4, "url(#hatch)", "#DC2626", 0.8, 3); fill = "#991B1B"
            label = "native gap" if not (nf or np_) else f"F×{nf}  P×{np_}"
            cv.text(x + (cw - 6) / 2, y + 15, label, 10.5, fill, "middle", 600)
        if c["origin"] != "framework":
            cv.rect(1008, y + 3, 96, rowh - 6, "#FEF3C7", "#D97706", 1, 8); cv.text(1056, y + 15, "regulatory", 10, "#92400E", "middle", 700)
        y += rowh
    y += 22
    for fw, x in cols.items():
        c = cov[fw]; cv.text(x, y, f"{c['coverage_pct']}% coverage", 14, FW_COLOR[fw], weight=700)
        cv.text(x, y + 18, f"{c['full']} full · {c['partial']} partial · {c['none']} gaps", 10.5, MUTED)
        cv.rect(x, y + 28, cw - 6, 8, GRID, rx=4); cv.rect(x, y + 28, (cw - 6) * c["coverage_pct"] / 100, 8, FW_COLOR[fw], rx=4)
    cv.text(28, y + 8, "Coverage of the 33-capability spine", 12.5, INK, weight=700)
    cv.text(28, y + 62, "Gaps are findings, not defects: they show where one vendor's framework alone leaves an executive blind.", 11, MUTED)
    return cv.render()


def raci(m):
    roles = m.raci["roles"]; rowh, top, cw = 21, 112, 62
    x0 = 400; W = x0 + cw * len(roles) + 60; H = top + rowh * len(m.caps) + 120
    cv = Canvas(W, H, "Executive accountability map (default RACI)", "One Accountable executive per capability. Override per organisation; the validator rejects 0 or 2+ Accountables.")
    for i, r in enumerate(roles): cv.text(x0 + i * cw + cw / 2, 100, r, 12, INK, "middle", 700)
    sty = {"A": ("#0F172A", "#fff"), "R": ("#2563EB", "#fff"), "C": ("#BFDBFE", INK), "I": ("#E2E8F0", MUTED)}
    y = top; last = None; load = {r: 0 for r in roles}
    for cid, c in m.caps.items():
        if last and c["domain"] != last: cv.line(28, y - 1, W - 28, y - 1, "#CBD5E1")
        last = c["domain"]; a = m.raci["assignments"][cid]
        cv.rect(28, y + 2, 5, rowh - 4, DOMAIN_COLOR[c["domain"]])
        cv.text(42, y + 15, cid, 11, INK, weight=700); cv.text(100, y + 15, trunc(c["name"], 48), 11)
        for i, r in enumerate(roles):
            k = "A" if a["A"] == r else "R" if r in a["R"] else "C" if r in a["C"] else "I" if r in a["I"] else None
            if a["A"] == r: load[r] += 1
            if k:
                bg, fg = sty[k]; cv.rect(x0 + i * cw + 3, y + 2, cw - 6, rowh - 4, bg, rx=3); cv.text(x0 + i * cw + cw / 2, y + 15, k, 11, fg, "middle", 700)
        y += rowh
    y += 30; cap = m.raci.get("max_accountable_per_role", 99)
    cv.text(28, y, "Accountable load (capabilities)", 12.5, INK, weight=700)
    for i, r in enumerate(roles):
        n = load[r]; bad = n > cap
        cv.rect(x0 + i * cw + 12, y - 12 - n * 5, cw - 24, n * 5, "#DC2626" if bad else "#0F172A", rx=2)
        cv.text(x0 + i * cw + cw / 2, y + 14, f"{n}", 12, "#DC2626" if bad else INK, "middle", 700)
    lx = 28
    for k, lab in (("A", "Accountable"), ("R", "Responsible"), ("C", "Consulted"), ("I", "Informed")):
        cv.rect(lx, H - 34, 20, 16, sty[k][0], rx=3); cv.text(lx + 10, H - 22, k, 10.5, sty[k][1], "middle", 700); cv.text(lx + 26, H - 21, lab, 11, MUTED); lx += 120
    return cv.render()


def architecture(m):
    W, H = 1400, 900
    cv = Canvas(W, H, "CAF Crosswalk Engine: reference architecture of the running system",
                "Evidence flows left to right through validation and reconciliation into one capability model, then out as three framework views and an executive roadmap.")
    cv.arrow_marker("a1", "#475569"); cv.arrow_marker("a2", "#DC2626")
    def box(x, y, w, h, title, lines=(), fill="#fff", stroke="#94A3B8", tc=INK, rx=10, sw=1.4):
        cv.rect(x, y, w, h, fill, stroke, sw, rx); cv.text(x + 14, y + 22, title, 12.5, tc, weight=700)
        for i, l in enumerate(lines): cv.text(x + 14, y + 40 + i * 15, l, 10.5, MUTED)
    def col(x, w, label):
        cv.rect(x, 82, w, 700, "#F1F5F9", "none", rx=14); cv.text(x + w / 2, 104, label, 12, MUTED, "middle", 700)
    col(24, 330, "1 · EVIDENCE AND INPUTS"); col(380, 300, "2 · CONTROLS"); col(706, 340, "3 · CORE"); col(1072, 304, "4 · OUTPUTS")
    # inputs
    cv.rect(40, 120, 298, 150, "#fff", "#94A3B8", 1.4, 10); cv.text(54, 142, "Cloud evidence collectors (run in each tenant)", 12, INK, weight=700)
    for i, (fw, l1, l2) in enumerate((("azure", "Azure", "Resource Graph · Policy · Defender"), ("aws", "AWS", "Config aggregator · Security Hub"), ("gcp", "Google Cloud", "Cloud Asset Inventory · SCC"))):
        yy = 154 + i * 36; cv.rect(54, yy, 270, 30, FW_COLOR[fw], rx=6, op=0.15); cv.rect(54, yy, 6, 30, FW_COLOR[fw], rx=3)
        cv.text(70, yy + 13, l1, 11.5, INK, weight=700); cv.text(70, yy + 26, l2, 10, MUTED)
    box(40, 296, 298, 74, "Metrics export (JSON)", ["9 machine-measurable signals: tagging, drift,", "MFA, vuln MTTR, DR age, IaC %, guardrails,", "quota headroom, MTTD"])
    box(40, 396, 298, 70, "Executive self-assessment", ["Workshop scores 0-5 for all 33 capabilities", "(current and target), one row per capability"])
    box(40, 492, 298, 84, "Vendor framework sources", ["azure_caf.json · aws_caf.json · gcp_caf.json", "Curated, versioned, each with a source URL", "and last_reviewed date"])
    box(40, 602, 298, 70, "Sector profiles and default RACI", ["Importance weights: bank, federal, parastatal,", "enterprise. One Accountable executive each."])
    box(40, 698, 298, 70, "Trust boundary", ["Engine holds no cloud credentials. Collectors", "export metrics; the engine only reads files."], "#FFFBEB", "#D97706", "#92400E")
    # controls
    box(396, 120, 268, 112, "CI gate: validate.py", ["Orphan vendor element → build fails", "Dependency cycle → build fails", "RACI without exactly one A → build fails", "Stale last_reviewed → warning"], "#FEF2F2", "#DC2626", "#991B1B")
    box(396, 262, 268, 96, "Evidence rules (evidence.py)", ["metric → maturity 0..5 by threshold", "Evidence overrides self-assessment", "Provenance kept on every score"])
    box(396, 388, 268, 96, "Attestation variance detector", ["self-assessed − evidence ≥ 2 levels", "→ finding: maturity likely overstated", "Reported to the Accountable executive"], "#FEF2F2", "#DC2626", "#991B1B")
    box(396, 514, 268, 110, "Provenance and review", ["Frameworks are versioned data, not code", "Mapping changes are reviewed as diffs", "Every output states evidence ratio:", "share of scores backed by telemetry"])
    # core
    cv.rect(722, 120, 308, 150, "#EEF2FF", "#4F46E5", 2, 12); cv.text(738, 144, "Unified Capability Model", 14, "#3730A3", weight=700)
    cv.text(738, 164, "33 capabilities · 7 domains · dependency DAG", 11, MUTED)
    for i, fw in enumerate(FRAMEWORKS):
        xx = 738 + i * 96; cv.rect(xx, 180, 88, 34, FW_COLOR[fw], rx=6, op=0.9); cv.text(xx + 44, 201, FW_LABEL[fw], 11, "#fff", "middle", 700)
    cv.text(738, 240, "full / partial mapping strength per element", 10.5, MUTED); cv.text(738, 256, "native gaps and regulatory extensions explicit", 10.5, MUTED)
    box(722, 300, 308, 96, "Scoring engine (scoring.py)", ["element score = weighted mean of mapped", "capability scores (full 1.0, partial 0.5)", "Aggregates to methodology / perspective / theme"])
    box(722, 426, 308, 110, "Roadmap planner (roadmap.py)", ["Longest-path waves over the dependency DAG", "Priority = gap × sector weight × unblock factor", "Maturity gates + capacity-limited quarter schedule"])
    box(722, 566, 308, 96, "Executive load (roadmap.py)", ["Capability-quarters per Accountable executive", "Flags span-of-control overload before it bites"])
    # outputs
    outs = [("Three framework scorecards", "One assessment, three vendor vocabularies"), ("Roadmap and Gantt", "Waves, gates, quarters, owners"), ("Diagrams (SVG)", "Generated from data on every build"),
            ("HTML report", "Board-ready, self-contained"), ("REST API", "/crosswalk /score /roadmap /health")]
    for i, (t, s) in enumerate(outs):
        box(1088, 120 + i * 100, 272, 82, t, [s], "#ECFDF5", "#059669", "#065F46")
    # consumers
    cv.rect(24, 800, 1352, 78, "#fff", "#94A3B8", 1.4, 12); cv.text(40, 824, "CONSUMERS AND DECISIONS", 11, MUTED, weight=700)
    cons = [("Board / CEO", "Is the programme worth its cost?"), ("CIO / CTO", "What do we build first, and why?"), ("CISO", "Where is attestation ahead of evidence?"), ("CFO", "Which capabilities fund the next wave?"), ("CRO / Audit", "Which gaps no vendor framework covers?")]
    for i, (t, s) in enumerate(cons):
        cv.text(40 + i * 266, 846, t, 12.5, INK, weight=700); cv.text(40 + i * 266, 863, s, 10.5, MUTED)
    # arrows
    A = "#475569"
    cv.line(338, 195, 396, 300, A, 1.6, marker="a1")
    cv.line(338, 333, 396, 322, A, 1.6, marker="a1")
    cv.line(338, 431, 396, 436, A, 1.6, marker="a1")
    cv.path("M338,534 L367,534 L367,190 L396,190", "none", A, 1.6, marker="a1")
    cv.line(664, 176, 722, 176, "#DC2626", 1.8, marker="a2")
    cv.line(664, 322, 722, 322, A, 1.6, marker="a1")
    cv.line(664, 436, 722, 372, A, 1.6, marker="a1")
    cv.line(876, 270, 876, 300, A, 1.6, marker="a1")
    cv.line(876, 396, 876, 426, A, 1.6, marker="a1")
    cv.line(876, 536, 876, 566, A, 1.6, marker="a1")
    for y in (348, 481, 614): cv.line(1030, y, 1059, y, "#059669", 1.4)
    cv.line(1059, 161, 1059, 614, "#059669", 1.4)
    for i in range(5): cv.line(1059, 161 + i * 100, 1088, 161 + i * 100, "#059669", 1.4, marker="a1")
    cv.line(1224, 606, 1224, 800, "#059669", 1.6, marker="a1")
    return cv.render()


def sector_weights(m):
    profs = list(m.profiles["profiles"]); rowh, top, x0, cw = 21, 112, 400, 120
    W, H = x0 + cw * len(profs) + 40, top + rowh * len(m.caps) + 60
    cv = Canvas(W, H, "Sector priority profiles: what each executive audience weights most", "Weight multiplies the maturity gap when ranking the roadmap. 1.0 = neutral. Tune per institution.")
    for i, p in enumerate(profs): cv.text(x0 + i * cw + cw / 2, 100, m.profiles["profiles"][p]["label"].split("/")[0].strip(), 12, INK, "middle", 700)
    y = top
    for cid, c in m.caps.items():
        cv.rect(28, y + 2, 5, rowh - 4, DOMAIN_COLOR[c["domain"]]); cv.text(42, y + 15, cid, 11, INK, weight=700); cv.text(100, y + 15, trunc(c["name"], 48), 11)
        for i, p in enumerate(profs):
            wv = m.weight(p, cid); t = (wv - 1) / 1.0
            cv.rect(x0 + i * cw + 3, y + 2, cw - 6, rowh - 4, f"rgb({int(241-t*200)},{int(245-t*180)},{int(249-t*60)})", rx=3)
            cv.text(x0 + i * cw + cw / 2, y + 15, f"{wv:.1f}", 10.5, "#fff" if t > 0.55 else INK, "middle", 600)
        y += rowh
    return cv.render()


PLURAL = {"Methodology": "methodologies", "Perspective": "perspectives", "Theme": "themes"}


# ------------------------------------------------------------------ per-assessment diagrams
def _radar(cv, cx, cy, r, labels, cur, tgt, title, color):
    n = len(labels)
    for ring in range(1, 6):
        pts = [polar(cx, cy, r * ring / 5, i, n)[:2] for i in range(n)]
        cv.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z", "none", GRID, 1)
    for i, lab in enumerate(labels):
        x, y, a = polar(cx, cy, r, i, n); cv.line(cx, cy, x, y, GRID)
        lx, ly, _ = polar(cx, cy, r + 16, i, n)
        anc = "middle" if abs(math.cos(a)) < 0.2 else ("start" if math.cos(a) > 0 else "end")
        cv.text(lx, ly + 4, lab, 10.5, INK, anc, 600)
    for ring in (1, 3, 5): cv.text(cx + 3, cy - r * ring / 5 + 3, str(ring), 8.5, MUTED)
    tp = [polar(cx, cy, r * v / 5, i, n)[:2] for i, v in enumerate(tgt)]
    cv.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in tp) + " Z", "none", "#475569", 1.6, dash="5 4")
    cp = [polar(cx, cy, r * v / 5, i, n)[:2] for i, v in enumerate(cur)]
    cv.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in cp) + " Z", color, color, 2, op=0.30)
    cv.path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in cp) + " Z", "none", color, 2.2)
    for x, y in cp: cv.circle(x, y, 3.2, color)
    cv.text(cx, cy - r - 38, title, 13.5, INK, "middle", 700)


def radars(m, sc):
    cv = Canvas(1000, 1000, f"{sc['org']}: one assessment, four lenses",
                "Solid = current maturity · dashed = target. Same underlying scores re-expressed in each vendor's vocabulary.")
    panels = [("Unified capability domains", list(sc["domains"].values()), "#4F46E5", 270, 280)]
    for fw, pos in zip(FRAMEWORKS, ((730, 280), (270, 730), (730, 730))):
        panels.append((f"{FW_LABEL[fw]} · {PLURAL[m.frameworks[fw]['group_label']]}", list(sc["groups"][fw].values()), FW_COLOR[fw], *pos))
    for title, vals, color, cx, cy in panels:
        _radar(cv, cx, cy, 150, [v["label"] for v in vals], [v["current"] for v in vals], [v["target"] for v in vals], title, color)
    cv.text(28, 986, f"Readiness index (sector-weighted): {sc['readiness_index']['current']} now → {sc['readiness_index']['target']} target · evidence-backed scores: {sc['evidence_n']} of 33", 11.5, MUTED)
    return cv.render()


def dag(m, sc, rm):
    items = {i["id"]: i for i in rm["items"]}
    cols = defaultdict(list)
    for cid in m.caps:
        cols[items[cid]["wave"] if cid in items else 0].append(cid)
    keys = sorted(cols); nw, nh, gx, gy = 206, 26, 56, 7
    W = 40 + len(keys) * (nw + gx); H = 130 + max(len(v) for v in cols.values()) * (nh + gy) + 50
    cv = Canvas(W, H, f"{sc['org']}: dependency waves", "Columns are delivery waves (a capability cannot mature before its prerequisites). Red outline = a prerequisite is below level 2: maturity gate.")
    cv.arrow_marker("ad", "#94A3B8")
    pos = {}
    for ci, k in enumerate(keys):
        x = 28 + ci * (nw + gx)
        cv.text(x, 96, "Already at target" if k == 0 else f"Wave {k}", 12.5, INK, weight=700)
        cv.line(x, 104, x + nw, 104, "#CBD5E1", 1.5)
        for ri, cid in enumerate(sorted(cols[k], key=lambda c: (m.caps[c]["domain"], c))):
            pos[cid] = (x, 116 + ri * (nh + gy))
    for cid, c in m.caps.items():
        for d in c["deps"]:
            x1, y1 = pos[d][0] + nw, pos[d][1] + nh / 2; x2, y2 = pos[cid][0], pos[cid][1] + nh / 2
            if x2 <= x1: continue
            xm = (x1 + x2) / 2
            cv.path(f"M{x1},{y1} C{xm},{y1} {xm},{y2} {x2},{y2}", "none", "#94A3B8", 1, 0.55, marker="ad")
    for cid, (x, y) in pos.items():
        it = items.get(cid); cur = sc["capabilities"][cid]["current"]
        gated = bool(it and it["gated_by"])
        cv.rect(x, y, nw, nh, mat(cur), "#DC2626" if gated else "#fff", 2.2 if gated else 1, 5, 0.92)
        cv.rect(x, y, 4, nh, DOMAIN_COLOR[m.caps[cid]["domain"]], rx=2)
        cv.text(x + 10, y + 17, cid, 10.5, INK, weight=700); cv.text(x + 56, y + 17, trunc(m.caps[cid]["name"], 21), 10, INK)
        if it: cv.text(x + nw - 6, y + 17, f"+{it['gap']}", 10, INK, "end", 700)
    return cv.render()


def gantt(m, sc, rm):
    items = sorted(rm["items"], key=lambda i: (i["start_q"], i["wave"], i["id"]))
    q = rm["quarters"]; lw, qw, rh = 330, 56, 22
    W, H = lw + q * qw + 80, 118 + len(items) * rh + 90
    cv = Canvas(W, H, f"{sc['org']}: capability roadmap", "One quarter per maturity level, max 8 concurrent capabilities, dependencies finish first. Label = from → to.")
    for i in range(q):
        x = lw + i * qw; cv.rect(x, 82, qw - 2, 22, "#E2E8F0", rx=3); cv.text(x + qw / 2, 97, f"Q{i+1}", 11, INK, "middle", 700)
        cv.line(x, 106, x, 118 + len(items) * rh, "#EEF2F7", 1)
    for r, it in enumerate(items):
        y = 112 + r * rh
        cv.rect(28, y + 3, 4, rh - 6, DOMAIN_COLOR[it["domain"]]); cv.text(40, y + 15, it["id"], 10.5, INK, weight=700); cv.text(96, y + 15, trunc(it["name"], 40), 10.5)
        x = lw + (it["start_q"] - 1) * qw
        cv.rect(x + 1, y + 3, it["dur_q"] * qw - 4, rh - 6, DOMAIN_COLOR[it["domain"]], rx=4, op=0.88)
        cv.text(x + 8, y + 15, f"L{it['current']}→L{it['target']}", 10, "#fff", weight=700)
        if it["gated_by"]: cv.circle(x + it["dur_q"] * qw - 12, y + rh / 2, 5, "#fff", "#DC2626", 1.8); cv.text(x + it["dur_q"] * qw - 12, y + rh / 2 + 3.5, "!", 9, "#DC2626", "middle", 800)
    yb = 130 + len(items) * rh; lx = 28
    for d, lab in m.domains.items():
        cv.rect(lx, yb, 12, 12, DOMAIN_COLOR[d], rx=3); cv.text(lx + 17, yb + 10, lab, 10.5, MUTED); lx += 170
    cv.text(28, yb + 34, "! = prerequisite capability currently below level 2 (maturity gate): sequence its uplift first or accept delivery risk.", 10.5, MUTED)
    return cv.render()


def gaps(m, sc, rm, top_n=20):
    items = sorted(rm["items"], key=lambda i: -i["priority"])[:top_n]
    lw, bw, rh = 380, 360, 28; W, H = lw + bw + 260, 120 + len(items) * rh + 60
    cv = Canvas(W, H, f"{sc['org']}: highest-priority maturity gaps", "Solid = current, pale = gap to target · ◆ = telemetry-backed · priority = gap × sector weight × unblock factor")
    for v in range(6):
        x = lw + bw * v / 5; cv.line(x, 96, x, 106 + len(items) * rh, GRID); cv.text(x, 90, str(v), 10, MUTED, "middle")
    for r, it in enumerate(items):
        y = 106 + r * rh; col = DOMAIN_COLOR[it["domain"]]
        cv.text(28, y + 18, it["id"], 11, INK, weight=700); cv.text(86, y + 18, trunc(it["name"], 44), 11)
        cv.rect(lw, y + 6, bw * it["current"] / 5, 16, col, rx=3); cv.rect(lw + bw * it["current"] / 5, y + 6, bw * it["gap"] / 5, 16, col, rx=3, op=0.25)
        if it["source"] == "evidence": cv.text(lw + bw * it["current"] / 5 - 4, y + 19, "◆", 11, "#fff", "end")
        cv.text(lw + bw + 14, y + 19, f"priority {it['priority']}", 11, INK, weight=700)
        cv.text(lw + bw + 100, y + 19, f"wave {it['wave']} · Q{it['start_q']}-Q{it['end_q']}", 10.5, MUTED)
        cv.text(lw + bw + 215, y + 19, m.raci["assignments"][it["id"]]["A"], 10.5, MUTED, weight=700)
    return cv.render()


def evidence_dumbbell(m, sc, metrics):
    rules = list(m.rules.items()); lw, bw, rh = 420, 340, 54
    W, H = lw + bw + 240, 130 + len(rules) * rh + 70
    cv = Canvas(W, H, f"{sc['org']}: attestation vs evidence", f"Hollow = self-assessed · filled = telemetry-implied · red = overstated by 2+ levels · evidence backs {sc['evidence_n']} of 33")
    for v in range(6):
        x = lw + bw * v / 5; cv.line(x, 96, x, 108 + len(rules) * rh, GRID); cv.text(x, 90, str(v), 10, MUTED, "middle")
    for r, (cid, rule) in enumerate(rules):
        y = 110 + r * rh; res = sc["capabilities"][cid]
        cv.text(28, y + 20, cid, 11.5, INK, weight=700); cv.text(86, y + 20, trunc(m.caps[cid]["name"], 40), 11.5)
        cv.text(86, y + 36, f"{rule['metric']} = {metrics.get(rule['metric'], 'n/a')}", 10, MUTED)
        if res["evidence"] is None: continue
        xs, xe = lw + bw * res["self"] / 5, lw + bw * res["evidence"] / 5; yy = y + 26
        bad, warn = res["variance"] >= 2, res["variance"] == 1
        cv.line(xs, yy, xe, yy, "#DC2626" if bad else "#F59E0B" if warn else "#94A3B8", 3 if bad else 2)
        cv.circle(xs, yy, 9, "#fff", "#0F172A", 2.2); cv.circle(xe, yy, 5.5, "#0F172A")
        v = res["variance"]; tag = f"overstated by {v}" if v > 0 else f"understated by {-v}" if v < 0 else "aligned"
        cv.text(lw + bw + 24, yy + 4, tag, 11, "#DC2626" if bad else INK, weight=700 if bad else 500)
    return cv.render()


def exec_load_chart(m, rm, load, sc):
    roles = m.raci["roles"]; lw, bw, rh = 120, 520, 40; W, H = lw + bw + 220, 120 + len(roles) * rh + 60
    mx = max(max(v["quarters_A"] for v in load.values()), 1)
    cv = Canvas(W, H, f"{sc['org']}: executive programme load", "Bar = capability-quarters Accountable across the roadmap · A = Accountable count, R = Responsible count")
    for i, r in enumerate(roles):
        y = 100 + i * rh; v = load[r]; n = v["quarters_A"] / mx
        cv.text(28, y + 22, r, 13, INK, weight=700)
        cv.rect(lw, y + 6, bw, 22, GRID, rx=4); cv.rect(lw, y + 6, max(2, bw * n), 22, "#DC2626" if n > 0.85 else "#0F172A", rx=4)
        cv.text(lw + bw + 14, y + 22, f"{v['quarters_A']} cap-quarters · A×{v['accountable']} · R×{v['responsible']}", 11, MUTED)
    return cv.render()


STATIC = {"01-crosswalk-flow": sankey, "02-crosswalk-matrix": matrix, "03-executive-raci": raci,
          "04-system-architecture": architecture, "05-sector-weights": sector_weights}
