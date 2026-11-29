#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
mode=${1:---serve}
case "$mode" in
  --check|--serve) (( $# <= 1 )) || die 'Argumentos inválidos.' ;;
  --smoke) (( $# <= 2 )) || die 'Argumentos inválidos.' ;;
  *) die "Uso: $0 --check | --serve | --smoke [saida]" ;;
esac
unset ELEVENLABS_API_KEY
if [[ "$mode" == --check ]]; then
  exec bash "$cloud_dir/prepare-mcp.sh"
fi
port=${STUDIO_MCP_PORT:-9876}
[[ "$port" =~ ^[1-9][0-9]{0,4}$ ]] && (( port >= 1024 && port <= 65535 )) ||
  die 'STUDIO_MCP_PORT deve estar entre 1024 e 65535.'
bash "$cloud_dir/bootstrap.sh" >&2
bash "$cloud_dir/prepare-mcp.sh" >&2
source "$studio_root/.cache/studio-cloud.env"
source "$studio_cache/mcp.env"

# Hold one session per port for this cache and never attach to a foreign listener.
exec 7>"$studio_cache/.blender-port-$port.lock"
flock -n 7 || die "Uma sessão do projeto já usa a porta $port."
"$STUDIO_MCP_VENV/bin/python" - "$port" <<'PY'
import socket, sys
with socket.socket() as sock:
    sock.bind(("127.0.0.1", int(sys.argv[1])))
PY
# Logs and ephemeral display live separately from reusable caches and authored files.
session=$(mktemp -d "$studio_cache/blender-session.XXXXXX")
x_pid= b_pid= mcp_pid=
cleanup() {
  local status=$? pid
  for pid in "$mcp_pid" "$b_pid" "$x_pid"; do
    if [[ -n "$pid" ]]; then kill "$pid" 2>/dev/null || true; fi
  done
  wait 2>/dev/null || true
  case "$status" in
    0|130|143) rm -rf -- "$session" ;;
    *) notice "Logs locais da sessão com falha: $session" ;;
  esac
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

"$STUDIO_XVFB" -displayfd 1 -nolisten tcp -screen 0 1280x800x24 >"$session/display" 2>"$session/xvfb.log" &
x_pid=$!
for ((n=0; n<100; n++)); do
  [[ -s "$session/display" ]] && break
  kill -0 "$x_pid" 2>/dev/null || die 'Xvfb encerrou antes de abrir o display.'
  sleep 0.1
done
[[ -s "$session/display" ]] || die 'Xvfb não informou um display.'
export DISPLAY=":$(<"$session/display")"
export STUDIO_MCP_PORT="$port" STUDIO_MCP_READY_FILE="$session/ready"
export LIBGL_ALWAYS_SOFTWARE=1
scene=()
if [[ -n ${STUDIO_BLEND_FILE:-} ]]; then
  [[ "$mode" == --serve && "$STUDIO_BLEND_FILE" == /* && -f "$STUDIO_BLEND_FILE" ]] ||
    die 'STUDIO_BLEND_FILE requer um arquivo absoluto e modo --serve.'
  scene=("$STUDIO_BLEND_FILE")
fi
"$BLENDER" --factory-startup --disable-autoexec -noaudio -t 2 "${scene[@]}" \
  --python-exit-code 1 --python "$cloud_dir/start-blender-mcp.py" >"$session/blender.log" 2>&1 &
b_pid=$!
for ((n=0; n<200; n++)); do
  [[ -f "$session/ready" ]] && break
  kill -0 "$b_pid" 2>/dev/null || die 'Blender encerrou antes de iniciar o addon.'
  sleep 0.1
done
[[ -f "$session/ready" ]] || die 'Blender não iniciou o addon no prazo.'
notice "Blender MCP pronto em 127.0.0.1:$port."

if [[ "$mode" == --smoke ]]; then
  PATH="$STUDIO_MCP_VENV/bin:$PATH" "$STUDIO_MCP_VENV/bin/python" \
    "$studio_root/studio/tools/blender-mcp-smoke.py" --port "$port" \
    --output "${2:-"$studio_root/studio/out/blender-mcp-smoke"}" 2>"$session/smoke.log" &
else
  # Background wait keeps signal handling active and stdin remains the stdio MCP channel.
  exec 3<&0
  "$STUDIO_MCP_VENV/bin/mcp-for-blender" --host 127.0.0.1 --port "$port" \
    <&3 2>"$session/mcp.log" &
fi
mcp_pid=$!
if ! wait "$mcp_pid"; then
  die 'A sessão MCP encerrou com falha.'
fi
mcp_pid=
