// static/script.js ✅ FULL FINAL COPY-PASTE CODE (WORKFLOW FIXED)

let currentSessionId = Math.random().toString(36).slice(2);
let isChatListView = false;
let isWorkflowOpen = false;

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

    if (res.ok) alert("Agent added successfully");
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

async function confirmDeleteAgent(name) {
    if (!confirm(`Delete "${name}"?`)) return;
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

/* ✅ KEEP ORIGINAL sendMessage (BASELINE) */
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
    document.getElementById("agent-select").innerHTML =
        data.map(a => `<option>${a.name}</option>`).join("");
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

/* --------------------------------------------------
   ✅ CHAT LIST VIEW TOGGLE
-------------------------------------------------- */
function toggleChatListView() {
    const chatBox = document.getElementById("chat-box");
    const chatList = document.getElementById("chat-list-container");

    isChatListView = !isChatListView;

    if (isChatListView) {
        chatBox.style.display = "none";
        chatList.style.display = "grid";
    } else {
        chatBox.style.display = "block";
        chatList.style.display = "none";
    }
}
/* ================================
   LOGS PANEL (READ-ONLY)
================================ */

let logsOpen = false;

async function toggleLogsPanel() {
  const panel = document.getElementById("logs-panel");
  logsOpen = !logsOpen;
  panel.style.display = logsOpen ? "flex" : "none";

  if (logsOpen) {
    loadAllLogs();
  }
}

async function loadAllLogs() {
  const res = await fetch("/api/chatlist");
  const data = await res.json();
  const box = document.getElementById("logs-content");

  let output = "";

  Object.keys(data).forEach(file => {
    output += `===== ${file} =====\n`;
    data[file].forEach(entry => {
      output += `[${entry.role.toUpperCase()}]\n${entry.content}\n\n`;
    });
  });

  box.textContent = output || "No logs found.";
}

/* --------------------------------------------------
   ✅ OUTPUT WORKFLOW — PROPER FORMAT (USER → GA → CHILD → FINAL)
-------------------------------------------------- */

async function showWorkflow() {
    const chatBox = document.getElementById("chat-box");
    const workflowBox = document.getElementById("chat-list-container");

    isWorkflowOpen = !isWorkflowOpen;

    chatBox.style.display = isWorkflowOpen ? "none" : "block";
    workflowBox.style.display = isWorkflowOpen ? "block" : "none";

    // ✅ when workflow opens, it overrides list view state
    isChatListView = false;

    if (!isWorkflowOpen) return;

    workflowBox.style.overflowY = "auto";
    workflowBox.style.maxHeight = "calc(100vh - 220px)";
    workflowBox.innerHTML = "";

    const res = await fetch("/api/workflow");
    const workflow = await res.json();

    const generalLogs = workflow.general || [];
    const childLogs = workflow.children || {};

    // -----------------------------
    // Split general logs into sessions by each user message
    // -----------------------------
    let sessions = [];
    let current = null;

    generalLogs.forEach(entry => {
        if (entry.role === "user") {
            if (current) sessions.push(current);
            current = { user: entry.content, logs: [] };
        } else if (current) {
            current.logs.push(entry);
        }
    });
    if (current) sessions.push(current);

    // -----------------------------
    // Helper: extract delegation plan JSON from GA thoughts
    // -----------------------------
    function extractDelegationPlan(logs) {
        let plan = null;
        logs.forEach(l => {
            if (l.role === "thought" && typeof l.content === "string") {
                if (l.content.startsWith("Delegation plan:")) {
                    const raw = l.content.replace("Delegation plan:", "").trim();
                    try {
                        plan = JSON.parse(raw);
                    } catch (e) {
                        plan = null;
                    }
                }
            }
        });
        return plan;
    }

    // -----------------------------
    // Helper: get LAST instruction/thought/response from child conversation
    // -----------------------------
    function getChildLastDetails(childConversation) {
        let lastInstruction = null;
        let lastThought = null;
        let lastResponse = null;

        childConversation.forEach(m => {
            if (m.role === "user") lastInstruction = m.content;
            if (m.role === "thought") lastThought = m.content;
            if (m.role === "assistant") lastResponse = m.content;
        });

        return { lastInstruction, lastThought, lastResponse };
    }

    // -----------------------------
    // Render sessions
    // -----------------------------
    sessions.forEach(session => {
        const container = document.createElement("div");
        container.className = "workflow-card";

        const header = document.createElement("div");
        header.className = "workflow-card-header";
        header.innerHTML = `
          <strong>User Query: ${session.user}</strong>
          <span class="workflow-badge">Click to expand</span>
        `;

        const body = document.createElement("div");
        body.className = "workflow-body";

        let output = "";
        output += `USER QUERY\n`;
        output += `---------------------------------\n`;
        output += `${session.user}\n\n`;

        // General Agent thoughts
        output += `GENERAL AGENT THOUGHTS\n`;
        output += `---------------------------------\n`;
        let gaThoughts = session.logs.filter(l => l.role === "thought").map(t => t.content);

        if (gaThoughts.length === 0) {
            output += `No General Agent thoughts found.\n\n`;
        } else {
            gaThoughts.forEach((t, idx) => {
                output += `Thought ${idx + 1}: ${t}\n\n`;
            });
        }

        // Delegation plan
        const plan = extractDelegationPlan(session.logs);

        let accessedAgents = [];
        if (plan && Array.isArray(plan)) {
            accessedAgents = [...new Set(plan.map(p => (p.agent || "").trim()).filter(Boolean))];
        }

        output += `AGENTS ACCESSED\n`;
        output += `---------------------------------\n`;
        output += `${accessedAgents.length ? accessedAgents.join(", ") : "None"}\n\n`;

        // Child agent details
        output += `CHILD AGENTS DETAILS\n`;
        output += `---------------------------------\n`;

        if (!plan || !Array.isArray(plan) || plan.length === 0) {
            output += `No delegation plan found. Child agent details unavailable.\n\n`;
        } else {
            plan.forEach((p, i) => {
                const agentName = (p.agent || "").trim();
                const instruction = p.instruction || "N/A";

                // ✅ FIXED: MUST MATCH BACKEND FILE KEY EXACTLY
                // backend creates: agent_{name.replace(' ', '_').lower()}
                const key = ("agent_" + agentName.replace(/ /g, "_").toLowerCase());

                const childConversation = childLogs[key] || [];
                const details = getChildLastDetails(childConversation);

                output += `Step ${i + 1}\n`;
                output += `Agent: ${agentName || "N/A"}\n`;
                output += `Instruction: ${instruction}\n`;
                output += `Agent Thought: ${details.lastThought || "N/A"}\n`;
                output += `Agent Response: ${details.lastResponse || "N/A"}\n`;
                output += `---------------------------------\n\n`;
            });
        }

        // ✅ Final assistant should be the LAST assistant message
        const finalAssistant = [...session.logs].reverse().find(l => l.role === "assistant");

        output += `FINAL OUTPUT\n`;
        output += `---------------------------------\n`;
        output += `${finalAssistant ? finalAssistant.content : "N/A"}\n`;

        body.textContent = output;
        body.style.display = "none";

        header.onclick = () => {
            body.style.display = body.style.display === "none" ? "block" : "none";
        };

        container.appendChild(header);
        container.appendChild(body);
        workflowBox.appendChild(container);
    });
}

showTab("add");

/* ==================================================
   ✅ UI UPGRADE — APPEND ONLY
================================================== */

function appendBubble(role, text) {
    const box = document.getElementById("chat-box");
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${role}`;
    bubble.innerHTML = `<div class="chat-meta">${role === "user" ? "You" : "Assistant"}</div>${text}`;
    box.appendChild(bubble);
    box.scrollTop = box.scrollHeight;
}

const originalSendMessage = sendMessage;

sendMessage = async function () {
    const agent = document.getElementById("agent-select").value;
    const input = document.getElementById("chat-input");

    const msg = input.value.trim();
    if (!msg) return;

    appendBubble("user", msg);
    input.value = "";

    const res = await fetch("/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ agent, message: msg })
    });

    const data = await res.json();
    appendBubble("assistant", data.reply);
};
/* ==================================================
   🔒 LOGS PANEL — BOXED DEBUG RENDERER
   JSON ONLY | APPEND ONLY | UI SAFE
================================================== */

async function loadAllLogs() {
  const res = await fetch("/api/workflow");
  const workflow = await res.json();
  renderBoxedLogs(workflow);
}

function renderBoxedLogs(workflow) {
  const container = document.getElementById("logs-content");
  container.innerHTML = "";

  const generalLogs = workflow.general || [];
  const childLogs = workflow.children || {};

  // -------- Split sessions by user --------
  let sessions = [];
  let current = null;

  generalLogs.forEach(entry => {
    if (entry.role === "user") {
      if (current) sessions.push(current);
      current = { user: entry.content, logs: [] };
    } else if (current) {
      current.logs.push(entry);
    }
  });
  if (current) sessions.push(current);

  sessions.forEach(session => {

    // ---------- USER ----------
    container.appendChild(createLogBox(
      "From User",
      session.user,
      "user"
    ));

    // ---------- GENERAL AGENT THOUGHTS ----------
    const gaThoughts = session.logs.filter(l => l.role === "thought");

    if (gaThoughts.length) {
      container.appendChild(createLogBox(
        "From: General Agent",
        gaThoughts.map(t => t.content).join("\n\n"),
        "general"
      ));
    }

    // ---------- CHILD AGENTS ----------
    Object.keys(childLogs).forEach(key => {
      const convo = childLogs[key];
      if (!Array.isArray(convo)) return;

      const thoughts = convo.filter(m => m.role === "thought");
      if (!thoughts.length) return;

      container.appendChild(createLogBox(
        `From: ${key.replace("agent_", "").replace(/_/g, " ")}`,
        thoughts.map(t => t.content).join("\n\n"),
        "child"
      ));
    });

    // ---------- FINAL ANSWER ----------
    const finalAnswer = [...session.logs]
      .reverse()
      .find(l => l.role === "assistant");

    if (finalAnswer) {
      container.appendChild(createLogBox(
        "From: General Agent — Final Answer",
        finalAnswer.content,
        "general"
      ));
    }

    const sep = document.createElement("div");
    sep.className = "log-separator";
    container.appendChild(sep);
  });
}

function createLogBox(title, content, type) {
  const box = document.createElement("div");
  box.className = "log-entry";

  const header = document.createElement("div");
  header.className = `log-header ${type}`;
  header.textContent = title;

  const body = document.createElement("div");
  body.className = "log-body";
  body.textContent = content;

  box.appendChild(header);
  box.appendChild(body);
  return box;
}
