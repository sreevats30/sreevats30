#!/usr/bin/env python3
"""
forge.py — turns your GitHub activity into fire.

Generates (into ./generated):
  • phoenix-stats.svg    streak flame, all-time stats, top languages, phoenix rank
  • phoenix-inferno.svg  your contribution graph — a phoenix sweeps across and ignites it

Usage
  python scripts/forge.py --demo                       # offline preview with fake data
  GITHUB_TOKEN=ghp_xxx python scripts/forge.py --user sreevats30

In GitHub Actions it runs daily (see .github/workflows/phoenix-forge.yml).
Stdlib only — no pip installs.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

from svgkit import FIRE_RAMP, esc, fonts_css
import fx

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "generated"
API = "https://api.github.com/graphql"

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
LEVEL_FILL = ["#1f1410", "#5c1a0b", "#a8320f", "#e8590c", "#ffb300"]
RANKS = [  # (min score, title)
    (0, "EMBER"), (150, "SPARK"), (500, "FLAME"), (1200, "BLAZE"), (2500, "INFERNO"), (5000, "PHOENIX"),
]


# ══════════════════════════════════════════════════════════════════
#  DATA
# ══════════════════════════════════════════════════════════════════
def gql(token: str, query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "phoenix-forge"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            payload = json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"GitHub API error {e.code}: {e.read().decode()[:300]}")
    if payload.get("errors"):
        sys.exit(f"GraphQL error: {payload['errors']}")
    return payload["data"]


MAIN_QUERY = """
query($login: String!) {
  user(login: $login) {
    login name createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
    contributionsCollection {
      contributionYears
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""


def fetch(login: str, token: str) -> dict:
    u = gql(token, MAIN_QUERY, {"login": login})["user"]
    if not u:
        sys.exit(f"No GitHub user named {login!r}")
    cc = u["contributionsCollection"]

    # one aliased query for every year → all-time totals + streaks
    years = sorted(cc["contributionYears"])
    parts = [
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
        "{ contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } } }"
        for y in years
    ]
    yd = gql(token, "query($login: String!) { user(login: $login) { %s } }" % " ".join(parts), {"login": login})["user"]
    days: dict[str, int] = {}
    total_all = 0
    for y in years:
        cal = yd[f"y{y}"]["contributionCalendar"]
        total_all += cal["totalContributions"]
        for w in cal["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]

    langs: dict[str, int] = {}
    stars = 0
    for repo in u["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    return {
        "login": u["login"],
        "name": u["name"] or u["login"],
        "followers": u["followers"]["totalCount"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "stars": stars,
        "commits_year": cc["totalCommitContributions"],
        "total_year": cc["contributionCalendar"]["totalContributions"],
        "total_all": total_all,
        "weeks": cc["contributionCalendar"]["weeks"],
        "days": days,
        "langs": langs,
        "demo": False,
    }


def demo_data(login: str) -> dict:
    rnd = random.Random(30)
    today = dt.date.today()
    start = today - dt.timedelta(days=today.isoweekday() % 7 + 52 * 7)
    weeks, days = [], {}
    d = start
    heat = 0.0
    while d <= today:
        week = []
        for _ in range(7):
            if d > today:
                break
            heat = max(0.0, min(1.0, heat + rnd.uniform(-0.25, 0.27)))
            n = 0 if rnd.random() > 0.35 + heat * 0.55 else int(rnd.expovariate(1 / (2 + heat * 9)))
            if (today - d).days < 9:
                n = max(n, 1 + rnd.randint(0, 6))  # keep a live streak in the demo
            days[d.isoformat()] = n
            week.append({"date": d.isoformat(), "contributionCount": n})
            d += dt.timedelta(days=1)
        weeks.append({"contributionDays": week})
    for w in weeks:
        for day in w["contributionDays"]:
            n = day["contributionCount"]
            day["contributionLevel"] = LEVELS[0 if n == 0 else 1 if n < 3 else 2 if n < 6 else 3 if n < 9 else 4]
    total_year = sum(days.values())
    return {
        "login": login, "name": login, "followers": 48, "prs": 63, "issues": 21, "repos": 17, "stars": 112,
        "commits_year": int(total_year * 0.78), "total_year": total_year, "total_all": total_year + 640,
        "weeks": weeks, "days": days,
        "langs": {"Kotlin": 410_000, "Java": 300_000, "Python": 220_000, "TypeScript": 150_000, "JavaScript": 60_000, "CSS": 30_000},
        "demo": True,
    }


def streaks(days: dict[str, int]) -> tuple[int, int]:
    if not days:
        return 0, 0
    today = dt.date.today()
    longest = run = 0
    prev = None
    for ds in sorted(days):
        d = dt.date.fromisoformat(ds)
        if d > today:
            break
        if days[ds] > 0:
            run = run + 1 if prev and (d - prev).days == 1 else 1
            prev = d
            longest = max(longest, run)
    # current streak: today counts if active, otherwise start from yesterday
    cur = 0
    d = today if days.get(today.isoformat(), 0) > 0 else today - dt.timedelta(days=1)
    while days.get(d.isoformat(), 0) > 0:
        cur += 1
        d -= dt.timedelta(days=1)
    return cur, longest


def fmt(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 10_000 else f"{n:,}"


def rank(s: dict) -> tuple[str, float]:
    score = s["total_all"] + s["stars"] * 4 + s["prs"] * 3 + s["followers"] * 2
    title, lo, hi = RANKS[0][1], 0, RANKS[1][0]
    for i, (mn, t) in enumerate(RANKS):
        if score >= mn:
            title, lo = t, mn
            hi = RANKS[i + 1][0] if i + 1 < len(RANKS) else mn
    prog = 1.0 if hi == lo else (score - lo) / (hi - lo)
    return title, max(0.04, min(1.0, prog))


# ══════════════════════════════════════════════════════════════════
#  CARD 1 — THE FORGE (stats)
# ══════════════════════════════════════════════════════════════════
ICONS = {  # 16×16 glyph paths
    "fire": "M8 1c1 3 4 4 4 8a4 4 0 0 1-8 0c0-2 1-3 2-4 0 2 1 3 2 3-1-2 0-5 0-7z",
    "commit": "M8 5a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM0 7h4.5v2H0zm11.5 0H16v2h-4.5z",
    "pr": "M4 2a2 2 0 1 0 1 3.7V10.3A2 2 0 1 0 6 14V5.7A2 2 0 0 0 4 2zm8 8.3V6c0-1.7-1.3-3-3-3H8V1L5 4l3 3V5h1c.6 0 1 .4 1 1v4.3a2 2 0 1 0 2 0z",
    "issue": "M8 1a7 7 0 1 0 0 14A7 7 0 0 0 8 1zm0 2a5 5 0 1 1 0 10A5 5 0 0 1 8 3zm-1 2h2v4H7zm0 5h2v2H7z",
    "star": "M8 .8l2.2 4.6 5 .7-3.6 3.5.9 5L8 12.2 3.5 14.6l.9-5L.8 6.1l5-.7z",
    "repo": "M3 1h10v12H5a1 1 0 0 0 0 2h8v1H5a2 2 0 0 1-2-2zm2 2v8h6V3z",
    "people": "M5.5 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6zm5-1a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5zM0 15c0-3 2.5-5 5.5-5s5.5 2 5.5 5zm11.5 0c0-1.8-.6-3.3-1.7-4.4.5-.1 1-.1 1.2-.1 2.5 0 4.5 1.8 4.5 4.5z",
}


def stats_svg(s: dict) -> str:
    W, H = 1000, 320
    cur, longest = streaks(s["days"])
    title, prog = rank(s)
    rows = [
        ("fire", "All-time contributions", fmt(s["total_all"])),
        ("commit", "Commits · last 12 months", fmt(s["commits_year"])),
        ("pr", "Pull requests", fmt(s["prs"])),
        ("issue", "Issues opened", fmt(s["issues"])),
        ("star", "Stars earned", fmt(s["stars"])),
        ("repo", "Public repositories", fmt(s["repos"])),
        ("people", "Followers", fmt(s["followers"])),
    ]
    row_svg = "".join(
        f'<g transform="translate(330,{84 + i * 31})"><g class="row" style="animation-delay:{0.15 + i * 0.09:.2f}s">'
        f'<path d="{ICONS[ic]}" fill="#ff7b00" transform="translate(0,-13)"/>'
        f'<text x="28" y="0" class="lbl">{esc(label)}</text>'
        f'<text x="300" y="0" class="val" text-anchor="end">{esc(val)}</text>'
        f'<rect x="28" y="9" width="272" height="1" fill="#2b1810"/></g></g>'
        for i, (ic, label, val) in enumerate(rows)
    )

    # languages
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1])[:6]
    tot = sum(v for _, v in langs) or 1
    bar, legend, x = [], [], 0.0
    BW = 290
    for i, (name, size) in enumerate(langs):
        w = BW * size / tot
        col = FIRE_RAMP[i]
        bar.append(f'<rect x="{x:.1f}" width="{max(w - 2, 1):.1f}" height="12" fill="{col}"/>')
        x += w
        lx, ly = (i % 2) * 150, 54 + (i // 2) * 34
        legend.append(
            f'<g transform="translate({lx},{ly})"><g class="row" style="animation-delay:{0.4 + i * 0.08:.2f}s">'
            f'<circle cx="6" cy="-5" r="6" fill="{col}"/><text x="18" y="0" class="lbl">{esc(name)}</text>'
            f'<text x="18" y="17" class="pct">{100 * size / tot:.1f}%</text></g></g>'
        )

    demo = (
        f'<text x="{W - 30}" y="{H - 12}" text-anchor="end" class="demo">DEMO DATA · run the Action for real stats</text>'
        if s["demo"] else ""
    )
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="GitHub stats for {esc(s['login'])}: {cur} day streak, {s['total_all']} contributions">
<defs><style>
  {fonts_css("cinzel900", "mono400", "mono700")}
  .big{{font-family:Cinzel,serif;font-weight:900}}
  .cap{{font-family:JBMono,monospace;font-size:11px;letter-spacing:3px;fill:#b08a6e}}
  .lbl{{font-family:JBMono,monospace;font-size:13.5px;fill:#f3dcc4}}
  .val{{font-family:JBMono,monospace;font-weight:700;font-size:15px;fill:#ffd166}}
  .pct{{font-family:JBMono,monospace;font-size:11.5px;fill:#b08a6e}}
  .demo{{font-family:JBMono,monospace;font-size:10px;fill:#ff5e00;letter-spacing:1px}}
  .row{{opacity:0;animation:fadeUp .7s cubic-bezier(.2,.8,.2,1) forwards}}
  @keyframes fadeUp{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:translateY(0)}}}}
  @keyframes flick{{0%,100%{{transform:scale(1,1)}}30%{{transform:scale(1.03,.96)}}60%{{transform:scale(.97,1.05)}}}}
  .flick{{transform-origin:150px 250px;transform-box:view-box;animation:flick 1.6s ease-in-out infinite}}
</style>
<linearGradient id="fl1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7a0f0f"/><stop offset=".45" stop-color="#ff5e00"/><stop offset="1" stop-color="#ffb300"/></linearGradient>
<linearGradient id="fl2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ff7b00"/><stop offset="1" stop-color="#fff4d6"/></linearGradient>
<linearGradient id="num" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4d6"/><stop offset="1" stop-color="#ffb300"/></linearGradient>
<linearGradient id="rk" x1="0" x2="1"><stop offset="0" stop-color="#b3200e"/><stop offset="1" stop-color="#ffd166"/></linearGradient>
<radialGradient id="glw" cx=".15" cy=".6" r=".45"><stop offset="0" stop-color="#ff5e00" stop-opacity=".25"/><stop offset="1" stop-color="#ff5e00" stop-opacity="0"/></radialGradient>
<clipPath id="bar"><rect width="290" height="12" rx="6"/></clipPath>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="#120906"/><rect width="{W}" height="{H}" fill="url(#glw)"/>

<!-- streak flame -->
<g class="flick">
  <path d="M150,44 C170,96 236,120 236,190 A86,86 0 0 1 64,190 C64,150 86,128 104,108 C102,140 116,158 134,164 C118,128 130,84 150,44 Z" fill="url(#fl1)" filter="url(#soft)" opacity=".7"/>
  <path d="M150,44 C170,96 236,120 236,190 A86,86 0 0 1 64,190 C64,150 86,128 104,108 C102,140 116,158 134,164 C118,128 130,84 150,44 Z" fill="url(#fl1)"/>
  <path d="M150,120 C160,150 196,164 196,206 A46,46 0 0 1 104,206 C104,182 118,170 128,160 C128,178 136,188 146,190 C138,170 142,144 150,120 Z" fill="url(#fl2)" opacity=".95"/>
</g>
<text x="150" y="228" text-anchor="middle" class="big" font-size="46" fill="#140a06" opacity=".55">{cur}</text>
<text x="150" y="225" text-anchor="middle" class="big" font-size="46" fill="#fff4d6">{cur}</text>
<text x="150" y="266" text-anchor="middle" class="cap" fill="#ffb300">DAY STREAK</text>
<text x="150" y="288" text-anchor="middle" class="pct">longest · {longest} days</text>

<!-- stats -->
<text x="330" y="44" class="cap">THE FORGE · {esc(s['login'].upper())}</text>
{row_svg}

<!-- languages + rank -->
<g transform="translate(680,0)">
  <text x="0" y="44" class="cap">TOP LANGUAGES</text>
  <g transform="translate(0,60)">
    <g clip-path="url(#bar)"><rect width="290" height="12" fill="#2b1810"/>
      <g>{"".join(bar)}<animateTransform attributeName="transform" type="scale" from="0 1" to="1 1" dur="1.2s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></g>
    </g>
    <g transform="translate(0,4)">{"".join(legend)}</g>
  </g>
  <text x="0" y="230" class="cap">PHOENIX RANK</text>
  <text x="0" y="262" class="big" font-size="24" fill="url(#num)" letter-spacing="4">{title}</text>
  <rect x="0" y="276" width="290" height="8" rx="4" fill="#2b1810"/>
  <rect x="0" y="276" width="{290 * prog:.1f}" height="8" rx="4" fill="url(#rk)">
    <animate attributeName="width" from="0" to="{290 * prog:.1f}" dur="1.4s" fill="freeze"/></rect>
</g>
<text x="330" y="{H - 16}" class="pct" font-size="10">forged {stamp} · refreshes daily</text>
{demo}
<rect width="{W}" height="{H}" rx="16" fill="none" stroke="#3a1408" stroke-width="2"/>
<line x1="300" y1="36" x2="300" y2="{H - 36}" stroke="#2b1810"/><line x1="650" y1="36" x2="650" y2="{H - 36}" stroke="#2b1810"/>
</g>
</svg>"""


# ══════════════════════════════════════════════════════════════════
#  CARD 2 — INFERNO (contribution graph set alight)
# ══════════════════════════════════════════════════════════════════
def inferno_svg(s: dict) -> str:
    W, H = 1000, 292
    CELL, GAP = 13, 4
    STEP = CELL + GAP
    X0, Y0 = 52, 122
    LANE = 80  # the phoenix's flight lane, above the grid
    weeks = s["weeks"][-53:]
    CROSS, T = 6.5, 10.0  # seconds for the phoenix to cross / full loop
    X_FROM, X_TO = -80, W + 80

    css = [f"@keyframes ig0{{0%{{fill:{LEVEL_FILL[0]}}}1.5%{{fill:#7a2a10}}7%,100%{{fill:{LEVEL_FILL[0]}}}}}"]
    for lv in range(1, 5):
        css.append(
            f"@keyframes ig{lv}{{0%{{fill:{LEVEL_FILL[lv]}}}1.2%{{fill:#fff4d6}}3.5%{{fill:#ffd166}}"
            f"{6 + lv}%,100%{{fill:{LEVEL_FILL[lv]}}}}}"
        )

    cells, months = [], []
    last_month, last_wi = None, -9
    for wi, week in enumerate(weeks):
        x = X0 + wi * STEP
        t_hit = (x + CELL / 2 - X_FROM) / (X_TO - X_FROM) * CROSS
        days = week["contributionDays"]
        if days:
            m = dt.date.fromisoformat(days[0]["date"]).strftime("%b")
            if m != last_month and wi < len(weeks) - 2:
                if months and wi - last_wi < 3:
                    months.pop()  # previous label was a sliver of a month — drop it
                months.append(f'<text x="{x}" y="{Y0 - 10}" class="m">{m}</text>')
                last_month, last_wi = m, wi
        for day in days:
            wd = (dt.date.fromisoformat(day["date"]).isoweekday()) % 7  # Sun=0
            lv = LEVELS.index(day.get("contributionLevel", "NONE")) if day.get("contributionLevel") in LEVELS else 0
            y = Y0 + wd * STEP
            cells.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{LEVEL_FILL[lv]}" '
                f'style="animation:ig{lv} {T}s linear {t_hit + wd * 0.025:.2f}s infinite">'
                f'<title>{day["date"]}: {day["contributionCount"]} contributions</title></rect>'
            )

    legend = "".join(
        f'<rect x="{W - 190 + i * 18}" y="{H - 30}" width="13" height="13" rx="3" fill="{c}"/>' for i, c in enumerate(LEVEL_FILL)
    )
    demo = f'<text x="52" y="{H - 14}" class="demo">DEMO DATA · run the Action for real stats</text>' if s["demo"] else ""
    grid_mid = Y0 + 3 * STEP + CELL / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{s['total_year']} contributions in the last year">
<defs><style>
  {fonts_css("cinzel900", "mono400")}
  .m,.d{{font-family:JBMono,monospace;font-size:11px;fill:#b08a6e}}
  .hd{{font-family:Cinzel,serif;font-weight:900;font-size:20px;fill:#ffd166;letter-spacing:2px}}
  .sub{{font-family:JBMono,monospace;font-size:12px;fill:#ff9a3c}}
  .demo{{font-family:JBMono,monospace;font-size:10px;fill:#ff5e00;letter-spacing:1px}}
  {"".join(css)}
  @keyframes fly{{0%{{transform:translate({X_FROM}px,{LANE + 6}px)}}{CROSS / T * 100 * 0.5:.1f}%{{transform:translate({(X_FROM + X_TO) / 2}px,{LANE - 6}px)}}{CROSS / T * 100:.1f}%{{transform:translate({X_TO}px,{LANE + 6}px)}}100%{{transform:translate({X_TO}px,{LANE + 6}px)}}}}
  .flyer{{animation:fly {T}s linear infinite}}
</style>
<linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="#ff5e00" stop-opacity="0"/><stop offset="1" stop-color="#ffb300" stop-opacity=".35"/></linearGradient>
<clipPath id="ic"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#ic)">
<rect width="{W}" height="{H}" fill="#120906"/>
<text x="52" y="38" class="hd">{fmt(s['total_year'])} contributions</text>
<text x="{W - 50}" y="38" class="sub" text-anchor="end">the phoenix sweeps the last 12 months →</text>
{"".join(months)}
<text x="18" y="{Y0 + STEP + 10}" class="d">Mon</text><text x="18" y="{Y0 + 3 * STEP + 10}" class="d">Wed</text><text x="18" y="{Y0 + 5 * STEP + 10}" class="d">Fri</text>
{"".join(cells)}
<text x="{W - 232}" y="{H - 19}" class="d">ash</text>{legend}<text x="{W - 94}" y="{H - 19}" class="d">molten</text>
{demo}
<g class="flyer">
  <ellipse cx="-120" cy="10" rx="130" ry="12" fill="url(#trail)" opacity=".8"/>
  <ellipse cx="-20" cy="0" rx="70" ry="34" fill="#ff6a00" opacity=".12"/>
  <image href="{fx.image_uri('phoenix-sprite.webp')}" x="-104" y="-50" width="140" height="98">
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" dur="1.2s" repeatCount="indefinite"/></image>
</g>
<rect width="{W}" height="{H}" rx="16" fill="none" stroke="#3a1408" stroke-width="2"/>
</g>
</svg>"""


# ══════════════════════════════════════════════════════════════════
def main():
    ap = argparse.ArgumentParser(description="Forge phoenix-themed GitHub stats SVGs.")
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "sreevats30"))
    ap.add_argument("--demo", action="store_true", help="use fake data (no token / network needed)")
    a = ap.parse_args()

    if a.demo:
        data = demo_data(a.user)
    else:
        token = os.environ.get("PHOENIX_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("Set GITHUB_TOKEN (or PHOENIX_TOKEN), or run with --demo")
        data = fetch(a.user, token)

    OUT.mkdir(exist_ok=True)
    (OUT / "phoenix-stats.svg").write_text(stats_svg(data), encoding="utf-8")
    (OUT / "phoenix-inferno.svg").write_text(inferno_svg(data), encoding="utf-8")
    cur, longest = streaks(data["days"])
    print(f"🔥 forged for @{data['login']}: {data['total_all']} contributions all-time, "
          f"streak {cur} (best {longest}), rank {rank(data)[0]}{'  [DEMO]' if data['demo'] else ''}")


if __name__ == "__main__":
    main()
