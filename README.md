```markdown
# 🧠 Agent Studio — Multi-Agent AI Orchestration System

Agent Studio is a **Flask-based multi-agent AI system** where a **General Orchestrator Agent** controls the conversation, delegates work to **specialized Child Agents**, evaluates their outputs, and returns a **single final response** to the user.

The focus of this project is **clean architecture**, **clear agent responsibilities**, and **full execution traceability**.

---

## 🔍 Overview

The system is built around **one authoritative General Agent** that:

- Interacts directly with the user  
- Decides whether a query needs delegation  
- Breaks complex requests into clear goals  
- Delegates tasks to internal Child Agents  
- Evaluates and consolidates results  
- Produces the final user-facing response  

Child Agents are **internal workers only** and never talk to the user.

---

## ✨ Key Features

- General Agent as the single decision-maker  
- AI-driven delegation (no hard-coded routing rules)  
- Specialized Child Agents for scoped tasks  
- Context-aware follow-up handling  
- Per-agent JSON conversation logs  
- SQLite-backed agent registry  
- Read-only Logs panel for execution trace  
- Clean web UI for agent management and chat  

---

## 🔄 High-Level Flow

1. User sends a message  
2. Message is logged  
3. General Agent analyzes intent  
   - Simple query → direct response  
   - Actionable query → delegation  
4. Child Agents execute assigned tasks  
5. General Agent evaluates results  
6. Final response is returned to the user  
7. Logs are stored for replay and debugging  

---

## 📁 Project Structure

```

.
├── app.py
├── agents/
│   ├── agent.py
│   └── common_agent.py
├── database/
│   ├── db.py
│   └── models.py
├── conversations/
│   └── agent_<name>.json
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── README.md

````

---

## 🧰 Technology Stack

- **Backend:** Python 3.11+, Flask  
- **Frontend:** HTML, CSS, Vanilla JavaScript  
- **Database:** SQLite  
- **AI Access:** Azure OpenAI Proxy  
- **Storage:**
  - SQLite → agents & message history  
  - JSON → per-agent conversation logs  

---

## ▶️ Setup & Run

### 1. Create Virtual Environment

```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
````

### 2. Install Dependencies

```bash
pip install flask requests
```

### 3. Run the Application

```bash
python app.py
```

### 4. Open in Browser

```
http://127.0.0.1:9000
```

---

## 🧪 Demo Usage

### Create Agents

* Go to **Create Agent**
* Enter agent name, system prompt, and description
* Deploy the agent

### Chat

* Select **General Agent**
* Example:

  ```
  fetch account details for a sample user
  ```
* Follow-up:

  ```
  verify the same with another source
  ```

The system maintains context **without hard-coded logic**.

---

## 🪵 Conversation & Logs

* Each agent has its own JSON log file:

  ```
  conversations/agent_<agent_name>.json
  ```
* General Agent logs:

  * User messages
  * Internal thoughts
  * Final answers
* Child Agents log:

  * Delegated task thoughts
  * Raw outputs only

Logs are displayed in the UI as a **read-only, boxed execution trace**.

---

## ✅ Design Guarantees

* Only the General Agent responds to the user
* Child Agents are strictly internal
* No rule-based routing
* No UI-side reasoning
* Deterministic and inspectable workflow
* Architecture baseline is locked

---

## 🎯 Intended Use

* Multi-agent AI system demos
* Agent orchestration projects
* Debuggable LLM workflows
* Portfolio / GitHub showcase

---

## 👤 Author

**Krithick Kumar Sivakumar**
AI / ML Systems — Agent Architecture

---

## 📌 Status

* Working demo
* Core workflow locked
* Ready for extension

```
::contentReference[oaicite:0]{index=0}
```
