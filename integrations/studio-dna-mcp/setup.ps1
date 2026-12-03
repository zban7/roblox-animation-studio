[CmdletBinding()]
param([string]$RepoRoot, [switch]$RegisterMarketplace)
$ErrorActionPreference = "Stop"
$scriptDirectory = Split-Path -Parent $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($RepoRoot)) {
    $RepoRoot = (& git -C $scriptDirectory rev-parse --show-toplevel 2>$null).Trim()
}
if ([string]::IsNullOrWhiteSpace($RepoRoot)) { throw "Could not detect Git root. Pass -RepoRoot explicitly." }
$RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)
if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot "AGENTS.md") -PathType Leaf)) { throw "AGENTS.md not found; no config written." }
if (-not (Test-Path -LiteralPath (Join-Path $RepoRoot ".git"))) { throw "Not a Git checkout; no config written." }
$codex = Get-Command codex -ErrorAction Stop
$python = Get-Command py -ErrorAction Stop
$codexVersion = (& $codex.Source --version 2>&1 | Out-String).Trim()
$pythonVersion = (& $python.Source -3.12 --version 2>&1 | Out-String).Trim()
if ($codexVersion -notmatch "codex-cli") { throw "Codex CLI verification failed." }
if ($pythonVersion -notmatch "Python 3\.12") { throw "Python 3.12 verification failed." }
$configDirectory = Join-Path $env:LOCALAPPDATA "StudioDNA"
$configPath = Join-Path $configDirectory "bridge.json"
New-Item -ItemType Directory -Path $configDirectory -Force | Out-Null
[ordered]@{ repo_root=$RepoRoot; bridge_version="0.1.0"; configured_at=(Get-Date).ToUniversalTime().ToString("o") } |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $configPath -Encoding UTF8
Write-Host "Bridge config saved: $configPath" -ForegroundColor Green
Write-Host "Repository: $RepoRoot"
Write-Host $codexVersion
Write-Host $pythonVersion
if ($RegisterMarketplace) {
    $existing = (& $codex.Source plugin marketplace list 2>&1 | Out-String)
    if ($existing -notmatch [regex]::Escape($RepoRoot)) {
        & $codex.Source plugin marketplace add $RepoRoot
        if ($LASTEXITCODE -ne 0) { throw "Marketplace registration failed; bridge config remains saved." }
    }
    Write-Host "Local marketplace registered. Restart ChatGPT Desktop." -ForegroundColor Green
} else {
    Write-Host "Marketplace not registered. Re-run with -RegisterMarketplace when ready."
}
