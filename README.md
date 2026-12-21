# Chicken Run - PS1 static recompilation (v0.1.1)

Native Windows x64 static recompilation of *Chicken Run* for the original PlayStation (USA, `SLUS-01304`), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game's MIPS R3000A code is translated to C, compiled natively, and run against psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

No game files, BIOS images, generated code or compiled binaries are committed to this repository. Release packages also contain no disc image and no retail BIOS.

![Chicken Run Recompiled: title screen](docs/media/title.webp)

## Status at a Glance

**Tracker: ~70% complete.** Detailed numbers and milestone checks live in [docs/data/tracker.json](docs/data/tracker.json) and on the [Coverage & Progress Tracker](https://neck0l.github.io/chickenrun-recomp/).

**Works now (verified in this alpha, USA `SLUS-01304`):**

- Cold boot through the bundled OpenBIOS backend (and through a retail SCPH-5501 backend when supplied) past the Aardman/Blitz/Eidos logos and intro FMV to the **title screen** ("Chicken Run - Start Game / Load Game").
- **Fowler's hut main menu** after pressing START at the title; selecting the Door starts a new game.
- **New-game intro cutscene** with the film's cast (Ginger and Mac planning the wire-cutter escape) and on-screen dialogue.
- **Gameplay start** with the in-game HUD help buttons (Jump / Action / Inventory), character movement and action inputs, and the **pause menu** (Return to Game, Quit Game, volume and vibration options).
- **All 5 code overlays** from `CRTEST.DAT` (VID, SUB1, SUB2, SUB4, DEB) statically recompiled at `0x800BAF7C`: 5/5 images, 7,740 audited static variants linked into the release executable.
- **99.98% native guest instructions** on the 10,500-frame verified route (boot -> title -> hut menu -> intro cutscene -> gameplay start and movement): 3,978,341,158 native vs 796,422 interpreted instructions, all five overlay dispatches static.
- **Memory-card probe** is reached at boot; settings persist beside the executable and memory cards use `saves/` next to it.

**Not yet tested / known limits:**

- Acts 2-3, boss levels, mini-games (egg catch, catapult, seesaw, crate engine, dog chase, etc.), endings and full playthroughs are untested.
- Memory-card save/load inside the game is untested (only the boot-time card probe has run).
- Audio is present and non-silent at boot, but music/voice mixing and XA streaming have not been verified by ear across the game.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter at lower speed.
- Only the USA release (`SLUS-01304`) is supported. Europe (`SLES-03285`) and UK (`SLES-03188`) discs are not supported.

![Chicken Run Recompiled: gameplay start with HUD help buttons](docs/media/gameplay-hud.webp)

## Coverage & Progress Tracker

| Milestone | State | Notes |
|---|---|---|
| Disc analysis, hashes, ISO9660, `SYSTEM.CNF`, boot EXE | Verified | Track 01 SHA-1 `3e5ff2ca9fd62c33817ec909d502137d59bcebe9`, `SLUS_013.04` |
| Main EXE static recompilation (`SLUS_013.04`) | Verified | 1,224 first-pass seeds, 2,429 dispatch entries, 197 generated C shards |
| Five `CRTEST.DAT` overlays located, extracted, statically recompiled | Verified | 5/5 images, 7,740 audited variants, load base `0x800BAF7C` |
| CD-ROM DMA runtime fix (in-flight transfer latch) | Verified | psxrecomp fork commit `80b80138` (`chickenrun-cd-dma`) |
| Cold boot, logos, intro FMV | Verified | OpenBIOS and SCPH-5501 backends |
| Title screen | Verified | Start Game / Load Game |
| Fowler's hut main menu | Verified | Entered from title via START |
| New-game intro cutscene | Verified | Ginger / Mac dialogue |
| Gameplay start, HUD help buttons, movement, pause | Verified | Jump / Action / Inventory overlay, movement inputs |
| Acts 2-3, boss levels, mini-games, endings | Untested | Rest of the game pending |
| Memory-card save/load in game | Untested | Pending |
| **Overall project tracker** | **~70%** | Boot-to-gameplay route verified; full-game coverage pending |

## What You Need

- Your own legal **Chicken Run (USA, `SLUS-01304`)** disc dump:
  - `.cue` + `.bin` raw Mode 2/2352 track. Convert `.chd` to CUE/BIN first (MAME `chdman extractcd`, or `psxrecomp\tools\psx_chd.py` with `libchdr`); the packaged launcher accepts CUE/BIN.
- **BIOS:**
  - **OpenBIOS** is bundled (MIT, from PCSX-Redux, recompiled by psxrecomp) and verified to reach the title screen, menus, intro and gameplay start.
  - Optional: your own **SCPH-5501 (USA v3.0)** dump (`scph5501.bin`) to use the linked retail BIOS backend.
- **Windows x64** for the packaged build. Building from source additionally needs Python 3.11+, Git (or the source zip) and the portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x).

