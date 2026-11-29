#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/../.."
source_dir=skills/roblox-engine/engine/assets/sfx
mkdir -p studio/public/audio
ffmpeg -nostdin -v error -y -i "$source_dir/step_concrete/footstep_concrete_000.ogg" studio/public/audio/step.wav
ffmpeg -nostdin -v error -y -i "$source_dir/alert/question_001.ogg" studio/public/audio/notice.wav
ffmpeg -nostdin -v error -y -i "$source_dir/pick/handleSmallLeather.ogg" studio/public/audio/pick.wav
