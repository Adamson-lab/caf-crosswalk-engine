import copy, json, pathlib, sys, tempfile, unittest, xml.dom.minidom
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from caf_crosswalk.loader import Model, FRAMEWORKS
from caf_crosswalk.validate import validate, coverage, uncovered_by_all
from caf_crosswalk.evidence import level, resolve, variance_findings
from caf_crosswalk.scoring import build as score
from caf_crosswalk.roadmap import plan, exec_load
from caf_crosswalk import api, build as B


class Base(unittest.TestCase):
    def setUp(self): self.m = Model()


class TestValidation(Base):
    def test_shipped_data_has_no_errors(self):
        errs, _ = validate(self.m); self.assertEqual(errs, [])

    def test_orphan_vendor_element_is_caught(self):
        self.m.frameworks["gcp"]["elements"].append({"id": "gcp.scale.new-thing", "name": "x", "group": "scale"})
        self.m.elements["gcp"]["gcp.scale.new-thing"] = {"id": "gcp.scale.new-thing", "name": "x", "group": "scale"}
        errs, _ = validate(self.m); self.assertTrue(any("orphan" in e for e in errs))

    def test_dependency_cycle_is_caught(self):
        self.m.caps["STR-01"]["deps"].append("STR-02")
        errs, _ = validate(self.m); self.assertTrue(any("cycle" in e for e in errs))

    def test_raci_requires_exactly_one_accountable(self):
        self.m.raci["assignments"]["STR-01"]["A"] = ["CEO", "CIO"]
        errs, _ = validate(self.m); self.assertTrue(any("STR-01" in e and "Accountable" in e for e in errs))

    def test_unknown_mapping_target_is_caught(self):
        self.m.caps["STR-01"]["maps"]["aws"]["full"].append("aws.business.nonexistent")
        errs, _ = validate(self.m); self.assertTrue(any("unknown aws element" in e for e in errs))

    def test_regulatory_extension_is_the_only_universal_gap(self):
        self.assertEqual(uncovered_by_all(self.m), ["GOV-05"])

    def test_coverage_ordering_reflects_real_framework_breadth(self):
        c = coverage(self.m)
        self.assertGreater(c["aws"]["coverage_pct"], c["azure"]["coverage_pct"]); self.assertGreater(c["azure"]["coverage_pct"], c["gcp"]["coverage_pct"])


class TestEvidence(Base):
    def test_higher_is_better_thresholds(self):
        r = self.m.rules["FIN-02"]; self.assertEqual([level(r, v) for v in (10, 50, 71, 90, 99.5)], [0, 1, 2, 3, 5])

    def test_lower_is_better_thresholds(self):
        r = self.m.rules["OPS-04"]; self.assertEqual([level(r, v) for v in (50, 20, 6.2, 2, 0.5)], [0, 1, 3, 4, 5])

    def test_evidence_overrides_self_assessment_and_flags_overstatement(self):
        a = self.m.assessment("sample-bank"); res = resolve(self.m, a, self.m.metrics("sample-bank"))
        self.assertEqual(res["SEC-05"]["source"], "evidence"); self.assertEqual(res["SEC-05"]["current"], 2)
        self.assertIn("SEC-05", [c for c, _, _ in variance_findings(res)])

    def test_missing_metric_falls_back_to_self_assessment(self):
        a = self.m.assessment("sample-bank"); res = resolve(self.m, a, {})
        self.assertTrue(all(r["source"] == "self-assessed" for r in res.values()))


