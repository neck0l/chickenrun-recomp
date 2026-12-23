# Verification notes: v0.1.2 (2026-12-22)

How the v0.1.2 builds were made and checked. Both packages run the same game code with the same submodule pins as v0.1.1 (`psxrecomp` `80b80138`, `recomp-ui` `6b3e908`); no gameplay or runtime source changed. Background on the disc, overlays and DMA fix is in [technical-notes.md](technical-notes.md).

## Inputs

- Disc: USA Original `SLUS-01304`, `/disc/ChickenRun.cue` + `ChickenRun.bin` (559,157,424 bytes, Track 01 SHA-1 `3e5ff2ca9fd62c33817ec909d502137d59bcebe9`).
- BIOS: bundled OpenBIOS (`bios/openbios.bin`). The optional SCPH-5501 backend was linked but not re-run.
- Scripted pads: `tools/inputs/clean_playthrough.txt` (START at 3300, CROSS on the Door at 3900, dialogue CROSS presses 5200-8100, movement 8600-9150, SQUARE/CROSS actions 9500-9620, movement 9700-10000).

## Linux build

Debian 12 (bookworm) container, GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1, Python 3.11.2, glibc 2.36, SDL3 3.4.10 fetched and linked statically. No `PSXRECOMP_TOOLCHAIN_DIR`.

