#!/usr/bin/env python3
"""Regenerate aot/overlays.json for Chicken Run (USA, SLUS-01304).

The extracted directory must contain SLUS_013.04 and CRTEST.DAT at their
original ISO9660 root.  Everything here is re-derived from those two original
files; no captured RAM or generated code is an input.

Loader facts encoded (verified from the retail main EXE):
  overlay_load_slot (0x80030B64) picks a name from the 5-entry pointer table
  at 0x8009CA6C (BIN\\VID_OVL.BIN, SUB1, SUB2, SUB4, DEB) and copies the
  CRTEST.DAT member raw to the shared destination table at 0x8009CA80.
  All five destinations are 0x800BAF7C (one resident overlay slot).
  CRTEST.DAT header: u32 magic 0x12345678, u32 count, then {u32 crc,
  u32 sector, u32 size} records; payload begins at 0x4000 and members are
  stored consecutively on 0x800 boundaries (verified through entry 258).
  The five overlay members (archive indices 254..258) are stored raw.
"""
import argparse
import hashlib
import json
import os
import struct

EXE_BASE = 0x80010000
EXE_TEXT_OFFSET = 0x800
EXE_TEXT_SIZE = 0x97000
DISC_SHA1 = "3e5ff2ca9fd62c33817ec909d502137d59bcebe9"
OVERLAY_BASE = 0x800BAF7C
DAT_MAGIC = 0x12345678
DAT_PAYLOAD = 0x4000
DAT_ALIGN = 0x800

# Slot order follows the loader's filename pointer table at 0x8009CA6C.
OVERLAYS = [
    ("BIN\\VID_OVL.BIN", 255, 0x350),
    ("BIN\\SUB1_OVL.BIN", 256, 0x480),
    ("BIN\\SUB2_OVL.BIN", 257, 0x7F4),
    ("BIN\\SUB4_OVL.BIN", 258, 0xDB4),
    ("BIN\\DEB_OVL.BIN", 254, 0xDE0),
]

# Main-EXE loader facts.
NAME_TABLE = 0x8009CA6C
DEST_TABLE = 0x8009CA80
LOADER_WORDS = [
    0x80030B64, 0x80030B9C, 0x80030BA0, 0x80030BA4, 0x80030BA8,
    0x80030BAC, 0x80030BB0, 0x80030BB4, 0x80030BB8, 0x80030BBC,
    0x80030BC0, 0x80030BC8, 0x80030BD0, 0x80030BD4,
    0x80030BD8, 0x80030BE8, 0x80030BF4, 0x80030BFC, 0x80030C00,
]
# Explicit overlay pointers held in main-EXE data (function tables + thunks).
DATA_POINTERS = [
    0x800BB3FC, 0x800BBDF4, 0x800BBEE4, 0x800BF1CC, 0x800BFE98,
    0x800C0CB8, 0x800C39D0, 0x800C7158, 0x800C7180, 0x800C71A8,
    0x800C71D0, 0x800C8218, 0x800CB248,
]


def word(data, offset):
    return struct.unpack_from("<I", data, offset)[0]


def prologue(w):
    # addiu $sp, $sp, -N with N > 0
    return (w & 0xFFFF0000) == 0x27BD0000 and (w & 0x8000) != 0 and (w & 0xFFFF) != 0x8000


