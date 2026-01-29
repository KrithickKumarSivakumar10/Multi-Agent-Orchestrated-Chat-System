#agent.py
import os
import json
from database.models import save_message


class Agent:
    def __init__(self, name, system, description):
        self.name = name
        self.system = system
        self.description = description
        self.messages = []

        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.conversation_dir = os.path.join(base_dir, "conversations")
        os.makedirs(self.conversation_dir, exist_ok=True)

        self.conversation_file = os.path.join(
            self.conversation_dir,
            f"agent_{self.name.replace(' ', '_').lower()}.json"
        )

        self._load()

        if self.system:
            if not self.messages or "systemprompt" not in self.messages[0]:
                self.messages.insert(0, {"systemprompt": self.system})
                self._save()

    def _load(self):
        if os.path.exists(self.conversation_file):
            try:
                with open(self.conversation_file, "r", encoding="utf-8") as f:
                    self.messages = json.load(f)
            except Exception:
                self.messages = []

    def _save(self):
        with open(self.conversation_file, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, indent=2)

    def add_user_message(self, content):
        self.messages.append({"role": "user", "content": content})
        self._save()
        save_message(self.name, "user", content)

    def add_assistant_message(self, content):
        self.messages.append({"role": "assistant", "content": content})
        self._save()
        save_message(self.name, "assistant", content)

    # ✅ ADDED — INTERNAL ONLY
    def add_thought(self, content):
        self.messages.append({"role": "thought", "content": content})
        self._save()

    def clear_conversation(self):
        self.messages = []
        if os.path.exists(self.conversation_file):
            os.remove(self.conversation_file)
