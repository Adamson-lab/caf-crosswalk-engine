"""Structural validation of the crosswalk. Runs in CI; any ERROR fails the build."""
from .loader import FRAMEWORKS


def validate(m):
    errs, warns = [], []
    # 1. referential integrity of mappings
    for cid, c in m.caps.items():
        if c["domain"] not in m.domains:
            errs.append(f"{cid}: unknown domain {c['domain']}")
        for dep in c["deps"]:
            if dep not in m.caps:
                errs.append(f"{cid}: unknown dependency {dep}")
        for fw in FRAMEWORKS:
            seen = set()
            for strength in ("full", "partial"):
                for e in c["maps"][fw][strength]:
                    if e not in m.elements[fw]:
                        errs.append(f"{cid}: maps to unknown {fw} element {e}")
                    if e in seen:
                        errs.append(f"{cid}: element {e} listed as both full and partial or twice")
                    seen.add(e)
    # 2. every framework element is mapped (no orphaned vendor concepts)
    for fw in FRAMEWORKS:
        for e, links in m.reverse_index(fw).items():
            if not links:
                errs.append(f"{e}: orphan element, mapped to no capability")
    # 3. dependency graph must be a DAG
    state = {}
    def visit(n, path):
        if state.get(n) == 1:
            errs.append("dependency cycle: " + " -> ".join(path + [n])); return
        if state.get(n) == 2: return
        state[n] = 1
        for d in m.caps[n]["deps"]:
            if d in m.caps: visit(d, path + [n])
        state[n] = 2
    for n in m.caps: visit(n, [])
    # 4. RACI: exactly one Accountable, at least one Responsible, roles known, load cap
    roles = set(m.raci["roles"]); load = {r: 0 for r in roles}
    for cid in m.caps:
        a = m.raci["assignments"].get(cid)
        if not a:
            errs.append(f"{cid}: no RACI assignment"); continue
        if not isinstance(a["A"], str) or a["A"] not in roles:
            errs.append(f"{cid}: exactly one valid Accountable role required, got {a['A']!r}")
        else:
            load[a["A"]] += 1
        if not a["R"]: errs.append(f"{cid}: no Responsible role")
        for k in "RCI":
            for r in a[k]:
                if r not in roles: errs.append(f"{cid}: unknown role {r} in {k}")
        if a["A"] in a["R"]:
            pass  # A also being R is legitimate
    cap = m.raci.get("max_accountable_per_role", 99)
    for r, n in load.items():
        if n > cap: warns.append(f"{r} is Accountable for {n} capabilities (cap {cap}): span-of-control risk")
    # 5. profile weights reference real capabilities
    for p, prof in m.profiles["profiles"].items():
        for cid in prof["weights"]:
            if cid not in m.caps: errs.append(f"profile {p}: unknown capability {cid}")
    for cid in m.rules:
        if cid not in m.caps: errs.append(f"evidence rule for unknown capability {cid}")
    # 6. provenance warnings
    for fw in FRAMEWORKS:
        if not m.frameworks[fw].get("last_reviewed"):
            warns.append(f"{fw}: framework data has no last_reviewed date; verify against {m.frameworks[fw]['source']}")
    return errs, warns


def coverage(m):
    """Per framework: share of UCM capabilities covered fully / partially / not at all, plus native gaps."""
    out = {}
    for fw in FRAMEWORKS:
        full = part = none = 0; gaps = []
        for cid, c in m.caps.items():
            mp = c["maps"][fw]
            if mp["full"]: full += 1
            elif mp["partial"]: part += 1
            else: none += 1; gaps.append(cid)
        n = len(m.caps)
        out[fw] = {"full": full, "partial": part, "none": none, "gaps": gaps,
                   "coverage_pct": round(100 * (full + 0.5 * part) / n, 1)}
    return out


def uncovered_by_all(m):
    """Capabilities no vendor framework covers (regulation-driven extensions)."""
    return [cid for cid, c in m.caps.items()
            if all(not c["maps"][fw]["full"] and not c["maps"][fw]["partial"] for fw in FRAMEWORKS)]
