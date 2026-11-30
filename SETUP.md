# 🔥 Phoenix profile — setup

## 1 · Create the special repo
On GitHub, create a **public** repo named exactly **`sreevats30`** (same as the username).
GitHub will say *"✨ You found a secret! sreevats30/sreevats30 is a special repository…"* — that's the one.
Leave it empty (no README / license).

## 2 · Push this folder
```bash
cd sreevats30            # this unzipped folder
git init -b main
git add .
git commit -m "🔥 phoenix rises"
git remote add origin https://github.com/sreevats30/sreevats30.git
git push -u origin main
```

## 3 · Light the forge
Repo → **Actions** → (enable workflows if asked) → **Phoenix Forge 🔥** → **Run workflow**.
In ~30 s it commits fresh `generated/phoenix-stats.svg` + `generated/phoenix-inferno.svg`
with your real numbers (the shipped ones say **DEMO DATA**). After that it refreshes itself twice a day.

> If the run fails with a 403 on `git push`: **Settings → Actions → General → Workflow permissions → Read and write**.

**Optional — count private contributions:** create a classic token with the `read:user` scope,
add it as a repo secret named `PHOENIX_TOKEN`. The workflow picks it up automatically.

## 4 · Make it yours
| What | Where |
|---|---|
| Name, title, tagline, motto, rotating ring text | `CONFIG` in `scripts/build_assets.py` |
| Project cards (title, bullets, stack chips, emblem) | `PROJECTS` in `scripts/build_assets.py` |
| Section titles | `SECTIONS` in `scripts/build_assets.py` |
| About-me code, skill icons, links | `README.md` |

Then re-forge and push:
```bash
python scripts/build_assets.py
git add . && git commit -m "re-forge" && git push
```
Emblems available for cards: `spine`, `lens`, `mask`, `forge`.

## 5 · Preview locally
```bash
python scripts/forge.py --demo     # demo stats (no token needed)
python -m http.server 8000         # open http://localhost:8000/preview.html
```
Real stats locally: `GITHUB_TOKEN=ghp_xxx python scripts/forge.py --user sreevats30`

## Notes
- Everything is plain Python 3.8+ — no `pip install`.
- The phoenix is a painting from Pixabay (free to use, see `scripts/img/CREDITS.md`). Its fire effects live in `scripts/fx.py`; `CYCLE` there sets how often it breathes.
- To use a different phoenix image: replace `scripts/img/phoenix-hero.webp` (dark background works best), set its size and beak position in `PHOENIX` in `scripts/build_assets.py`, and re-run it.
- All SVGs embed their fonts (Cinzel + JetBrains Mono, OFL — see `scripts/fonts/`), so they look identical everywhere.
- GitHub caches images for a few minutes; hard-refresh if a change doesn't show right away.
- maaya26 links to `github.com/sreevats30/maaya26` — make the repo public (or swap the link) so visitors don't hit a 404.
