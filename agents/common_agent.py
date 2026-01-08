#common_agent.py
import requests
import json
import time

from agents.agent import Agent
from database.models import get_all_agents

API_URL = "YOUR_API_URL_HERE"
API_CODE = "YOUR_API_CODE_HERE"


# --------------------------------------------------
# MODEL CALL (UNCHANGED)
# --------------------------------------------------
def call_model(system_prompt, user_prompt):
    for attempt in range(3):  # retry
        try:
            time.sleep(0.8)  # throttle (CRITICAL)

            response = requests.post(
                API_URL,
                params={"code": API_CODE},
                json={
                    "systemprompt": system_prompt,
                    "userprompt": user_prompt,
                    "model": "gpt-4o-2024-08-06-applogs",
                    "max_tokens": 400
                },
                timeout=30
            )

            if response.status_code != 200:
                continue

            text = response.text.strip()
            if text:
                return text

        except Exception:
            continue

    return None


def find_relevant_agent(user_message, agents):
    agent_list = "\n".join(
        [f"- {a['name']}: {a['description']}" for a in agents]
    )

    prompt = f"""
You are an intent router.

Available agents:
{agent_list}

User query:
{user_message}

Which ONE agent is best suited for this query?
Reply ONLY with the agent name.
If NONE apply, reply NONE.
"""

    reply = call_model(
        system_prompt="You route tasks accurately.",
        user_prompt=prompt
    )

    if not reply or reply.strip().upper() == "NONE":
        return None

    return reply.strip()


# --------------------------------------------------
# FINAL PROCESS (LOCKED)
# --------------------------------------------------
def process(agent, user_message):
    """
    FINAL LOCKED PROCESS (AUTHORITATIVE)

    Guarantees:
    - General Agent always responds to user
    - Child agents are internal workers ONLY
    - Thoughts stored locally, never shown
    - Session context always respected
    - Follow-ups like "add them" work
    - No hardcoding
    """

    # --------------------------------------------------
    # STEP 0 — STORE USER MESSAGE
    # --------------------------------------------------
    agent.add_user_message(user_message)

    agents = get_all_agents()

    # --------------------------------------------------
    # STEP 1 — BUILD SESSION CONTEXT (USER + ASSISTANT)
    # --------------------------------------------------
    def build_conversation():
        convo = ""
        for msg in agent.messages:
            if msg.get("role") in ("user", "assistant"):
                convo += f"{msg['role'].capitalize()}: {msg['content']}\n"
        return convo

    conversation = build_conversation()

    # --------------------------------------------------
    # STEP 2 — SIMPLE CHAT SHORT-CIRCUIT
    # --------------------------------------------------
    chat_check_prompt = f"""
User message:
{user_message}

Is this ONLY greeting, acknowledgement,
small talk, or opinion with NO action?

Reply ONLY YES or NO.
"""

    chat_check = call_model(
        "You classify intent accurately.",
        chat_check_prompt
    )

    if chat_check and chat_check.strip().upper() == "YES":
        reply = call_model(agent.system, conversation + "Assistant:")
        agent.add_assistant_message(reply)
        return reply

    # --------------------------------------------------
    # STEP 3 — TASK DECOMPOSITION (RETRY SAFELY)
    # --------------------------------------------------
    agent_catalog = "\n".join(
        [f"- {a['name']}: {a['description']}" for a in agents]
    )

    plan = None
    for attempt in range(3):  # 🔑 RETRY FIX
        decomposition_prompt = f"""
Available agents:
{agent_catalog}

Conversation:
{conversation}

User request:
{user_message}

Break this into ordered steps.

Rules:
- Each step maps to ONE agent or GENERAL
- Preserve logical order
- Output JSON ARRAY ONLY

Format:
[
  {{ "step": "<what to do>", "agent": "<agent name or GENERAL>" }}
]
"""
        raw_plan = call_model(
            "You decompose tasks accurately.",
            decomposition_prompt
        )

        try:
            parsed = json.loads(raw_plan)
            if isinstance(parsed, list) and parsed:
                plan = parsed
                break
        except Exception:
            continue

    if not plan:
        agent.add_thought("Decomposition failed after retries. Falling back to chat.")
        reply = call_model(agent.system, conversation + "Assistant:")
        agent.add_assistant_message(reply)
        return reply

    # --------------------------------------------------
    # STEP 4 — GENERIC STATE EXTRACTION
    # --------------------------------------------------
    def extract_state(text):
        prompt = f"""
Response:
{text}

Does this contain reusable factual data
(numbers, results, entities)?

Reply NONE or JSON ONLY:
{{ "type": "...", "value": ... }}
"""
        raw = call_model("You extract structured data.", prompt)
        try:
            data = json.loads(raw)
            if "value" in data:
                return data
        except Exception:
            return None

    context_buffer = conversation

    # --------------------------------------------------
    # STEP 5 — EXECUTE PLAN (CHILD → GENERAL → USER)
    # --------------------------------------------------
    for idx, item in enumerate(plan, start=1):
        step = item.get("step")
        agent_name = item.get("agent")

        agent.add_thought(
            f"Step {idx}: '{step}' delegated to '{agent_name}'."
        )

        # ------------------------------
        # GENERAL STEP
        # ------------------------------
        if agent_name == "GENERAL":
            reply = call_model(
                agent.system,
                context_buffer + f"\nUser: {step}\nAssistant:"
            )
            context_buffer += f"\nAssistant: {reply}"
            continue

        # ------------------------------
        # CHILD AGENT STEP
        # ------------------------------
        agent_data = next(
            (a for a in agents if a["name"] == agent_name),
            None
        )

        if not agent_data:
            agent.add_thought(f"Agent '{agent_name}' not found.")
            continue

        child = Agent(
            agent_data["name"],
            agent_data["system"],
            agent_data["description"]
        )

        child_prompt = context_buffer
        if hasattr(agent, "last_state"):
            child_prompt += f"\nPrevious result:\n{json.dumps(agent.last_state)}\n"

        child_prompt += f"\nUser: {step}\nAssistant:"

        child.add_user_message(step)
        child_reply = call_model(child.system, child_prompt)
        child.add_assistant_message(child_reply)

        # 🔑 ALWAYS RETURN TO GENERAL
        verify_prompt = f"""
Conversation so far:
{context_buffer}

Child output:
{child_reply}

User intent:
{user_message}

You are the General Agent.
Verify correctness, fix mistakes,
and respond naturally to the user.
"""
        general_reply = call_model(agent.system, verify_prompt)

        state = extract_state(child_reply)
        if state:
            agent.last_state = state

        context_buffer += f"\nAssistant: {general_reply}"

    # --------------------------------------------------
    # STEP 6 — FINAL USER RESPONSE
    # --------------------------------------------------
    final_answer = context_buffer.strip().split("Assistant:")[-1].strip()
    agent.add_assistant_message(final_answer)
    return final_answer
