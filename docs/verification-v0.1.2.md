# Verification record - v0.1.2 (2026-12-22)

This file records how the v0.1.2 builds were produced and checked. Both
packages run the same game code and the same `psxrecomp` (`80b80138`) and
`recomp-ui` (`6b3e908`) pins as v0.1.1; no gameplay or runtime source changed
for this release.

## Inputs

- Disc: USA Original `SLUS-01304`, `/disc/ChickenRun.cue` + `ChickenRun.bin`
  (559,157,424 bytes, Track 01 SHA-1 `3e5ff2ca9fd62c33817ec909d502137d59bcebe9`).
- BIOS: bundled OpenBIOS (`bios/openbios.bin`); the optional SCPH-5501
  backend was linked but not re-run for this release.
- Scripted pads: `tools/inputs/clean_playthrough.txt` (START at 3300, CROSS on
  the Door at 3900, dialogue CROSS presses 5200-8100, movement 8600-9150,
  SQUARE/CROSS actions 9500-9620, movement 9700-10000).

## Linux build

Debian 12 (bookworm) container, GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1,
Python 3.11.2, glibc 2.36, SDL3 3.4.10 fetched and linked statically. No
`PSXRECOMP_TOOLCHAIN_DIR`.

```sh
python3 psxrecomp/tools/title.py build --project-root . --manifest title.toml --mode release \
  --disc /disc/ChickenRun.cue --jobs 8 \
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=/bios/scph5501.bin \
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

Build notes:

- The `psxrecomp` CLI prefers `clang` when it is on `PATH`. Debian 12's Clang
  14 rejects a structured-binding lambda capture in
  `psxrecomp/recompiler/src/code_generator.cpp:4561`; the build was made with
  GCC 12.2 (with `clang`/`clang++` hidden from `PATH`). No submodule source
  was edited.
- Static overlay generation reported `Published 7740 audited static variants
  in 6 files` and `Verified 5 images / 5 recipes`, matching Windows.
- Output: `build/release/ChickenRunRecomp`, ELF 64-bit LSB PIE x86-64,
  35,044,144 bytes, SHA-256
  `f3006ec0afe53fde272094bb60e556dcc61f36130c881278bed487aef1e00f4e`,
  no RPATH/RUNPATH.
- Dynamic dependencies (`readelf -d`): `libz.so.1`, `libfreetype.so.6`,
  `libOpenGL.so.0`, `libharfbuzz.so.0`, `libstdc++.so.6`, `libm.so.6`,
  `libgcc_s.so.1`, `libc.so.6`. Highest symbol versions used: `GLIBC_2.35`,
  `GLIBCXX_3.4.30`.

## Linux verification run (release binary and extracted package, 960x720)

Commands (run from the extracted `ChickenRunRecomp-0.1.2-linux-x86_64` folder
on Debian 12 with Xvfb and Mesa llvmpipe; a clean environment with
`PATH=/usr/bin:/bin` and a fresh `HOME`):

```sh
export LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy
xvfb-run -a -s "-screen 0 1920x1080x24" \
  ./ChickenRunRecomp --no-launcher --game game.toml \
    --disc /disc/ChickenRun.cue --bios bios/openbios.bin \
    --exit-at-frame 10500 --capture-out runs/linux_verify \
    --capture-to 10500 --capture-from 3000 --capture-every 100 \
    --input-script tools/inputs/clean_playthrough.txt \
    --capture-wav runs/linux_verify/audio.wav
```

Equivalently `XVFB_SCREEN=1920x1080x24 CAPTURE_EVERY=100 tools/verify_linux.sh
/disc/ChickenRun.cue` (the script defaults to `1280x800x24` and capture every
300 frames).

Result:

- Exit code 0, wall time 613 s on software rendering (Windows took
  60.5 s on the AMD GPU in the same session).
- Renderer log: `OpenGL context created (4.5 (Core Profile) Mesa 22.3.6;
  llvmpipe (LLVM 15.0.6, 256 bits))`, `GL GPU pipeline ready (internal scale
  4x, mask-bit stencil, texture window, GPU copy/upload)`,
  `disc region NTSC-U (serial SLUS-01304)`,
  `bios_backend=LLE (recompiled BIOS) bios_boot=HLE (shell skipped)
  image=OPENBIOS`.
- Instructions: `native=3978341158 (99.980%) interpreted=796422 (0.020%)` -
  identical counts to the Windows v0.1.1 and v0.1.2 runs. `10501 VBlank rows`.
- Capture: 76 frames `frame_003000.png` ... `frame_010500.png` at 960x720
  (`capture: done frames_written=76 ... present_size=960x720`), 4x internal
  resolution.
- Audio: WAV 44,100 Hz stereo 16-bit, 5,513,235 samples (125.02 s), non-silent
  (RMS 1097, peak 15778 for 16-bit samples).
- Route checked in the captured frames: title screen `START GAME` / `LOAD
  GAME` (3300), Fowler's hut menu (3900-4500), intro cutscene with Mac/Ginger
  and on-screen dialogue (5100-7500), gameplay start with Jump / Action /
  Inventory HUD help buttons (8000), movement and action inputs (8600-10000).
  Frames 8000-10400 are continuously updated. The scripted route does not
  press START during gameplay, so the pause menu (verified on Windows in
  v0.1.1 with a separate input script) is not part of this run.
- Frame comparison against the Windows x64 baseline
  (`runs/clean_playthrough`, 76 frames, 960x720): all 76 frames match the Windows baseline at 960x720. 14 PNGs are byte-identical; the other 62 differ only in scattered pixels (at most 33% of pixels, mean absolute channel difference on changed pixels at most 1.01/255, largest single-channel difference 70/255 at isolated pixels, median per-frame max difference 20.5/255), consistent with llvmpipe versus AMD rasterization. No frame differs in content, layout, text or timing..
- A second, earlier Linux run of the same binary under a 1280x800 Xvfb screen
  (640x480 capture window, 655 s wall, shared host) also exited 0 with the
  same instruction counts and a non-silent 175.02 s WAV (RMS 1639, peak 15778
  for 16-bit samples).
- Launcher UI: `./ChickenRunRecomp` with no arguments was started under Xvfb
  1280x800 + llvmpipe; the recomp-ui launcher window rendered (Game / Player 1
  / Card 1 / Mods / Settings / Play, SDL 3.4.10) and stayed up until closed.
  It was not clicked through.

## Windows verification run (960x720)

`build/release/ChickenRunRecomp.exe` was rebuilt at VERSION 0.1.2 with the
portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x),
35,765,248 bytes, SHA-256
`b8c88b087390fbb0d12b6ae73b9d35d19145fca462b1bf1b081793e75f9d9153`:

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify_windows.ps1 -Cue C:\path\to\ChickenRun.cue
```

