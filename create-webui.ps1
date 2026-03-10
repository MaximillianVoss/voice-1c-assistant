$root = "Voice1CAssistantWebUI"

$dirs = @(
    "$root\app",
    "$root\app\templates",
    "$root\app\static\css",
    "$root\app\static\js",
    "$root\app\static\img"
)

foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

$files = @(
    "$root\app\__init__.py",
    "$root\app\main.py",
    "$root\app\routes.py",
    "$root\app\templates\index.html",
    "$root\app\static\css\style.css",
    "$root\app\static\js\app.js",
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
httpx
"@

Set-Content -Path "$root\.env.example" -Encoding UTF8 -Value @"
APP_NAME=Voice1CAssistantWebUI
APP_HOST=0.0.0.0
APP_PORT=8001
BACKEND_URL=http://localhost:8000
"@

Set-Content -Path "$root\README.md" -Encoding UTF8 -Value @"
# Voice1CAssistantWebUI

Веб-интерфейс для эмуляции клиента 1С.
"@

Set-Content -Path "$root\app\main.py" -Encoding UTF8 -Value @"
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routes import router

app = FastAPI(title=""Voice1CAssistantWebUI"")

app.include_router(router)
app.mount(""/static"", StaticFiles(directory=""app/static""), name=""static"")
"@

Set-Content -Path "$root\app\routes.py" -Encoding UTF8 -Value @"
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory=""app/templates"")

@router.get(""/"", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(""index.html"", {""request"": request})
"@

Set-Content -Path "$root\app\templates\index.html" -Encoding UTF8 -Value @"
<!DOCTYPE html>
<html lang=""ru"">
<head>
    <meta charset=""UTF-8"">
    <title>Voice1CAssistantWebUI</title>
    <link rel=""stylesheet"" href=""/static/css/style.css"">
</head>
<body>
    <h1>Веб-эмулятор интерфейса 1С</h1>
    <p>Заглушка стартовой страницы.</p>
    <script src=""/static/js/app.js""></script>
</body>
</html>
"@

Set-Content -Path "$root\app\static\css\style.css" -Encoding UTF8 -Value @"
body {
    font-family: Arial, sans-serif;
    margin: 40px;
}
"@

Set-Content -Path "$root\app\static\js\app.js" -Encoding UTF8 -Value @"
// JS-заглушка
"@

Write-Host ""
Write-Host "Создание виртуального окружения..."
python -m venv "$root\.venv"

Write-Host ""
Write-Host "Структура WebUI-проекта создана:"
Write-Host $root
Write-Host ""
Write-Host "Дальше можно выполнить:"
Write-Host "cd $root"
Write-Host ".\.venv\Scripts\activate"
Write-Host "pip install -r requirements.txt"