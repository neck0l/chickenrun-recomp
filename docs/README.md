# docs/ folder

Source of the GitHub Pages site for Chicken Run Recompiled (PS1, USA, `SLUS-01304`): https://nekiklokan.github.io/chickenrun-recomp/

The site is static HTML, CSS and JS. No build step, no external fonts, no CDNs, no analytics, no cookies.

## Files

| Path | Purpose |
|---|---|
| `index.html` | Single-page site: hero, about, plan, tracker, screenshots, download, links, footer. Also carries a fallback copy of the tracker blocks. |
| `styles.css` | All styling. |
| `app.js` | Fetches `data/tracker.json` and renders the tracker blocks. Handles copy buttons and nav scroll-spy. Falls back to the inline snapshot when `fetch` fails (e.g. `file://`). |
| `data/tracker.json` | Tracker numbers, labels, milestones, verification runs, overlay table and checksums. |
| `assets/favicon.svg` | Pixel-chicken favicon. |
| `tools/sync_fallback.mjs` | Refreshes the inline fallback blocks in `index.html` from `data/tracker.json` using the renderers in `app.js`. |
| `verification-v0.1.2.md` | Build and run notes for the v0.1.2 verification runs. |
| `technical-notes.md` | Disc layout, checksums, CRTEST.DAT overlay archive, CD-ROM DMA fix and Linux build. |
| `media/*.webp` | 960x720 captures from the Windows x64 build. |

## Preview locally

```powershell
# Static server (live tracker.json fetch), from the repository root
python -m http.server 8765 --bind 127.0.0.1 --directory docs
# open http://127.0.0.1:8765/

# Or just open docs\index.html in a browser (file://)
# The page shows the inline snapshot and a "Built-in snapshot (inline fallback)" pill.
```

## Updating the tracker

Edit `docs/data/tracker.json`:

- `meta.version` / `meta.snapshot`: release label and snapshot date shown next to the data source pill (`v0.1.2`, `2026-12-22`).
- `overall.percent`: headline percentage (`70`). Keep it equal to the weighted result of `tracks[]`.
- `tracks[]`: the 8 weighted workstreams (`weight` sums to 100, `value` 0-100, `state`: `verified` / `untested`). Verified workstreams count at full weight; untested ones count as 0% until a verification run covers them. If `overall.percent` disagrees with the weighted result, the page shows the computed value and a warning.
- `stats[]`: the six snapshot cards.
- `milestones[]`: checklist items with `state: "verified" | "untested"` and an evidence `note`. Rendered as tick boxes in the plan and as rows in the milestone table.
- `runs[]`: unattended verification runs (`label`, `platform`, `renderer`, `backend`, `frames`, `native`, `interpreted`, `native_pct`, `wall_s`, `result`, `note`). Rendered as the verification runs table.
- `overlays[]`: slot, member, role, archive index, size, code start (file → RAM), load base, CRC-32, state.
- `checksums[]`: rows in the download checksum table (`copy: false` hides the copy button). Release archive hashes are the SHA-256 values in `SHA256SUMS.txt` on the v0.1.2 release page.

Over HTTP (GitHub Pages, local server) the page picks up changes on reload. To also refresh the inline fallback used by `file://`:

```powershell
node docs\tools\sync_fallback.mjs
```

## Notes

- External links point at `github.com/nekiklokan/chickenrun-recomp` (repo, releases, release assets), `nekiklokan.github.io/chickenrun-recomp/`, `github.com/RetroPortingToolKit/psxrecomp`, `github.com/nekiklokan/psxrecomp` and `recomp.fyi`. If a release asset filename changes, update the download section in `index.html` and the checksum rows in `tracker.json`.
- Only `.webp` and `.svg` images are used.
- `media/*.webp` are game captures and remain the property of their respective owners; this is an unofficial fan project.
