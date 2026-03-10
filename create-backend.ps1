$root = "Voice1CAssistantBackend"

$dirs = @(
    "$root\app\api",
    "$root\app\core",
    "$root\app\db",
    "$root\app\schemas",
    "$root\app\services",
    "$root\app\utils",
    "$root\app\web\templates",
    "$root\app\web\static\css",
    "$root\app\web\static\js",
    "$root\scripts",
    "$root\data\raw",
    "$root\data\processed",
    "$root\docker"
)

foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

$files = @(
    "$root\app\__init__.py",
    "$root\app\main.py",

    "$root\app\api\__init__.py",
    "$root\app\api\routes_health.py",
    "$root\app\api\routes_ask.py",
    "$root\app\api\routes_voice.py",
    "$root\app\api\routes_search.py",

    "$root\app\core\__init__.py",
    "$root\app\core\config.py",
    "$root\app\core\logging.py",

    "$root\app\db\__init__.py",
    "$root\app\db\session.py",
    "$root\app\db\models.py",
    "$root\app\db\repository.py",

    "$root\app\schemas\__init__.py",
    "$root\app\schemas\ask_schema.py",
    "$root\app\schemas\search_schema.py",
    "$root\app\schemas\voice_schema.py",

    "$root\app\services\__init__.py",
    "$root\app\services\asr_service.py",
    "$root\app\services\embedding_service.py",
    "$root\app\services\retrieval_service.py",
    "$root\app\services\answer_service.py",
    "$root\app\services\ingestion_service.py",

    "$root\app\utils\__init__.py",
    "$root\app\utils\audio_utils.py",
    "$root\app\utils\text_utils.py",

    "$root\app\web\__init__.py",
    "$root\app\web\routes.py",
    "$root\app\web\templates\index.html",
    "$root\app\web\static\css\style.css",
    "$root\app\web\static\js\app.js",

    "$root\scripts\init_db.py",
    "$root\scripts\ingest_documents.py",

    "$root\docker\Dockerfile",

    "$root\docker-compose.yml",
    "$root\requirements.txt",
    "$root\.env.example",
    "$root\README.md"
)

foreach ($file in $files) {
    if (-not (Test-Path $file)) {
        New-Item -ItemType File -Force -Path $file | Out-Null
    }
}

Set-Content -Path "$root\requirements.txt" -Encoding UTF8 -Value @"
fastapi
uvicorn[standard]
jinja2
python-multipart
pydantic
pydantic-settings
sqlalchemy
psycopg[binary]
pgvector
faster-whisper
sentence-transformers
"@

Set-Content -Path "$root\.env.example" -Encoding UTF8 -Value @"
APP_NAME=Voice1CAssistantBackend
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=true

POSTGRES_DB=voice_1c
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
"@

Set-Content -Path "$root\README.md" -Encoding UTF8 -Value @"
# Voice1CAssistantBackend

Серверная часть MVP сервиса голосовых запросов к базе знаний 1С.
"@

Write-Host ""
Write-Host "Создание виртуального окружения..."
python -m venv "$root\.venv"

Write-Host ""
Write-Host "Структура backend-проекта создана:"
Write-Host $root
Write-Host ""
Write-Host "Дальше можно выполнить:"
Write-Host "cd $root"
Write-Host ".\.venv\Scripts\activate"
Write-Host "pip install -r requirements.txt"