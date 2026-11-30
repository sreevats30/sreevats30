"""
svgkit — tiny stdlib-only helpers shared by build_assets.py and forge.py.

Everything here is plain Python (no pip installs), so it runs anywhere,
including inside the GitHub Action.
"""
from __future__ import annotations

import base64
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

FONT_DIR = Path(__file__).resolve().parent / "fonts"

# ── Phoenix palette ────────────────────────────────────────────────
PAL = {
    "void": "#0b0604",      # page background
    "card": "#120906",      # card background
    "ash": "#1f1410",       # empty cell / muted fill
    "soot": "#2b1810",
    "border": "#3a1408",
    "ember": "#5c1a0b",
    "crimson": "#b3200e",
    "blood": "#7a0f0f",
    "flame": "#ff5e00",
    "orange": "#ff7b00",
    "amber": "#ffb300",
    "gold": "#ffd166",
    "white": "#fff4d6",     # white-hot
    "text": "#f3dcc4",
    "muted": "#b08a6e",
}

# Hottest → coolest. Used for language bars, levels, etc.
FIRE_RAMP = ["#ffd166", "#ffb300", "#ff8c00", "#ff5e00", "#e63900", "#b3200e", "#7a0f0f", "#5c1a0b"]


def font_face(family: str, file: str, weight: int = 400) -> str:
    """@font-face rule with the font embedded as base64 (works inside <img> SVGs)."""
    data = base64.b64encode((FONT_DIR / file).read_bytes()).decode()
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{data}) format('woff2');}}"
    )


def fonts_css(*which: str) -> str:
    table = {
        "cinzel900": ("Cinzel", "cinzel-900.woff2", 900),
        "cinzel600": ("Cinzel", "cinzel-600.woff2", 600),
        "mono400": ("JBMono", "jbmono-400.woff2", 400),
        "mono700": ("JBMono", "jbmono-700.woff2", 700),
    }
    return "".join(font_face(*table[w]) for w in which)


def esc(s) -> str:
    return escape(str(s))


def f1(x: float) -> str:
    """Compact float formatting for path data."""
    s = f"{x:.1f}"
    return s[:-2] if s.endswith(".0") else s


# ── Geometry ───────────────────────────────────────────────────────
def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (
        u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
        u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
    )


def _bez_d(p0, p1, p2, p3, t):
    u = 1 - t
    return (
        3 * u * u * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0]),
        3 * u * u * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1]),
    )


def ribbon(p0, p1, p2, p3, w0, w_tip=0.0, n=26, swell=0.35, power=0.9) -> str:
    """
    A tapered 'flame tongue' along a cubic Bézier centre-line.
    Width profile: w0 at the base, swelling a bit, tapering to w_tip.
    Returns SVG path data.
    """
    left, right = [], []
    for i in range(n + 1):
        t = i / n
        x, y = _bez(p0, p1, p2, p3, t)
        dx, dy = _bez_d(p0, p1, p2, p3, t)
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        w = (w0 * (1 - t) ** power + w_tip * t) * (1 + swell * math.sin(math.pi * t))
        left.append((x + nx * w / 2, y + ny * w / 2))
        right.append((x - nx * w / 2, y - ny * w / 2))
    pts = left + right[::-1]
    d = "M" + " L".join(f"{f1(px)},{f1(py)}" for px, py in pts) + "Z"
    return d


def polar(cx, cy, r, deg):
    a = math.radians(deg)
    return (cx + r * math.cos(a), cy + r * math.sin(a))


def flame_strip(width, height, base_y, teeth, seed, jitter=0.45) -> str:
    """A row of curling flame licks — used for the burning floor/footer.
    Seamless when drawn at 2× width and scrolled by exactly `width/2`."""
    rnd = random.Random(seed)
    half = teeth // 2
    shapes = [(0.35 + rnd.random() * 0.65, (rnd.random() - 0.5) * jitter) for _ in range(half)]
    shapes = shapes + shapes  # repeat so the strip tiles seamlessly
    step = width / teeth
    d = [f"M0,{f1(base_y + height)}", f"L0,{f1(base_y)}"]
    x = 0.0
    for hf, lean in shapes:
        h = height * hf
        tip = (x + step * (0.5 + lean), base_y - h)
        d.append(
            f"C{f1(x + step * 0.05)},{f1(base_y - h * 0.45)} {f1(tip[0] - step * 0.35)},{f1(tip[1] + h * 0.35)} {f1(tip[0])},{f1(tip[1])}"
        )
        d.append(
            f"C{f1(tip[0] + step * 0.05)},{f1(tip[1] + h * 0.45)} {f1(x + step * 0.95)},{f1(base_y - h * 0.4)} {f1(x + step)},{f1(base_y)}"
        )
        x += step
    d.append(f"L{f1(width)},{f1(base_y + height)}Z")
    return " ".join(d)
