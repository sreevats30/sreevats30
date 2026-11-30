#!/usr/bin/env python3
"""
build_assets.py — forges every static SVG in ./assets

    python scripts/build_assets.py

Edit the CONFIG block below (name, tagline, boot log lines …), re-run,
commit. Stdlib only — no pip installs needed.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from svgkit import esc, f1, flame_strip, fonts_css, ribbon

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ╔══════════════════════════════════════════════════════════════════╗
# ║  CONFIG — make it yours                                          ║
# ╚══════════════════════════════════════════════════════════════════╝
CONFIG = {
    "name": "SREEVATSHAN",
    "full_name": "Sreevatshan S",
    "title": "BACKEND ENGINEER",
    "tagline": "Spring Boot  ·  Kotlin  ·  React  ·  FastAPI  ·  LangGraph",
    "motto": "> rising from every failed build",
    "handle": "sreevats30",
    "app": "PhoenixApplication",
}


# ══════════════════════════════════════════════════════════════════
#  HERO BANNER
# ══════════════════════════════════════════════════════════════════
def embers(n, w, h, seed, y0=None, rise=(220, 380), size=(1.0, 3.2)) -> tuple[str, str]:
    """Rising sparks. Returns (css, elements)."""
    rnd = random.Random(seed)
    css, els = [], []
    for v in range(6):
        dx = (v - 2.5) * 22
        css.append(
            f"@keyframes rise{v}{{0%{{transform:translate(0,0);opacity:0}}12%{{opacity:1}}"
            f"60%{{opacity:.85}}100%{{transform:translate({dx}px,-{rise[1]}px);opacity:0}}}}"
        )
    for i in range(n):
        x = rnd.uniform(0, w)
        y = (y0 if y0 is not None else h) + rnd.uniform(-10, 20)
        r = rnd.uniform(*size)
        dur = rnd.uniform(4.5, 9.0)
        delay = -rnd.uniform(0, dur)
        col = rnd.choice(["#ffd166", "#ffb300", "#ff7b00", "#fff4d6", "#ff5e00"])
        els.append(
            f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{r:.1f}" fill="{col}" '
            f'style="animation:rise{i % 6} {dur:.1f}s linear {delay:.1f}s infinite"/>'
        )
    return "".join(css), "".join(els)


# Where the phoenix sits in the banner, and where its beak is inside phoenix-hero.webp
PHOENIX = {
    "file": "phoenix-hero.webp", "w": 1100, "h": 717,   # image size (px)
    "x": 560, "y": -12, "scale": 0.64,                   # placement in the 1200×440 banner
    "beak": (186, 356),                                  # beak tip inside the image (px)
    "fade": (560, 655),                                  # left edge fades in over this x-range
}


def hero() -> str:
    import fx

    W, H = 1200, 440
    c, P = CONFIG, PHOENIX
    GROUND = 414
    bx, by = P["x"] + P["beak"][0] * P["scale"], P["y"] + P["beak"][1] * P["scale"]
    target = (612, GROUND - 4)
    ang = math.degrees(math.atan2(target[1] - by, target[0] - bx))
    dist = math.hypot(target[0] - bx, target[1] - by)
    breath_svg, breath_css = fx.fire_breath((bx, by), ang, dist / 0.95)
    impact_svg = fx.impact(target[0] - 4, target[1])
    img = fx.image_uri(P["file"])
    iw, ih = P["w"] * P["scale"], P["h"] * P["scale"]

    ember_css, ember_els = embers(50, W, H, seed=11, y0=GROUND, rise=(200, 360), size=(0.8, 2.4))
    rnd = random.Random(3)
    pts, x = [], -20
    while x < W + 40:
        pts.append((x, GROUND + rnd.uniform(-6, 8)))
        x += rnd.uniform(26, 60)
    ridge = "M-20,{0} ".format(H + 10) + " ".join(f"L{f1(px)},{f1(py)}" for px, py in pts) + f" L{W + 40},{H + 10} Z"
    rim = "M" + " L".join(f"{f1(px)},{f1(py)}" for px, py in pts)
    fires = []
    for fx_, sc in [(560, .38), (628, .66), (700, .5), (748, .3), (1060, .36)]:
        tongues = "".join(
            f'<path d="{ribbon((dx, 0), (dx + rnd.uniform(-6, 6), -h * .4), (dx + rnd.uniform(-12, 12), -h * .75), (dx + rnd.uniform(-8, 8), -h), w, 0, n=14, swell=.55)}" fill="url(#tongueG)"/>'
            for dx, h, w in [(-22, 40, 16), (-6, 62, 22), (10, 50, 18), (24, 30, 12)]
        )
        fires.append(f'<g transform="translate({fx_},{GROUND + 4}) scale({sc})">{tongues}</g>')
    smoke = "".join(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#1b1e2b" opacity="{op}" filter="url(#smokeBlur)" '
        f'style="animation:smoke{i % 2} {d}s ease-in-out {-d * rnd.random():.1f}s infinite alternate"/>'
        for i, (cx, cy, rx, ry, op, d) in enumerate([
            (420, 90, 260, 70, .45, 16), (200, 330, 260, 60, .4, 13), (640, 380, 240, 50, .35, 11), (90, 60, 200, 60, .3, 19),
        ])
    )
    fk = fx.kt(0, fx.T_INHALE, fx.T_FIRE, fx.T_FIRE + 0.2, fx.T_HOLD_END, fx.T_FADE_END + 0.4, fx.CYCLE)
    pulse = f'values="0;0;.25;.9;.8;0;0" keyTimes="{fk}" dur="{fx.CYCLE}s" repeatCount="indefinite"'
    # the painting rears back on the inhale and lunges as it breathes
    mk = fx.kt(0, fx.T_INHALE, fx.T_FIRE - 0.05, fx.T_FIRE + 0.15, fx.T_HOLD_END, fx.T_FADE_END + 0.5, fx.CYCLE)
    motion = (
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;7 -5;-6 4;-4 3;0 0;0 0" keyTimes="{mk}" '
        f'dur="{fx.CYCLE}s" repeatCount="indefinite" calcMode="spline" keySplines="0 0 1 1;.4 0 .6 1;.2 .9 .3 1;.4 0 .6 1;.4 0 .6 1;0 0 1 1"/>'
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(c['name'])} — {esc(c['title'])}. A phoenix breathes fire.">
<defs>
  <style>
    {fonts_css("cinzel900", "cinzel600", "mono400")}
    .name{{font-family:Cinzel,serif;font-weight:900;letter-spacing:5px}}
    .sub{{font-family:Cinzel,serif;font-weight:600}}
    .mono{{font-family:JBMono,monospace}}
    {ember_css}
    {breath_css}
    @keyframes smoke0{{from{{transform:translate(0,0)}}to{{transform:translate(-60px,-24px)}}}}
    @keyframes smoke1{{from{{transform:translate(0,0)}}to{{transform:translate(50px,-30px)}}}}
    @keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
    @keyframes rise-in{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:translateY(0)}}}}
    .cursor{{animation:blink 1.1s step-end infinite}}
    .in2{{animation:rise-in 1.2s .1s cubic-bezier(.2,.8,.2,1) both}}
    .in3{{animation:rise-in 1.2s .35s cubic-bezier(.2,.8,.2,1) both}}
    .in4{{animation:rise-in 1.2s .6s cubic-bezier(.2,.8,.2,1) both}}
  </style>
  {fx.defs()}
  <radialGradient id="bgGlow" cx=".62" cy="1.08" r="1">
    <stop offset="0" stop-color="#2a0f08"/><stop offset=".35" stop-color="#0b0a10"/><stop offset="1" stop-color="#03050c"/>
  </radialGradient>
  <radialGradient id="fireLight" cx="{target[0] / W:.3f}" cy="{(target[1] - 60) / H:.3f}" r=".8">
    <stop offset="0" stop-color="#ff8c1a" stop-opacity=".5"/><stop offset=".35" stop-color="#ff4d00" stop-opacity=".2"/><stop offset="1" stop-color="#ff4d00" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="nameFill" x1="0" y1="0" x2="640" y2="0" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#ffd166"/><stop offset=".35" stop-color="#fff4d6"/>
    <stop offset=".55" stop-color="#ffb300"/><stop offset="1" stop-color="#ff5e00"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-640 0;640 0" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <linearGradient id="nameFill2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb300"/><stop offset="1" stop-color="#e63900"/></linearGradient>
  <linearGradient id="rule" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></linearGradient>
  <linearGradient id="rimG" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00" stop-opacity=".15"/><stop offset=".5" stop-color="#ffb300" stop-opacity=".8"/><stop offset="1" stop-color="#ff5e00" stop-opacity=".3"/></linearGradient>
  <linearGradient id="vign" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity=".35"/><stop offset=".3" stop-color="#000" stop-opacity="0"/></linearGradient>
  <linearGradient id="fadeXg" x1="{P['fade'][0]}" x2="{P['fade'][1]}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <linearGradient id="fadeYg" x1="0" y1="300" x2="0" y2="{GROUND + 6}" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#555"/></linearGradient>
  <mask id="fadeX" maskUnits="userSpaceOnUse" x="0" y="-40" width="{W}" height="{H + 80}"><rect x="0" y="-40" width="{W}" height="{H + 80}" fill="url(#fadeXg)"/></mask>
  <mask id="fadeY" maskUnits="userSpaceOnUse" x="0" y="-40" width="{W}" height="{H + 80}"><rect x="0" y="-40" width="{W}" height="{H + 80}" fill="url(#fadeYg)"/></mask>
  <filter id="smokeBlur" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="26"/></filter>
  <filter id="heatBlur" x="-10%" y="-60%" width="120%" height="220%"><feGaussianBlur stdDeviation="9"/></filter>
  <filter id="rimBlur"><feGaussianBlur stdDeviation="2.5"/></filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <image id="phxImg" href="{img}" x="{P['x']}" y="{P['y']}" width="{iw:.1f}" height="{ih:.1f}" preserveAspectRatio="none"/>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#bgGlow)"/>
  {smoke}

  <g>{motion}
    <g mask="url(#fadeX)"><g mask="url(#fadeY)">
      <use href="#phxImg" filter="url(#living)"/>
      <use href="#phxImg" filter="url(#bloom)" style="mix-blend-mode:screen" opacity=".15">
        <animate attributeName="opacity" values=".15;.15;.45;1;.85;.15;.15" keyTimes="{fk}" dur="{fx.CYCLE}s" repeatCount="indefinite"/></use>
    </g></g>
    {breath_svg}
  </g>

  <rect width="{W}" height="{H}" fill="url(#fireLight)" opacity="0"><animate attributeName="opacity" {pulse}/></rect>

  <g transform="translate(60,0)">
    <g opacity="0"><animate attributeName="opacity" {pulse}/>
      <text class="name" x="-3" y="160" font-size="66" fill="#ff7b00" filter="url(#heatBlur)">{esc(c["name"])}</text></g>
    <text class="name in2" x="-3" y="160" font-size="66" fill="url(#nameFill)">{esc(c['name'])}</text>
    <text class="name in3" x="-1" y="208" font-size="29" fill="url(#nameFill2)" letter-spacing="8">{esc(c['title'])}</text>
    <rect class="in3" x="0" y="230" width="470" height="2" fill="url(#rule)"/>
    <text class="sub in4" x="0" y="264" font-size="17.5" fill="#f3dcc4" letter-spacing=".6">{esc(c['tagline'])}</text>
    <text class="mono in4" x="0" y="298" font-size="15" fill="#a8927e">{esc(c['motto'])}<tspan class="cursor" fill="#ffb300">█</tspan></text>
  </g>

  <path d="{ridge}" fill="#030308"/>
  <path d="{rim}" fill="none" stroke="url(#rimG)" stroke-width="3" filter="url(#rimBlur)"/>
  <path d="{rim}" fill="none" stroke="#ffb300" stroke-opacity=".3" stroke-width="1"/>
  {impact_svg}
  <g filter="url(#burnSmall)">{"".join(fires)}</g>
  <g>{ember_els}</g>
  <rect width="{W}" height="{H}" fill="url(#vign)"/>
  <rect width="{W}" height="{H}" rx="18" fill="none" stroke="#2a1a14" stroke-width="2"/>
</g>
</svg>"""


