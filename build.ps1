$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$parentPython = Join-Path $PSScriptRoot "..\.venv\Scripts\python.exe"
if (-not (Test-Path $python) -and (Test-Path $parentPython)) {
    $python = $parentPython
}
if (-not (Test-Path $python)) {
    # "python" may be the Microsoft Store alias, so fall through on failure.
    $creators = @(
        @{ Command = "py"; Args = @("-3", "-m", "venv", ".venv") },
        @{ Command = "python"; Args = @("-m", "venv", ".venv") },
        @{ Command = "uv"; Args = @("venv", "--seed", ".venv") }
    )
    foreach ($creator in $creators) {
        if (Get-Command $creator.Command -ErrorAction SilentlyContinue) {
            & $creator.Command @($creator.Args)
            if ($LASTEXITCODE -eq 0 -and (Test-Path $python)) {
                break
            }
        }
    }
    if (-not (Test-Path $python)) {
        throw "Could not create the Python virtual environment. Install Python 3.10-3.14 (python.org or uv)."
    }
}

& $python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    throw "Could not install the application dependencies."
}

foreach ($output in "build\PomodoroTimer", "dist\PomodoroTimer") {
    # OneDrive marks these folders read-only, which PyInstaller cannot delete,
    # and may briefly lock files while syncing, so retry the removal.
    for ($attempt = 1; Test-Path $output; $attempt++) {
        try {
            Remove-Item $output -Recurse -Force
        } catch {
            if ($attempt -ge 5) {
                throw "Could not remove $output. Close PomodoroTimer.exe and try again. $_"
            }
            Start-Sleep -Seconds 3
        }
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
