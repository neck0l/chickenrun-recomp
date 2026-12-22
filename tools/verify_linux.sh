#!/usr/bin/env bash
# Reproduce the Linux verification route: 10,500 frames of the scripted
# clean_playthrough input under Xvfb with Mesa llvmpipe software OpenGL.
#
# Usage:
#   tools/verify_linux.sh <ChickenRun.cue> [out-dir]
#
# Run it from the repository root (uses build-linux/release or build/release
# when present) or from an extracted release package directory (uses the
# ChickenRunRecomp binary beside the script's parent folder).
# Environment:
#   XVFB_SCREEN   Xvfb screen (default 1280x800x24 -> 640x480 capture window;
#                 use 1920x1080x24 for 960x720 captures)
#   CAPTURE_EVERY capture interval in frames (default 300; 100 matches the
#                 Windows baseline frame numbers 003000..010500)
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
CUE="${1:?usage: tools/verify_linux.sh <ChickenRun.cue> [out-dir]}"
OUT="${2:-$REPO/runs/linux_verify}"
SCRIPT="${INPUT_SCRIPT:-$REPO/tools/inputs/clean_playthrough.txt}"
EVERY="${CAPTURE_EVERY:-300}"
SCREEN="${XVFB_SCREEN:-1280x800x24}"

if [ -x "$REPO/ChickenRunRecomp" ]; then
  EXE_DIR="$REPO"
elif [ -x "$REPO/build-linux/release/ChickenRunRecomp" ]; then
  EXE_DIR="$REPO/build-linux/release"
elif [ -x "$REPO/build/release/ChickenRunRecomp" ]; then
  EXE_DIR="$REPO/build/release"
else
  echo "verify_linux: no Linux ChickenRunRecomp executable found beside $REPO, in build-linux/release or in build/release" >&2
  exit 1
fi
for tool in xvfb-run python3; do
  command -v "$tool" >/dev/null || { echo "verify_linux: missing $tool" >&2; exit 1; }
done
[ -f "$CUE" ] || { echo "verify_linux: disc cue not found: $CUE" >&2; exit 1; }
[ -f "$SCRIPT" ] || { echo "verify_linux: input script not found: $SCRIPT" >&2; exit 1; }

rm -rf "$OUT"
mkdir -p "$OUT"
export LIBGL_ALWAYS_SOFTWARE=1
export SDL_AUDIODRIVER=dummy
export SDL_VIDEODRIVER=x11
echo "verify_linux: exe=$EXE_DIR/ChickenRunRecomp screen=$SCREEN every=$EVERY out=$OUT"
cd "$EXE_DIR"
START=$(date +%s)
set +e
xvfb-run -a -s "-screen 0 $SCREEN" \
  ./ChickenRunRecomp --no-launcher --game game.toml \
    --disc "$CUE" --bios "$EXE_DIR/bios/openbios.bin" \
    --exit-at-frame 10500 --capture-out "$OUT" --capture-to 10500 --capture-from 3000 --capture-every "$EVERY" \
    --input-script "$SCRIPT" --capture-wav "$OUT/audio.wav" \
    > "$OUT/run.out" 2> "$OUT/run.err"
RC=$?
set -e
END=$(date +%s)
echo "verify_linux: exit=$RC wall_s=$((END - START))" | tee "$OUT/result.txt"
grep -E 'OpenGL context created|GL GPU pipeline ready|disc region|bios_backend=|capture: done|guest instructions native=|VBlank rows' \
  "$OUT/run.out" "$OUT/run.err" | sed 's/^[^:]*://' | tee -a "$OUT/result.txt" || true
python3 - "$OUT/audio.wav" <<'PY' | tee -a "$OUT/result.txt"
import sys, wave
p = sys.argv[1]
with wave.open(p, "rb") as w:
    n = w.getnframes()
    rate = w.getframerate()
    ch = w.getnchannels()
    width = w.getsampwidth()
    data = w.readframes(n)
if width == 2:
    import array
    samples = array.array("h")
    samples.frombytes(data)
    if sys.byteorder == "big":
        samples.byteswap()
    peak = max(abs(s) for s in samples) if samples else 0
    rms = (sum(s * s for s in samples) / len(samples)) ** 0.5 if samples else 0.0
    print(f"wav: rate={rate} channels={ch} width={width} frames={n} duration={n / rate:.2f}s peak={peak} rms={rms:.1f}")
else:
    print(f"wav: rate={rate} channels={ch} width={width} frames={n} duration={n / rate:.2f}s")
PY
echo "verify_linux: frames=$(ls "$OUT"/frame_*.png | wc -l)"
exit "$RC"
