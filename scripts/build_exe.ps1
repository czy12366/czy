param(
  [switch]$OneFile = $true,
  [switch]$OneDir = $true
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $root "..")

Write-Host "Cleaning previous build artifacts..."
if (Test-Path build) { Remove-Item -Recurse -Force build }
if (Test-Path dist) { Remove-Item -Recurse -Force dist }

$datas = @(
  "predictor\data;predictor\data",
  "predictor\config.yaml;predictor",
  "predictor\model_weights.json;predictor"
)

$commonArgs = @("--noconfirm", "--clean")
foreach ($d in $datas) {
  $commonArgs += @("--add-data", $d)
}

if ($OneFile) {
  Write-Host "Building one-file executable (PredictorCLI.exe)..."
  pyinstaller @commonArgs --name PredictorCLI --onefile predictor\__main__.py
}

if ($OneDir) {
  Write-Host "Building one-folder executable (PredictorCLI_dir)..."
  pyinstaller @commonArgs --name PredictorCLI_dir --onedir predictor\__main__.py
}

Write-Host "Build complete. Output in dist/"
