# Changelog

## v0.1.2 - 2026-12-22 (alpha)

Linux x86_64 support alongside Windows x64. No gameplay or runtime code changed; the `psxrecomp` (`80b80138`) and `recomp-ui` (`6b3e908`) pins are unchanged.

### Added

- Linux x86_64 release build, `ChickenRunRecomp-0.1.2-linux-x86_64.tar.gz`: ELF executable built with GCC 12.2 on Debian 12 (glibc 2.36), launcher assets, bundled OpenBIOS, mod catalog, default input maps, docs, `START_HERE.txt`, `.desktop` entry and icon.
- Linux verification on Xvfb with Mesa llvmpipe software OpenGL 4.5. The 10,500-frame OpenBIOS route (cold boot, title screen, Fowler's hut menu, intro cutscene, gameplay start with HUD help buttons, movement and action inputs) produced the same instruction counts as Windows (3,978,341,158 native, 796,422 interpreted, 99.980% native) and the same 960x720 captured frames.
- `tools/package_release.py` with `--platform windows|linux|all`, Linux tar.gz staging with payload checks, verification helpers in both packages and per-platform `RELEASE_MANIFEST.json` entries. It emits the Windows zip, Linux tar.gz, source zip, `SHA256SUMS.txt` and `RELEASE_MANIFEST.json`.
- `packaging/release/START_HERE-linux.txt`, Linux build instructions in `README.md`, `docs/verification-v0.1.2.md`, `tools/verify_linux.sh`, `tools/verify_windows.ps1` and the scripted pad input `tools/inputs/clean_playthrough.txt`.

### Changed

- Windows x64 package rebuilt and re-verified: clean-folder smoke test passed, and the 10,500-frame capture is byte-identical to the v0.1.1 frames.
- `launcher.json` describes both `windows-x64` and `linux-x86_64`; `.recomp.json` targets `["Windows","Linux"]`; the docs site and tracker list the v0.1.2 archives, checksums and Linux run.

### Known limits

- The Linux build was verified only under Xvfb with Mesa llvmpipe software OpenGL on Debian 12. Hardware GPUs, Wayland sessions, audio devices and other distributions or glibc versions were not tested; glibc 2.36 or newer is required. Verification runs use `--no-launcher`; the launcher window on Linux was only checked to start and render. The optional retail SCPH-5501 backend and the pause menu (both verified on Windows in v0.1.1) were not re-run for v0.1.2 or on Linux.
- Building on Linux: `psxrecomp_cli.py` prefers Clang when present, and Debian 12's Clang 14 rejects a structured-binding lambda capture in `psxrecomp/recompiler/src/code_generator.cpp`; use GCC 12 or a newer Clang.
- Untested on both platforms: Acts 2-3, boss levels, mini-games, endings, full playthroughs, in-game memory-card save/load and audio by ear. Static overlay coverage is not proven exhaustive. Only the USA release (`SLUS-01304`) is supported.

## v0.1.1 - 2026-12-21 (alpha)

First public alpha: native Windows x64 static recompilation of *Chicken Run* (PS1, USA, `SLUS-01304`) built on [psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

### Verified in this alpha

- Cold boot through the bundled OpenBIOS backend, and through an optional retail SCPH-5501 backend with the user's own dump, past the Aardman/Blitz/Eidos logos and intro FMV to the title screen (`START GAME` / `LOAD GAME`).
- Fowler's hut main menu after START, the new-game intro cutscene with Ginger and Mac dialogue, gameplay start with the HUD help buttons (`Jump` / `Action` / `Inventory`), movement and action inputs, and the pause menu.
- All five `CRTEST.DAT` overlays (`VID`, `SUB1`, `SUB2`, `SUB4`, `DEB`) mapped to the shared slot `0x800BAF7C` and statically recompiled: 5/5 images, 7,740 audited static variants linked into the release executable via `aot/overlays.json`.
- 99.98% native guest instructions on the 10,500-frame route (3,978,341,158 native, 796,422 interpreted, 33.4 s wall, OpenBIOS).
- Progress tracker at about 70% overall; details in `docs/data/tracker.json` and `.recomp.json`.

### Runtime fix

- `psxrecomp` fork ([nekiklokan/psxrecomp](https://github.com/nekiklokan/psxrecomp), branch `chickenrun-cd-dma`, commit `80b80138`): the in-flight CD-ROM DMA destination and step are latched at kick instead of following the live `channels[3]` registers. A pending multi-frame transfer could otherwise be redirected into the stack when the guest rewrote `MADR`/`BCR`/`CHCR` for a later request, crashing the game in the font routine at `0x8007C650` right after the intro cutscene.

### Known limits

- Untested: Acts 2-3, boss levels, mini-games, endings, full playthroughs, in-game memory-card save/load and audio by ear.
- Static overlay coverage is not proven exhaustive; uncovered code falls back to the interpreter at lower speed.
- Only the USA release (`SLUS-01304`) is supported.
- You need your own USA disc dump and, optionally, your own SCPH-5501 dump; OpenBIOS is bundled. Release packages contain no disc, retail BIOS image or generated code.
