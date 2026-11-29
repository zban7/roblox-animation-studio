#!/usr/bin/env bash
set -euo pipefail

version=5.2.5
platform=blender-$version-linux-x64
archive=$platform.tar.xz
checksums=blender-$version.sha256
official=https://download.blender.org/release/Blender5.2
install_root=${BASELINE_TOOLS_DIR:-"$HOME/.local/opt/roblox-baseline"}
python=${BASELINE_PYTHON:-python3}

[[ "$(uname -s):$(uname -m)" == Linux:x86_64 ]] || {
  echo "Este instalador requer Linux x86_64." >&2
  exit 1
}
for cmd in ffmpeg ffprobe; do command -v "$cmd" >/dev/null; done
"$python" -c 'import sys, numpy, PIL; assert sys.version_info >= (3, 10); print(f"Python {sys.version.split()[0]}, NumPy {numpy.__version__}, Pillow {PIL.__version__}", file=sys.stderr)'
encoders=$(ffmpeg -hide_banner -encoders 2>/dev/null)
filters=$(ffmpeg -hide_banner -filters 2>/dev/null)
for encoder in libx264 aac; do
  grep -qE "[[:space:]]$encoder[[:space:]]" <<< "$encoders"
done
for filter in ass loudnorm ebur128; do
  grep -qE "[[:space:]]$filter[[:space:]]" <<< "$filters"
done

mkdir -p "$install_root"
install_root=$(cd "$install_root" && pwd)
blender=$install_root/$platform/blender
if [[ ! -x "$blender" ]]; then
  staging=$(mktemp -d "$install_root/.install.XXXXXX")
  trap 'rm -rf -- "$staging"' EXIT
  if [[ -n ${BLENDER_OFFICIAL_BUNDLE_DIR:-} ]]; then
    cp -- "$BLENDER_OFFICIAL_BUNDLE_DIR/$archive" "$BLENDER_OFFICIAL_BUNDLE_DIR/$checksums" "$staging/"
  else
    curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 60 --output "$staging/$checksums" "$official/$checksums"
    curl --fail --silent --show-error --location --proto '=https' --proto-redir '=https' \
      --connect-timeout 15 --max-time 1200 --output "$staging/$archive" "$official/$archive"
  fi
  (
    cd "$staging"
    awk -v archive="$archive" '
      ($2 == archive || $2 == "*" archive) && length($1) == 64 && $1 !~ /[^[:xdigit:]]/ {
        print $1 "  " archive; count++
      }
      END { if (count != 1) exit 1 }
    ' "$checksums" > verified.sha256
    sha256sum -c verified.sha256 >&2
    tar -xJf "$archive" -- "$platform"
    printf '%s\n' "$official/$archive" > "$platform/official-source.txt"
    cp verified.sha256 "$platform/archive.sha256"
    "$platform/blender" --version >&2
  )
  mv -T -- "$staging/$platform" "$install_root/$platform"
fi

[[ -s "$install_root/$platform/archive.sha256" ]] || {
  echo "Instalação sem registro de verificação em $install_root/$platform" >&2
  exit 1
}
info=$("$blender" --version)
grep -qx 'Blender 5\.2\.5' <<< "$info"
"$blender" -b --factory-startup --python-exit-code 1 --python-expr \
  'import bpy, numpy; assert bpy.app.version == (5, 2, 5); assert hasattr(bpy.types.Scene, "compositing_node_group") or "compositing_node_group" in bpy.types.Scene.bl_rna.properties' >&2
printf '%s\n' "$blender"
