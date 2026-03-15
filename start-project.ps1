param(
    [switch]$ForceLocal,
    [switch]$MockAsr,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"

$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $rootDir "Voice1CAssistantBackend"
$webuiDir = Join-Path $rootDir "Voice1CAssistantWebUI"
$backendHealthUrl = "http://localhost:8000/health"
$webuiHealthUrl = "http://localhost:8001/health"
$swaggerUrl = "http://localhost:8000/docs"
$webuiUrl = "http://localhost:8001"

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

function Wait-HttpReady {
    param(
        [string]$Url,
        [int]$TimeoutSeconds = 120,
        [string]$Label = $Url
    )

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    while ((Get-Date) -lt $deadline) {
        try {
            $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 5
            if ($response.StatusCode -ge 200 -and $response.StatusCode -lt 500) {
                Write-Host "$Label is ready."
                return $true
            }
        }
        catch {
        }
        Start-Sleep -Seconds 2
    }

    Write-Warning "$Label did not become ready within $TimeoutSeconds seconds."
    return $false
}

function Open-ProjectBrowsers {
    if ($NoBrowser) {
        return
    }

    Write-Host "Opening browser tabs..."
    Start-Process $webuiUrl | Out-Null
    Start-Process $swaggerUrl | Out-Null
}

Ensure-EnvFile -ProjectDir $backendDir
Ensure-EnvFile -ProjectDir $webuiDir

if (Test-DockerReady) {
    Write-Host "Docker is available. Starting backend and web UI with docker compose..."
    Push-Location $backendDir
    try {
        docker compose up -d --build
        if ($LASTEXITCODE -ne 0) {
            throw "docker compose startup failed."
        }
        docker compose ps
    }
    finally {
        Pop-Location
    }

    Wait-HttpReady -Url $backendHealthUrl -Label "Backend"
    Wait-HttpReady -Url $webuiHealthUrl -Label "Web UI"
    Open-ProjectBrowsers

    Write-Host ""
    Write-Host "Project started with Docker."
    Write-Host "Backend: $backendHealthUrl"
    Write-Host "Swagger: $swaggerUrl"
    Write-Host "Web UI:  $webuiUrl"
    Write-Host ""
    Write-Host "To stop the stack:"
    Write-Host "cd $backendDir"
    Write-Host "docker compose down"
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

$resolvedAsrProvider = if ($MockAsr) { "mock" } else { "auto" }
$resolvedModelsLocalOnly = if ($MockAsr) { "true" } else { "false" }
$resolvedAsrDescription = if ($MockAsr) { "mock ASR" } else { "faster-whisper auto" }

$backendCommand = @"
`$env:STORAGE_PROVIDER='memory'
`$env:EMBEDDING_PROVIDER='hash'
`$env:ASR_PROVIDER='$resolvedAsrProvider'
`$env:MODELS_LOCAL_ONLY='$resolvedModelsLocalOnly'
& '$($backendVenv.PythonExe)' -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"@

$webuiCommand = @"
& '$($webuiVenv.PythonExe)' -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
"@

Start-LocalProcess -Title "backend" -ProjectDir $backendDir -Command $backendCommand
Start-LocalProcess -Title "webui" -ProjectDir $webuiDir -Command $webuiCommand

Wait-HttpReady -Url $backendHealthUrl -Label "Backend"
Wait-HttpReady -Url $webuiHealthUrl -Label "Web UI"
Open-ProjectBrowsers

Write-Host ""
Write-Host "Project started in local mode."
Write-Host "Backend: $backendHealthUrl"
Write-Host "Swagger: $swaggerUrl"
Write-Host "Web UI:  $webuiUrl"
Write-Host ""
Write-Host "Local mode uses in-memory storage and hash embeddings."
Write-Host "ASR mode: $resolvedAsrDescription"
if (-not $MockAsr) {
    Write-Host "Voice recognition will work if faster-whisper can initialize/download the model."
    Write-Host "If you want guaranteed demo mode without real ASR, run: .\start-project.ps1 -MockAsr"
}