- Exit code 0, 60.5 s wall, OpenGL 3.3 core on AMD Radeon RX 7900 XTX.
- `native=3978341158 (99.980%) interpreted=796422 (0.020%)`, 10,501 VBlank
  rows, 76 frames at 960x720, 125.02 s non-silent WAV.
- All 76 captured frames are byte-identical to the v0.1.1 baseline in
  `runs/clean_playthrough` (33.4 s wall in the v0.1.1 run; the longer wall
  time here reflects host load while the Linux build and capture ran).

## Release packages and smoke tests

`python tools/package_release.py --platform all --toolchain-bin <cmake-clang-v1>/bin`
stages both packages from the release builds and cuts:

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| `ChickenRunRecomp-0.1.2-windows-x64.zip` | 16,535,976 | `46bfe5b22e3540a12379e8a7c298fe431a27ab3bba9ff3bcca39d9b491c85a6d` |
| `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz` | 16,897,765 | `6e001a179aea311953df89f3cf1516bc0adfbdb4b05afb903bfbc4ff1e91639e` |
| `chickenrun-recomp-v0.1.2-src.zip` | see `RELEASE_MANIFEST.json` | see `SHA256SUMS.txt` |

`SHA256SUMS.txt` lists all three archives with their SHA-256; the published
hash of the source archive is in that file and in the release notes (it
cannot be embedded in files inside that same archive).

Package contents:

- Windows zip: `ChickenRunRecomp.exe`, `libc++.dll`, `libunwind.dll`,
  `libwinpthread-1.dll`, `assets/` (fonts, images, `psxrecomp.png`), `bios/`
  (`openbios.bin`, `OpenBIOS.LICENSE`), `mods/` (5 bundled manifests plus
  `state.toml`), `docs/media/*.webp`, `game.toml`, `input.ini`,
  `keybinds.ini`, `launcher.json`, `README.md`, `LICENSE`, `START_HERE.txt`,
  `tools/` (`verify_windows.ps1`, `verify_linux.sh`,
  `inputs/clean_playthrough.txt`).
- Linux tar.gz (single top-level folder
  `ChickenRunRecomp-0.1.2-linux-x86_64/`): the same payload with the ELF
  `ChickenRunRecomp` (mode 0755), `ChickenRunRecomp.desktop` (0755),
  `ChickenRunRecomp.png`, and a Linux `START_HERE.txt`.
- Neither package contains a disc image, retail BIOS, generated C, save or
  compiler output. The source zip contains tracked files only, including the
  files tracked in the `psxrecomp` and `recomp-ui` submodules.

Smoke tests (extracted package, clean environment):

- Linux tar.gz: extracted into a fresh Debian 12 container directory and run
  with `env -i PATH=/usr/bin:/bin HOME=<fresh> LIBGL_ALWAYS_SOFTWARE=1
  SDL_AUDIODRIVER=dummy` under Xvfb + llvmpipe with only the disc mounted; it
  boots to the title screen and exits 0. Full 10,500-frame record above.
- Windows zip: extracted to a fresh temporary folder and run with `PATH`
  limited to `C:\Windows\System32;C:\Windows` (no toolchain, Python or Git);
  it reaches title and gameplay and exits 0 with frames byte-identical to the
  v0.1.1 baseline.

## Not tested / caveats

- Linux: only Debian 12 under Xvfb with Mesa llvmpipe software OpenGL was
  run. Hardware GPUs, Wayland sessions, real audio devices and other
  distributions/glibc versions were not tested.
- The retail SCPH-5501 backend and the pause menu were not re-run for v0.1.2
  and were never run on Linux (the SCPH-5501 backend is linked into both
  executables).
- The launcher UI was not clicked through on either platform in this release;
  the game route was run with `--no-launcher`. On Linux the launcher window
  was started under Xvfb and checked to render.
- Gameplay limits from v0.1.1 are unchanged: Acts 2-3, boss levels,
  mini-games, endings, full playthroughs, in-game memory-card save/load and
  audio by ear are untested; overlay coverage is not proven exhaustive.
