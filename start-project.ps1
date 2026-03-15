param(
    [switch]$ForceLocal
)

$ErrorActionPreference = "Stop"

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $rootDir "Voice1CAssistantBackend"
$webuiDir = Join-Path $rootDir "Voice1CAssistantWebUI"

function Ensure-EnvFile {
    param([string]$ProjectDir)

    $envPath = Join-Path $ProjectDir ".env"
    $examplePath = Join-Path $ProjectDir ".env.example"
    if (-not (Test-Path $envPath) -and (Test-Path $examplePath)) {
        Copy-Item $examplePath $envPath
        Write-Host "Created $envPath from .env.example"
    }
}

function Test-DockerReady {
    if ($ForceLocal) {
        return $false
    }

    $dockerCommand = Get-Command docker -ErrorAction SilentlyContinue
    if (-not $dockerCommand) {
        return $false
    }

    try {
        docker version *> $null
        return $LASTEXITCODE -eq 0
    }
    catch {
        return $false
    }
}

function Ensure-Venv {
    param([string]$ProjectDir)

    $pythonExe = Join-Path $ProjectDir ".venv\Scripts\python.exe"
    if (Test-Path $pythonExe) {
        return @{
            PythonExe = $pythonExe
            Created = $false
        }
    }

    $pythonCommand = Get-Command python -ErrorAction SilentlyContinue
    if (-not $pythonCommand) {
        throw "Python is not installed or not available in PATH."
    }

    Write-Host "Creating virtual environment in $ProjectDir\.venv"
    Push-Location $ProjectDir
    try {
        & python -m venv ".venv"
        if ($LASTEXITCODE -ne 0) {
            throw "Failed to create virtual environment in $ProjectDir."
        }
    }
    finally {
        Pop-Location
    }

    return @{
        PythonExe = $pythonExe
        Created = $true
    }
}

function Install-Requirements {
    param(
        [string]$ProjectDir,
        [string]$PythonExe
    )

    Write-Host "Installing dependencies in $ProjectDir"
    Push-Location $ProjectDir
    try {
        & $PythonExe -m pip install --upgrade pip
        & $PythonExe -m pip install -r "requirements.txt"
        if ($LASTEXITCODE -ne 0) {
            throw "Dependency installation failed in $ProjectDir."
        }
    }
    finally {
        Pop-Location
    }
}

function Start-LocalProcess {
    param(
        [string]$Title,
        [string]$ProjectDir,
        [string]$Command
    )

    Write-Host "Starting $Title in a new PowerShell window"
    Start-Process powershell -ArgumentList @(
        "-NoExit",
        "-Command",
        "Set-Location '$ProjectDir'; $Command"
    ) | Out-Null
}

Ensure-EnvFile -ProjectDir $backendDir
Ensure-EnvFile -ProjectDir $webuiDir

if (Test-DockerReady) {
    Write-Host "Docker is available. Starting project with docker compose..."
    Push-Location $backendDir
    try {
        docker compose up --build
    }
    finally {
        Pop-Location
    }
    exit 0
}

Write-Host "Docker is unavailable. Falling back to local startup."

$backendVenv = Ensure-Venv -ProjectDir $backendDir
if ($backendVenv.Created) {
    Install-Requirements -ProjectDir $backendDir -PythonExe $backendVenv.PythonExe
}

$webuiVenv = Ensure-Venv -ProjectDir $webuiDir
if ($webuiVenv.Created) {
    Install-Requirements -ProjectDir $webuiDir -PythonExe $webuiVenv.PythonExe
}

$backendCommand = @"
`$env:STORAGE_PROVIDER='memory'
`$env:EMBEDDING_PROVIDER='hash'
`$env:ASR_PROVIDER='mock'
`$env:MODELS_LOCAL_ONLY='true'
& '$($backendVenv.PythonExe)' -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"@

$webuiCommand = @"
& '$($webuiVenv.PythonExe)' -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
"@

Start-LocalProcess -Title "backend" -ProjectDir $backendDir -Command $backendCommand
Start-LocalProcess -Title "webui" -ProjectDir $webuiDir -Command $webuiCommand

Write-Host ""
Write-Host "Project started in local fallback mode."
Write-Host "Backend: http://localhost:8000"
Write-Host "Swagger: http://localhost:8000/docs"
Write-Host "Web UI:  http://localhost:8001"
Write-Host ""
Write-Host "Fallback mode uses in-memory storage, hash embeddings and mock ASR."
