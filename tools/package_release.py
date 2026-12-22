#!/usr/bin/env python3
"""Cut the Chicken Run Recompiled release artifacts.

Produces under --out-dir (default dist/):
  ChickenRunRecomp-<version>-windows-x64.zip   runnable Windows x64 package
                                              (no disc, no retail BIOS, no generated code)
  ChickenRunRecomp-<version>-linux-x86_64.tar.gz
                                              runnable Linux x86_64 package
                                              (same payload layout, ELF executable)
  chickenrun-recomp-v<version>-src.zip        portable source tree with submodule contents
  SHA256SUMS.txt                              SHA-256 of all archives
  RELEASE_MANIFEST.json                       provenance and artifact metadata

Run after committing the tree you want to ship.  Needs build/release with the
release executables (`title.py build --mode release ...` on the matching
platform; the Linux tree is build-linux/release or --linux-build-dir) and, for
the Windows archive, the portable toolchain DLLs (--toolchain-bin or
PSXRECOMP_TOOLCHAIN_DIR/bin).  --platform limits the archives to one platform.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_SUFFIXES = {".exe", ".dll", ".chd", ".bin", ".cue", ".iso", ".img", ".pdb", ".obj", ".mcr", ".mcd"}
WINDOWS_PACKAGE_ALLOWED = {
    "ChickenRunRecomp.exe", "libc++.dll", "libunwind.dll", "libwinpthread-1.dll",
    "bios/openbios.bin",
}
LINUX_PACKAGE_ALLOWED = {"bios/openbios.bin"}
# Fixed timestamp (2026-12-22T00:00:00Z) for generated text files and tar
# members so repackaging unchanged inputs gives byte-identical archives.
REPRO_MTIME = 1797897600
LINUX_GLIBC_BUILT_ON = "2.36"
LINUX_REQUIREMENTS = {
    "os": "Linux x86_64",
    "glibc": ">= 2.36 (built on Debian 12 with GCC 12.2)",
    "graphics": "OpenGL 3.3 (Mesa or vendor driver; verified with Mesa llvmpipe 4.5 under Xvfb)",
    "audio": "SDL3 audio (PulseAudio, PipeWire or ALSA)",
    "runtime_libraries": [
        "libc.so.6", "libm.so.6", "libstdc++.so.6", "libgcc_s.so.1", "libz.so.1",
        "libfreetype.so.6", "libharfbuzz.so.0", "libOpenGL.so.0",
    ],
    "debian_ubuntu_packages": ["libgl1", "libopengl0", "libfreetype6", "libharfbuzz0b", "zlib1g"],
    "sdl3": "linked into the executable",
}
LINUX_DESKTOP = """[Desktop Entry]
Type=Application
Name=Chicken Run Recompiled
Comment=Static recompilation of Chicken Run (PS1, USA) for Linux x86_64
Exec=sh -c 'cd "$(dirname "$1")" && exec ./ChickenRunRecomp' sh %k
Icon=ChickenRunRecomp
Terminal=false
Categories=Game;
"""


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


def copy_common_payload(out: Path, build: Path) -> None:
    for folder in ("assets", "mods"):
        src = build / folder
        if not src.is_dir():
            raise SystemExit(f"missing runtime folder: {src}")
        shutil.copytree(src, out / folder)
    (out / "bios").mkdir(parents=True)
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
    shutil.copy2(ROOT / "game.toml", out / "game.toml")
    for name in ("input.ini", "keybinds.ini"):
        src = build / name if (build / name).is_file() else ROOT / name
        if not src.is_file():
            raise SystemExit(f"missing default input map: {name} (run the release executable once to generate it, or copy it beside the executable)")
        shutil.copy2(src, out / name)
    # Reproducible verification helpers (scripted pads + platform runners).
    (out / "tools" / "inputs").mkdir(parents=True)
    for rel in ("tools/verify_linux.sh", "tools/verify_windows.ps1", "tools/inputs/clean_playthrough.txt"):
        src = ROOT / rel
        if not src.is_file():
            raise SystemExit(f"missing verification helper: {src}")
        shutil.copy2(src, out / rel)


def stage_windows(version: str, toolchain_bin: Path, stage_root: Path, build: Path) -> Path:
    zip_base = f"ChickenRunRecomp-{version}-windows-x64"
    out = stage_root / "win" / zip_base
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    exe = build / "ChickenRunRecomp.exe"
    if not exe.is_file():
        raise SystemExit(f"missing release executable: {exe} (run title.py build --mode release first)")
    shutil.copy2(exe, out / "ChickenRunRecomp.exe")
    for dll in ("libc++.dll", "libunwind.dll", "libwinpthread-1.dll"):
        src = toolchain_bin / dll
        if not src.is_file():
            raise SystemExit(f"missing runtime DLL: {src}")
        shutil.copy2(src, out / dll)
    copy_common_payload(out, build)
    start = (ROOT / "packaging" / "release" / "START_HERE.txt").read_text(encoding="utf-8")
    if "@VERSION@" not in start:
        raise SystemExit("Windows START_HERE.txt template is missing @VERSION@")
    start_path = out / "START_HERE.txt"
    start_path.write_text(start.replace("@VERSION@", version), encoding="ascii", newline="\r\n")
    # Fixed mtime: create_release_zip stores mtimes, so a fresh "now" stamp
    # would change the zip bytes on every run.
    os.utime(start_path, (REPRO_MTIME, REPRO_MTIME))
    # Hard gate: nothing copyrighted / generated may enter the player package.
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        suf = path.suffix.lower()
        if suf in FORBIDDEN_SUFFIXES and rel not in WINDOWS_PACKAGE_ALLOWED:
            raise SystemExit(f"refusing forbidden file in Windows package: {rel}")
    return stage_root / "win"


def stage_linux(version: str, stage_root: Path, build: Path) -> Path:
    top = f"ChickenRunRecomp-{version}-linux-x86_64"
    out = stage_root / "linux" / top
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    exe = build / "ChickenRunRecomp"
    if not exe.is_file():
        raise SystemExit(f"missing release executable: {exe} (build the Linux release first)")
    with exe.open("rb") as f:
        magic = f.read(4)
    if magic != b"\x7fELF":
        raise SystemExit(f"not an ELF executable: {exe}")
    shutil.copy2(exe, out / "ChickenRunRecomp")
    out.joinpath("ChickenRunRecomp").chmod(0o755)
    copy_common_payload(out, build)
    start = (ROOT / "packaging" / "release" / "START_HERE-linux.txt").read_text(encoding="utf-8")
    if "@VERSION@" not in start:
        raise SystemExit("Linux START_HERE-linux.txt template is missing @VERSION@")
    (out / "START_HERE.txt").write_text(start.replace("@VERSION@", version), encoding="utf-8", newline="\n")
    # Optional desktop entry + PNG icon for file managers.
    (out / "ChickenRunRecomp.desktop").write_text(LINUX_DESKTOP, encoding="utf-8", newline="\n")
    icon = build / "assets" / "psxrecomp.png"
    if icon.is_file():
        shutil.copy2(icon, out / "ChickenRunRecomp.png")
    # Hard gate: no game data, retail BIOS, generated C or Windows binaries.
    for path in out.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        suf = path.suffix.lower()
        if suf in FORBIDDEN_SUFFIXES and rel not in LINUX_PACKAGE_ALLOWED:
            raise SystemExit(f"refusing forbidden file in Linux package: {rel}")
        if rel != "ChickenRunRecomp" and suf in (".c", ".h", ".o", ".a", ".so"):
            raise SystemExit(f"refusing build artifact in Linux package: {rel}")
    return stage_root / "linux"


def write_tarball(source_parent: Path, top: str, target: Path) -> None:
    """Write a deterministic .tar.gz with one top-level folder and POSIX modes."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        target.unlink()
    src_dir = source_parent / top
    entries = [src_dir] + sorted(src_dir.rglob("*"), key=lambda p: p.relative_to(source_parent).as_posix())
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for path in entries:
            arcname = path.relative_to(source_parent).as_posix()
            info = tarfile.TarInfo(arcname)
            rel = arcname.split("/", 1)[1] if "/" in arcname else ""
            info.mtime = REPRO_MTIME  # fixed for reproducible archives
            if path.is_dir():
                info.type = tarfile.DIRTYPE
                info.mode = 0o755
                tar.addfile(info)
            else:
                info.type = tarfile.REGTYPE
                if arcname.endswith("/ChickenRunRecomp"):
                    info.mode = 0o755
                elif arcname.endswith(".desktop"):
                    info.mode = 0o755
                elif arcname.endswith(".sh"):
                    info.mode = 0o755
                else:
                    info.mode = 0o644
                info.size = path.stat().st_size
                with path.open("rb") as f:
                    tar.addfile(info, f)
    with target.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0) as gz:
            gz.write(buf.getvalue())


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
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default=(ROOT / "VERSION").read_text().strip())
    parser.add_argument("--out-dir", type=Path, default=ROOT / "dist")
    parser.add_argument("--platform", choices=("windows", "linux", "all"), default="all")
    parser.add_argument("--toolchain-bin", type=Path,
                        default=Path(os.environ.get("PSXRECOMP_TOOLCHAIN_DIR", "")) / "bin")
    parser.add_argument("--win-build-dir", type=Path, default=ROOT / "build" / "release")
    parser.add_argument("--linux-build-dir", type=Path, default=None,
                        help="Linux build/release directory (default: build-linux/release if present, else build/release)")
    args = parser.parse_args()
    version = args.version
    out_dir = args.out_dir.resolve()
    stage_root = ROOT / "dist" / "stage"
    if stage_root.exists():
        shutil.rmtree(stage_root)
    stage_root.mkdir(parents=True)
    want_win = args.platform in ("windows", "all")
    want_linux = args.platform in ("linux", "all")
    linux_build = args.linux_build_dir
    if linux_build is None:
        candidate = ROOT / "build-linux" / "release"
        linux_build = candidate if (candidate / "ChickenRunRecomp").is_file() else ROOT / "build" / "release"

    out_dir.mkdir(parents=True, exist_ok=True)
    zip_tool = ROOT / "psxrecomp" / "tools" / "create_release_zip.py"
    artifacts: list[Path] = []

    if want_win:
        toolchain_bin = args.toolchain_bin
        if not (toolchain_bin / "libc++.dll").is_file():
            raise SystemExit(f"toolchain bin not found or missing DLLs: {toolchain_bin} (pass --toolchain-bin)")
        win_src = stage_windows(version, toolchain_bin, stage_root, args.win_build_dir)
        target = out_dir / f"ChickenRunRecomp-{version}-windows-x64.zip"
        if target.exists():
            target.unlink()
        subprocess.run([sys.executable, str(zip_tool), "--source", str(win_src), "--output", str(target)], check=True)
        artifacts.append(target)

    if want_linux:
        linux_parent = stage_linux(version, stage_root, linux_build)
        target = out_dir / f"ChickenRunRecomp-{version}-linux-x86_64.tar.gz"
        write_tarball(linux_parent, f"ChickenRunRecomp-{version}-linux-x86_64", target)
        artifacts.append(target)

    src_parent = stage_source(version, stage_root)
    target = out_dir / f"chickenrun-recomp-v{version}-src.zip"
    if target.exists():
        target.unlink()
    subprocess.run([sys.executable, str(zip_tool), "--source", str(src_parent), "--output", str(target)], check=True)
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
        "psxrecomp_origin": "https://github.com/nekiklokan/psxrecomp (branch chickenrun-cd-dma)",
        "artifacts": manifest_files,
    }
    if want_linux:
        manifest["platforms"] = {
            "windows-x64": "ChickenRunRecomp-{0}-windows-x64.zip".format(version) if want_win else None,
            "linux-x86_64": {
                "artifact": f"ChickenRunRecomp-{version}-linux-x86_64.tar.gz",
                "executable": "ChickenRunRecomp",
                "glibc_built_on": LINUX_GLIBC_BUILT_ON,
                "requirements": LINUX_REQUIREMENTS,
            },
        }
    elif want_win:
        manifest["platforms"] = {"windows-x64": f"ChickenRunRecomp-{version}-windows-x64.zip"}
    (out_dir / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("wrote:")
    for target in [*artifacts, out_dir / "SHA256SUMS.txt", out_dir / "RELEASE_MANIFEST.json"]:
        print(f"  {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