```sh
python3 psxrecomp/tools/title.py build --project-root . --manifest title.toml --mode release \
  --disc /disc/ChickenRun.cue --jobs 8 \
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=/bios/scph5501.bin \
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

- The `psxrecomp` CLI prefers `clang` when it is on `PATH`. Debian 12's Clang 14 rejects a structured-binding lambda capture in `psxrecomp/recompiler/src/code_generator.cpp:4561`, so the build used GCC 12.2 with `clang`/`clang++` hidden from `PATH`. No submodule source was edited.
- Overlay generation reported `Published 7740 audited static variants in 6 files` and `Verified 5 images / 5 recipes`, matching Windows.
- Output: `build/release/ChickenRunRecomp`, ELF 64-bit LSB PIE x86-64, 35,044,144 bytes, SHA-256 `f3006ec0afe53fde272094bb60e556dcc61f36130c881278bed487aef1e00f4e`, no RPATH/RUNPATH. Dependencies and symbol versions: [technical-notes.md](technical-notes.md#linux-build).

## Linux run (release package, 960x720)

From the extracted `ChickenRunRecomp-0.1.2-linux-x86_64` folder on Debian 12, in a clean environment (`PATH=/usr/bin:/bin`, fresh `HOME`):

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

The wrapper `XVFB_SCREEN=1920x1080x24 CAPTURE_EVERY=100 tools/verify_linux.sh /disc/ChickenRun.cue` runs the same command (its defaults are `1280x800x24` and capture every 300 frames).

- Exit code 0, 613 s wall on software rendering (Windows: 60.5 s on the GPU).
- Renderer: OpenGL 4.5 core, Mesa 22.3.6 `llvmpipe` (LLVM 15.0.6), internal scale 4x, `disc region NTSC-U (serial SLUS-01304)`, `image=OPENBIOS`.
- Instructions: `native=3978341158 (99.980%) interpreted=796422 (0.020%)`, same counts as Windows; `10501 VBlank rows`.
- 76 captured frames (`frame_003000.png` through `frame_010500.png`) at 960x720.
- Audio: WAV 44,100 Hz stereo 16-bit, 5,513,235 samples (125.02 s), non-silent (RMS 1097, peak 15778).
- Route: title screen (3300), Fowler's hut menu (3900-4500), intro cutscene with Mac and Ginger dialogue (5100-7500, dialogue at 6600 and 7000), gameplay start with Jump / Action / Inventory HUD help buttons (8000), movement and action inputs (8600-10000); frames 8000-10400 are continuously updated. The script does not press START during gameplay, so the pause menu is not part of this run.
- Frame comparison with the Windows baseline (76 frames, 960x720): 14 PNGs are byte-identical; 62 differ only in scattered pixels (at most 33% of pixels, mean absolute channel difference on changed pixels at most 1.01/255, largest single-channel difference 70/255, median per-frame max difference 20.5/255), consistent with llvmpipe vs AMD rasterization. Content, layout, text and timing match.
- Earlier run on a 1280x800 Xvfb screen (640x480 capture window, 655 s wall): exit 0, same instruction counts, non-silent 175.02 s WAV (RMS 1639, peak 15778).
- Launcher: `./ChickenRunRecomp` with no arguments started under Xvfb 1280x800 + llvmpipe and rendered the recomp-ui window (Game / Player 1 / Card 1 / Mods / Settings / Play, SDL 3.4.10). It was not clicked through.

## Windows run (960x720)

`build/release/ChickenRunRecomp.exe` was rebuilt at VERSION 0.1.2 with the portable `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x), 35,765,248 bytes, SHA-256 `b8c88b087390fbb0d12b6ae73b9d35d19145fca462b1bf1b081793e75f9d9153`:

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify_windows.ps1 -Cue C:\path\to\ChickenRun.cue
```

- Exit code 0, 60.5 s wall, OpenGL 3.3 core on AMD Radeon RX 7900 XTX.
- `native=3978341158 (99.980%) interpreted=796422 (0.020%)`, 10,501 VBlank rows, 76 frames at 960x720, 125.02 s non-silent WAV.
- All 76 frames are byte-identical to the v0.1.1 baseline in `runs/clean_playthrough` (33.4 s wall in the v0.1.1 run; the longer time here was host load during the Linux build and capture).

## Packages and smoke tests

`python tools/package_release.py --platform all --toolchain-bin <cmake-clang-v1>/bin` produces:

| Artifact | Size (bytes) | SHA-256 |
|---|---:|---|
| `ChickenRunRecomp-0.1.2-windows-x64.zip` | 16,535,976 | `46bfe5b22e3540a12379e8a7c298fe431a27ab3bba9ff3bcca39d9b491c85a6d` |
| `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz` | 16,897,765 | `6e001a179aea311953df89f3cf1516bc0adfbdb4b05afb903bfbc4ff1e91639e` |
| `chickenrun-recomp-v0.1.2-src.zip` | see `RELEASE_MANIFEST.json` | see `SHA256SUMS.txt` |

`SHA256SUMS.txt` lists all three archives; the source archive hash cannot be embedded in files inside that archive.

- Windows zip: `ChickenRunRecomp.exe`, `libc++.dll`, `libunwind.dll`, `libwinpthread-1.dll`, `assets/`, `bios/` (`openbios.bin`, `OpenBIOS.LICENSE`), `mods/` (5 manifests plus `state.toml`), `docs/media/*.webp`, `game.toml`, `input.ini`, `keybinds.ini`, `launcher.json`, `README.md`, `LICENSE`, `START_HERE.txt`, `tools/` (`verify_windows.ps1`, `verify_linux.sh`, `inputs/clean_playthrough.txt`).
- Linux tar.gz (top-level `ChickenRunRecomp-0.1.2-linux-x86_64/`): the same payload with the ELF `ChickenRunRecomp` (0755), `ChickenRunRecomp.desktop` (0755), `ChickenRunRecomp.png` and a Linux `START_HERE.txt`.
- Neither package contains a disc image, retail BIOS, generated C, saves or compiler output. The source zip contains tracked files only, including the files tracked in the `psxrecomp` and `recomp-ui` submodules.
- Smoke tests: the Linux tar.gz was extracted into a fresh Debian 12 container directory and run with `env -i PATH=/usr/bin:/bin HOME=<fresh> LIBGL_ALWAYS_SOFTWARE=1 SDL_AUDIODRIVER=dummy` under Xvfb + llvmpipe with only the disc mounted; it reached the title screen and exited 0 (full run above). The Windows zip was extracted to a fresh temporary folder and run with `PATH` limited to `C:\Windows\System32;C:\Windows`; it reached title and gameplay, exited 0 and produced frames byte-identical to the v0.1.1 baseline.

## Not tested

- Linux: only Debian 12 under Xvfb with Mesa llvmpipe. Hardware GPUs, Wayland, real audio devices and other distributions or glibc versions were not tested.
- The retail SCPH-5501 backend and the pause menu were not re-run for v0.1.2 and were never run on Linux. The pause menu was verified on Windows in v0.1.1 with a separate input script (`game_probe1`). The launcher UI was not clicked through on either platform in this release.
- From v0.1.1, unchanged: Acts 2-3, boss levels, mini-games, endings, full playthroughs, in-game memory-card save/load and audio by ear are untested; overlay coverage is not proven exhaustive.
