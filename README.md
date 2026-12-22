# Chicken Run - PS1 static recompilation (v0.1.2)

Native **Windows x64** and **Linux x86_64** static recompilation of *Chicken Run* for the original PlayStation (USA, `SLUS-01304`), built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp). The game's MIPS R3000A code is translated to C, compiled natively, and run against psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads and memory cards).

No game files, BIOS images, generated code or compiled binaries are committed to this repository. Release packages also contain no disc image and no retail BIOS.

![Chicken Run Recompiled: title screen](docs/media/title.webp)

## Status at a Glance

**Tracker: ~70% complete.** Detailed numbers and milestone checks live in [docs/data/tracker.json](docs/data/tracker.json) and on the [Coverage & Progress Tracker](https://nekiklokan.github.io/chickenrun-recomp/).

**Works now (verified in the alpha on the USA disc; v0.1.2 runs re-verified on Windows x64 and Linux x86_64):**

- Cold boot through the bundled OpenBIOS backend (and through a retail SCPH-5501 backend when supplied) past the Aardman/Blitz/Eidos logos and intro FMV to the **title screen** ("Chicken Run - Start Game / Load Game").
- **Fowler's hut main menu** after pressing START at the title; selecting the Door starts a new game.
- **New-game intro cutscene** with the film's cast (Ginger and Mac planning the wire-cutter escape) and on-screen dialogue.
- **Gameplay start** with the in-game HUD help buttons (Jump / Action / Inventory), character movement and action inputs, and the **pause menu** (Return to Game, Quit Game, volume and vibration options; pause menu verified on Windows in v0.1.1).
- **All 5 code overlays** from `CRTEST.DAT` (VID, SUB1, SUB2, SUB4, DEB) statically recompiled at `0x800BAF7C`: 5/5 images, 7,740 audited static variants linked into the release executable.
- **99.98% native guest instructions** on the 10,500-frame verified route (boot -> title -> hut menu -> intro cutscene -> gameplay start and movement): 3,978,341,158 native vs 796,422 interpreted instructions, all five overlay dispatches static. The same instruction counts were recorded on Windows (OpenGL, AMD Radeon RX 7900 XTX) and on Linux (Xvfb + Mesa llvmpipe software OpenGL 4.5).
- **Memory-card probe** is reached at boot; settings persist beside the executable and memory cards use `saves/` next to it.

**Not yet tested / known limits:**

- Acts 2-3, boss levels, mini-games (egg catch, catapult, seesaw, crate engine, dog chase, etc.), endings and full playthroughs are untested.
- Memory-card save/load inside the game is untested (only the boot-time card probe has run).
- Audio is present and non-silent at boot (captured WAV output is non-silent on both platforms), but music/voice mixing and XA streaming have not been verified by ear across the game.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter at lower speed.
- Only the USA release (`SLUS-01304`) is supported. Europe (`SLES-03285`) and UK (`SLES-03188`) discs are not supported.
- **Linux scope:** verified on Debian 12 (glibc 2.36) under Xvfb with Mesa llvmpipe software OpenGL 4.5. The 10,500-frame Linux run covers cold boot, title screen, Fowler's hut menu, intro cutscene, gameplay start with HUD help buttons, movement and action inputs. Hardware GPUs (AMD/Intel/NVIDIA), Wayland sessions, real audio devices and other distributions or glibc versions were not tested. Verification runs use `--no-launcher`; the launcher window was only checked to start and render on Linux, not clicked through. The retail SCPH-5501 backend and the pause menu (verified separately on Windows in v0.1.1) were not re-run for v0.1.2.

![Chicken Run Recompiled: gameplay start with HUD help buttons](docs/media/gameplay-hud.webp)

## Coverage & Progress Tracker

| Milestone | State | Notes |
|---|---|---|
| Disc analysis, hashes, ISO9660, `SYSTEM.CNF`, boot EXE | Verified | Track 01 SHA-1 `3e5ff2ca9fd62c33817ec909d502137d59bcebe9`, `SLUS_013.04` |
| Main EXE static recompilation (`SLUS_013.04`) | Verified | 1,224 first-pass seeds, 2,429 dispatch entries, 197 generated C shards |
| Five `CRTEST.DAT` overlays located, extracted, statically recompiled | Verified | 5/5 images, 7,740 audited variants, load base `0x800BAF7C` |
| CD-ROM DMA runtime fix (in-flight transfer latch) | Verified | psxrecomp fork commit `80b80138` (`chickenrun-cd-dma`) |
| Cold boot, logos, intro FMV | Verified | OpenBIOS and SCPH-5501 backends (SCPH-5501 on Windows) |
| Title screen | Verified | Start Game / Load Game |
| Fowler's hut main menu | Verified | Entered from title via START |
| New-game intro cutscene | Verified | Ginger / Mac dialogue |
| Gameplay start, HUD help buttons, movement, pause | Verified | Jump / Action / Inventory overlay, movement inputs; pause menu verified on Windows in v0.1.1 |
| Windows x64 release build and 10,500-frame route | Verified | 99.980% native, 76 captured frames; v0.1.2 build re-verified, frames byte-identical to v0.1.1 |
| Linux x86_64 release build and 10,500-frame route | Verified | Debian 12 + Xvfb + Mesa llvmpipe 4.5; 99.980% native, 76 captured frames at 960x720 |
| Acts 2-3, boss levels, mini-games, endings | Untested | Rest of the game pending |
| Memory-card save/load in game | Untested | Pending |
| **Overall project tracker** | **~70%** | Boot-to-gameplay route verified on Windows and Linux; full-game coverage pending |

## What You Need

- Your own legal **Chicken Run (USA, `SLUS-01304`)** disc dump:
  - `.cue` + `.bin` raw Mode 2/2352 track. Convert `.chd` to CUE/BIN first (MAME `chdman extractcd`, or `psxrecomp\tools\psx_chd.py` with `libchdr`); the packaged launcher accepts CUE/BIN.
- **BIOS:**
  - **OpenBIOS** is bundled (MIT, from PCSX-Redux, recompiled by psxrecomp) and verified to reach the title screen, menus, intro and gameplay start on Windows and Linux.
  - Optional: your own **SCPH-5501 (USA v3.0)** dump (`scph5501.bin`) to use the linked retail BIOS backend.
- **To run the packaged build:**
  - **Windows x64.**
  - **Linux x86_64** with glibc 2.36 or newer (built on Debian 12; e.g. Debian 12+, Ubuntu 23.04+, SteamOS 3, Fedora 37+), an OpenGL 3.3 driver and an X11 or Wayland session. Runtime libraries: zlib, FreeType, HarfBuzz, libOpenGL and the C/C++ runtime (Debian/Ubuntu: `libgl1 libopengl0 libfreetype6 libharfbuzz0b zlib1g`). SDL3 is linked into the executable; it loads the system X11/Wayland, OpenGL and audio libraries at runtime.
- **To build from source:**
  - Windows: Python 3.11+, Git (or the source zip) and the portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x).
  - Linux: GCC (12 or newer), CMake 3.20+, Ninja, Python 3.11+, Git and the X11/Wayland/OpenGL/audio development packages listed under [Building from Source](#building-from-source). SDL3 is fetched by CMake.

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

Release packages are attached to the [v0.1.2 release](https://github.com/nekiklokan/chickenrun-recomp/releases/tag/v0.1.2):

- `ChickenRunRecomp-0.1.2-windows-x64.zip` - runnable Windows x64 build (executable, runtime libraries, OpenBIOS, mod catalog, input maps, docs). No disc, no retail BIOS, no generated code.
- `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz` - runnable Linux x86_64 build (ELF executable, launcher assets, OpenBIOS, mod catalog, input maps, docs, `START_HERE.txt`, desktop entry and icon). No disc, no retail BIOS, no generated code.
- `chickenrun-recomp-v0.1.2-src.zip` - full source tree with `psxrecomp` and `recomp-ui` submodule contents for building locally. Contains no `.git`, no disc or BIOS dump, no game data and no generated game code; submodule-tracked files are included unchanged (the `psxrecomp` submodule tracks its own Windows overlay-toolchain helper files).
- `SHA256SUMS.txt` - SHA-256 checksums for all three archives.
- `RELEASE_MANIFEST.json` - provenance (title commit, submodule pins) and artifact hashes/sizes.

Machine-readable metadata lives in `.recomp.json` (recomp.board / recomp.fyi) and `launcher.json` (launcher front-end manifest, included in both packages; it describes both `windows-x64` and `linux-x86_64`).

The repository itself contains only source code, metadata, AOT overlay profile, docs and the tracker; never game data.

## Quick Start (from the release package)

**Windows x64**

1. Download and unzip `ChickenRunRecomp-0.1.2-windows-x64.zip`.
2. Run `ChickenRunRecomp.exe`.
3. In the launcher choose your own `Chicken Run (USA)` disc (`.cue` + `.bin`; convert `.chd` first). Optionally select your own `scph5501.bin`; otherwise keep the bundled OpenBIOS.
4. Press START at the title screen, then CROSS (X) on the Door in Fowler's hut to begin a new game.

**Linux x86_64**

1. Download and extract `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz`:

   ```sh
   tar -xzf ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz
   cd ChickenRunRecomp-0.1.2-linux-x86_64
   ./ChickenRunRecomp
   ```

2. Run it from its own folder (the launcher reads `assets/`, `mods/`, `game.toml` and `bios/openbios.bin` beside the executable). In the launcher choose your own `Chicken Run (USA)` disc; optionally select your own `scph5501.bin`, otherwise keep the bundled OpenBIOS.
3. Without the launcher window (as used by the verification runs):

   ```sh
   ./ChickenRunRecomp --no-launcher --game game.toml \
     --disc /path/to/ChickenRun.cue --bios bios/openbios.bin
   ```

   Add `--exit-at-frame 10500 --capture-out <dir> --capture-every 300 --input-script tools/inputs/clean_playthrough.txt --capture-wav <dir>/audio.wav` (plus `--capture-from 3000 --capture-to 10500` to match the baseline frame numbers) for an unattended run. See `tools/verify_linux.sh` and `docs/verification-v0.1.2.md`.
4. Press START at the title screen, then CROSS (X) on the Door in Fowler's hut to begin a new game. Settings, memory cards and saves are stored beside the executable (`settings.toml`, `saves/`, `mods/state.toml`); keep them when updating.

## Building from Source

With submodules checked out at their pinned commits (`psxrecomp` points to the `nekiklokan/psxrecomp` fork, branch `chickenrun-cd-dma`, commit `80b80138`; `recomp-ui` `6b3e908`). `title.py build` regenerates the static overlays from the original disc using `aot/overlays.json` (5 images / 7,740 audited variants) and compiles the game C, the static overlay shards and the OpenBIOS + SCPH-5501 BIOS backends from `game.toml` and `title.toml`.

### Windows x64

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

Output: `build\release\ChickenRunRecomp.exe`.

### Linux x86_64

Do not set `PSXRECOMP_TOOLCHAIN_DIR`; the Linux build uses the system GCC, CMake, Ninja and Python. On Debian 12/Ubuntu (SDL3 is fetched and built from source by CMake, so the X11/Wayland development headers are needed):

```sh
sudo apt install build-essential gcc g++ cmake ninja-build pkg-config python3 python3-venv git \
  libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxi-dev libxfixes-dev \
  libxss-dev libxtst-dev libxinerama-dev libgl-dev libglx-dev libegl-dev \
  libasound2-dev libpulse-dev libudev-dev libdbus-1-dev libwayland-dev libxkbcommon-dev wayland-protocols

# The psxrecomp CLI prefers clang when one is on PATH. Debian 12's Clang 14
# rejects a structured-binding lambda capture in
# psxrecomp/recompiler/src/code_generator.cpp:4561, so build with GCC 12
# (hide clang/clang++ or use PATH without them) or with a newer Clang.
python3 psxrecomp/tools/title.py build --project-root . --manifest title.toml --mode release \
  --disc /path/to/ChickenRun.cue --jobs 8 \
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=/path/to/scph5501.bin \
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

Output: `build/release/ChickenRunRecomp` (x86-64 ELF). The verification build used Debian 12 (bookworm), GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1 and Python 3.11.2 inside a Docker container with the disc mounted read-only; no `psxrecomp` or `recomp-ui` source was changed for Linux.

A `.chd` can be converted to CUE/BIN with MAME `chdman extractcd` (or `psxrecomp\tools\psx_chd.py` with `libchdr`) before building. `game.toml` verifies the Track 01 digest before doing any work.

To regenerate the AOT overlay profile from an extracted disc tree (`analysis\disc_extracted` with `SLUS_013.04` and `CRTEST.DAT`):

```powershell
python tools\make_aot_profile.py --extracted analysis\disc_extracted --out aot\overlays.json
```

### Packaging a release

`tools/package_release.py` cuts every artifact (`--platform windows|linux|all`): the Windows zip from `build/release`, the Linux tar.gz from `build-linux/release` (or `build/release` when packaging inside Linux), the source zip from tracked files plus submodule contents, `SHA256SUMS.txt` and `RELEASE_MANIFEST.json`. Run it after committing the tree you want to ship:

```powershell
python tools\package_release.py --platform all --toolchain-bin C:\path\to\cmake-clang-v1\bin
```

The shared `psxrecomp/tools/package_title_release.py` packager is not used: it pins the `OpenBIOS + SCPH-1001` backends (this title links `OpenBIOS + SCPH-5501`) and builds an AppImage from a `[linux]` recipe section this title does not define. Both packagers refuse to include disc images, retail BIOS files, saves, generated C or compiler outputs.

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

### CD-ROM DMA fix (`nekiklokan/psxrecomp` `80b80138`)

On the USA disc the game's CD pump can issue a new CD-DMA kick while an earlier asynchronous CD-DMA is still waiting for disc data (observed at frame 2817: a 504-word transfer to `0x124A7C` still had words pending when the guest rewrote `MADR` for a later request). The runtime used the live `channels[3]` registers for the remaining words, so stragglers were written to the new `MADR` (`0x8009EE38`, inside the stack), overwriting a saved return address and crashing in the font routine at `0x8007C650`. The fix latches the in-flight CD destination and step at kick (`s_cdrom_cur_addr`, `s_cdrom_step`), keeps them updated only by the transfer itself, and re-derives them on snapshot load. It is carried as commit `80b80138` on branch `chickenrun-cd-dma` of the [psxrecomp fork](https://github.com/nekiklokan/psxrecomp).

### Linux build and packaging

- Toolchain: Debian 12 (bookworm) container, GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1, Python 3.11.2, glibc 2.36. No `PSXRECOMP_TOOLCHAIN_DIR`; SDL3 3.4.10 is fetched by CMake and linked statically. Both X11 and Wayland SDL video drivers and PulseAudio/PipeWire/ALSA audio drivers are compiled in; the system libraries are loaded at runtime.
- `build/release/ChickenRunRecomp`: ELF 64-bit LSB PIE, x86-64, 35,044,144 bytes, SHA-256 `f3006ec0afe53fde272094bb60e556dcc61f36130c881278bed487aef1e00f4e` (unstripped), no `RPATH`/`RUNPATH`.
- Dynamic dependencies (`readelf -d`): `libz.so.1`, `libfreetype.so.6`, `libOpenGL.so.0`, `libharfbuzz.so.0`, `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6`. Highest symbol versions used by the executable: `GLIBC_2.35` and `GLIBCXX_3.4.30`; glibc 2.36 was the build environment.
- Build flags match the Windows release: `PSXRECOMP_BIOS_SCPH5501_IMAGE=<scph5501.bin>`, `PSX_SHELLWIN_INTERP=ON`, `static_overlays = true` via `aot/overlays.json`, `PSX_SDL_BACKEND=SDL3`, launcher UI on. The Linux build log reports the same 5 overlay images and 7,740 audited static variants as Windows.
- Input maps (`input.ini`, `keybinds.ini`) and `mods/state.toml` are generated by the runtime on first launch and then staged into the package; the Linux and Windows packages use the same defaults.

### Verification evidence

Unattended 10,500-frame route with the scripted pads in `tools/inputs/clean_playthrough.txt`, OpenBIOS, 4x internal resolution, capture from frame 3000 to 10500:

| Run | Platform / renderer | Result |
|---|---|---|
| v0.1.1 baseline | Windows x64, OpenGL, AMD Radeon RX 7900 XTX | 99.980% native (3,978,341,158 native / 796,422 interpreted), 76 frames, 33.4 s wall |
| v0.1.2 Windows release | Windows x64, OpenGL, AMD Radeon RX 7900 XTX | 99.980% native (same counts), 76 frames byte-identical to the v0.1.1 baseline, 60.5 s wall |
| v0.1.2 Linux release | Debian 12, Xvfb 1920x1080x24, Mesa llvmpipe 22.3.6 (LLVM 15.0.6) software OpenGL 4.5 | 99.980% native (same counts), 76 frames at 960x720, 613 s wall, WAV 125.02 s non-silent |

- Route: title screen frame 3300 -> START -> loading -> Fowler's hut menu (3900) -> CROSS on Door -> intro cutscene (dialogue at 6600/7000) -> gameplay start with HUD help buttons (8000) -> movement and action inputs (8600-10000) -> frames 8000-10400 continuously updated. The pause menu was verified on Windows in v0.1.1 with a separate input script (`game_probe1`) and was not re-run for v0.1.2 or on Linux.
- Linux frames vs Windows baseline: all 76 frames match the Windows baseline at 960x720. 14 PNGs are byte-identical; the other 62 differ only in scattered pixels (at most 33% of pixels, mean absolute channel difference on changed pixels at most 1.01/255, largest single-channel difference 70/255 at isolated pixels, median per-frame max difference 20.5/255), consistent with llvmpipe versus AMD rasterization. No frame differs in content, layout, text or timing.
- The Linux capture runs at 960x720 (Xvfb screen 1920x1080x24 selects the same 960x720 window as the Windows 1080p desktop); with a 1280x800 Xvfb screen the window opens at 640x480.
- WAV capture: the 960x720 Linux run writes 44.1 kHz stereo 16-bit audio, 125.02 s, non-silent (RMS 1097, peak 15778).
- Retail SCPH-5501 backend: separate 3,600-frame Windows capture reached the same title screen (99.93% native); not re-run for v0.1.2 or on Linux.
- Package smoke tests and exact commands: `docs/verification-v0.1.2.md`. Reproduce with `tools/verify_linux.sh` and `tools/verify_windows.ps1`.

## Credits and Legal

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). OpenBIOS is from PCSX-Redux (MIT). Chicken Run is a trademark of its respective owners; this is an unofficial fan project, not affiliated with or endorsed by Aardman Animations, DreamWorks, Eidos Interactive or Blitz Games. No game assets are distributed. Title code is licensed under the PolyForm Noncommercial License 1.0.0 (see `LICENSE`); the submodules keep their own licenses.