def crc_table():
    table = []
    for i in range(256):
        c = i << 24
        for _ in range(8):
            c = ((c << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if c & 0x80000000 else (c << 1) & 0xFFFFFFFF
        table.append(c)
    return table


def util_str2crc(text, table):
    # Port of the table-driven routine at 0x8007A84C (CRC-32/MPEG-2 style).
    crc = 0
    for ch in text.upper().encode("ascii"):
        crc = ((crc << 8) & 0xFFFFFFFF) ^ table[((crc >> 24) ^ ch) & 0xFF]
    return crc


def parse_crtest(dat):
    magic, count = struct.unpack_from("<II", dat, 0)
    assert magic == DAT_MAGIC, f"unexpected CRTEST.DAT magic {magic:#x}"
    records = [struct.unpack_from("<III", dat, 8 + i * 12) for i in range(count)]
    offsets = []
    cursor = DAT_PAYLOAD
    for i, (_, sector, size) in enumerate(records):
        offsets.append(cursor)
        pad_end = (cursor + size + DAT_ALIGN - 1) & ~(DAT_ALIGN - 1)
        if i <= 260:
            assert not any(dat[cursor + size:pad_end]), f"nonzero padding after archive entry {i}"
        cursor = pad_end
    return records, offsets


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extracted", default=os.path.join("analysis", "disc_extracted"),
                        help="directory containing SLUS_013.04 and CRTEST.DAT")
    parser.add_argument("--out", default=os.path.join("aot", "overlays.json"))
    args = parser.parse_args()
    root = args.extracted

    exe = open(os.path.join(root, "SLUS_013.04"), "rb").read()
    text = exe[EXE_TEXT_OFFSET:EXE_TEXT_OFFSET + EXE_TEXT_SIZE]
    dat = open(os.path.join(root, "CRTEST.DAT"), "rb").read()
    records, offsets = parse_crtest(dat)
    table = crc_table()

    def exe_word(va):
        assert EXE_BASE <= va < EXE_BASE + EXE_TEXT_SIZE
        return word(exe, EXE_TEXT_OFFSET + (va - EXE_BASE))

    # Resolve the five archive members by name hash and verify placement/payload.
    overlay_bodies = {}
    for name, index, code_start in OVERLAYS:
        crc, sector, size = records[index]
        assert crc == util_str2crc(name, table), f"name hash changed for {name}"
        off = offsets[index]
        assert off == DAT_PAYLOAD + sector * DAT_ALIGN, f"archive sector changed for {name}"
        body = dat[off:off + size]
        assert prologue(word(body, code_start)), f"no prologue at code start of {name}"
        overlay_bodies[name] = dict(off=off, size=size, body=body, code_start=code_start,
                                    sha256=hashlib.sha256(body).hexdigest())

    # Direct JAL targets in the main EXE that land on an overlay function prologue.
    jal_entries = {name: set() for name, _, _ in OVERLAYS}
    jal_sites = []
    for off in range(0, len(text) - 3, 4):
        w = word(text, off)
        if (w >> 26) != 3:
            continue
        target = ((EXE_BASE + off + 4) & 0xF0000000) | ((w & 0x03FFFFFF) << 2)
        for name, _, _ in OVERLAYS:
            info = overlay_bodies[name]
            rel = target - OVERLAY_BASE
            if 0 <= rel <= info["size"] - 4 and prologue(word(info["body"], rel)):
                jal_entries[name].add(target)
                jal_sites.append((EXE_BASE + off, target))

    # Explicit pointer constants in main-EXE data.
    ptr_sites = []
    for off in range(0, len(text) - 3, 4):
        w = word(text, off)
        if w in DATA_POINTERS:
            ptr_sites.append((EXE_BASE + off, w))

    # Main EXE loader evidence: name pointer table strings, destination table,
    # loader words, direct call sites and overlay pointer constants.
    name_strings = []
    for i in range(len(OVERLAYS)):
        pointer = exe_word(NAME_TABLE + 4 * i)
        start = EXE_TEXT_OFFSET + (pointer - EXE_BASE)
        end = exe.find(b"\0", start)
        name_strings.append(exe[start:end].decode("ascii"))
    assert name_strings == [name for name, _, _ in OVERLAYS], "overlay name table changed"

    main_words = {f"0x{va:08X}": exe_word(va) for va in LOADER_WORDS}
    for i in range(len(OVERLAYS)):
        va = NAME_TABLE + 4 * i
        main_words[f"0x{va:08X}"] = exe_word(va)
        va = DEST_TABLE + 4 * i
        assert exe_word(va) == OVERLAY_BASE, "overlay destination table changed"
        main_words[f"0x{va:08X}"] = exe_word(va)
    for va, _ in sorted(set(jal_sites)):
        main_words[f"0x{va:08X}"] = exe_word(va)
    for va, _ in sorted(set(ptr_sites)):
        main_words[f"0x{va:08X}"] = exe_word(va)
    checks = [
        {
            "method": "pointer_strings", "file": "SLUS_013.04", "base": "0x80010000",
            "file_offset": "0x800", "table": f"0x{NAME_TABLE:08X}", "stride": 4,
            "strings": name_strings,
        },
        {
            "method": "words", "file": "SLUS_013.04", "base": "0x80010000",
            "file_offset": "0x800",
            "values": {k: f"0x{v:08X}" for k, v in main_words.items()},
        },
    ]

    # One extent image per overlay variant; all share the single overlay slot.
    images = []
    for name, _, code_start in OVERLAYS:
        info = overlay_bodies[name]
        body, base = info["body"], OVERLAY_BASE
        entries = {base + code_start}
        for target in jal_entries[name]:
            entries.add(target)
        for _, target in ptr_sites:
            rel = target - base
            if 0 <= rel <= info["size"] - 4 and prologue(word(body, rel)):
                entries.add(target)
        entries = sorted(entries)

        words = {f"0x{0:08X}": word(body, 0)}
        for entry in entries:
            rel = entry - base
            words[f"0x{rel:08X}"] = word(body, rel)
            words[f"0x{rel + 4:08X}"] = word(body, rel + 4)
        checks.append({
            "method": "words", "file": "CRTEST.DAT", "base": "0x0",
            "file_offset": f"0x{info['off']:X}",
            "values": {k: f"0x{v:08X}" for k, v in words.items()},
        })
        images.append({
            "method": "fixed_address_extents",
            "allow_missing": True,
            "supplemental_entries": False,
            "extents": [{
                "file": "CRTEST.DAT",
                "file_offset": f"0x{info['off']:X}",
                "base": "0x0",
                "address": "0x0",
                "size": f"0x{info['size']:X}",
                "sha256": info["sha256"],
                "load_addr": f"0x{base:08X}",
                "entries": [f"0x{x:08X}" for x in entries],
            }],
        })

    profile = {
        "schema": "psxrecomp AOT methods v1",
        "game_id": "SLUS-01304",
        "disc_hashes": {"sha1": DISC_SHA1},
        "expected_records": len(images),
        "strict_bounds": True,
        "bios_resident": False,
        "static_output": "build/generated/game/overlays_static.c",
        "checks": checks,
        "images": images,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(profile, f, indent=2)
        f.write("\n")
    print(f"wrote {args.out}: {len(images)} images, {profile['expected_records']} records")
    for name, index, _ in OVERLAYS:
        info = overlay_bodies[name]
        count = len(images[[n for n, _, _ in OVERLAYS].index(name)]["extents"][0]["entries"])
        print(f"  {name:18s} idx={index} off=0x{info['off']:X} size=0x{info['size']:X} entries={count}")


if __name__ == "__main__":
    main()
