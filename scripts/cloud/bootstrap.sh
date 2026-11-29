#!/usr/bin/env bash
set -euo pipefail
unset ELEVENLABS_API_KEY
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
cd -- "$studio_root"

mcp=0
legacy=0
verify=0
portable=0
for option in "$@"; do
  case "$option" in
    --mcp) mcp=1 ;;
    --try-baseline) legacy=1 ;;
    --check) verify=1 ;;
    --portable) portable=1 ;;
    --offline) export STUDIO_OFFLINE=1 ;;
    *) die "Uso: $0 [--mcp] [--try-baseline] [--check] [--portable] [--offline]" ;;
  esac
done
[[ "$(uname -s):$(uname -m)" == Linux:x86_64 ]] || die 'Use uma imagem Cloud Linux x86-64.'
exec 9>"$studio_cache/.bootstrap.lock"
flock -w 300 9 || die 'Outra restauração ainda está em execução.'

node_version=$(<.node-version)
npm_version=11.19.1
blender_version=4.3.2
media_version=7.1.5
node_dist=$studio_cache/tools/node-v$node_version-linux-x64
blender_dist=$studio_cache/tools/blender-$blender_version-debian
media_dist=$studio_cache/tools/ffmpeg-$media_version-debian

# A provisioned executable is preferred. Portable fallbacks retain the same version.
select_node() {
  local node_info npm_info
  node_info=$(node --version 2>/dev/null) || return 1
  npm_info=$(npm --version 2>/dev/null) || return 1
  [[ "$node_info" == "v$node_version" && "$npm_info" == "$npm_version" ]]
}
if (( portable )) || ! select_node; then
  if [[ ! -x "$node_dist/bin/node" || ! -x "$node_dist/bin/npm" ]]; then
    node_archive=$(artifact "${node_dist##*/}.tar.xz") || die 'Node oficial indisponível.'
    staging=$(mktemp -d "$studio_cache/tools/.node.XXXXXX")
    trap 'rm -rf -- "$staging"' EXIT
    tar -xJf "$node_archive" -C "$staging" -- "${node_dist##*/}"
    if [[ -e "$node_dist" ]]; then mv -T -- "$node_dist" "$staging/previous"; fi
    mv -T -- "$staging/${node_dist##*/}" "$node_dist"
    rm -rf -- "$staging"
    trap - EXIT
  fi
  export PATH="$node_dist/bin:$PATH"
fi
select_node || die "Node/npm precisam ser $node_version e $npm_version."

blender_ok() {
  local info
  info=$("$1" --version 2>/dev/null) || return 1
  [[ "${info%%$'\n'*}" == "Blender $blender_version" ]]
}
media_ok() {
  local info
  info=$("$1" -version 2>/dev/null) || return 1
  local first=${info%%$'\n'*}
  [[ "$first" == "$2 version $media_version "* || "$first" == "$2 version $media_version-"* ]]
}
blender_bin=$(command -v blender || true)
ffmpeg_bin=$(command -v ffmpeg || true)
ffprobe_bin=$(command -v ffprobe || true)
blender_resources=
if (( portable )) || ! blender_ok "$blender_bin"; then
  unpack_debs "$blender_dist" "usr/bin/blender usr/share/blender/scripts" blender_4.3.2+dfsg-2_amd64.deb blender-data_4.3.2+dfsg-2_all.deb ||
    die 'Restaure Blender 4.3.2 na imagem ou no bundle aprovado.'
  blender_bin=$blender_dist/usr/bin/blender
  blender_resources=$blender_dist/usr/share/blender
fi
if (( portable )) || ! media_ok "$ffmpeg_bin" ffmpeg || ! media_ok "$ffprobe_bin" ffprobe; then
  unpack_debs "$media_dist" "usr/bin/ffmpeg usr/bin/ffprobe" ffmpeg_7.1.5-0+deb13u1_amd64.deb ||
    die 'Restaure FFmpeg/ffprobe 7.1.5 na imagem ou no bundle aprovado.'
  ffmpeg_bin=$media_dist/usr/bin/ffmpeg
  ffprobe_bin=$media_dist/usr/bin/ffprobe
fi
blender_bin=$(realpath -e -- "$blender_bin")
ffmpeg_bin=$(realpath -e -- "$ffmpeg_bin")
ffprobe_bin=$(realpath -e -- "$ffprobe_bin")
case "$blender_bin" in
  */blender-4.3.2-debian/usr/bin/blender) blender_resources=${blender_bin%/bin/blender}/share/blender ;;
esac
blender_ok "$blender_bin" || die 'Blender 4.3.2 precisa das bibliotecas da imagem Debian validada.'
media_ok "$ffmpeg_bin" ffmpeg && media_ok "$ffprobe_bin" ffprobe ||
  die 'FFmpeg/ffprobe 7.1.5 precisam das bibliotecas da imagem Debian validada.'