<details>
<summary>Expected disc and BIOS checksums</summary>

| Check | USA Original (`SLUS-01304`) |
|---|---|
| Serial / volume ID | `SLUS-01304` / `SLUS-01304` |
| Region / video | NTSC-U, 59.94 Hz |
| Track 01 size | 559,157,424 bytes (237,737 x 2352, single Mode 2/2352 data track) |
| Track 01 MD5 | `d9cc861c639ed4c9d80e7f41f7670a2f` |
| Track 01 SHA-1 | `3e5ff2ca9fd62c33817ec909d502137d59bcebe9` |
| Track 01 SHA-256 | `2564c9fd492a8faaeafc525e0dcd7806669a5bd74fc3f10e17a99761648b4a75` |
| Track 01 CRC32 | `342e3904` |
| TOC fingerprint (`psxrecomp-toc-v1`) | `1c992621a41e65ad5a31ad25c7c74084143d29c4228def7eecc30dd4a9628227` |
| Boot EXE | `SLUS_013.04`, 620,544 bytes, SHA-256 `584d3619b4ddabab0f8445dc97f987898bafba558cc5c1b0342da9ee3bf175d7` |
| Retail BIOS (optional) | SCPH-5501: SHA-256 `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |

</details>

## Download

Release packages are attached to the [v0.1.1 release](https://github.com/neck0l/chickenrun-recomp/releases/tag/v0.1.1):

- `ChickenRunRecomp-0.1.1-windows-x64.zip` - runnable Windows build (executable, runtime libraries, OpenBIOS, mod catalog, input maps, docs). No disc, no retail BIOS, no generated code.
- `chickenrun-recomp-v0.1.1-src.zip` - full source tree with `psxrecomp` and `recomp-ui` submodule contents for building locally (no `.git`, no binaries, no disc/BIOS).
- `SHA256SUMS.txt` - checksums for both archives.

Machine-readable metadata lives in `.recomp.json` (recomp.board / recomp.fyi) and `launcher.json` (launcher front-end manifest, also included in the Windows package).

The repository itself contains only source code, metadata, AOT overlay profile, docs and the tracker; never game data.

## Quick Start (from the release package)

1. Download and unzip `ChickenRunRecomp-0.1.1-windows-x64.zip`.
2. Run `ChickenRunRecomp.exe`.
3. In the launcher choose your own `Chicken Run (USA)` disc (`.cue` + `.bin`; convert `.chd` first). Optionally select your own `scph5501.bin`; otherwise keep the bundled OpenBIOS.
4. Press START at the title screen, then CROSS (X) on the Door in Fowler's hut to begin a new game.

## Building from Source

With submodules checked out at their pinned commits (`psxrecomp` points to the `neck0l/psxrecomp` fork, branch `chickenrun-cd-dma`, commit `80b80138`; `recomp-ui` `6b3e908`):

```powershell
# One-time: make the portable Clang/CMake/Ninja pack available
$env:PSXRECOMP_TOOLCHAIN_DIR = 'C:\path\to\cmake-clang-v1'
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# Build the release executable from your own CUE/BIN (disc is prepared into disc\)
python psxrecomp\tools\title.py build --project-root . --manifest title.toml --mode release `
  --disc "C:\path\to\ChickenRun.cue" --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/scph5501.bin `
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

`title.py build` regenerates the static overlays from the original disc using `aot/overlays.json` (5 images / 7,740 audited variants) and compiles the game C, the static overlay shards and the OpenBIOS + SCPH-5501 BIOS backends. Output: `build\release\ChickenRunRecomp.exe`.

A `.chd` can be converted to CUE/BIN with MAME `chdman extractcd` (or `psxrecomp\tools\psx_chd.py` with `libchdr`) before building. `game.toml` verifies the Track 01 digest before doing any work.

To regenerate the AOT overlay profile from an extracted disc tree (`analysis\disc_extracted` with `SLUS_013.04` and `CRTEST.DAT`):

```powershell
python tools\make_aot_profile.py --extracted analysis\disc_extracted --out aot\overlays.json
```

## Technical Notes

### Disc and boot executable