class TestScoring(Base):
    def test_every_element_gets_a_score_in_range(self):
        sc = score(self.m, "sample-bank")
        for fw in FRAMEWORKS:
            self.assertEqual(set(sc["elements"][fw]), set(self.m.elements[fw]))
            for e in sc["elements"][fw].values(): self.assertTrue(0 <= e["current"] <= 5 and e["current"] <= e["target"] + 1e-9)

    def test_raising_a_capability_raises_every_mapped_element(self):
        a = self.m.assessment("sample-federal"); base = score(self.m, assessment=a, metrics={})
        a2 = copy.deepcopy(a); a2["scores"]["ORG-03"]["current"] = 4; a2["scores"]["ORG-03"]["target"] = 5
        up = score(self.m, assessment=a2, metrics={})
        for fw in FRAMEWORKS:
            for e in self.m.caps["ORG-03"]["maps"][fw]["full"]:
                self.assertGreater(up["elements"][fw][e]["current"], base["elements"][fw][e]["current"])

    def test_sector_weights_change_the_index(self):
        a = self.m.assessment("sample-bank"); a1 = dict(a, sector="bank"); a2 = dict(a, sector="parastatal")
        self.assertNotEqual(score(self.m, assessment=a1, metrics={})["readiness_index"], score(self.m, assessment=a2, metrics={})["readiness_index"])


class TestRoadmap(Base):
    def test_schedule_never_starts_before_prerequisites_finish(self):
        for s in self.m.assessment_slugs():
            rm = plan(self.m, score(self.m, s)); end = {i["id"]: i["end_q"] for i in rm["items"]}
            for i in rm["items"]:
                for d in self.m.caps[i["id"]]["deps"]:
                    if d in end: self.assertGreaterEqual(i["start_q"], end[d] + 0, f"{i['id']} before {d}")

    def test_wave_is_strictly_after_gapped_prerequisites(self):
        rm = plan(self.m, score(self.m, "sample-bank")); w = {i["id"]: i["wave"] for i in rm["items"]}
        for i in rm["items"]:
            for d in self.m.caps[i["id"]]["deps"]:
                if d in w: self.assertGreater(i["wave"], w[d])

    def test_capacity_is_respected(self):
        rm = plan(self.m, score(self.m, "sample-parastatal"), capacity=8)
        for q in range(1, rm["quarters"] + 1): self.assertLessEqual(sum(1 for i in rm["items"] if i["start_q"] <= q <= i["end_q"]), 8)

    def test_exec_load_counts_every_item_once(self):
        rm = plan(self.m, score(self.m, "sample-bank")); load = exec_load(self.m, rm)
        self.assertEqual(sum(v["accountable"] for v in load.values()), len(rm["items"]))

    def test_maturity_gate_flag(self):
        rm = plan(self.m, score(self.m, "sample-parastatal"))
        self.assertTrue(any(i["gated_by"] for i in rm["items"]))


class TestApi(Base):
    def test_health_and_crosswalk(self):
        self.assertEqual(api.route(self.m, "GET", "/health")[0], 200)
        code, body = api.route(self.m, "GET", "/crosswalk"); self.assertEqual(code, 200); self.assertEqual(len(body["capabilities"]), 33)

    def test_score_and_unknown(self):
        self.assertEqual(api.route(self.m, "GET", "/score/sample-bank")[0], 200)
        self.assertEqual(api.route(self.m, "GET", "/score/nope")[0], 404); self.assertEqual(api.route(self.m, "GET", "/roadmap/sample-bank")[0], 200)

    def test_post_validates_input(self):
        self.assertEqual(api.route(self.m, "POST", "/score", b"not json")[0], 400)
        self.assertEqual(api.route(self.m, "POST", "/score", json.dumps({"scores": {}}).encode())[0], 400)
        a = self.m.assessment("sample-bank"); a["scores"]["STR-01"]["current"] = 9
        self.assertEqual(api.route(self.m, "POST", "/score", json.dumps(a).encode())[0], 400)
        a["scores"]["STR-01"]["current"] = 3; self.assertEqual(api.route(self.m, "POST", "/score", json.dumps(a).encode())[0], 200)


class TestDiagrams(Base):
    def test_all_diagrams_are_wellformed_xml_and_deterministic(self):
        with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2:
            B.all(self.m, t1); B.all(self.m, t2)
            files = sorted(pathlib.Path(t1).rglob("*.svg")); self.assertGreaterEqual(len(files), 29)
            for f in files:
                xml.dom.minidom.parse(str(f)); self.assertEqual(f.read_text(), (pathlib.Path(t2) / f.relative_to(t1)).read_text())


if __name__ == "__main__": unittest.main()