# Recreate these links per checkout so fallback selection also survives new shells.
runtime_bin=$studio_root/.cache/studio-cloud-bin
mkdir -p -- "$runtime_bin"
ln -sfnT -- "$blender_bin" "$runtime_bin/blender"
ln -sfnT -- "$ffmpeg_bin" "$runtime_bin/ffmpeg"
ln -sfnT -- "$ffprobe_bin" "$runtime_bin/ffprobe"
node_dir=$(dirname -- "$(command -v node)")
npm_dir=$(dirname -- "$(command -v npm)")
runtime_path=$runtime_bin:$node_dir:$npm_dir
chromium=$(command -v chromium || command -v chromium-browser || true)
runtime_file=$studio_root/.cache/studio-cloud.env
runtime_tmp=$(mktemp "$studio_root/.cache/.studio-cloud.XXXXXX")
{
  printf 'export PATH=%q:"$PATH"\n' "$runtime_path"
  printf 'export BLENDER=%q FFMPEG=%q FFPROBE=%q CHROMIUM=%q\n' "$blender_bin" "$ffmpeg_bin" "$ffprobe_bin" "$chromium"
  if [[ -n "$blender_resources" ]]; then
    printf 'export BLENDER_SYSTEM_RESOURCES=%q\n' "$blender_resources"
  fi
  printf 'export BLENDER_USER_RESOURCES=%q BLENDER_USER_CONFIG=%q BLENDER_USER_SCRIPTS=%q BLENDER_USER_EXTENSIONS=%q\n' \
    "$studio_cache/blender/4.3" "$studio_cache/blender/4.3/config" \
    "$studio_cache/blender/4.3/scripts" "$studio_cache/blender/4.3/extensions"
} > "$runtime_tmp"
mv -f -- "$runtime_tmp" "$runtime_file"
source "$runtime_file"
mkdir -p -- "$BLENDER_USER_CONFIG" "$BLENDER_USER_SCRIPTS" "$BLENDER_USER_EXTENSIONS"

# Never run npm ci for an intact checkout with the same lock and tool versions.
dependency_id=$( { sha256sum package-lock.json; printf '%s\n' "$node_version" "$npm_version"; } | sha256sum | cut -d' ' -f1 )
receipt=node_modules/.studio-cloud-deps
if [[ ! -f "$receipt" || $(<"$receipt") != "$dependency_id" ]] || ! npm ls --depth=0 --offline >/dev/null 2>&1; then
  args=(--no-audit --no-fund --prefer-offline --fetch-retries=1 --fetch-timeout=30000)
  if [[ ${STUDIO_OFFLINE:-0} == 1 ]]; then args+=(--offline); fi
  npm ci "${args[@]}"
  printf '%s\n' "$dependency_id" > "$receipt"
else
  notice 'Dependências verificadas no checkout e reutilizadas.'
fi
node --input-type=module - <<'JS'
import {readFileSync, statSync} from 'node:fs';
const skills = Object.keys(JSON.parse(readFileSync('skills-lock.json', 'utf8')).skills);
if (skills.length !== 14) throw Error('O lock deve incluir as 14 skills Remotion');
for (const name of [...skills, 'nocodehack-roblox', 'studio-cloud-init']) {
  const file = readFileSync(`.agents/skills/${name}/SKILL.md`, 'utf8');
  const metadata = file.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1] ?? '';
  const declaredName = metadata.match(/^name: (.+)$/m)?.[1]?.trim();
  if (declaredName !== name || !/^description: \S/m.test(metadata)) {
    throw Error(`Metadados inválidos na skill ${name}`);
  }
}
for (const file of [
  'studio/public/models/lobby.glb', 'studio/public/models/courier.glb',
  'studio/public/audio/notice.wav', 'studio/public/audio/pick.wav', 'studio/public/audio/step.wav',
  'skills/roblox-engine/SKILL.md', 'skills/roblox-engine/engine/short.schema.md',
]) {
  const entry = statSync(file);
  if (!entry.isFile() || entry.size === 0) throw Error(`Arquivo inválido: ${file}`);
}
JS

if (( mcp )); then
  if ! timeout --kill-after=5s 120s bash "$cloud_dir/prepare-mcp.sh"; then
    notice 'Blender MCP ainda indisponível. A engine batch permanece pronta.'
  fi
fi
if (( legacy )); then
  if [[ ${STUDIO_OFFLINE:-0} == 1 && -z ${BLENDER_OFFICIAL_BUNDLE_DIR:-} &&
    ! -x "$studio_cache/legacy/blender-5.2.5-linux-x64/blender" ]]; then
    notice 'Baseline 5.2.5 sem bundle local. Blender 4.3.2 permanece selecionado.'
  elif ! BASELINE_TOOLS_DIR="$studio_cache/legacy" timeout 90 bash "$studio_root/quality/baseline/setup-linux.sh"; then
    notice 'Baseline 5.2.5 indisponível. Blender 4.3.2 permanece selecionado.'
  fi
fi
if (( verify )); then
  "$BLENDER" -b --factory-startup --python-exit-code 1 --python-expr \
    'import bpy, numpy; assert bpy.app.version == (4, 3, 2); assert bpy.ops.export_scene.gltf.get_rna_type()'
  npm ls --depth=0 --offline
  npm run typecheck
  npm test
  npm run test:integrations
fi
if [[ -z "$CHROMIUM" ]]; then
  notice 'Sem Chromium do sistema. Remotion pode usar seu navegador oficial se o host de download estiver disponível.'
fi
notice "Ambiente pronto com Blender $blender_version, FFmpeg $media_version, Node $node_version e npm $npm_version."
