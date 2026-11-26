"""Minimal read-only JSON API (stdlib only). GET /health /crosswalk /assessments /score/<slug> /roadmap/<slug>; POST /score."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse
from .loader import Model
from .scoring import build as score
from .roadmap import plan, exec_load
from .validate import validate, coverage, uncovered_by_all

M = None


def _send(h, code, obj):
    b = json.dumps(obj).encode()
    h.send_response(code); h.send_header("Content-Type", "application/json"); h.send_header("Content-Length", str(len(b)))
    h.send_header("Cache-Control", "no-store"); h.send_header("X-Content-Type-Options", "nosniff"); h.end_headers(); h.wfile.write(b)


def route(m, method, path, body=None):
    parts = [p for p in urlparse(path).path.split("/") if p]
    if method == "GET" and parts == ["health"]:
        errs, warns = validate(m); return (200 if not errs else 503), {"status": "ok" if not errs else "invalid", "errors": errs, "warnings": warns}
    if method == "GET" and parts == ["crosswalk"]:
        return 200, {"coverage": coverage(m), "regulatory_extensions": uncovered_by_all(m), "capabilities": list(m.caps.values())}
    if method == "GET" and parts == ["assessments"]:
        return 200, {"assessments": m.assessment_slugs()}
    if method == "GET" and len(parts) == 2 and parts[0] in ("score", "roadmap"):
        if parts[1] not in m.assessment_slugs(): return 404, {"error": f"unknown assessment {parts[1]}"}
        sc = score(m, parts[1])
        if parts[0] == "score": return 200, sc
        rm = plan(m, sc); return 200, {"roadmap": rm, "exec_load": exec_load(m, rm)}
    if method == "POST" and parts == ["score"]:
        try:
            a = json.loads(body or b"{}"); missing = [c for c in m.caps if c not in a.get("scores", {})]
            if missing: return 400, {"error": "scores missing capabilities", "missing": missing}
            for c, s in a["scores"].items():
                if c not in m.caps or not (0 <= s["current"] <= 5 and 0 <= s["target"] <= 5): return 400, {"error": f"invalid score for {c}"}
            a.setdefault("org", "ad-hoc"); a.setdefault("sector", "enterprise")
            return 200, score(m, assessment=a, metrics=a.get("metrics", {}))
        except (ValueError, KeyError, TypeError) as ex:
            return 400, {"error": f"bad request: {ex}"}
    return 404, {"error": "not found"}


class H(BaseHTTPRequestHandler):
    def do_GET(self): _send(self, *route(M, "GET", self.path))
    def do_POST(self):
        n = min(int(self.headers.get("Content-Length", 0)), 1_000_000)
        _send(self, *route(M, "POST", self.path, self.rfile.read(n)))
    def log_message(self, *a): pass


def serve(host="127.0.0.1", port=8080):
    global M; M = Model()
    print(f"CAF crosswalk API on http://{host}:{port}  (read-only, no credentials)")
    ThreadingHTTPServer((host, port), H).serve_forever()
