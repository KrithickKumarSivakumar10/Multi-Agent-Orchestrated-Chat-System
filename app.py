from flask import Flask, render_template, request, jsonify
import os
import json

from database.db import init_db
from database.models import (
    add_agent,
    get_all_agents,
    get_agent_by_name,
    update_agent,
    delete_agent
)

from agents.agent import Agent
from agents.common_agent import process

app = Flask(__name__)
init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/add-agent", methods=["POST"])
def add_agent_route():
    data = request.get_json()
    try:
        add_agent(
            data.get("name"),
            data.get("system"),
            data.get("description")
        )
        return jsonify({"message": "Agent added successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/list-agents", methods=["GET"])
def list_agents():
    agents = get_all_agents()

    result = [{
        "name": "General Agent",
        "system": "You are the General Orchestrator Agent.",
        "description": "Parent agent that manages all others"
    }]

    for a in agents:
        result.append({
            "name": a["name"],
            "system": a["system"],
            "description": a["description"]
        })

    return jsonify(result)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    agent_name = data.get("agent")
    user_message = data.get("message")

    if agent_name == "General Agent":
        agent = Agent(
            name="General Agent",
            system=(
                "You are a General Orchestrator Agent.\n"
                "You answer like a human chatbot.\n"
                "You may internally delegate tasks."
            ),
            description="Parent agent"
        )
    else:
        agent_data = get_agent_by_name(agent_name)
        agent = Agent(
            agent_data["name"],
            agent_data["system"],
            agent_data["description"]
        )

    reply = process(agent, user_message)
    return jsonify({"reply": reply})


@app.route("/clear-chat", methods=["POST"])
def clear_chat():
    data = request.get_json()
    agent_name = data.get("agent")

    if agent_name:
        Agent(agent_name, "", "").clear_conversation()

    return jsonify({"status": "cleared"})


@app.route("/delete-agent", methods=["POST"])
def delete_agent_route():
    data = request.get_json()
    agent_name = data.get("name")

    if agent_name == "General Agent":
        return jsonify({"error": "General Agent cannot be deleted"}), 403

    delete_agent(agent_name)
    Agent(agent_name, "", "").clear_conversation()

    return jsonify({"status": "deleted"})


@app.route("/api/chatlist", methods=["GET"])
def api_chatlist():
    conversations_dir = os.path.join(os.path.dirname(__file__), "conversations")
    result = {}

    if not os.path.exists(conversations_dir):
        return jsonify(result)

    for file in os.listdir(conversations_dir):
        if file.endswith(".json"):
            with open(os.path.join(conversations_dir, file), "r", encoding="utf-8") as f:
                result[file] = json.load(f)

    return jsonify(result)

@app.route("/api/workflow", methods=["GET"])
def api_workflow():
    conversations_dir = os.path.join(os.path.dirname(__file__), "conversations")
    workflow = {
        "general": [],
        "children": {}
    }

    if not os.path.exists(conversations_dir):
        return jsonify(workflow)

    for file in os.listdir(conversations_dir):
        if not file.endswith(".json"):
            continue

        path = os.path.join(conversations_dir, file)

        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if file.startswith("agent_general_agent"):
                workflow["general"] = data
            else:
                agent_name = file.replace("agent_", "").replace(".json", "")
                workflow["children"][agent_name] = data

        except Exception:
            continue

    return jsonify(workflow)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=9000, debug=True)