- Source: CHD v5 (306,617,345 bytes), single Mode 2/RAW data track, 237,737 frames; extracted Track 01 `ChickenRun.bin` = 559,157,424 bytes.
- ISO9660 volume `SLUS-01304`, publisher `EIDOS_INTERACTIVE`; 46 files plus `ENG\` (16 `.STR` FMVs, 26 `.XA` streams, `CRTEST.DAT`, `DUMMY.`, `SLUS_013.04`, `SYSTEM.CNF`).
- `SYSTEM.CNF`: `BOOT = cdrom:\SLUS_013.04;1`, `TCB = 4`, `EVENT = 10`, `STACK = 801FFF00`.
- `SLUS_013.04`: PS-X EXE, 620,544 bytes, load `0x80010000`, entry `0x8008783C`, text `0x97000`, stack `0x801FFF00`.
- Main EXE: 2,429 dispatch entries, 197 generated C shards, 1,224 first-pass JAL seeds.

### Five overlays in `CRTEST.DAT`

`CRTEST.DAT` (77,174,784 bytes) is the Blitz/ISL archive (`u32 magic 0x12345678`, 579 12-byte records `{u32 name_hash, u32 sector, u32 size}`, payload from `0x4000` on 0x800 boundaries). The main EXE's loader at `0x80030B64` selects one of five members from the filename table at `0x8009CA6C` and copies it raw into the shared overlay slot at `0x800BAF7C`:

| Slot | Member | Archive index | Size | Code start (file -> RAM) |
|---:|---|---:|---:|---|
| 0 | `BIN\VID_OVL.BIN` (MDEC movie player) | 255 | 84,072 | `0x350` -> `0x800BB2CC` |
| 1 | `BIN\SUB1_OVL.BIN` (dog chase) | 256 | 28,796 | `0x480` -> `0x800BB3FC` |
| 2 | `BIN\SUB2_OVL.BIN` (catapult/seesaw/fireworks) | 257 | 61,204 | `0x7F4` -> `0x800BB770` |
| 3 | `BIN\SUB4_OVL.BIN` (crate engine/construct) | 258 | 91,592 | `0xDB4` -> `0x800BBD30` |
| 4 | `BIN\DEB_OVL.BIN` (debug menu/viewer) | 254 | 26,820 | `0xDE0` -> `0x800BBD5C` |

`aot/overlays.json` (schema `psxrecomp AOT methods v1`) encodes those five archive extents via `fixed_address_extents` on `CRTEST.DAT`, pins the loader words, pointer tables and direct call sites as evidence, and links 7,740 audited variants as `build/generated/game/overlays_static*.c` (`static_overlays = true`).

### CD-ROM DMA fix (`neck0l/psxrecomp` `80b80138`)

On the USA disc the game's CD pump can issue a new CD-DMA kick while an earlier asynchronous CD-DMA is still waiting for disc data (observed at frame 2817: a 504-word transfer to `0x124A7C` still had words pending when the guest rewrote `MADR` for a later request). The runtime used the live `channels[3]` registers for the remaining words, so stragglers were written to the new `MADR` (`0x8009EE38`, inside the stack), overwriting a saved return address and crashing in the font routine at `0x8007C650`. The fix latches the in-flight CD destination and step at kick (`s_cdrom_cur_addr`, `s_cdrom_step`), keeps them updated only by the transfer itself, and re-derives them on snapshot load. It is carried as commit `80b80138` on branch `chickenrun-cd-dma` of the [psxrecomp fork](https://github.com/neck0l/psxrecomp).

### Verification evidence

- Release run `runs\clean_playthrough` (10,500 frames, hidden OpenGL presenter, OpenBIOS, scripted pads): 99.980% native (`3,978,341,158` native / `796,422` interpreted), 5/5 overlays static, 33.4 s wall.
- Route: title screen frame 3300 -> START -> loading -> Fowler's hut menu (3900) -> CROSS on Door -> intro cutscene (dialogue at 6600/7000) -> gameplay start with HUD help buttons (8000) -> movement/action inputs and pause menu -> frames 8000-10400 continuously updated.
- Retail SCPH-5501 backend: separate 3,600-frame capture reached the same title screen (99.93% native).

## Credits and Legal

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). OpenBIOS is from PCSX-Redux (MIT). Chicken Run is a trademark of its respective owners; this is an unofficial fan project, not affiliated with or endorsed by Aardman Animations, DreamWorks, Eidos Interactive or Blitz Games. No game assets are distributed. Title code is licensed under the PolyForm Noncommercial License 1.0.0 (see `LICENSE`); the submodules keep their own licenses.
