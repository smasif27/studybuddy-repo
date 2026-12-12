import json

from prompts import SYSTEM_PROMPT


class Conversation:
    def __init__(self):
        self.messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def add_message(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})

    def trim(self, max_messages: int = 10):
        # keep the system prompt pinned at index 0
        system = self.messages[0]
        rest = self.messages[1:]

        if len(rest) > max_messages:
            rest = rest[-max_messages:]

        # make sure the history after the system prompt starts with a user message
        while rest and rest[0]["role"] != "user":
            rest = rest[1:]

        self.messages = [system] + rest

    def save(self, filename: str = "conversation.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.messages, f, indent=2, ensure_ascii=False)

    def load(self, filename: str = "conversation.json"):
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list) or not data or data[0].get("role") != "system":
            raise ValueError("Invalid conversation file")

        self.messages = data
