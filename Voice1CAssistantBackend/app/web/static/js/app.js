const healthPayload = document.getElementById("health-payload");
const statusNode = document.getElementById("api-status");

async function loadHealth() {
    try {
        const response = await fetch("/health");
        const data = await response.json();
        statusNode.textContent = data.status === "ok" ? "Доступен" : "Проблема";
        healthPayload.textContent = JSON.stringify(data, null, 2);
    } catch (error) {
        statusNode.textContent = "Недоступен";
        healthPayload.textContent = `Ошибка запроса: ${error}`;
    }
}

loadHealth();
