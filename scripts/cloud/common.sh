#!/usr/bin/env bash
# Shared paths, version checks and verified downloads for the Linux Cloud image.
cloud_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
studio_root=$(cd -- "$cloud_dir/../.." && pwd -P)
umask 077
mkdir -p -- "${STUDIO_CACHE_DIR:-"$studio_root/.cache/studio-cloud"}"
studio_cache=$(cd -- "${STUDIO_CACHE_DIR:-"$studio_root/.cache/studio-cloud"}" && pwd -P)
mkdir -p -- "$studio_cache/downloads" "$studio_cache/tools"
export STUDIO_CACHE_DIR="$studio_cache"
export npm_config_cache="$studio_cache/npm"
export UV_CACHE_DIR="$studio_cache/uv"
audio_cache=$studio_cache/elevenlabs
if [[ -d "$studio_root/.cache/elevenlabs" ]]; then audio_cache=$studio_root/.cache/elevenlabs; fi
export ELEVENLABS_CACHE_DIR="${ELEVENLABS_CACHE_DIR:-"$audio_cache"}"

notice() { printf '%s\n' "$*" >&2; }
die() { notice "$*"; exit 1; }

checksum_matches() {
  printf '%s  %s\n' "$1" "$2" | sha256sum --check --status
}

artifact() (
  set -e
  local name=$1 record digest url tmp dest
  record=$(awk -v name="$name" '$1 == name {print $2, $3}' "$cloud_dir/artifacts.tsv")
  read -r digest url <<< "$record"
  [[ "$digest" =~ ^[a-f0-9]{64}$ && "$url" == https://* ]] || die "Artefato sem pin: $name"
  dest=$studio_cache/downloads/$name
  if [[ -f "$dest" ]] && checksum_matches "$digest" "$dest"; then
    printf '%s\n' "$dest"
    exit
  fi

  tmp=$(mktemp "$studio_cache/downloads/.download.XXXXXX")
  trap 'rm -f -- "$tmp"' EXIT
  if [[ -n ${STUDIO_OFFLINE_DIR:-} && -f "$STUDIO_OFFLINE_DIR/$name" ]]; then
    cp -- "$STUDIO_OFFLINE_DIR/$name" "$tmp"
  elif [[ ${STUDIO_OFFLINE:-0} == 1 ]]; then
    die "Artefato indisponível offline: $name"
  else
    curl -fsSL --proto '=https' --proto-redir '=https' --connect-timeout 10 \
      --max-time 120 --retry 1 -o "$tmp" "$url" || die "Download indisponível: $name. Use STUDIO_OFFLINE_DIR."
  fi
  checksum_matches "$digest" "$tmp" || die "SHA-256 inválido: $name"
  mv -f -- "$tmp" "$dest"
  printf '%s\n' "$dest"
)

unpack_debs() (
  set -e
  local destination=$1 archive temporary file valid=1
  local -a required
  read -r -a required <<< "$2"
  shift 2
  for file in "${required[@]}"; do
    [[ -e "$destination/$file" ]] || valid=0
  done
  if (( valid )) && [[ -f "$destination/.extracted" ]]; then exit; fi
  temporary=$(mktemp -d "$studio_cache/tools/.deb.XXXXXX")
  trap 'rm -rf -- "$temporary"' EXIT
  mkdir -- "$temporary/install"
  for archive in "$@"; do
    archive=$(artifact "$archive") || exit 1
    dpkg-deb --extract "$archive" "$temporary/install"
  done
  for file in "${required[@]}"; do
    [[ -e "$temporary/install/$file" ]] || die "Arquivo ausente no pacote: $file"
  done
  touch "$temporary/install/.extracted"
  if [[ -e "$destination" ]]; then mv -T -- "$destination" "$temporary/previous"; fi
  mv -T -- "$temporary/install" "$destination"
)
