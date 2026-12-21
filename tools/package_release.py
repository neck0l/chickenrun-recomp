#!/usr/bin/env python3
"""Cut the Chicken Run Recompiled release artifacts.

Produces under --out-dir (default dist/):
  ChickenRunRecomp-<version>-windows-x64.zip  runnable Windows x64 package
                                             (no disc, no retail BIOS, no generated code)
  chickenrun-recomp-v<version>-src.zip        portable source tree with submodule contents
  SHA256SUMS.txt                              SHA-256 of both archives
  RELEASE_MANIFEST.json                       provenance and artifact metadata

Run after committing the tree you want to ship.  Needs build/release with a
release ChickenRunRecomp.exe (title.py build --mode release ...) and the
portable toolchain DLLs (--toolchain-bin or PSXRECOMP_TOOLCHAIN_DIR/bin).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_SUFFIXES = {".exe", ".dll", ".chd", ".bin", ".cue", ".iso", ".img", ".pdb", ".obj", ".mcr", ".mcd"}
WINDOWS_PACKAGE_ALLOWED = {
    "ChickenRunRecomp.exe", "libc++.dll", "libunwind.dll", "libwinpthread-1.dll",
    "bios/openbios.bin",
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_output(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True, encoding="utf-8").strip()


def git_files(repo: Path, recurse: bool = False) -> list[str]:
    args = ["ls-files", "-z"]
    if recurse:
        args.append("--recurse-submodules")
    raw = subprocess.check_output(["git", "-C", str(repo), *args])
    return [p.decode("utf-8", "surrogateescape") for p in raw.split(b"\0") if p]


def stage_windows(version: str, toolchain_bin: Path, stage_root: Path) -> Path:
    zip_base = f"ChickenRunRecomp-{version}-windows-x64"
    out = stage_root / "win" / zip_base
    if out.exists():
        shutil.rmtree(out)
    (out / "bios").mkdir(parents=True)
    build = ROOT / "build" / "release"
    exe = build / "ChickenRunRecomp.exe"
    if not exe.is_file():
        raise SystemExit(f"missing release executable: {exe} (run title.py build --mode release first)")
    shutil.copy2(exe, out / "ChickenRunRecomp.exe")
    for dll in ("libc++.dll", "libunwind.dll", "libwinpthread-1.dll"):
        src = toolchain_bin / dll
        if not src.is_file():
            raise SystemExit(f"missing runtime DLL: {src}")
        shutil.copy2(src, out / dll)
    for folder in ("assets", "mods"):
        src = build / folder
        if not src.is_dir():
            raise SystemExit(f"missing runtime folder: {src}")
        shutil.copytree(src, out / folder)
    for name in ("openbios.bin", "OpenBIOS.LICENSE"):
        shutil.copy2(ROOT / "psxrecomp" / "bios" / name, out / "bios" / name)
    media = ROOT / "docs" / "media"
    if media.is_dir():
        (out / "docs" / "media").mkdir(parents=True)
        for item in sorted(media.iterdir()):
            if item.is_file() and item.suffix.lower() in (".webp", ".jpg", ".svg"):
                shutil.copy2(item, out / "docs" / "media" / item.name)
    shutil.copy2(ROOT / "README.md", out / "README.md")
    shutil.copy2(ROOT / "LICENSE", out / "LICENSE")
    shutil.copy2(ROOT / "launcher.json", out / "launcher.json")
    start = (ROOT / "packaging" / "release" / "START_HERE.txt").read_text(encoding="utf-8")
    (out / "START_HERE.txt").write_text(start.replace("@VERSION@", version), encoding="ascii", newline="\r\n")
    shutil.copy2(ROOT / "game.toml", out / "game.toml")
    for name in ("input.ini", "keybinds.ini"):
        src = build / name if (build / name).is_file() else ROOT / name
        if src.is_file():
            shutil.copy2(src, out / name)
    # Hard gate: nothing copyrighted / generated may enter the player package.
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        suf = path.suffix.lower()
        if suf in FORBIDDEN_SUFFIXES and rel not in WINDOWS_PACKAGE_ALLOWED:
            raise SystemExit(f"refusing forbidden file in Windows package: {rel}")
    return stage_root / "win"


def stage_source(version: str, stage_root: Path) -> Path:
    top = f"chickenrun-recomp-{version}"
    # stage_root/src/<top> contains the repo tree; zip stage_root/src so the
    # archive has one top-level folder.
    dest = stage_root / "src" / top
    dest.mkdir(parents=True, exist_ok=True)
    copied = 0
    for repo, prefix, recurse in ((ROOT, "", False), (ROOT / "psxrecomp", "psxrecomp/", True),
                                  (ROOT / "recomp-ui", "recomp-ui/", True)):
        for rel in git_files(repo, recurse):
            rel_posix = rel.replace("\\", "/")
            if prefix == "" and rel_posix in ("psxrecomp", "recomp-ui"):
                continue
            if "/.git/" in f"/{rel_posix}/" or rel_posix.startswith(".git/"):
                continue
            src = repo / rel
            if not src.is_file():
                raise SystemExit(f"tracked file missing on disk: {repo}/{rel}")
            target = dest / (prefix + rel_posix)
            if target.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)
            copied += 1
    # Hard gate: source tree must not contain binaries / game data / generated code.
    for path in dest.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(dest).as_posix()
        if not rel.startswith(("psxrecomp/", "recomp-ui/")) and path.suffix.lower() in FORBIDDEN_SUFFIXES:
            raise SystemExit(f"refusing forbidden file in source package: {rel}")
        if rel.startswith(("build/", "disc/", "analysis/", "runs/", "saves/", ".cache/")):
            raise SystemExit(f"refusing generated/private path in source package: {rel}")
    print(f"staged source tree: {copied} files")
    return stage_root / "src"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default=(ROOT / "VERSION").read_text().strip())
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    parser.add_argument("--toolchain-bin", type=Path,
                        default=Path(os.environ.get("PSXRECOMP_TOOLCHAIN_DIR", "")) / "bin")
    args = parser.parse_args()
    version = args.version
    out_dir = args.out_dir.resolve()
    stage_root = ROOT / "dist" / "stage"
    if stage_root.exists():
        shutil.rmtree(stage_root)
    stage_root.mkdir(parents=True)
    toolchain_bin = args.toolchain_bin
    if not (toolchain_bin / "libc++.dll").is_file():
        raise SystemExit(f"toolchain bin not found or missing DLLs: {toolchain_bin} (pass --toolchain-bin)")

    win_src = stage_windows(version, toolchain_bin, stage_root)
    src_parent = stage_source(version, stage_root)
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_tool = ROOT / "psxrecomp" / "tools" / "create_release_zip.py"
    artifacts = []
    for source, name in ((win_src, f"ChickenRunRecomp-{version}-windows-x64.zip"),
                         (src_parent, f"chickenrun-recomp-v{version}-src.zip")):
        target = out_dir / name
        if target.exists():
            target.unlink()
        subprocess.run([sys.executable, str(zip_tool), "--source", str(source), "--output", str(target)],
                       check=True)
        artifacts.append(target)
    sums = []
    manifest_files = []
    for target in artifacts:
        digest = sha256(target)
        sums.append(f"{digest}  {target.name}")
        manifest_files.append({"name": target.name, "sha256": digest, "size": target.stat().st_size})
    (out_dir / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="ascii", newline="\n")
    manifest = {
        "product": "Chicken Run Recompiled",
        "version": version,
        "tag": f"v{version}",
        "commit": git_output(ROOT, "rev-parse", "HEAD"),
        "psxrecomp": git_output(ROOT / "psxrecomp", "rev-parse", "HEAD"),
        "recomp_ui": git_output(ROOT / "recomp-ui", "rev-parse", "HEAD"),
        "psxrecomp_origin": "https://github.com/neck0l/psxrecomp (branch chickenrun-cd-dma)",
        "artifacts": manifest_files,
    }
    (out_dir / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("wrote:")
    for target in [*artifacts, out_dir / "SHA256SUMS.txt", out_dir / "RELEASE_MANIFEST.json"]:
        print(f"  {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
