# Voice1CAssistantBackend

Backend MVP голосового помощника 1С. Сервис принимает текстовый или голосовой вопрос, распознает речь через `faster-whisper`, ищет релевантные фрагменты в базе знаний и возвращает текстовый ответ с источниками.

## Быстрый запуск

Из корня репозитория:

```powershell
cd C:\Users\FossW\PycharmProjects\1С.ВКР
.\start-project.ps1
```

Скрипт:

- запускает backend и web UI
- использует Docker, если он доступен
- автоматически переходит в локальный режим, если Docker отсутствует или выключен
- открывает `http://localhost:8001` и `http://localhost:8000/docs`

## Основные возможности

- FastAPI API для текстовых и голосовых запросов
- PostgreSQL + pgvector для хранения knowledge base и векторного поиска
- ingestion документов из `data/knowledge_base`
- `sentence-transformers` для эмбеддингов с fallback на hash-эмбеддинги
- `faster-whisper` для ASR с fallback на `mock`
- health endpoint с отображением текущего storage и ASR режима

## Структура

- `app/api` - API-роуты
- `app/services` - ASR, retrieval, ingestion, answer generation
- `app/db` - SQLAlchemy-модели, session, repository
- `data/knowledge_base` - демо-регламенты и инструкции
- `scripts/init_db.py` - инициализация схемы БД
- `scripts/ingest_documents.py` - ручной реиндекс документов

## Режимы запуска

### 1. Docker

```powershell
cd Voice1CAssistantBackend
Copy-Item .env.example .env
docker compose up -d --build
```

Открыть:

- `http://localhost:8000/health`
- `http://localhost:8000/docs`
- `http://localhost:8001`

Остановить:

```powershell
docker compose down
```

### 2. Локально без Docker

Если PostgreSQL или Docker недоступны, backend можно поднять в локальном режиме:

```powershell
cd Voice1CAssistantBackend
Copy-Item .env.example .env
.\.venv\Scripts\activate
pip install -r requirements.txt
$env:STORAGE_PROVIDER="memory"
$env:EMBEDDING_PROVIDER="hash"
$env:ASR_PROVIDER="auto"
$env:MODELS_LOCAL_ONLY="false"
uvicorn app.main:app --reload
```

Если нужно принудительно отключить реальное распознавание речи:

```powershell
$env:ASR_PROVIDER="mock"
```

## Переменные окружения

Ключевые параметры:

- `STORAGE_PROVIDER=auto|postgres|memory`
- `EMBEDDING_PROVIDER=auto|sentence_transformers|hash`
- `ASR_PROVIDER=auto|faster_whisper|mock`
- `MODELS_LOCAL_ONLY=false`
- `AUTO_INGEST_ON_STARTUP=true`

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

## Проверка работы

Текстовые примеры:

- `Как закрыть смену кассира?`
- `Как оформить возврат покупателя?`
- `Как провести счет от поставщика?`
- `Как выполнить сверку остатков на складе?`

Голосовые примеры:

- `Как закрыть смену кассира`
- `Как оформить возврат покупателя`
- `Почему не проводится счет от поставщика`
- `Как сделать сверку остатков на складе`

## Web UI

Отдельный UI-эмулятор клиента 1С находится в `../Voice1CAssistantWebUI`.
