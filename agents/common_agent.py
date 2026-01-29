import requests
import json
import time

from agents.agent import Agent
from database.models import get_all_agents

API_URL = "YOUR_API_URL_HERE"
API_CODE = "YOUR_API_CODE_HERE"


# --------------------------------------------------
# MODEL CALL
# --------------------------------------------------
def call_model(system_prompt, user_prompt):
    for _ in range(3):
        try:
            time.sleep(0.8)
            response = requests.post(
                API_URL,
                params={"code": API_CODE},
                json={
                    "systemprompt": system_prompt,
                    "userprompt": user_prompt,
                    "model": "gpt-4o-2024-08-06-applogs",
                    "max_tokens": 500
                },
                timeout=30
            )
            if response.status_code == 200 and response.text.strip():
                return response.text.strip()
        except Exception:
            continue
    return None


# --------------------------------------------------
# PROCESS (LLM-DRIVEN ORCHESTRATION)
# --------------------------------------------------
def process(agent, user_message):
    # STEP 0 — LOG USER MESSAGE
    agent.add_user_message(user_message)

    agents_data = get_all_agents()
    agent_names = [a["name"] for a in agents_data]

    # --------------------------------------------------
    # STEP 1 — ASK LLM: SHOULD WE DELEGATE?
    # --------------------------------------------------
    decision_prompt = f"""
You are a General Orchestrator Agent.

User request:
{user_message}

Available internal agents:
{", ".join(agent_names)}

TASK:
Decide whether this request:
- Can be answered directly using general knowledge
OR
- Requires querying internal system agents

RULES:
- General knowledge questions → delegate = false
- Greetings / small talk → delegate = false
- Internal system data (users, alerts, monitors, mappings, assignments) → delegate = true

If delegation is required:
- Identify clear goal(s)
- Assign primary and secondary agents per goal

Return STRICT JSON ONLY in this format:

{{
  "delegate": true | false,
  "reason": "<short explanation>",
  "goals": [
    {{
      "goal": "<what needs to be achieved>",
      "primary_agents": ["Agent A"],
      "secondary_agents": ["Agent B"]
    }}
  ]
}}

If delegate=false, return goals as empty list.
"""

    decision_text = call_model(agent.system, decision_prompt)

    try:
        decision = json.loads(decision_text)
    except Exception:
        decision = {
            "delegate": False,
            "reason": "Failed to parse delegation decision.",
            "goals": []
        }

    # --------------------------------------------------
    # STEP 2 — INITIAL GA THOUGHT (ONE ONLY)
    # --------------------------------------------------
    agent.add_thought(
        f"Delegation decision: {decision['delegate']}. "
        f"Reason: {decision.get('reason')}"
    )

    # --------------------------------------------------
    # PATH A — DIRECT ANSWER (NO DELEGATION)
    # --------------------------------------------------
    if not decision["delegate"]:
        direct_answer = call_model(
            agent.system,
            f"Answer the following user query directly:\n{user_message}"
        )
        agent.add_assistant_message(
            direct_answer or "Hello! How can I assist you today?"
        )
        return direct_answer

    # --------------------------------------------------
    # PATH B — DELEGATION REQUIRED
    # --------------------------------------------------
    agent.add_thought(
        f"Goals identified for delegation: "
        f"{[g['goal'] for g in decision['goals']]}"
    )

    all_results = []

    # --------------------------------------------------
    # STEP 3 — EXECUTE PER GOAL
    # --------------------------------------------------
    for goal in decision["goals"]:
        goal_results = []

        # --- PRIMARY AGENTS ---
        for agent_name in goal.get("primary_agents", []):
            match = next((a for a in agents_data if a["name"] == agent_name), None)
            if not match:
                continue

            instruction = f"{goal['goal']}"

            agent.add_thought(
                f"Tool --> execute_task --> "
                f"{{agent={agent_name}, instruction={instruction}}}"
            )

            child = Agent(match["name"], match["system"], match["description"])

            child_thought = call_model(
                child.system,
                f"Analyze and execute:\n{instruction}"
            )
            if child_thought:
                child.add_thought(child_thought)

            child_reply = call_model(child.system, instruction)

            if child_reply and child_reply.strip().upper() != "NO_DATA":
                child.add_assistant_message(child_reply)
                goal_results.append({
                    "agent": agent_name,
                    "role": "primary",
                    "output": child_reply
                })
            else:
                child.add_thought("No data found.")
                goal_results.append({
                    "agent": agent_name,
                    "role": "primary",
                    "output": None
                })

        # --- SECONDARY AGENTS (ONLY IF PRIMARY SUCCEEDED) ---
        if any(r["output"] for r in goal_results):
            for agent_name in goal.get("secondary_agents", []):
                match = next((a for a in agents_data if a["name"] == agent_name), None)
                if not match:
                    continue

                instruction = f"{goal['goal']} (verification)"

                agent.add_thought(
                    f"Tool --> execute_task --> "
                    f"{{agent={agent_name}, instruction={instruction}}}"
                )

                child = Agent(match["name"], match["system"], match["description"])

                child_thought = call_model(
                    child.system,
                    f"Analyze and execute:\n{instruction}"
                )
                if child_thought:
                    child.add_thought(child_thought)

                child_reply = call_model(child.system, instruction)

                if child_reply and child_reply.strip().upper() != "NO_DATA":
                    child.add_assistant_message(child_reply)
                    goal_results.append({
                        "agent": agent_name,
                        "role": "secondary",
                        "output": child_reply
                    })
                else:
                    child.add_thought("No additional data found.")

        all_results.extend(goal_results)

    # --------------------------------------------------
    # STEP 4 — GA EVALUATION
    # --------------------------------------------------
    agent.add_thought(
        "Agent execution completed. Evaluating consistency and sufficiency of results."
    )

    # --------------------------------------------------
    # STEP 5 — FINAL RESPONSE
    # --------------------------------------------------
    final_prompt = f"""
User request:
{user_message}

Collected agent outputs:
{json.dumps(all_results, indent=2)}

Synthesize the final response.
"""
    final_reply = call_model(agent.system, final_prompt)

    agent.add_assistant_message(final_reply or "NO_DATA")
    return final_reply
