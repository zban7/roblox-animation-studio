#!/usr/bin/env bash
set -euo pipefail

baseline=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd "$baseline/../.." && pwd)
python=${BASELINE_PYTHON:-python3}
story=${1:-fmt_skit}
tier=${BASELINE_TIER:-draft}
case "$story" in
  fmt_skit|fmt_pov|fmt_time_skit|fmt_narrated_twist|fmt_in_this_world) ;;
  *) echo "História fora do recorte documentado: $story" >&2; exit 2 ;;
esac
case "$tier" in
  none|draft|preview) ;;
  *) echo "Tier não suportado: $tier" >&2; exit 2 ;;
esac
: "${BLENDER:?Exporte BLENDER com o caminho absoluto produzido por setup-linux.sh}"
[[ "$BLENDER" = /* && -x "$BLENDER" ]]
version=$("$BLENDER" --version)
grep -qx 'Blender 5\.2\.5' <<< "$version" || {
  echo "A baseline comparativa exige Blender 5.2.5. Encontrado: ${version%%$'\n'*}" >&2
  exit 1
}

if [[ -n ${BASELINE_INPUT_DIR:-} ]]; then
  BASELINE_INPUT_DIR=$(cd "$BASELINE_INPUT_DIR" && pwd)
fi
runs=${BASELINE_RUNS_DIR:-"$baseline/runs"}
mkdir -p "$runs"
runs=$(cd "$runs" && pwd)
run=$(mktemp -d "$runs/$story-$tier.XXXXXX")
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
echo "Resultados: $run"
cp -a "$repo/skills/roblox-engine/engine" "$scratch/engine"
cd "$scratch/engine"
mkdir -p "$run/input"
if [[ -n ${BASELINE_INPUT_DIR:-} ]]; then
  cp -a "$BASELINE_INPUT_DIR/." "$run/input/"
  if [[ -e "$run/input/scenes" || -e "$run/input/$tier.mp4" ]]; then
    echo "O diretório de entrada deve conter apenas roteiro e mídia de entrada." >&2
    exit 2
  fi
else
  cp "stories/$story/story.json" "$run/input/"
fi
input=$run/input/story.json
expected=$("$python" -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["scenes"]))' "$input")

{
  git -C "$repo" rev-parse HEAD
  printf '%s\n' "$version"
  uname -sm
  "$python" -c 'import sys,numpy,PIL; print(sys.version, numpy.__version__, PIL.__version__)'
  ffmpeg -version | sed -n '1p'
  ffprobe -version | sed -n '1p'
  python_report=$("$python" tools/check_machine.py) || true
  printf '%s\n' "$python_report"
  "$python" tools/fetch_library.py status
  if command -v nvidia-smi >/dev/null; then nvidia-smi || true; fi
} > "$run/environment.txt" 2>&1
find assets -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > "$run/assets.sha256"

"$python" tools/story_lint.py "$input" > "$run/lint.log" 2>&1
L1DEBUG=1 "$python" - "$run" "$input" "$tier" <<'PY' > "$run/engine.log" 2>&1
import json
from pathlib import Path
import resource
import subprocess
import sys
import time

run, story, tier = sys.argv[1:]
start = time.monotonic()
command = [sys.executable, "-u", "story.py", story, "--tier", tier, "--jobs", "1"]
result = subprocess.run(command)
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
metrics = {"wall_seconds": time.monotonic() - start, "max_child_rss_kib": usage.ru_maxrss,
           "exit_code": result.returncode}
Path(run, "process-metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
sys.exit(result.returncode)
PY

"$python" - "$run" "$expected" "$tier" <<'PY'
import json
from pathlib import Path
import sys

run, expected, tier = sys.argv[1:]
scenes = Path(run, "input", "scenes")
reports = sorted(scenes.glob("s*/report.json"))
if len(reports) != int(expected):
    sys.exit(f"Esperava {expected} relatórios novos, encontrei {len(reports)}")
rows = []
for file in reports:
    report = json.loads(file.read_text())
    render = report.get("render", {})
    rows.append({"scene": file.parent.name, "build_s": report["build_s"],
                 "render": render, "gates": report["gates"],
                 "l1": report.get("L1"), "pen_hits": report.get("pen_hits"),
                 "foot_slide": report.get("foot_slide"), "visibility": report.get("visibility")})
Path(run, "scenes-metrics.json").write_text(json.dumps(rows, indent=2) + "\n")
for row in rows:
    if row["gates"] != "PASS" or (tier != "none" and not row["render"].get("frames")):
        sys.exit(f"Falha em {row['scene']}. Consulte scenes-metrics.json.")
PY

if [[ "$tier" != none ]]; then
  video=$run/input/$tier.mp4
  [[ -s "$video" ]]
  "$python" tools/sound_mix.py "$input" --video "$video" --out "$run/final.mp4" > "$run/audio.log" 2>&1
  ffmpeg -v error -xerror -i "$run/final.mp4" -map 0:v:0 -map 0:a:0 -f null - > "$run/decode.log" 2>&1
  ffprobe -v error -count_frames -show_streams -show_format -of json "$run/final.mp4" > "$run/final.ffprobe.json"
fi
