"""
fx.py — fire effects shared by the banner and the contribution graph.

Everything is SVG that GitHub can render inside an <img>: gradients, SMIL and CSS
animation, and noise-driven filters (feTurbulence + feDisplacementMap) for real-looking fire.
"""
from __future__ import annotations

import base64
import math
import random
from pathlib import Path

from svgkit import f1, ribbon

IMG_DIR = Path(__file__).resolve().parent / "img"

# ── one shared timeline (seconds) ────────────────────────────────
CYCLE = 6.0                     # one full breath
T_INHALE, T_FIRE, T_HOLD_END, T_FADE_END = 1.5, 2.1, 4.2, 4.8


def kt(*secs) -> str:
    """SMIL keyTimes string from seconds on the shared cycle."""
    return ";".join("0" if s == 0 else f"{s / CYCLE:.4f}" for s in secs)


def image_uri(name: str) -> str:
    data = base64.b64encode((IMG_DIR / name).read_bytes()).decode()
    return f"data:image/webp;base64,{data}"


def defs() -> str:
    return """
    <linearGradient id="fireG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff"/><stop offset=".08" stop-color="#fff4c2"/>
      <stop offset=".3" stop-color="#ffc233"/><stop offset=".55" stop-color="#ff6a00"/>
      <stop offset=".8" stop-color="#d42a0a" stop-opacity=".85"/><stop offset="1" stop-color="#6b0f05" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fireCore" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff"/><stop offset=".35" stop-color="#fff1b0"/>
      <stop offset=".7" stop-color="#ffc233" stop-opacity=".8"/><stop offset="1" stop-color="#ff8c1a" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="tongueG" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#fff4c2"/><stop offset=".3" stop-color="#ffc233"/>
      <stop offset=".65" stop-color="#ff6a00"/><stop offset="1" stop-color="#c2260e" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="blobG"><stop offset="0" stop-color="#fff1b0"/><stop offset=".45" stop-color="#ff9a1f"/><stop offset=".8" stop-color="#e0400a" stop-opacity=".7"/><stop offset="1" stop-color="#a01a08" stop-opacity="0"/></radialGradient>
    <radialGradient id="impactG"><stop offset="0" stop-color="#fff4c2"/><stop offset=".3" stop-color="#ffb300" stop-opacity=".85"/><stop offset=".7" stop-color="#ff4d00" stop-opacity=".35"/><stop offset="1" stop-color="#ff4d00" stop-opacity="0"/></radialGradient>
    <radialGradient id="mouthG"><stop offset="0" stop-color="#fff4c2"/><stop offset=".4" stop-color="#ffb300" stop-opacity=".8"/><stop offset="1" stop-color="#ff4d00" stop-opacity="0"/></radialGradient>

    <!-- boiling fire: noise-displaced -->
    <filter id="burn" x="-40%" y="-60%" width="180%" height="220%">
      <feTurbulence type="fractalNoise" baseFrequency="0.018 0.035" numOctaves="3" seed="4" result="n">
        <animate attributeName="baseFrequency" values="0.018 0.035;0.024 0.045;0.016 0.03;0.018 0.035" dur="0.9s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="34" xChannelSelector="R" yChannelSelector="G" result="d"/>
      <feGaussianBlur in="d" stdDeviation="1.2"/>
    </filter>
    <filter id="burnSoft" x="-40%" y="-60%" width="180%" height="220%">
      <feTurbulence type="fractalNoise" baseFrequency="0.03 0.05" numOctaves="2" seed="9" result="n">
        <animate attributeName="baseFrequency" values="0.03 0.05;0.036 0.06;0.03 0.05" dur="0.7s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="20" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="burnSmall" x="-30%" y="-60%" width="160%" height="200%">
      <feTurbulence type="fractalNoise" baseFrequency="0.05 0.03" numOctaves="2" seed="11" result="n">
        <animate attributeName="baseFrequency" values="0.05 0.03;0.06 0.04;0.045 0.028;0.05 0.03" dur="0.8s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="11" xChannelSelector="R" yChannelSelector="G"/>
    </filter>

    <!-- living painting: only the hot (bright) parts of the image ripple like real flame -->
    <filter id="living" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.011 0.028" numOctaves="2" seed="3" result="n">
        <animate attributeName="baseFrequency" values="0.011 0.028;0.014 0.036;0.01 0.025;0.011 0.028" dur="1.6s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G" result="wavy"/>
      <feColorMatrix in="SourceGraphic" type="matrix"
        values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.6 1.1 0.1 0 -0.55" result="hot"/>
      <feComposite in="wavy" in2="hot" operator="in" result="flick"/>
      <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="flick"/></feMerge>
    </filter>
    <!-- bloom: bright parts blurred + brightened, blended with screen -->
    <filter id="bloom" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix" values="1.5 0 0 0 -0.25  0 1.2 0 0 -0.25  0 0 .6 0 -0.2  0 0 0 1 0" result="b"/>
      <feGaussianBlur in="b" stdDeviation="10"/>
    </filter>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
    """


