$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$parentPython = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
if (-not (Test-Path $python) -and (Test-Path $parentPython)) {
    $python = $parentPython
}
if (-not (Test-Path $python)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        throw "Could not create the Python virtual environment. Install Python 3.10 or later."
    }
}

& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw "Could not install the application dependencies."
}

foreach ($output in "build\PomodoroTimer", "dist\PomodoroTimer") {
    # OneDrive marks these folders read-only, which PyInstaller cannot delete.
    if (Test-Path $output) {
        Remove-Item $output -Recurse -Force
    }
}

& $python -m PyInstaller `
    --noconfirm `
    --clean `
    --windowed `
    --onedir `
    --name PomodoroTimer `
    main.py
if ($LASTEXITCODE -ne 0) {
    throw "Could not build the application."
}

Write-Host "Build complete: $(Join-Path $PSScriptRoot 'dist\PomodoroTimer\PomodoroTimer.exe')"
