import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FRAMEWORKS = ("azure", "aws", "gcp")


def _j(p):
    return json.loads(pathlib.Path(p).read_text())


class Model:
    """Immutable-ish bundle of everything the engine reasons over."""

    def __init__(self, data_dir=DATA):
        d = pathlib.Path(data_dir)
        self.data_dir = d
        self.frameworks = {f: _j(d / "frameworks" / f"{f}_caf.json") for f in FRAMEWORKS}
        u = _j(d / "ucm.json")
        self.domains = u["domains"]
        self.caps = {c["id"]: c for c in u["capabilities"]}
        self.raci = _j(d / "raci.json")
        self.profiles = _j(d / "profiles.json")
        self.rules = _j(d / "evidence" / "rules.json")["rules"]
        self.elements = {f: {e["id"]: e for e in self.frameworks[f]["elements"]} for f in FRAMEWORKS}

    def assessment_slugs(self):
        return sorted(p.stem for p in (self.data_dir / "assessments").glob("*.json"))

    def assessment(self, slug):
        return _j(self.data_dir / "assessments" / f"{slug}.json")

    def metrics(self, slug):
        p = self.data_dir / "evidence" / f"{slug}.metrics.json"
        return _j(p)["metrics"] if p.exists() else {}

    def reverse_index(self, fw):
        """element id -> list of (ucm id, strength weight)"""
        idx = {e: [] for e in self.elements[fw]}
        for cid, c in self.caps.items():
            for strength, w in (("full", 1.0), ("partial", 0.5)):
                for e in c["maps"][fw][strength]:
                    idx.setdefault(e, []).append((cid, w))
        return idx

    def weight(self, sector, cid):
        prof = self.profiles["profiles"].get(sector, {"weights": {}})
        return prof["weights"].get(cid, self.profiles["default"])
