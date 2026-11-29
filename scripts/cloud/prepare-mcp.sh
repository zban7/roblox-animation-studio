#!/usr/bin/env bash
set -euo pipefail
unset ELEVENLABS_API_KEY
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
exec 8>"$studio_cache/.mcp.lock"
flock -w 180 8 || die 'Outro preparo do Blender MCP ainda está em execução.'
command -v uv >/dev/null || die 'Use a imagem Cloud com uv ou disponibilize uv no PATH.'
python_bin=$(command -v python3)
python_abi=$("$python_bin" -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
[[ "$python_abi" == 3.12 ]] || die 'O lock do Blender MCP é para Python 3.12.'
mcp_lock=$(sha256sum "$cloud_dir/mcp-requirements.txt" | cut -d' ' -f1)
venv=$studio_cache/tools/blender-mcp-2.4.0-${mcp_lock:0:16}
args=()
if [[ ${STUDIO_OFFLINE:-0} == 1 ]]; then args+=(--offline); fi
if [[ ! -f "$venv/.studio-ready" ]] ||
  ! "$venv/bin/python" -c 'import mcp, blender_mcp; from importlib.metadata import version; assert version("mcp-for-blender") == "2.4.0"' 2>/dev/null ||
  ! "$venv/bin/mcp-for-blender" --help >/dev/null 2>&1; then
  uv venv --clear --python "$python_bin" "$venv"
  uv pip sync "${args[@]}" --python "$venv/bin/python" "$cloud_dir/mcp-requirements.txt"
  "$venv/bin/mcp-for-blender" --help >/dev/null
  touch "$venv/.studio-ready"
fi
addon=$("$venv/bin/python" -c 'from importlib.resources import files; print(files("blender_mcp").joinpath("bundled/addon.py"))')
[[ -s "$addon" ]] || die 'O wheel oficial não contém o addon.'
xvfb_dist=$studio_cache/tools/xvfb-21.1.16-deb13u4
# Use the exact Debian build that passed the Cloud scene test.
unpack_debs "$xvfb_dist" "usr/bin/Xvfb" xvfb_21.1.16-1.3+deb13u4_amd64.deb ||
  die 'Xvfb indisponível. Forneça o .deb verificado ou restaure o cache.'
xvfb=$xvfb_dist/usr/bin/Xvfb
xvfb_info=$("$xvfb" -version 2>&1 || true)
[[ "$xvfb_info" == *'Xvfb'* || "$xvfb_info" == *'Unrecognized option'* ]] ||
  die 'Xvfb precisa das bibliotecas da imagem Debian validada.'

# Install only under the managed Blender profile, leaving the user's global addons intact.
addon_dir=$studio_cache/blender/4.3/scripts/addons
mkdir -p -- "$addon_dir"
if ! cmp -s "$addon" "$addon_dir/blender_mcp_addon.py"; then
  addon_tmp=$(mktemp "$addon_dir/.addon.XXXXXX")
  trap 'rm -f -- "$addon_tmp"' EXIT
  cp -- "$addon" "$addon_tmp"
  mv -f -- "$addon_tmp" "$addon_dir/blender_mcp_addon.py"
  trap - EXIT
fi
profile=$(mktemp "$studio_cache/.mcp-profile.XXXXXX")
{
  printf 'export STUDIO_MCP_VENV=%q STUDIO_MCP_ADDON=%q STUDIO_XVFB=%q\n' \
    "$venv" "$addon_dir/blender_mcp_addon.py" "$xvfb"
} > "$profile"
mv -f -- "$profile" "$studio_cache/mcp.env"
notice 'Blender MCP 2.4.0, addon oficial e Xvfb preparados.'
