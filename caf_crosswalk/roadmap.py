import math
from collections import defaultdict


def plan(m, sc, capacity=8, max_duration=4):
    """Dependency-aware sequencing of maturity gaps.
    wave      = 1 + max wave of prerequisites that also have gaps (longest-path layering)
    priority  = gap x sector weight x (1 + 0.25 x number of downstream capabilities it unblocks)
    schedule  = quarter slots, one maturity level per quarter (capped), limited concurrent capacity."""
    caps = sc["capabilities"]; w = sc["weights"]
    gap = {c: caps[c]["target"] - caps[c]["current"] for c in m.caps}
    gapped = [c for c in m.caps if gap[c] > 0]
    children = defaultdict(list)
    for c in m.caps:
        for d in m.caps[c]["deps"]: children[d].append(c)

    def downstream(c, seen=None):
        seen = seen if seen is not None else set()
        for ch in children[c]:
            if ch not in seen:
                seen.add(ch); downstream(ch, seen)
        return seen

    wave = {}
    def wv(c):
        if c in wave: return wave[c]
        deps = [d for d in m.caps[c]["deps"] if gap[d] > 0]
        wave[c] = 1 + max((wv(d) for d in deps), default=0)
        return wave[c]
    for c in gapped: wv(c)

    items = {}
    for c in gapped:
        unblocks = len([x for x in downstream(c) if gap[x] > 0])
        gates = [d for d in m.caps[c]["deps"] if caps[d]["current"] < 2]
        ceiling = [d for d in m.caps[c]["deps"] if caps[c]["target"] > caps[d]["target"] + 1]
        items[c] = {"id": c, "name": m.caps[c]["name"], "domain": m.caps[c]["domain"], "wave": wave[c],
                    "gap": gap[c], "current": caps[c]["current"], "target": caps[c]["target"],
                    "weight": w[c], "unblocks": unblocks,
                    "priority": round(gap[c] * w[c] * (1 + 0.25 * unblocks), 2),
                    "gated_by": gates, "target_exceeds_prereq": ceiling, "source": caps[c]["source"]}
    order = sorted(items.values(), key=lambda x: (x["wave"], -x["priority"], x["id"]))
    load = defaultdict(int); end = {}
    for it in order:
        dur = min(max_duration, max(1, it["gap"]))
        earliest = max((end[d] for d in m.caps[it["id"]]["deps"] if d in end), default=0)
        q = earliest
        while any(load[x] >= capacity for x in range(q, q + dur)): q += 1
        for x in range(q, q + dur): load[x] += 1
        it["start_q"], it["dur_q"], it["end_q"] = q + 1, dur, q + dur
        end[it["id"]] = q + dur
    return {"items": order, "waves": max((i["wave"] for i in order), default=0),
            "quarters": max((i["end_q"] for i in order), default=0), "no_gap": [c for c in m.caps if gap[c] <= 0]}


def exec_load(m, rm):
    """Accountability load per executive over the scheduled programme, in capability-quarters."""
    load = {r: {"accountable": 0, "responsible": 0, "quarters_A": 0} for r in m.raci["roles"]}
    for it in rm["items"]:
        a = m.raci["assignments"][it["id"]]
        load[a["A"]]["accountable"] += 1; load[a["A"]]["quarters_A"] += it["dur_q"]
        for r in a["R"]: load[r]["responsible"] += 1
    return load