def fire_breath(origin, angle: float, length: float) -> tuple[str, str]:
    """Fire stream from `origin` along `angle` (deg). Returns (svg, css)."""
    L = length
    cone = f"M0,-5 C{L * .25},-14 {L * .6},-30 {L * .92},-52 C{L * 1.06},-34 {L * 1.06},34 {L * .92},52 C{L * .6},30 {L * .25},14 0,5 Z"
    core = f"M0,-3 C{L * .2},-6 {L * .45},-10 {L * .7},-14 C{L * .78},-5 {L * .78},5 {L * .7},14 C{L * .45},10 {L * .2},6 0,3 Z"
    halo = f"M0,-10 C{L * .3},-30 {L * .6},-55 {L},-80 L{L},80 C{L * .6},55 {L * .3},30 0,10 Z"
    rnd = random.Random(77)
    blobs, css = [], []
    for i in range(16):
        dur = rnd.uniform(0.5, 0.8)
        delay = -rnd.uniform(0, dur)
        off = rnd.uniform(-12, 12)
        r_end = rnd.uniform(22, 38)
        css.append(
            f"@keyframes bl{i}{{0%{{transform:translate(0,0) scale(.15);opacity:1}}"
            f"75%{{opacity:.9}}100%{{transform:translate({L * rnd.uniform(.88, 1.02):.0f}px,{off * 2.4:.0f}px) scale(1);opacity:0}}}}"
        )
        blobs.append(f'<circle r="{r_end:.0f}" fill="url(#blobG)" style="animation:bl{i} {dur:.2f}s linear {delay:.2f}s infinite"/>')
    k = kt(0, T_FIRE - 0.01, T_FIRE + 0.25, T_HOLD_END, T_FADE_END, CYCLE)
    mk = kt(0, T_INHALE, T_FIRE, T_HOLD_END, T_FADE_END, CYCLE)
    svg = f"""<g transform="translate({f1(origin[0])},{f1(origin[1])})">
  <circle r="26" fill="url(#mouthG)" opacity="0">
    <animate attributeName="opacity" values="0;.15;1;.9;0;0" keyTimes="{mk}" dur="{CYCLE}s" repeatCount="indefinite"/></circle>
  <g transform="rotate({angle:.1f})">
    <g opacity="0">
      <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{k}" dur="{CYCLE}s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="scale" values="0.05 .4;0.05 .4;1 1;1.02 1.05;1.12 1.2;1.12 1.2" keyTimes="{k}" dur="{CYCLE}s" repeatCount="indefinite"/>
      <path d="{halo}" fill="#ff4d00" opacity=".22" filter="url(#glow)"/>
      <g filter="url(#burn)"><path d="{cone}" fill="url(#fireG)"/>{"".join(blobs)}</g>
      <path d="{core}" fill="url(#fireCore)" filter="url(#burnSoft)"/>
      <animateTransform attributeName="transform" type="scale" additive="sum" values="1 1;1 1.06;1 .95;1 1" dur=".24s" repeatCount="indefinite"/>
    </g>
  </g>
</g>"""
    return svg, "".join(css)


def impact(x: float, y: float) -> str:
    """Where the breath hits the ground: flare, licking flames, a spray of sparks."""
    k = kt(0, T_FIRE + 0.15, T_FIRE + 0.45, T_HOLD_END + 0.1, T_FADE_END + 0.5, CYCLE)
    rnd = random.Random(31)
    tongues = "".join(
        f'<path d="{ribbon((dx, 0), (dx + rnd.uniform(-10, 10), -h * .35), (dx + rnd.uniform(-22, 22), -h * .7), (dx + rnd.uniform(-14, 14), -h), w, 0, n=18, swell=.5)}" fill="url(#tongueG)"/>'
        for dx, h, w in [(-66, 44, 22), (-38, 78, 30), (-8, 112, 38), (22, 94, 32), (50, 64, 26), (76, 40, 18)]
    )
    sparks = []
    for _ in range(18):
        ang = math.radians(rnd.uniform(-170, -10))
        dist = rnd.uniform(60, 160)
        tx, ty = math.cos(ang) * dist, math.sin(ang) * dist
        b = T_FIRE + 0.2 + rnd.uniform(0, 1.8)
        d = rnd.uniform(0.6, 1.1)
        ks = kt(0, b, b + 0.1 * d, b + 0.7 * d, b + d, CYCLE)
        sparks.append(
            f'<circle r="{rnd.uniform(1.4, 2.8):.1f}" fill="{rnd.choice(["#fff4c2", "#ffd166", "#ffb300"])}" opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;.8;0;0" keyTimes="{ks}" dur="{CYCLE}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;{tx * .12:.0f} {ty * .12:.0f};{tx:.0f} {ty:.0f};{tx * 1.1:.0f} {ty * .6 + 40:.0f};{tx * 1.1:.0f} {ty * .6 + 40:.0f}" '
            f'keyTimes="{ks}" dur="{CYCLE}s" repeatCount="indefinite"/></circle>'
        )
    return f"""<g transform="translate({x:.0f},{y:.0f})">
  <ellipse rx="160" ry="42" fill="url(#impactG)" opacity="0">
    <animate attributeName="opacity" values="0;0;1;.85;0;0" keyTimes="{k}" dur="{CYCLE}s" repeatCount="indefinite"/></ellipse>
  <g filter="url(#burn)" opacity="0">
    <animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{k}" dur="{CYCLE}s" repeatCount="indefinite"/>
    <g transform="scale(1,0)"><animateTransform attributeName="transform" type="scale" values="1 0;1 0;1 1;1 1.1;1 .2;1 0" keyTimes="{k}" dur="{CYCLE}s" repeatCount="indefinite"/>{tongues}</g>
  </g>
  {"".join(sparks)}
</g>"""
