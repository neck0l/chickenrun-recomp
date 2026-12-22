# Reproduce the Windows verification route: 10,500 frames of the scripted
# clean_playthrough input with OpenBIOS and frame/WAV capture.
#
# Usage (from the repository root, or from an extracted release package):
#   powershell -ExecutionPolicy Bypass -File tools\verify_windows.ps1 -Cue C:\path\to\ChickenRun.cue
param(
  [Parameter(Mandatory = $true)][string]$Cue,
  [string]$OutDir = "",
  [string]$InputScript = "",
  [string]$ExeDir = "",
  [string]$Every = "100",
  [string]$CaptureFrom = "3000",
  [string]$ExitAtFrame = "10500"
)
$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $here
if (-not $OutDir) { $OutDir = Join-Path $root "runs\windows_verify" }
if (-not $InputScript) { $InputScript = Join-Path $root "tools\inputs\clean_playthrough.txt" }
if (-not $ExeDir) {
  if (Test-Path (Join-Path $root "ChickenRunRecomp.exe")) { $ExeDir = $root }
  elseif (Test-Path (Join-Path $root "build\release\ChickenRunRecomp.exe")) { $ExeDir = Join-Path $root "build\release" }
  else { throw "verify_windows: ChickenRunRecomp.exe not found beside $root or in build\release" }
}
$exe = Join-Path $ExeDir "ChickenRunRecomp.exe"
$cueFull = (Resolve-Path $Cue).Path
$scriptFull = (Resolve-Path $InputScript).Path
if (Test-Path $OutDir) { Remove-Item -Recurse -Force $OutDir }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$outFull = (Resolve-Path $OutDir).Path
$outFile = Join-Path $outFull "run.out"
$errFile = Join-Path $outFull "run.err"
$wav = Join-Path $outFull "audio.wav"

# ChickenRunRecomp.exe is a GUI-subsystem program: piping its merged output
# to Out-File makes PowerShell wait for exit and keeps $LASTEXITCODE.
Push-Location $ExeDir
$sw = [System.Diagnostics.Stopwatch]::StartNew()
$savedEap = $ErrorActionPreference
$ErrorActionPreference = "Continue"
& $exe --no-launcher --game game.toml --disc $cueFull --bios (Join-Path $ExeDir "bios\openbios.bin") `
  --exit-at-frame $ExitAtFrame --capture-out $outFull --capture-from $CaptureFrom --capture-to $ExitAtFrame --capture-every $Every `
  --input-script $scriptFull --capture-wav $wav 2>&1 | Out-File -Encoding utf8 $outFile
$rc = $LASTEXITCODE
$ErrorActionPreference = $savedEap
$sw.Stop()
Pop-Location
$summary = @()
$summary += "verify_windows: exit=$rc wall_s=$([Math]::Round($sw.Elapsed.TotalSeconds, 1))"
$summary += (Select-String -Path $outFile -Pattern 'OpenGL context created|GL GPU pipeline ready|disc region|bios_backend=|capture: done|guest instructions native=|VBlank rows' | ForEach-Object { $_.Line })
$summary += "verify_windows: frames=$((Get-ChildItem $outFull -Filter 'frame_*.png').Count)"
$summary | Tee-Object -FilePath (Join-Path $outFull "result.txt")
exit $rc