# ══════════════════════════════════════════════════════════════════
#  ABOUT CARD  — Kotlin @RestController + focus pillars in ember theme
# ══════════════════════════════════════════════════════════════════
ABOUT = {
    "file": "Sreevatshan.kt",
    "base": "Bengaluru, India",
    "campus": "PES University",
    "primary": "Backend · Spring Boot · services that scale",
    "also_ships": [
        "Android · Kotlin + Compose",
        "React frontends",
        "FastAPI + LangGraph agents",
    ],
    "pillars": [
        [
            ("Backend-first", "Spring Boot, clean REST, data that doesn't lie"),
            ("Mobile", "Kotlin, Jetpack Compose, on-device ML with MediaPipe"),
            ("AI", "agent graphs with LangGraph, served over FastAPI"),
        ],
        [
            ("Security-curious", "static APK analysis, capture-the-flag nights"),
            ("Full-stack when needed", "React + TypeScript frontends"),
            ("Philosophy", "ship it, break it, learn, rise from the logs"),
        ],
    ],
}


def about_card() -> str:
    """Renders the 01 · ABOUT Kotlin endpoint + focus cards in the phoenix theme."""
    W, CODE_H, GAP, CARD_H = 1000, 460, 18, 200
    H = CODE_H + GAP + CARD_H
    c, a = CONFIG, ABOUT
    AN, KW, TY, ST, KY, TX = "#ff7b00", "#ff5e00", "#ffb300", "#ffd166", "#c97a45", "#f3dcc4"
    lines = [
        [("@RestController", AN)],
        [("@RequestMapping", AN), ("(", TX), ('"/api"', ST), (")", TX)],
        [("class ", KW), ("Sreevatshan", TY), (" {", TX)],
        [],
        [("    ", TX), ("@GetMapping", AN), ("(", TX), ('"/whoami"', ST), (")", TX)],
        [("    ", TX), ("fun ", KW), ("whoami", TY), ("() = ", TX), ("Engineer", TY), ("(", TX)],
        [("        ", TX), ("name", KY), ("      = ", TX), (f'"{c["full_name"]}"', ST), (",", TX)],
        [("        ", TX), ("base", KY), ("      = ", TX), (f'"{a["base"]}"', ST), (",", TX)],
        [("        ", TX), ("campus", KY), ("    = ", TX), (f'"{a["campus"]}"', ST), (",", TX)],
        [("        ", TX), ("primary", KY), ("   = ", TX), (f'"{a["primary"]}"', ST), (",", TX)],
        [("        ", TX), ("alsoShips", KY), (" = ", TX), ("listOf", TY), ("(", TX)],
        *[
            [("            ", TX), (f'"{item}"', ST), (",", TX)]
            for item in a["also_ships"]
        ],
        [("        ),", TX)],
        [("    )", TX)],
        [("}", TX)],
    ]
    code_svg = []
    for i, parts in enumerate(lines, 1):
        y = 70 + (i - 1) * 23
        spans = "".join(f'<tspan fill="{col}">{esc(txt)}</tspan>' for txt, col in parts)
        code_svg.append(
            f'<text x="26" y="{y}" class="ln">{i:02d}</text>'
            f'<text x="60" y="{y}" class="cd" xml:space="preserve">{spans}</text>'
        )

    cw = (W - GAP) // 2
    pillars_svg = []
    for col_idx, group in enumerate(a["pillars"]):
        gx = col_idx * (cw + GAP)
        items = []
        for row_idx, (title, desc) in enumerate(group):
            iy = 44 + row_idx * 58
            items.append(
                f'<text x="26" y="{iy}" class="pt"><tspan fill="#ff7b00">▸ </tspan>{esc(title)}</text>'
                f'<text x="42" y="{iy + 21}" class="pd">{esc(desc)}</text>'
            )
        pillars_svg.append(
            f'<g transform="translate({gx},{CODE_H + GAP})">'
            f'<rect width="{cw}" height="{CARD_H}" rx="14" fill="#120906"/>'
            f'<rect width="{cw}" height="{CARD_H}" rx="14" fill="url(#aglow)"/>'
            f'{"".join(items)}'
            f'<rect width="{cw}" height="{CARD_H}" rx="14" fill="none" stroke="#3a1408" stroke-width="2"/>'
            f'</g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="About {esc(c['full_name'])}">
<defs><style>
  {fonts_css("mono400", "mono700")}
  .bar{{font-family:JBMono,monospace;font-size:12px}}
  .ln{{font-family:JBMono,monospace;font-size:12px;fill:#6e5040}}
  .cd{{font-family:JBMono,monospace;font-size:13.5px}}
  .pt{{font-family:JBMono,monospace;font-weight:700;font-size:13.5px;fill:#ffd166}}
  .pd{{font-family:JBMono,monospace;font-size:12px;fill:#f3dcc4}}
  @keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
  .dot{{animation:pulse 2s ease-in-out infinite}}
</style>
<linearGradient id="abar" x1="0" x2="1"><stop offset="0" stop-color="#2b1208"/><stop offset="1" stop-color="#1a0c06"/></linearGradient>
<linearGradient id="aedge" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00" stop-opacity="0"/><stop offset=".5" stop-color="#ffd166"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></linearGradient>
<radialGradient id="aglow" cx=".85" cy=".2" r=".7"><stop offset="0" stop-color="#ff5e00" stop-opacity=".16"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></radialGradient>
<clipPath id="aclip"><rect width="{W}" height="{CODE_H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#aclip)">
  <rect width="{W}" height="{CODE_H}" fill="#140a06"/>
  <rect width="{W}" height="{CODE_H}" fill="url(#aglow)"/>
  <rect width="{W}" height="38" fill="url(#abar)"/>
  <circle cx="24" cy="19" r="6.5" fill="#ff5e00"/><circle cx="46" cy="19" r="6.5" fill="#ffb300"/><circle cx="68" cy="19" r="6.5" fill="#5c1a0b"/>
  <text class="bar" x="{W / 2}" y="24" text-anchor="middle" fill="#b08a6e">{esc(a['file'])} — GET /api/whoami</text>
  <g transform="translate(888,10)">
    <rect width="92" height="18" rx="9" fill="#2b1208" stroke="#5c1a0b"/>
    <circle cx="14" cy="9" r="3.5" fill="#ffb300" class="dot"/>
    <text x="54" y="13" text-anchor="middle" class="bar" font-size="10.5" fill="#ffd166">200 OK</text>
  </g>
  <rect y="38" width="{W}" height="1" fill="#3a1408"/>
  <rect y="0" width="240" height="2" fill="url(#aedge)"><animate attributeName="x" values="-240;{W}" dur="4.5s" repeatCount="indefinite"/></rect>
  {"".join(code_svg)}
  <rect width="{W}" height="{CODE_H}" rx="14" fill="none" stroke="#3a1408" stroke-width="2"/>
</g>
{"".join(pillars_svg)}
</svg>"""


# ══════════════════════════════════════════════════════════════════
#  SPRING BOOT TERMINAL  — the profile literally boots up
# ══════════════════════════════════════════════════════════════════
BANNER_ART = [
    r"    ____  __  ______  _______   _______  __",
    r"   / __ \/ / / / __ \/ ____/ | / /  _/ |/ /",
    r"  / /_/ / /_/ / / / / __/ /  |/ // / |   / ",
    r" / ____/ __  / /_/ / /___/ /|  // / /   |  ",
    r"/_/   /_/ /_/\____/_____/_/ |_/___//_/|_|  ",
]


def _log(level, logger, msg):
    col = {"INFO": "#ffb300", "WARN": "#ff5e00", "DEBUG": "#b08a6e"}[level]
    return [
        (f"{level:>5} ", col),
        ("1337 --- [phoenix] ", "#6e5040"),
        (f"{logger:<32} : ", "#c97a45"),
        (msg, "#f3dcc4"),
    ]


def terminal() -> str:
    c = CONFIG
    prompt = [(f"{c['handle']}@phoenix", "#ffb300"), (":", "#f3dcc4"), ("~", "#ff7b00"), ("$ ", "#f3dcc4")]
    # (segments, kind)  kind: 'type' = typed command, 'out' = printed output, 'gap' = blank line
    script = [
        (prompt + [("./gradlew bootRun", "#fff4d6")], "type"),
        ([], "gap"),
        *[([(ln, ["#ffd166", "#ffb300", "#ff8c00", "#ff5e00", "#e63900"][i])], "out") for i, ln in enumerate(BANNER_ART)],
        ([(" :: Spring Boot ::", "#ff7b00"), ("                (phoenix edition)", "#6e5040")], "out"),
        ([], "gap"),
        (_log("INFO", "c.s.phoenix." + c["app"], f"Starting {c['app']} using Java 21"), "out"),
        (_log("INFO", "c.s.phoenix." + c["app"], "Active profiles: backend, android, ai-agents"), "out"),
        (_log("INFO", "o.s.b.w.e.tomcat.TomcatWebServer", "Tomcat started on port 8080 (http)"), "out"),
        (_log("INFO", "c.s.phoenix.web.Router", "Mapped GET /api/whoami  /api/projects  /api/stack"), "out"),
        (_log("WARN", "c.s.phoenix.fuel.CoffeeMonitor", "Coffee below 20% — brewing a fresh pot"), "out"),
        (_log("INFO", "c.s.phoenix." + c["app"], f"Started {c['app']} in 1.337 seconds"), "out"),
        ([], "gap"),
        (prompt + [("curl -s localhost:8080/api/whoami | jq", "#fff4d6")], "type"),
        ([("{", "#f3dcc4")], "out"),
        ([('  "name"', "#ffb300"), (": ", "#f3dcc4"), (f'"{c["full_name"]}"', "#ffd166"), (",", "#f3dcc4")], "out"),
        ([('  "focus"', "#ffb300"), (": ", "#f3dcc4"), ('["Spring Boot", "Android/Kotlin", "AI agents"]', "#ffd166"), (",", "#f3dcc4")], "out"),
        ([('  "status"', "#ffb300"), (": ", "#f3dcc4"), ('"RISING"', "#ff5e00")], "out"),
        ([("}", "#f3dcc4")], "out"),
        (prompt, "cursor"),
    ]

    W, LH, PAD_X, TOP = 1000, 20, 28, 66
    H = TOP + LH * len(script) + 26
    T = 17.0  # full loop, seconds
    CHAR_W = 8.4  # JetBrains Mono @ 14px
    css, rows = [], []
    t = 0.6
    for i, (segs, kind) in enumerate(script):
        y = TOP + i * LH
        text = "".join(
            f'<tspan fill="{col}">{esc(txt)}</tspan>' for txt, col in segs
        ) if segs else ""
        start = t / T * 100
        css.append(
            f"@keyframes L{i}{{0%,{start:.2f}%{{opacity:0}}{start + 0.01:.2f}%,95%{{opacity:1}}98%,100%{{opacity:0}}}}"
        )
        row = f'<text class="t" x="{PAD_X}" y="{y}" style="animation:L{i} {T}s infinite" xml:space="preserve">{text}</text>'
        if kind == "type":
            pre = sum(len(s_) for s_, _ in segs[:4])
            cmd = sum(len(s_) for s_, _ in segs[4:])
            x0 = PAD_X + pre * CHAR_W
            dur = 0.055 * cmd + 0.2
            a, b = start, (t + dur) / T * 100
            css.append(
                f"@keyframes C{i}{{0%,{a:.2f}%{{transform:translateX(0);animation-timing-function:steps({cmd},end)}}"
                f"{b:.2f}%,100%{{transform:translateX({cmd * CHAR_W:.1f}px)}}}}"
            )
            row += (
                f'<g style="animation:C{i} {T}s infinite">'
                f'<rect x="{x0:.1f}" y="{y - 15}" width="{W}" height="{LH}" fill="#140a06"/>'
                f'<rect x="{x0:.1f}" y="{y - 14}" width="8.4" height="17" fill="#ffb300" style="animation:L{i} {T}s infinite"/></g>'
            )
            t += dur + 0.45
        elif kind == "cursor":
            x0 = PAD_X + sum(len(s_) for s_, _ in segs) * CHAR_W
            row += f'<rect class="blink" x="{x0:.1f}" y="{y - 14}" width="8.4" height="17" fill="#ffb300" style="animation:L{i} {T}s infinite"/>'
        else:
            t += 0.16 if kind == "out" else 0.1
        rows.append(row)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Spring Boot style boot log for {esc(c['name'])}">
<defs><style>
  {fonts_css("mono400", "mono700")}
  .t{{font-family:JBMono,monospace;font-size:14px;opacity:0}}
  .bar{{font-family:JBMono,monospace;font-size:12px}}
  @keyframes blink{{0%,49%{{fill-opacity:1}}50%,100%{{fill-opacity:0}}}}
  .blink{{fill-opacity:1}}
  {"".join(css)}
</style>
<linearGradient id="tbar" x1="0" x2="1"><stop offset="0" stop-color="#2b1208"/><stop offset="1" stop-color="#1a0c06"/></linearGradient>
<linearGradient id="tglow" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00"/><stop offset=".5" stop-color="#ffb300"/><stop offset="1" stop-color="#ff5e00"/></linearGradient>
<clipPath id="tclip"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<g clip-path="url(#tclip)">
  <rect width="{W}" height="{H}" fill="#140a06"/>
  <rect width="{W}" height="38" fill="url(#tbar)"/>
  <circle cx="24" cy="19" r="6.5" fill="#ff5e00"/><circle cx="46" cy="19" r="6.5" fill="#ffb300"/><circle cx="68" cy="19" r="6.5" fill="#5c1a0b"/>
  <text class="bar" x="{W / 2}" y="24" text-anchor="middle" fill="#b08a6e">{esc(c['handle'])}@phoenix: ~/{esc(c['handle'])} — zsh — 1000×{H}</text>
  <rect y="38" width="{W}" height="1" fill="#3a1408"/>
  {"".join(rows)}
  <rect width="{W}" height="{H}" rx="14" fill="none" stroke="url(#tglow)" stroke-opacity=".55" stroke-width="2"/>
</g>
</svg>"""


# ══════════════════════════════════════════════════════════════════
#  PROJECT CARDS
# ══════════════════════════════════════════════════════════════════
def _emblem(kind: str) -> str:
    """Little glowing sigils drawn on the right side of each card."""
    if kind == "spine":
        segs = []
        for i in range(7):
            y = -78 + i * 24
            w = 34 - abs(i - 3) * 3
            segs.append(
                f'<rect x="{-w / 2}" y="{y}" width="{w}" height="16" rx="7" fill="url(#cardHot)">'
                f'<animate attributeName="opacity" values=".45;1;.45" dur="2.4s" begin="{i * 0.18:.2f}s" repeatCount="indefinite"/></rect>'
                f'<path d="M{-w / 2 - 14},{y + 8} L{-w / 2},{y + 8} M{w / 2},{y + 8} L{w / 2 + 14},{y + 8}" stroke="#ff7b00" stroke-width="3" stroke-linecap="round" opacity=".6"/>'
            )
        # head + arms of a pose figure
        return (
            '<circle cx="0" cy="-104" r="14" fill="none" stroke="#ffd166" stroke-width="3"/>'
            '<path d="M-60,-120 L-18,-70 M60,-120 L18,-70" stroke="#ffb300" stroke-width="4" stroke-linecap="round" opacity=".8"/>'
            + "".join(segs)
        )
    if kind == "lens":
        return (
            '<path d="M0,-96 L64,-70 L64,-10 C64,40 30,70 0,86 C-30,70 -64,40 -64,-10 L-64,-70 Z" fill="none" stroke="#b3200e" stroke-width="3"/>'
            '<path d="M0,-80 L50,-60 L50,-12 C50,28 24,52 0,66 C-24,52 -50,28 -50,-12 L-50,-60 Z" fill="#ff5e00" fill-opacity=".12"/>'
            '<circle cx="-6" cy="-14" r="30" fill="none" stroke="#ffd166" stroke-width="5"/>'
            '<path d="M16,8 L46,38" stroke="#ffd166" stroke-width="9" stroke-linecap="round"/>'
            '<g opacity=".9"><rect x="-30" y="-16" width="48" height="3" fill="#fff4d6">'
            '<animate attributeName="y" values="-40;12;-40" dur="2.6s" repeatCount="indefinite"/></rect></g>'
        )
    if kind == "mask":
        rays = "".join(
            f'<path d="M0,0 L{f1(math.cos(math.radians(a)) * 72)},{f1(math.sin(math.radians(a)) * 72)}" stroke="#ff7b00" stroke-width="2" opacity=".45"/>'
            for a in range(0, 360, 30)
        )
        return (
            f'<g>{rays}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/></g>'
            '<path d="M-70,0 C-40,-46 40,-46 70,0 C40,46 -40,46 -70,0 Z" fill="#140a06" stroke="#ffb300" stroke-width="4"/>'
            '<circle r="22" fill="url(#cardHot)"><animate attributeName="r" values="18;24;18" dur="2.2s" repeatCount="indefinite"/></circle>'
            '<circle r="8" fill="#140a06"/><circle cx="5" cy="-5" r="3" fill="#fff4d6"/>'
            '<path d="M0,-58 L8,-40 L0,-46 L-8,-40 Z M0,58 L8,40 L0,46 L-8,40 Z" fill="#ffd166"/>'
        )
    # "forge" — anvil + rising spark
    return (
        '<path d="M-64,0 L64,0 L44,22 L14,22 L20,60 L-20,60 L-14,22 L-44,22 Z" fill="#2b1810" stroke="#ff7b00" stroke-width="3"/>'
        '<path d="M-70,72 L70,72" stroke="#b3200e" stroke-width="6" stroke-linecap="round"/>'
        + "".join(
            f'<circle cx="{dx}" cy="-6" r="3" fill="#ffd166"><animate attributeName="cy" values="-6;-110" dur="{d}s" begin="{b}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;0" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></circle>'
            for dx, d, b in [(-20, 1.8, 0), (6, 2.2, 0.5), (24, 1.6, 0.9), (-6, 2.0, 1.3)]
        )
    )


def project_card(p: dict) -> str:
    W, H = 600, 300
    chips, cx = [], 32
    for chip in p["stack"]:
        w = len(chip) * 7.6 + 22
        chips.append(
            f'<g transform="translate({cx:.1f},244)"><rect width="{w:.1f}" height="26" rx="13" fill="#2b1208" stroke="#5c1a0b"/>'
            f'<text x="{w / 2:.1f}" y="17.5" text-anchor="middle" class="chip">{esc(chip)}</text></g>'
        )
        cx += w + 8
    bullets = "".join(
        f'<text x="32" y="{150 + i * 27}" class="body"><tspan fill="#ff7b00">▸ </tspan>{esc(b)}</text>'
        for i, b in enumerate(p["points"])
    )
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(p['title'])} — {esc(p['tagline'])}">
<defs><style>
  {fonts_css("cinzel900", "mono400")}
  .title{{font-family:Cinzel,serif;font-weight:900;font-size:30px;letter-spacing:3px}}
  .tag{{font-family:JBMono,monospace;font-size:13px;fill:#ff9a3c}}
  .body{{font-family:JBMono,monospace;font-size:13.5px;fill:#f3dcc4}}
  .chip{{font-family:JBMono,monospace;font-size:12px;fill:#ffd166}}
  .kicker{{font-family:JBMono,monospace;font-size:11px;fill:#b08a6e;letter-spacing:3px}}
</style>
<linearGradient id="cardHot" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#e63900"/><stop offset="1" stop-color="#ffd166"/></linearGradient>
<linearGradient id="cardTitle" x1="0" x2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset=".5" stop-color="#ffb300"/><stop offset="1" stop-color="#ff5e00"/></linearGradient>
<radialGradient id="cardGlow" cx=".86" cy=".45" r=".5"><stop offset="0" stop-color="#ff5e00" stop-opacity=".28"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></radialGradient>
<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00" stop-opacity="0"/><stop offset=".5" stop-color="#ffd166"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></linearGradient>
<clipPath id="cc"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#cc)">
  <rect width="{W}" height="{H}" fill="#120906"/>
  <rect width="{W}" height="{H}" fill="url(#cardGlow)"/>
  <rect y="0" width="220" height="3" fill="url(#edge)"><animate attributeName="x" values="-220;{W}" dur="3.5s" repeatCount="indefinite"/></rect>
  <rect y="{H - 3}" width="220" height="3" fill="url(#edge)"><animate attributeName="x" values="{W};-220" dur="3.5s" repeatCount="indefinite"/></rect>
  <g transform="translate(512,140)">{_emblem(p['emblem'])}</g>
  <text x="32" y="46" class="kicker">{esc(p['kicker'])}</text>
  <text x="30" y="86" class="title" fill="url(#cardTitle)">{esc(p['title'])}</text>
  <text x="32" y="112" class="tag">{esc(p['tagline'])}</text>
  {bullets}
  {"".join(chips)}
  <rect width="{W}" height="{H}" rx="16" fill="none" stroke="#3a1408" stroke-width="2"/>
</g>
</svg>"""


# ══════════════════════════════════════════════════════════════════
#  SECTION HEADERS · DIVIDER · FOOTER
# ══════════════════════════════════════════════════════════════════
def section_header(label: str, index: str) -> str:
    W, H = 1000, 70
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">
<defs><style>
  {fonts_css("cinzel900", "mono400")}
  .h{{font-family:Cinzel,serif;font-weight:900;font-size:30px;letter-spacing:7px}}
  .i{{font-family:JBMono,monospace;font-size:13px;fill:#ff7b00;letter-spacing:2px}}
</style>
<linearGradient id="hg" x1="0" x2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset=".4" stop-color="#ffb300"/><stop offset="1" stop-color="#ff5e00"/></linearGradient>
<linearGradient id="hl" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00"/><stop offset=".6" stop-color="#b3200e" stop-opacity=".6"/><stop offset="1" stop-color="#b3200e" stop-opacity="0"/></linearGradient>
</defs>
<path d="M14,40 C8,30 14,22 18,14 C19,22 26,24 26,33 C26,40 21,46 16,46 C12,46 9,43 9,39 C9,35 12,33 12,33 C12,36 13,38 14,40 Z" fill="url(#hg)">
  <animateTransform attributeName="transform" type="scale" values="1 1;1 1.08;1 .96;1 1" dur="1.4s" additive="sum" repeatCount="indefinite"/>
</path>
<text x="46" y="45" class="h" fill="url(#hg)">{esc(label)}</text>
<text x="{W - 4}" y="45" class="i" text-anchor="end">{esc(index)}</text>
<rect x="46" y="58" width="{W - 46}" height="2" fill="url(#hl)"/>
<circle cy="59" r="3" fill="#ffd166"><animate attributeName="cx" values="46;{W * 0.75:.0f}" dur="4s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="4s" repeatCount="indefinite"/></circle>
</svg>"""


def divider() -> str:
    W, H = 1000, 24
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><linearGradient id="dl" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00" stop-opacity="0"/><stop offset=".5" stop-color="#ff7b00"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></linearGradient>
<radialGradient id="sp"><stop offset="0" stop-color="#fff4d6"/><stop offset=".4" stop-color="#ffb300"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></radialGradient></defs>
<rect y="11" width="{W}" height="2" fill="url(#dl)"/>
<path d="M{W / 2 - 9},12 L{W / 2},3 L{W / 2 + 9},12 L{W / 2},21 Z" fill="#ffb300"/>
<circle cy="12" r="10" fill="url(#sp)"><animate attributeName="cx" values="0;{W}" dur="5s" repeatCount="indefinite"/></circle>
</svg>"""


def footer() -> str:
    W, H = 1200, 200
    ember_css, ember_els = embers(40, W, H, seed=21, y0=H - 30, rise=(120, 180))
    back = flame_strip(W * 2, 110, H - 20, 40, seed=13)
    front = flame_strip(W * 2, 80, H - 6, 56, seed=17)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="The phoenix rests. The build goes on.">
<defs><style>
  {fonts_css("cinzel600", "mono400")}
  {ember_css}
  @keyframes drift{{from{{transform:translateX(0)}}to{{transform:translateX(-{W}px)}}}}
  @keyframes drift2{{from{{transform:translateX(-{W}px)}}to{{transform:translateX(0)}}}}
  .f1{{animation:drift 16s linear infinite}} .f2{{animation:drift2 10s linear infinite}}
  .q{{font-family:Cinzel,serif;font-weight:600;font-size:22px;letter-spacing:5px}}
  .m{{font-family:JBMono,monospace;font-size:12px;fill:#b08a6e;letter-spacing:2px}}
</style>
<linearGradient id="fg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff7b00"/><stop offset=".5" stop-color="#b3200e"/><stop offset="1" stop-color="#2b0a04"/></linearGradient>
<linearGradient id="fg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd166"/><stop offset=".4" stop-color="#ff5e00"/><stop offset="1" stop-color="#5c1a0b"/></linearGradient>
<linearGradient id="fq" x1="0" x2="1"><stop offset="0" stop-color="#ffb300"/><stop offset=".5" stop-color="#fff4d6"/><stop offset="1" stop-color="#ffb300"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0604" stop-opacity="0"/><stop offset=".55" stop-color="#0b0604"/></linearGradient>
<clipPath id="fc"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#fc)">
  <rect width="{W}" height="{H}" fill="url(#fade)"/>
  <g>{ember_els}</g>
  <text x="{W / 2}" y="62" text-anchor="middle" class="q" fill="url(#fq)">THE PHOENIX RESTS · THE BUILD GOES ON</text>
  <text x="{W / 2}" y="88" text-anchor="middle" class="m">// thanks for stopping by — git push --force-with-love</text>
  <g class="f1" opacity=".9"><path d="{back}" fill="url(#fg1)"/></g>
  <g class="f2"><path d="{front}" fill="url(#fg2)" opacity=".9"/></g>
</g>
</svg>"""


PROJECTS = [
    {
        "slug": "vertebrae",
        "kicker": "ANDROID · ON-DEVICE AI",
        "title": "VERTEBRAE",
        "tagline": "yoga motor-skill coach & wellness companion",
        "points": [
            "Live pose scoring — MediaPipe + CameraX",
            "Joint-angle biomechanics, offline voice cues",
            "Mood/sleep tracking, Room DB — zero network",
        ],
        "stack": ["Kotlin", "Compose", "MediaPipe", "Room"],
        "emblem": "spine",
    },
    {
        "slug": "apk-lens",
        "kicker": "SECURITY · MACHINE LEARNING",
        "title": "APK LENS",
        "tagline": "x-ray an Android APK before you install it",
        "points": [
            "Manifest, certs & bytecode via Androguard",
            "Random-forest risk model + VirusTotal",
            "0–10 score: SAFE → CRITICAL, install guard",
        ],
        "stack": ["Python", "Streamlit", "scikit-learn"],
        "emblem": "lens",
    },
    {
        "slug": "maaya26",
        "kicker": "WEB · UI/UX",
        "title": "MAAYA '26",
        "tagline": "the Eclectria portal for PES University's fest",
        "points": [
            "Event portal for MAAYA 2026 · Eclectria",
            "Collage-zine visual identity, hyper-styled UI",
            "Home of Jago, the fest mascot",
        ],
        "stack": ["Web", "UI/UX", "Vercel"],
        "emblem": "mask",
    },
    {
        "slug": "next",
        "kicker": "COMING SOON",
        "title": "NEXT BUILD",
        "tagline": "the next build is already heating up",
        "points": [
            "Spring Boot services, built to scale",
            "LangGraph agents that actually ship",
            "Watch this space — or star to follow",
        ],
        "stack": ["Spring Boot", "LangGraph", "Kotlin"],
        "emblem": "forge",
    },
]

SECTIONS = [
    ("about", "ABOUT ME", "01 / whoami"),
    ("boot", "BOOT SEQUENCE", "02 / ./gradlew bootRun"),
    ("arsenal", "TECH ARSENAL", "03 / stack"),
    ("projects", "FEATURED BUILDS", "04 / projects"),
    ("forge", "THE FORGE", "05 / stats"),
    ("inferno", "INFERNO", "06 / contributions"),
    ("connect", "SUMMON ME", "07 / contact"),
]

SOCIAL_ICONS = [
    ("github", "GitHub", "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"),
    ("linkedin", "LinkedIn", "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"),
    ("email", "Email", "M20 4H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V6c0-1.1-.9-2-2-2zm0 4-8 5-8-5V6l8 5 8-5v2z"),
    ("leetcode", "LeetCode", "M13.483 0a1.374 1.374 0 0 0-.961.438L7.116 6.226l-3.854 4.126a5.266 5.266 0 0 0-1.209 2.104 5.35 5.35 0 0 0-.125.513 5.527 5.527 0 0 0 .062 2.362 5.83 5.83 0 0 0 .349 1.017 5.938 5.938 0 0 0 1.271 1.818l4.277 4.193.039.038c2.248 2.165 5.852 2.133 8.063-.074l2.396-2.392c.54-.54.54-1.414.003-1.955a1.378 1.378 0 0 0-1.951-.003l-2.396 2.392a3.021 3.021 0 0 1-4.205.038l-.02-.019-4.276-4.193c-.652-.64-.972-1.469-.948-2.263a2.68 2.68 0 0 1 .066-.523 2.545 2.545 0 0 1 .619-1.164L9.13 8.114c1.058-1.134 3.204-1.27 4.43-.278l3.501 2.831c.593.48 1.461.387 1.94-.207a1.384 1.384 0 0 0-.207-1.943l-3.5-2.831c-.8-.647-1.766-1.045-2.774-1.202l2.015-2.158A1.384 1.384 0 0 0 13.483 0zm-2.866 12.815a1.38 1.38 0 0 0-1.38 1.382 1.38 1.38 0 0 0 1.38 1.382H20.79a1.38 1.38 0 0 0 1.38-1.382 1.38 1.38 0 0 0-1.38-1.382z"),
    ("instagram", "Instagram", "M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 1 0 0 12.324 6.162 6.162 0 0 0 0-12.324zM12 16a4 4 0 1 1 0-8 4 4 0 0 1 0 8zm6.406-11.845a1.44 1.44 0 1 0 0 2.881 1.44 1.44 0 0 0 0-2.881z"),
]


def social_icon(label: str, path_d: str) -> str:
    """Single-box icon tile matching the phoenix dark-ember theme."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 52 52" width="48" height="48" role="img" aria-label="{esc(label)}">
<defs>
  <radialGradient id="ib" cx=".5" cy=".35" r=".65"><stop offset="0" stop-color="#ff5e00" stop-opacity=".18"/><stop offset="1" stop-color="#140a06" stop-opacity="0"/></radialGradient>
  <linearGradient id="ig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset=".5" stop-color="#ffb300"/><stop offset="1" stop-color="#ff7b00"/></linearGradient>
</defs>
<rect x="1" y="1" width="50" height="50" rx="12" fill="#140a06" stroke="#ff7b00" stroke-opacity=".55" stroke-width="1.5"/>
<rect x="1" y="1" width="50" height="50" rx="12" fill="url(#ib)"/>
<g transform="translate(14,14)">
  <path d="{path_d}" fill="url(#ig)"/>
</g>
</svg>"""


def main():
    out = {
        "phoenix-hero.svg": hero(),
        "about-card.svg": about_card(),
        "boot-terminal.svg": terminal(),
        "divider.svg": divider(),
        "footer.svg": footer(),
    }
    for p in PROJECTS:
        out[f"projects/{p['slug']}.svg"] = project_card(p)
    for slug, label, idx in SECTIONS:
        out[f"headers/{slug}.svg"] = section_header(label, idx)
    for slug, label, path_d in SOCIAL_ICONS:
        out[f"icons/{slug}.svg"] = social_icon(label, path_d)
    for rel, svg in out.items():
        path = ASSETS / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg, encoding="utf-8")
        print(f"forged assets/{rel}  ({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
