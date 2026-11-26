"""Turns exported cloud metrics into maturity levels and reconciles them with self-assessment."""


def level(rule, value):
    best = 0
    for bound, score in rule["thresholds"]:
        ok = value >= bound if rule["direction"] == "higher" else value <= bound
        if ok: best = max(best, score)
    return best


def resolve(m, assessment, metrics):
    """Return per-capability resolved scores with provenance and attestation variance."""
    out = {}
    for cid in m.caps:
        s = assessment["scores"][cid]
        rule = m.rules.get(cid)
        ev = None
        if rule and rule["metric"] in metrics:
            ev = level(rule, metrics[rule["metric"]])
        cur = ev if ev is not None else s["current"]
        out[cid] = {"current": cur, "target": max(s["target"], cur), "self": s["current"], "evidence": ev,
                    "source": "evidence" if ev is not None else "self-assessed",
                    "variance": None if ev is None else s["current"] - ev}
    return out


def variance_findings(resolved, threshold=2):
    """Capabilities where self-assessment exceeds evidence by >= threshold levels (overstated)."""
    return sorted(((cid, r["self"], r["evidence"]) for cid, r in resolved.items()
                   if r["variance"] is not None and r["variance"] >= threshold), key=lambda x: x[1] - x[2], reverse=True)
