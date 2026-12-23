# Chicken Run Recompiled (v0.1.2)

Chicken Run Recompiled is a native Windows x64 and Linux x86_64 port of *Chicken Run* for the PlayStation (USA, `SLUS-01304`). The game's MIPS R3000A code is translated to C ahead of time and compiled into a normal executable, which runs on psxrecomp's PS1 hardware layer (OpenGL renderer, SPU, CD-ROM/XA, MDEC, GTE, pads, memory cards). Submodule pins: [psxrecomp](https://github.com/nekiklokan/psxrecomp) `80b80138` (fork of [RetroPortingToolKit/psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp), branch `chickenrun-cd-dma`) and `recomp-ui` `6b3e908`.

No game data is included in the repository or release packages; you need your own disc dump.

![Chicken Run Recompiled: title screen](docs/media/title.webp)

## Status

About 70% done; details in the [progress tracker](https://nekiklokan.github.io/chickenrun-recomp/) (data: [docs/data/tracker.json](docs/data/tracker.json)).

Verified on Windows x64 and Linux x86_64 with the USA disc and bundled OpenBIOS:

- Cold boot past the studio logos and intro FMV to the title screen, Fowler's hut menu and the new-game intro cutscene.
- Gameplay start with the HUD help buttons, movement and action inputs.
- All five `CRTEST.DAT` code overlays statically recompiled (7,740 audited variants); 99.98% native instructions on the 10,500-frame route (3,978,341,158 native, 796,422 interpreted).
- Boot-time memory-card probe; settings and cards live beside the executable.

Windows only (v0.1.1; not re-run for v0.1.2 or on Linux): the pause menu and optional retail SCPH-5501 backend (title screen, 3,600-frame run, 99.93% native).

Not yet tested:

- Acts 2-3, boss levels, mini-games, endings, full playthroughs, two-player paths and in-game memory-card save/load.
- Audio by ear: output is non-silent, but music, voice and XA mixing have not been checked.

Known limits:

- Linux was verified only on Debian 12 under Xvfb with Mesa llvmpipe (software OpenGL 4.5). Hardware GPUs, Wayland, audio devices and other distributions or glibc versions were not tested. Verification runs use `--no-launcher`; the Linux launcher window was only checked to start and render.
- Overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter.
- Only the USA release (`SLUS-01304`) is supported; Europe (`SLES-03285`) and UK (`SLES-03188`) are not.

![Gameplay start with HUD help buttons](docs/media/gameplay-hud.webp)

## Requirements

- Your own legal dump of Chicken Run (USA, `SLUS-01304`) as `.cue` + `.bin` (raw Mode 2/2352, 559,157,424 bytes, Track 01 SHA-1 `3e5ff2ca9fd62c33817ec909d502137d59bcebe9`). Convert `.chd` first with `chdman extractcd` or `psxrecomp\tools\psx_chd.py`. Disc and BIOS checksums: [docs/technical-notes.md](docs/technical-notes.md#disc-checksums).
- BIOS: OpenBIOS is bundled (MIT, from PCSX-Redux, recompiled by psxrecomp). Optional: your own SCPH-5501 (USA v3.0) dump (`scph5501.bin`) for the retail backend.
- To run a release build: Windows x64, or Linux x86_64 with glibc 2.36 or newer (built on Debian 12; Debian 12+, Ubuntu 23.04+, SteamOS 3, Fedora 37+ should work), an OpenGL 3.3 driver and X11 or Wayland. Runtime libraries (Debian/Ubuntu): `libgl1 libopengl0 libfreetype6 libharfbuzz0b zlib1g`. SDL3 is linked in; system video, OpenGL and audio libraries load at runtime.
- To build: Windows needs Python 3.11+, Git (or the source zip) and the `cmake-clang-v1` toolchain (Clang 22.x, CMake 3.31.x, Ninja 1.13.x). Linux needs GCC 12+, CMake 3.20+, Ninja, Python 3.11+, Git and the dev packages listed under [Build from source](#build-from-source); SDL3 is fetched by CMake.

## Download

Files are on the [v0.1.2 release page](https://github.com/nekiklokan/chickenrun-recomp/releases/tag/v0.1.2):

- `ChickenRunRecomp-0.1.2-windows-x64.zip`: Windows x64 build (executable, runtime DLLs, OpenBIOS, mod catalog, input maps, docs).
- `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz`: Linux x86_64 build (ELF, launcher assets, OpenBIOS, mod catalog, input maps, docs, `START_HERE.txt`, desktop entry, icon).
- `chickenrun-recomp-v0.1.2-src.zip`: source tree with the `psxrecomp` and `recomp-ui` submodule contents.
- `SHA256SUMS.txt`, `RELEASE_MANIFEST.json`: checksums, title commit, submodule pins and artifact sizes.

Metadata: `.recomp.json`, `launcher.json`.

## Run

Windows x64: unzip, run `ChickenRunRecomp.exe`, and pick your Chicken Run (USA) disc in the launcher (optionally your `scph5501.bin`; otherwise keep the bundled OpenBIOS). At the title screen press START, then CROSS on the Door in Fowler's hut to start a new game.

Linux x86_64:

```sh
tar -xzf ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz
cd ChickenRunRecomp-0.1.2-linux-x86_64
./ChickenRunRecomp
```

Run it from its own folder: the launcher and runtime read `assets/`, `mods/`, `game.toml` and `bios/openbios.bin` beside the executable. Without the launcher window:

```sh
./ChickenRunRecomp --no-launcher --game game.toml \
  --disc /path/to/ChickenRun.cue --bios bios/openbios.bin
```

Settings, memory cards and saves stay beside the executable (`settings.toml`, `saves/`, `mods/state.toml`); keep them when updating. Verification runs: `tools/verify_linux.sh`, `tools/verify_windows.ps1`; details in [docs/verification-v0.1.2.md](docs/verification-v0.1.2.md).

## Build from source

With the submodules at their pinned commits (above), `title.py build` regenerates the game C and five static overlays from your own disc (`aot/overlays.json`) and builds the OpenBIOS and SCPH-5501 backends from `game.toml` and `title.toml`. `game.toml` checks the Track 01 digest first.

Windows x64 (needs the portable `cmake-clang-v1` toolchain):

```powershell
# Make the portable Clang/CMake/Ninja pack available
$env:PSXRECOMP_TOOLCHAIN_DIR = 'C:\path\to\cmake-clang-v1'
$env:Path = "$env:PSXRECOMP_TOOLCHAIN_DIR\bin;$env:Path"

# Build the release executable from your own CUE/BIN (disc goes into disc\)
python psxrecomp\tools\title.py build --project-root . --manifest title.toml --mode release `
  --disc "C:\path\to\ChickenRun.cue" --jobs 8 `
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=C:/path/to/scph5501.bin `
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

Output: `build\release\ChickenRunRecomp.exe`.

Linux x86_64: do not set `PSXRECOMP_TOOLCHAIN_DIR`; the build uses the system GCC, CMake, Ninja and Python. On Debian 12/Ubuntu (SDL3 is built by CMake, so the X11/Wayland headers are needed):

```sh
sudo apt install build-essential gcc g++ cmake ninja-build pkg-config python3 python3-venv git \
  libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxi-dev libxfixes-dev \
  libxss-dev libxtst-dev libxinerama-dev libgl-dev libglx-dev libegl-dev \
  libasound2-dev libpulse-dev libudev-dev libdbus-1-dev libwayland-dev libxkbcommon-dev wayland-protocols

# Debian 12's Clang 14 fails on psxrecomp/recompiler/src/code_generator.cpp:4561;
# build with GCC 12 (hide clang/clang++ from PATH) or a newer Clang.
python3 psxrecomp/tools/title.py build --project-root . --manifest title.toml --mode release \
  --disc /path/to/ChickenRun.cue --jobs 8 \
  --cmake-arg=-DPSXRECOMP_BIOS_SCPH5501_IMAGE=/path/to/scph5501.bin \
  --cmake-arg=-DPSX_SHELLWIN_INTERP=ON
```

Output: `build/release/ChickenRunRecomp` (x86-64 ELF). Toolchain versions, disc layout and checksums: [docs/technical-notes.md](docs/technical-notes.md).

To regenerate the AOT overlay profile from an extracted disc tree (`analysis\disc_extracted` with `SLUS_013.04` and `CRTEST.DAT`):

```powershell
python tools\make_aot_profile.py --extracted analysis\disc_extracted --out aot\overlays.json
```

To package a release, `tools\package_release.py --platform windows|linux|all` builds the Windows zip, Linux tar.gz, source zip, `SHA256SUMS.txt` and `RELEASE_MANIFEST.json` from the committed tree:

```powershell
python tools\package_release.py --platform all --toolchain-bin C:\path\to\cmake-clang-v1\bin
```

The shared `psxrecomp/tools/package_title_release.py` packager is not used: it pins OpenBIOS + SCPH-1001 (this title links OpenBIOS + SCPH-5501) and builds an AppImage from a `[linux]` recipe section this title does not define.

## Credits and legal

Built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp) and [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui). OpenBIOS is from PCSX-Redux (MIT). Chicken Run is a trademark of its respective owners; this is an unofficial fan project, not affiliated with or endorsed by Aardman Animations, DreamWorks, Eidos Interactive or Blitz Games. Title code is licensed under the PolyForm Noncommercial License 1.0.0 (see `LICENSE`); the submodules keep their own licenses.
