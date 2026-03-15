const backendUrl = document.body.dataset.backendUrl;

const backendBadge = document.getElementById("backend-badge");
const micBadge = document.getElementById("mic-badge");
const questionInput = document.getElementById("question-input");
const textForm = document.getElementById("text-form");
const clearButton = document.getElementById("clear-button");
const askButton = document.getElementById("ask-button");
const recordButton = document.getElementById("record-button");
const stopButton = document.getElementById("stop-button");
const requestStatus = document.getElementById("request-status");
const recordingStatus = document.getElementById("recording-status");
const transcriptOutput = document.getElementById("transcript-output");
const answerOutput = document.getElementById("answer-output");
const sourcesList = document.getElementById("sources-list");

let mediaRecorder = null;
let audioChunks = [];

function setRequestState(message, isBusy = false) {
    requestStatus.textContent = message;
    askButton.disabled = isBusy;
}

function renderSources(sources) {
    sourcesList.innerHTML = "";
    if (!sources.length) {
        sourcesList.innerHTML = '<p class="empty-state">Источники не найдены.</p>';
        return;
    }

    for (const source of sources) {
        const card = document.createElement("article");
        card.className = "source-card";
        card.innerHTML = `
            <h3>${source.title}</h3>
            <div class="source-meta">
                <span>Файл: ${source.source_path}</span>
                <span>Chunk: ${source.chunk_index}</span>
                <span>Score: ${source.score.toFixed(3)}</span>
            </div>
            <p>${source.snippet}</p>
        `;
        sourcesList.appendChild(card);
    }
}

function renderResponse(payload) {
    transcriptOutput.textContent = payload.transcript || payload.question || "Не получено";
    answerOutput.textContent = payload.answer || "Ответ отсутствует";
    renderSources(payload.sources || []);
}

async function checkBackend() {
    try {
        const response = await fetch(`${backendUrl}/health`);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        const payload = await response.json();
        const storage = payload.storage_provider || "unknown";
        backendBadge.textContent = `Backend: ${payload.status}, storage: ${storage}`;

        if (payload.asr_provider === "mock") {
            micBadge.textContent = "Микрофон: mock ASR";
        } else if (payload.asr_provider === "faster_whisper") {
            micBadge.textContent = "Микрофон: faster-whisper";
        } else if (payload.asr_provider === "initializing") {
            micBadge.textContent = "Микрофон: инициализация ASR";
        }
    } catch (error) {
        backendBadge.textContent = "Backend: недоступен";
        requestStatus.textContent = `Ошибка backend: ${error.message}`;
    }
}

async function submitTextQuestion(question) {
    setRequestState("Отправка запроса...", true);
    try {
        const response = await fetch(`${backendUrl}/api/v1/ask`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question,
                limit: 4
            })
        });
        const payload = await response.json();
        if (!response.ok) {
            throw new Error(payload.detail || "Запрос завершился ошибкой");
        }
        renderResponse(payload);
        setRequestState(`Ответ получен. Провайдер эмбеддингов: ${payload.embedding_provider}`);
    } catch (error) {
        answerOutput.textContent = error.message;
        setRequestState("Ошибка выполнения запроса");
    } finally {
        askButton.disabled = false;
    }
}

async function submitVoiceQuestion(blob) {
    recordingStatus.textContent = "Отправка аудио...";
    const formData = new FormData();
    formData.append("audio", blob, "question.webm");
    if (questionInput.value.trim()) {
        formData.append("transcript_override", questionInput.value.trim());
    }
    formData.append("limit", "4");

    try {
        const response = await fetch(`${backendUrl}/api/v1/voice/ask`, {
            method: "POST",
            body: formData
        });
        const payload = await response.json();
        if (!response.ok) {
            throw new Error(payload.detail || "Голосовой запрос завершился ошибкой");
        }
        renderResponse(payload);
        recordingStatus.textContent = `Аудио обработано. ASR: ${payload.transcription_provider}`;
    } catch (error) {
        recordingStatus.textContent = error.message;
    }
}

textForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = questionInput.value.trim();
    if (!question) {
        setRequestState("Введите вопрос");
        return;
    }
    await submitTextQuestion(question);
});

clearButton.addEventListener("click", () => {
    questionInput.value = "";
    transcriptOutput.textContent = "Пока пусто";
    answerOutput.textContent = "Ответ появится после отправки запроса.";
    renderSources([]);
    setRequestState("Форма очищена");
});

document.querySelectorAll(".sample-button").forEach((button) => {
    button.addEventListener("click", () => {
        questionInput.value = button.dataset.question || "";
        questionInput.focus();
    });
});

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream, { mimeType: "audio/webm" });
        audioChunks = [];

        mediaRecorder.addEventListener("dataavailable", (event) => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        });

        mediaRecorder.addEventListener("stop", async () => {
            const blob = new Blob(audioChunks, { type: "audio/webm" });
            stream.getTracks().forEach((track) => track.stop());
            await submitVoiceQuestion(blob);
        });

        mediaRecorder.start();
        recordButton.disabled = true;
        stopButton.disabled = false;
        recordingStatus.textContent = "Запись идет...";
        micBadge.textContent = "Микрофон: запись";
    } catch (error) {
        recordingStatus.textContent = `Не удалось получить доступ к микрофону: ${error.message}`;
        micBadge.textContent = "Микрофон: ошибка";
    }
}

recordButton.addEventListener("click", async () => {
    if (!navigator.mediaDevices || typeof MediaRecorder === "undefined") {
        recordingStatus.textContent = "Браузер не поддерживает запись аудио.";
        micBadge.textContent = "Микрофон: недоступен";
        return;
    }
    await startRecording();
});

stopButton.addEventListener("click", () => {
    if (!mediaRecorder) {
        return;
    }
    mediaRecorder.stop();
    recordButton.disabled = false;
    stopButton.disabled = true;
    micBadge.textContent = "Микрофон: обработка";
});

checkBackend();
