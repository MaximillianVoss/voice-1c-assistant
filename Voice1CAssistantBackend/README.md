# Voice1CAssistantBackend

MVP backend для голосового помощника 1С. Сервис принимает текстовый или голосовой вопрос, распознает речь через `faster-whisper`, ищет релевантные фрагменты в базе знаний 1С через `pgvector`, и возвращает текстовый ответ с источниками.

## Быстрый запуск

Из корня репозитория можно запускать единым скриптом:

```powershell
cd C:\Users\FossW\PycharmProjects\1С.ВКР
.\start-project.ps1
```

Поведение скрипта:

- если Docker доступен, используется `docker compose`
- если Docker не установлен или daemon выключен, backend и web UI запускаются локально
- после старта автоматически открываются `http://localhost:8001` и `http://localhost:8000/docs`

## Что реализовано

- FastAPI API для текстовых и голосовых запросов
- PostgreSQL + pgvector для хранения knowledge base и векторного поиска
- Ингест документов из `data/knowledge_base`
- `sentence-transformers` для эмбеддингов с детерминированным fallback на hash-эмбеддинги
- `faster-whisper` для ASR с fallback-режимом `mock`
- Dockerfile и `docker-compose.yml` для локального запуска

## Структура

- `app/api` - API-роуты
- `app/services` - ASR, эмбеддинги, retrieval, answer generation, ingestion
- `app/db` - SQLAlchemy-модели и repository
- `data/knowledge_base` - демо-регламенты и инструкции
- `scripts/init_db.py` - инициализация схемы БД
- `scripts/ingest_documents.py` - ручной реиндекс знаний

## Переменные окружения

Скопируйте `.env.example` в `.env` и при необходимости измените настройки.

Ключевые параметры:

- `STORAGE_PROVIDER=auto|postgres|memory`
- `EMBEDDING_PROVIDER=auto|sentence_transformers|hash`
- `ASR_PROVIDER=auto|faster_whisper|mock`
- `MODELS_LOCAL_ONLY=false` - если `true`, модели не будут скачиваться
- `AUTO_INGEST_ON_STARTUP=true` - автоматически индексировать документы при старте

## Локальный запуск

```powershell
cd Voice1CAssistantBackend
Copy-Item .env.example .env
.\.venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
python scripts/ingest_documents.py
uvicorn app.main:app --reload
```

Если PostgreSQL недоступен, можно запустить backend в локальном режиме без Postgres:

```powershell
$env:STORAGE_PROVIDER="memory"
$env:EMBEDDING_PROVIDER="hash"
$env:ASR_PROVIDER="auto"
$env:MODELS_LOCAL_ONLY="false"
uvicorn app.main:app --reload
```

Если нужен mock вместо реального ASR:

```powershell
$env:ASR_PROVIDER="mock"
```

## Docker Compose

```powershell
cd Voice1CAssistantBackend
Copy-Item .env.example .env
docker compose up --build
```

После старта доступны:

- `http://localhost:8000/health`
- `http://localhost:8000/docs`

## API

### POST `/api/v1/ask`

```json
{
  "question": "Как закрыть смену кассира?",
  "limit": 4
}
```

### POST `/api/v1/search`

```json
{
  "query": "Как оформить возврат покупателя?",
  "limit": 4
}
```

### POST `/api/v1/voice/ask`

`multipart/form-data`:

- `audio` - аудиофайл
- `limit` - необязательно
- `transcript_override` - текст-заглушка для mock-режима

## Web UI

В репозитории также есть отдельный эмулятор клиента 1С: `../Voice1CAssistantWebUI`.
При запуске через `docker compose` UI будет доступен на `http://localhost:8001`.
