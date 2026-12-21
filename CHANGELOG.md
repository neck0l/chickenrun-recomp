# Changelog

## v0.1.1 - 2026-12-21 (alpha)

First public alpha of **Chicken Run Recompiled**: native Windows x64 static
recompilation of *Chicken Run* (PS1, USA, `SLUS-01304`) built on
[psxrecomp](https://github.com/RetroPortingToolKit/psxrecomp).

### Verified in this alpha

- Cold boot through the bundled OpenBIOS backend and through an optional retail
  SCPH-5501 backend (own dump) past the Aardman/Blitz/Eidos logos and intro FMV
  to the title screen (`START GAME` / `LOAD GAME`).
- Fowler's hut main menu after START, the new-game intro cutscene with Ginger
  and Mac dialogue, gameplay start with the in-game HUD help buttons
  (`Jump` / `Action` / `Inventory`), movement/action inputs and the pause menu.
- All five `CRTEST.DAT` overlays (`VID`, `SUB1`, `SUB2`, `SUB4`, `DEB`) mapped
  to the shared slot `0x800BAF7C` and statically recompiled: 5/5 images, 7,740
  audited static variants linked into the release executable via
  `aot/overlays.json`.
- 99.98% native guest instructions on the 10,500-frame verified route
  (3,978,341,158 native / 796,422 interpreted, 33.4 s wall, OpenBIOS).
- Progress tracker at approximately 70% overall; details in
  `docs/data/tracker.json` and `.recomp.json`.

### Runtime fix

- `psxrecomp` fork ([neck0l/psxrecomp](https://github.com/neck0l/psxrecomp),
  branch `chickenrun-cd-dma`, commit `80b80138`): the in-flight CD-ROM DMA
  destination and step are latched at kick instead of following the live
  `channels[3]` registers. This stops a pending multi-frame CD-DMA transfer
  from being redirected into the stack when the guest rewrites `MADR`/`BCR`/
  `CHCR` for a later request, which previously crashed the game in the font
  routine at `0x8007C650` right after the intro cutscene.

### Known limits

- Untested: Acts 2-3, boss levels, mini-games, endings, full playthroughs,
  in-game memory-card save/load and audio by ear.
- Static overlay coverage is not proven exhaustive; uncovered code falls back
  to the interpreter at lower speed.
- Only the USA release (`SLUS-01304`) is supported.
- Release packages contain no game disc, no retail BIOS image and no generated
  code. You need your own USA disc dump and, optionally, your own SCPH-5501
  dump; OpenBIOS is bundled.
