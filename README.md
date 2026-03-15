# Voice 1C Assistant MVP

MVP сервиса, в котором пользователь задает вопрос из интерфейса 1С голосом или текстом, backend распознает речь, ищет ответ в базе знаний и возвращает текстовый результат.

## Состав проекта

- `Voice1CAssistantBackend` - FastAPI backend, retrieval, ingestion, PostgreSQL/pgvector, ASR
- `Voice1CAssistantWebUI` - web UI-эмулятор интерфейса 1С
- `start-project.ps1` - единая точка запуска

## Рекомендуемый запуск

```powershell
cd C:\Users\FossW\PycharmProjects\1С.ВКР
.\start-project.ps1
```

Скрипт работает так:

- если Docker доступен и daemon запущен, проект стартует через `docker compose`
- если Docker отсутствует или выключен, запускается локальный fallback-режим

Локальный fallback-режим:

- backend стартует с `STORAGE_PROVIDER=memory`
- используются `EMBEDDING_PROVIDER=hash` и `ASR_PROVIDER=mock`
- web UI запускается локально через `uvicorn`

После старта:

- backend: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- web UI: `http://localhost:8001`

## Подробности

- backend: [Voice1CAssistantBackend/README.md](C:/Users/FossW/PycharmProjects/1С.ВКР/Voice1CAssistantBackend/README.md)
- web UI: [Voice1CAssistantWebUI/README.md](C:/Users/FossW/PycharmProjects/1С.ВКР/Voice1CAssistantWebUI/README.md)
