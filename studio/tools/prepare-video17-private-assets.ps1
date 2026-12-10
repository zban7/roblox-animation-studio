$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$source = Join-Path $root '.cache\blender-assets\blockbuddy\BlockBuddy_Free\GLB\BlockBuddy.glb'
$blender = $env:BLENDER
if (-not $blender) { $blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe' }
$targetDir = Join-Path $root 'studio\public\models\private-test'
$target = Join-Path $targetDir 'BlockBuddy.glb'

if (-not (Test-Path -LiteralPath $source -PathType Leaf)) {
  throw "Local BlockBuddy asset is missing: $source"
}
if (-not (Test-Path -LiteralPath $blender -PathType Leaf)) {
  throw "Blender 5.3.1 is required to build the phone prop. Set BLENDER to its executable path."
}

New-Item -ItemType Directory -Force -Path $targetDir | Out-Null
Copy-Item -LiteralPath $source -Destination $target -Force
Push-Location $root
try {
  & $blender -b --factory-startup --python-exit-code 1 --python studio/tools/build_video17_device.py
  if ($LASTEXITCODE -ne 0) { throw 'Failed to build the Blender phone prop.' }
} finally {
  Pop-Location
}
Push-Location $root
try {
  node studio/tools/generate-video17-ambience.mjs
  if ($LASTEXITCODE -ne 0) { throw 'Failed to generate the local ambience WAV.' }
} finally {
  Pop-Location
}

Write-Output 'Prepared local-only BlockBuddy GLB and ambience WAV for Video17Study.'
