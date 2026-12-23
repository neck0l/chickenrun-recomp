# Technical notes

Background for Chicken Run Recompiled (USA disc, `SLUS-01304`). Verification commands and results for the current release are in [verification-v0.1.2.md](verification-v0.1.2.md).

## Disc and boot executable

- Source: CHD v5 (306,617,345 bytes), single Mode 2/RAW data track, 237,737 frames; extracted Track 01 `ChickenRun.bin` is 559,157,424 bytes.
- ISO9660 volume `SLUS-01304`, publisher `EIDOS_INTERACTIVE`; 46 files plus `ENG\` (16 `.STR` FMVs, 26 `.XA` streams, `CRTEST.DAT`, `DUMMY.`, `SLUS_013.04`, `SYSTEM.CNF`).
- `SYSTEM.CNF`: `BOOT = cdrom:\SLUS_013.04;1`, `TCB = 4`, `EVENT = 10`, `STACK = 801FFF00`.
- `SLUS_013.04`: PS-X EXE, 620,544 bytes, load `0x80010000`, entry `0x8008783C`, text `0x97000`, stack `0x801FFF00`.
- Main EXE: 2,429 dispatch entries, 197 generated C shards, 1,224 first-pass JAL seeds.

## Disc checksums

USA Original (`SLUS-01304`, NTSC-U, 59.94 Hz, 559,157,424 bytes, 237,737 x 2352, single Mode 2/2352 data track):

| Check | Value |
|---|---|
| Track 01 MD5 | `d9cc861c639ed4c9d80e7f41f7670a2f` |
| Track 01 SHA-1 | `3e5ff2ca9fd62c33817ec909d502137d59bcebe9` |
| Track 01 SHA-256 | `2564c9fd492a8faaeafc525e0dcd7806669a5bd74fc3f10e17a99761648b4a75` |
| Track 01 CRC32 | `342e3904` |
| TOC fingerprint (`psxrecomp-toc-v1`) | `1c992621a41e65ad5a31ad25c7c74084143d29c4228def7eecc30dd4a9628227` |
| Boot EXE `SLUS_013.04` (620,544 bytes) | SHA-256 `584d3619b4ddabab0f8445dc97f987898bafba558cc5c1b0342da9ee3bf175d7` |
| Retail BIOS (optional) SCPH-5501 | SHA-256 `11052b6499e466bbf0a709b1f9cb6834a9418e66680387912451e971cf8a1fef` |

Release archive checksums are in `SHA256SUMS.txt` on the v0.1.2 release page and in the tracker's checksum table.

## Five overlays in CRTEST.DAT

`CRTEST.DAT` (77,174,784 bytes) is the Blitz/ISL archive (`u32 magic 0x12345678`, 579 12-byte records `{u32 name_hash, u32 sector, u32 size}`, payload from `0x4000` on `0x800` boundaries). The main EXE's loader at `0x80030B64` selects one of five members from the filename table at `0x8009CA6C` and copies it raw into the shared overlay slot at `0x800BAF7C`:

| Slot | Member | Archive index | Size | Code start (file -> RAM) |
|---:|---|---:|---:|---|
| 0 | `BIN\VID_OVL.BIN` (MDEC movie player) | 255 | 84,072 | `0x350` -> `0x800BB2CC` |
| 1 | `BIN\SUB1_OVL.BIN` (dog chase) | 256 | 28,796 | `0x480` -> `0x800BB3FC` |
| 2 | `BIN\SUB2_OVL.BIN` (catapult/seesaw/fireworks) | 257 | 61,204 | `0x7F4` -> `0x800BB770` |
| 3 | `BIN\SUB4_OVL.BIN` (crate engine/construct) | 258 | 91,592 | `0xDB4` -> `0x800BBD30` |
| 4 | `BIN\DEB_OVL.BIN` (debug menu/viewer) | 254 | 26,820 | `0xDE0` -> `0x800BBD5C` |

`aot/overlays.json` (schema `psxrecomp AOT methods v1`) encodes those five archive extents via `fixed_address_extents` on `CRTEST.DAT`, pins the loader words, pointer tables and direct call sites, and links 7,740 audited variants as `build/generated/game/overlays_static*.c` (`static_overlays = true`). The same table with CRC-32 values is in `docs/data/tracker.json`.

## CD-ROM DMA fix

Commit `80b80138` on branch `chickenrun-cd-dma` of the [psxrecomp fork](https://github.com/nekiklokan/psxrecomp).

On the USA disc the game's CD pump can issue a new CD-DMA kick while an earlier asynchronous CD-DMA is still waiting for disc data (observed at frame 2817: a 504-word transfer to `0x124A7C` still had words pending when the guest rewrote `MADR` for a later request). The runtime used the live `channels[3]` registers for the remaining words, so stragglers were written to the new `MADR` (`0x8009EE38`, inside the stack), overwriting a saved return address and crashing in the font routine at `0x8007C650`. The fix latches the in-flight CD destination and step at kick (`s_cdrom_cur_addr`, `s_cdrom_step`), keeps them updated only by the transfer itself, and re-derives them on snapshot load.

## Linux build

- Toolchain: Debian 12 (bookworm), GCC 12.2.0, CMake 3.25.1, Ninja 1.11.1, Python 3.11.2, glibc 2.36. No `PSXRECOMP_TOOLCHAIN_DIR`. SDL3 3.4.10 is fetched by CMake and linked statically; the X11 and Wayland SDL video drivers and the PulseAudio/PipeWire/ALSA audio drivers are compiled in, and the system libraries are loaded at runtime. No `psxrecomp` or `recomp-ui` source was changed.
- `build/release/ChickenRunRecomp`: ELF 64-bit LSB PIE, x86-64, 35,044,144 bytes, SHA-256 `f3006ec0afe53fde272094bb60e556dcc61f36130c881278bed487aef1e00f4e` (unstripped), no `RPATH`/`RUNPATH`.
- Dynamic dependencies (`readelf -d`): `libz.so.1`, `libfreetype.so.6`, `libOpenGL.so.0`, `libharfbuzz.so.0`, `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`, `libc.so.6`. Highest symbol versions used: `GLIBC_2.35` and `GLIBCXX_3.4.30`.
- Build flags match the Windows release: `PSXRECOMP_BIOS_SCPH5501_IMAGE=<scph5501.bin>`, `PSX_SHELLWIN_INTERP=ON`, `static_overlays = true` via `aot/overlays.json`, `PSX_SDL_BACKEND=SDL3`, launcher UI on. The Linux build log reports the same 5 overlay images and 7,740 audited static variants as Windows.
- `input.ini`, `keybinds.ini` and `mods/state.toml` are generated by the runtime on first launch and staged into the package; the Linux and Windows packages use the same defaults.
