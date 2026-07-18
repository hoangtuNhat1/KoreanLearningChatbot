import json
import os
from pathlib import Path
from typing import Dict, Any

class UserMemoryStore:
    def __init__(self, persistence_file: str = "data/user_memories.json"):
        self.persistence_file = Path(persistence_file)
        self.persistence_file.parent.mkdir(parents=True, exist_ok=True)
        self.store: Dict[str, Dict[str, Any]] = {}
        self.load()

    def get_user_data(self, user_id: str) -> Dict[str, Any]:
        user_id = str(user_id)
        if user_id not in self.store:
            self.store[user_id] = {
                "level": "beginner",
                "mode": "chat",
                "vocab_progress": [],
                "scores": {"quiz_attempts": 0, "correct_answers": 0}
            }
            self.save()
        return self.store[user_id]

    def update_user_data(self, user_id: str, updates: Dict[str, Any]) -> None:
        user_id = str(user_id)
        user_data = self.get_user_data(user_id)
        for key, value in updates.items():
            if isinstance(value, dict) and key in user_data and isinstance(user_data[key], dict):
                user_data[key].update(value)
            else:
                user_data[key] = value
        self.save()

    def load(self) -> None:
        if self.persistence_file.exists():
            try:
                with open(self.persistence_file, "r", encoding="utf-8") as f:
                    self.store = json.load(f)
            except Exception as e:
                print(f"Error loading memories: {e}")
                self.store = {}
        else:
            self.store = {}

    def save(self) -> None:
        try:
            with open(self.persistence_file, "w", encoding="utf-8") as f:
                json.dump(self.store, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving memories: {e}")

# Global instance
memory_store = UserMemoryStore()
