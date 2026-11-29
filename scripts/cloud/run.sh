#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/common.sh"
[[ $# -gt 0 ]] || die "Uso: $0 comando [argumentos]"
bash "$cloud_dir/bootstrap.sh" >&2
source "$studio_root/.cache/studio-cloud.env"
cd -- "$studio_root"
exec "$@"
