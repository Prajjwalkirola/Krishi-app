param(
    [switch]$CheckOnly
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

$venvDir = Join-Path $projectRoot ".venv311-gateway"
$venvPython = Join-Path $venvDir "Scripts\python.exe"
$requirementsFile = Join-Path $projectRoot "requirements-gsm-gateway.txt"
$envFile = Join-Path $projectRoot ".env.gsm-gateway"
$envExample = Join-Path $projectRoot ".env.gsm-gateway.example"

Write-Host "============================================================"
Write-Host "AI GSM Gateway One-Command Setup (Python 3.11)"
Write-Host "============================================================"

Write-Host "[1/8] Checking Python 3.11..."
& py -3.11 --version | Out-Host
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.11 is required. Install it, then rerun."
}

Write-Host "[2/8] Creating virtual environment (if missing)..."
if (-not (Test-Path $venvPython)) {
    & py -3.11 -m venv $venvDir
}

Write-Host "[3/8] Upgrading pip tooling..."
& $venvPython -m pip install --upgrade pip setuptools wheel | Out-Host

Write-Host "[4/8] Installing gateway dependencies..."
& $venvPython -m pip install -r $requirementsFile | Out-Host
& $venvPython -m pip install pyaudio | Out-Host

Write-Host "[5/8] Ensuring gateway env file..."
if (-not (Test-Path $envFile)) {
    if (-not (Test-Path $envExample)) {
        throw "Missing .env.gsm-gateway and .env.gsm-gateway.example"
    }
    Copy-Item -Path $envExample -Destination $envFile -Force
}

Write-Host "[6/8] Starting required backend containers..."
docker start krishi-postgres | Out-Null
docker start krishi-ml-service | Out-Null

Write-Host "[7/8] Runtime checks..."
$health = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 12
if (-not $health.status) {
    throw "ML service health check failed."
}
& adb devices | Out-Host

Write-Host "[8/8] Running gateway precheck..."
# Force direct in-call speaking via Android TTS bridge (no media player chooser).
$env:TTS_ENGINE = "gtts"
$env:VOICE_OUTPUT_MODE = "android_tts_broadcast"
$env:REALTIME_VOICE_STREAM = "true"

& $venvPython "$projectRoot\gateway_server.py" --check | Out-Host
if ($LASTEXITCODE -ne 0) {
    throw "Gateway precheck failed. Fix the reported issue(s) and rerun."
}

if ($CheckOnly) {
    Write-Host "Precheck passed. Exiting because -CheckOnly was provided."
    exit 0
}

Write-Host "Precheck passed. Starting live gateway..."
Write-Host "Place a call to the SIM in the connected phone now."
& $venvPython "$projectRoot\gateway_server.py"
