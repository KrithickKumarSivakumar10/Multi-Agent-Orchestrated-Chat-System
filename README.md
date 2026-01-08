# Agent Studio — Multi-Agent AI Orchestration System

Agent Studio is a **Flask-based multi-agent AI system** where a **General Orchestrator Agent** manages specialized **Child Agents**, maintains conversational context, and delivers accurate, human-like responses without hard-coded rules.

This repository provides a **working demo** of real agent orchestration, task decomposition, and state-aware follow-ups.

---

## Overview

The system is designed around a **single authoritative General Agent** that:

* Interacts with the user
* Decides whether a query is conversational or actionable
* Decomposes complex tasks into ordered steps
* Delegates work to internal Child Agents
* Verifies, corrects, and contextualizes results
* Responds naturally to the user

Child Agents are **internal workers only** and never communicate directly with the user.

---

## Key Features

* General Agent as the single decision-maker
* AI-driven task decomposition (no rule-based routing)
* Specialized Child Agents for delegated tasks
* Context-aware follow-up queries (e.g., “add them again”)
* Session-based memory handling
* Per-agent conversation logs stored as JSON
* SQLite-backed agent registry
* Clean web UI for agent management and chat

---

## High-Level Flow

1. User sends a message
2. Message is stored in the session history
3. General Agent classifies intent:

   * Simple chat → direct response
   * Actionable task → task decomposition
4. Tasks are executed sequentially
5. Child Agent outputs are returned to the General Agent
6. General Agent verifies and produces the final response
7. Reusable state is stored for follow-up queries

---

## Project Structure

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
```

---

## Technology Stack

* Backend: Python 3.11+, Flask
* Frontend: HTML, CSS, Vanilla JavaScript
* Database: SQLite
* AI Access: Azure OpenAI Proxy
* Storage:

  * SQLite for agents and messages
  * JSON files for per-agent conversations

---

## Setup and Run

### 1. Create a Virtual Environment

```bash
py -3.11 -m venv .venv
.venv\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install flask requests
```

### 3. Start the Application

```bash
python app.py
```

### 4. Open in Browser

```
http://127.0.0.1:9000
```

---

## Demo Usage

### Creating Agents

* Open **Create Agent**
* Provide agent name, system prompt, and description
* Deploy the agent

### Chatting

* Select **General Agent**
* Example:

  ```
  generate two random numbers and add them
  ```
* Follow-up:

  ```
  add them again
  ```

The system maintains context without any hard-coded logic.

---

## Conversation Storage

* Each agent maintains a separate conversation file:

```
conversations/agent_<agent_name>.json
```

* General Agent stores:

  * User messages
  * Assistant responses
  * Internal thoughts (not exposed to UI)

* Child Agents store **only delegated task interactions**

---

## Design Guarantees

* The General Agent always responds to the user
* Child Agents are strictly internal
* Internal reasoning is never shown
* No rule-based routing or hard-coded workflows
* Safe fallback to conversational mode on failure
* Deterministic, inspectable execution flow

---

## Intended Use

* Multi-agent AI system demonstrations
* Agent orchestration research
* AI workflow engines
* Portfolio and consulting projects

---

## Author

**Krithick Kumar Sivakumar**
AI / ML Systems — Agent Architecture

---

## Status

* Working demo
* Baseline architecture locked
* Ready for extension

---

