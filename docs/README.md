# docs/ — Chicken Run Recompiled static site (GitHub Pages root)

Static, self-contained site for the **Chicken Run Recompiled** project (PS1, USA, `SLUS-01304`).
No build step, no external fonts, no CDNs, no analytics, no cookies.

## Files

| Path | What it is |
|---|---|
| `index.html` | Single-page site: hero, What is this?, The Plan, Tracker, Screenshots, Download, Links, footer. Contains a baked-in fallback snapshot of the tracker. |
| `styles.css` | All styling (night-farm indigo / lantern amber / weathered wood / chicken-wire theme). |
| `app.js` | Fetches `data/tracker.json` and re-renders the tracker blocks; handles copy buttons and nav scroll-spy. Falls back to the inline snapshot when `fetch` fails (e.g. `file://`). |
| `data/tracker.json` | **Single source of truth** for tracker numbers, labels, milestones, verification runs, overlay table and checksums. |
| `assets/favicon.svg` | Original pixel-chicken favicon (SVG). |
| `tools/sync_fallback.mjs` | Optional Node helper that refreshes the inline fallback blocks in `index.html` from `data/tracker.json` using the renderers in `app.js`. |
| `verification-v0.1.2.md` | Commands and numbers behind the v0.1.2 Windows and Linux verification runs. |
| `media/*.webp` | Real 960×720 captures from our Windows x64 static recompilation build. Do not replace with mockups. |

## Preview locally

```powershell
# Option A: static server (live tracker.json fetch), run from the repository root
python -m http.server 8765 --bind 127.0.0.1 --directory docs
# open http://127.0.0.1:8765/

# Option B: just open docs\index.html in a browser (file://)
# The page shows the inline fallback snapshot and a "Built-in snapshot (inline fallback)" pill.
```

## Updating the tracker

Edit `docs/data/tracker.json`:

- `meta.version` / `meta.snapshot` — release label and snapshot date shown next to the data source pill (currently `v0.1.2`, `2026-12-22`).
- `overall.percent` — headline percentage (currently `70`). Keep it equal to the weighted result of `tracks[]`.
- `tracks[]` — the 8 weighted workstreams (`weight` sums to 100, `value` 0–100, `state`: `verified` / `untested`).
  Verified workstreams count at full weight; untested ones count as 0% until a verification run covers them.
  If `overall.percent` disagrees with the weighted result, the page shows the computed value and a warning note.
- `stats[]` — the six snapshot cards.
- `milestones[]` — checklist items with `state: "verified" | "untested"` and an evidence `note`.
  Rendered twice: as tick boxes in **The Plan** and as rows in the **Milestone ledger** table.
- `runs[]` — unattended verification runs (`label`, `platform`, `renderer`, `backend`, `frames`, `native`, `interpreted`, `native_pct`, `wall_s`, `result`, `note`). Rendered as the **Verification runs** table under the milestone ledger.
- `overlays[]` — slot, member, role, archive index, size, code start (file → RAM), load base, CRC-32, state.
- `checksums[]` — rows in the Download checksum table (`copy: false` hides the copy button). Release archive hashes are the SHA-256 values published in `SHA256SUMS.txt` on the v0.1.2 release page.
- `meta.snapshot` — snapshot date shown next to the data source pill.

After editing `tracker.json`, the live site (over HTTP / GitHub Pages) picks the changes up on reload.
To also refresh the `file://` fallback baked into `index.html` (optional):

```powershell
node docs\tools\sync_fallback.mjs
```

## Notes

- External links point at `github.com/nekiklokan/chickenrun-recomp` (repo, releases, release assets), `nekiklokan.github.io/chickenrun-recomp/`
  (Pages tracker), `github.com/RetroPortingToolKit/psxrecomp`, `github.com/nekiklokan/psxrecomp` and `recomp.fyi`.
  If a release asset filename changes, update the Download section in `index.html` and the checksum rows in `tracker.json`.
- Only `.webp` and `.svg` images are used; no new PNGs are added to `docs/`.
- `docs/media/*.webp` are real game captures and remain the property of their respective owners; the project is an unofficial fan project.
