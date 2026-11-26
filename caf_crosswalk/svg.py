"""Tiny dependency-free SVG toolkit."""
from html import escape as _e
import math

FONT = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
INK, MUTED, GRID, BG = "#0F172A", "#64748B", "#E2E8F0", "#F8FAFC"
FW_COLOR = {"azure": "#0078D4", "aws": "#F59E0B", "gcp": "#16A34A"}
FW_LABEL = {"azure": "Azure CAF", "aws": "AWS CAF", "gcp": "Google CAF"}
DOMAIN_COLOR = {"STR": "#7C3AED", "ORG": "#DB2777", "GOV": "#0F766E", "FIN": "#CA8A04",
                "PLT": "#2563EB", "SEC": "#DC2626", "OPS": "#EA580C"}


def esc(s): return _e(str(s), quote=True)


def mat(v):
    """maturity 0..5 -> colour (red -> amber -> green)"""
    v = max(0, min(5, v)); return f"hsl({int(6 + v / 5 * 124)},62%,{58 - int(v)}%)"


def trunc(s, n): return s if len(s) <= n else s[: n - 1] + "…"


class Canvas:
    def __init__(self, w, h, title, subtitle=""):
        self.w, self.h, self.parts = w, h, []
        self.defs = []
        self.parts.append(f'<rect width="{w}" height="{h}" fill="{BG}"/>')
        self.text(28, 38, title, 22, INK, weight=700)
        if subtitle: self.text(28, 60, subtitle, 12.5, MUTED)

    def text(self, x, y, s, size=11, fill=INK, anchor="start", weight=400, extra=""):
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
                          f'font-weight="{weight}" {extra}>{esc(s)}</text>')

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, op=1, extra=""):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" '
                          f'stroke="{stroke}" stroke-width="{sw}" opacity="{op}" {extra}/>')

    def line(self, x1, y1, x2, y2, stroke=GRID, sw=1, dash="", op=1, marker=""):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" '
                          f'stroke-width="{sw}"{d} opacity="{op}"{m}/>')

    def path(self, d, fill="none", stroke="none", sw=1, op=1, dash="", marker=""):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        m = f' marker-end="url(#{marker})"' if marker else ""
        self.parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"{da}{m}/>')

    def circle(self, x, y, r, fill="none", stroke="none", sw=1, op=1):
        self.parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')

    def arrow_marker(self, mid="arr", color=MUTED):
        self.defs.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                         f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker>')

    def hatch(self, pid="hatch", color="#DC2626"):
        self.defs.append(f'<pattern id="{pid}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                         f'<rect width="6" height="6" fill="#FEF2F2"/><line x1="0" y1="0" x2="0" y2="6" stroke="{color}" stroke-width="1.6" opacity=".55"/></pattern>')

    def render(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="{FONT}" role="img">\n<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.parts) + "\n</svg>\n")


def polar(cx, cy, r, i, n):
    a = -math.pi / 2 + 2 * math.pi * i / n
    return cx + r * math.cos(a), cy + r * math.sin(a), a
