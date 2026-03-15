# Voice1CAssistantWebUI

Веб-эмулятор интерфейса 1С для MVP голосового помощника. UI работает как тонкий клиент: записывает голос через браузер, отправляет вопросы в backend и показывает ответ вместе с найденными источниками.

## Быстрый запуск

Из корня репозитория:

```powershell
.\start-project.ps1
```

Скрипт запускает backend и UI, а затем открывает браузер на `http://localhost:8001`.

## Возможности

- Ввод вопроса текстом
- Запись голоса через `MediaRecorder`
- Отображение распознанного текста, ответа и источников
- Health-check backend прямо на стартовом экране

## Локальный запуск

```powershell
cd Voice1CAssistantWebUI
Copy-Item .env.example .env
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

После запуска откройте `http://localhost:8001`.
