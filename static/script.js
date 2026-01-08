let currentSessionId = Math.random().toString(36).slice(2);
let isChatListView = false;

/* ---------- EXISTING CODE (UNCHANGED) ---------- */

function showTab(id) {
    document.querySelectorAll(".tab-content").forEach(t => t.classList.remove("active"));
    document.querySelectorAll(".nav-item").forEach(b => b.classList.remove("active"));

    document.getElementById("tab-" + id).classList.add("active");
    document.getElementById("btn-" + id).classList.add("active");

    if (id === "list") loadAgents();
    if (id === "chat") loadAgentsIntoDropdown();
}

async function addAgent() {
    const name = document.getElementById("agent-name").value;
    const system = document.getElementById("agent-system").value;
    const description = document.getElementById("agent-desc").value;

    const res = await fetch("/add-agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, system, description })
    });

    const data = await res.json();

    /* 🔹 ADDITIVE POPUP (SAFE) */
    if (res.ok) {
        alert("✅ Agent added successfully");
    }
}

async function loadAgents() {
    const res = await fetch("/list-agents");
    const data = await res.json();
    const tbody = document.getElementById("agent-list");
    tbody.innerHTML = "";

    data.forEach(agent => {
        const row = document.createElement("tr");

        let action = agent.name !== "General Agent"
            ? `<button onclick="confirmDeleteAgent('${agent.name}')">🗑️</button>`
            : "-";

        row.innerHTML = `
            <td>${agent.name}</td>
            <td>${agent.description || "-"}</td>
            <td>${action}</td>
        `;

        tbody.appendChild(row);
    });
}

/* ---------- ADDITIVE CONFIRMATION WRAPPER ---------- */

async function confirmDeleteAgent(name) {
    const ok = confirm(
        `Are you sure you want to delete "${name}"?\nThis cannot be undone.`
    );
    if (!ok) return;
    deleteAgent(name);
}

async function deleteAgent(name) {
    await fetch("/delete-agent", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name })
    });
    loadAgents();
}

/* ---------- REST OF ORIGINAL FILE ---------- */

async function sendMessage() {
    const agent = document.getElementById("agent-select").value;
    const input = document.getElementById("chat-input");
    const box = document.getElementById("chat-box");

    const msg = input.value.trim();
    if (!msg) return;

    box.innerHTML += `<div>User: ${msg}</div>`;
    input.value = "";

    const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ agent, message: msg })
    });

    const data = await res.json();
    box.innerHTML += `<div>${data.reply}</div>`;
}

function handleKeyPress(e) {
    if (e.key === "Enter") sendMessage();
}

async function loadAgentsIntoDropdown() {
    const res = await fetch("/list-agents");
    const data = await res.json();
    const select = document.getElementById("agent-select");

    select.innerHTML = data.map(a => `<option>${a.name}</option>`).join("");
}

async function clearChat() {
    const agent = document.getElementById("agent-select").value;

    await fetch("/clear-chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ agent })
    });

    document.getElementById("chat-box").innerHTML = "";
}

showTab("add");
