import os
import json
import re
from typing import Dict, Any, Optional


class UserMemory:
    def __init__(self, path: str = "data/memory.json"):
        self.path = path
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self._data = self._load()

    def _load(self) -> Dict[str, Dict[str, Any]]:
        if not os.path.exists(self.path):
            return {}
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save(self) -> None:
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def get_user(self, user_id: str = "default") -> Dict[str, Any]:
        return self._data.get(user_id, {})

    def update_user(self, user_id: str = "default", **updates) -> None:
        user = self._data.get(user_id, {})
        user.update(updates)
        self._data[user_id] = user
        self._save()

    def set_name(self, name: str, user_id: str = "default") -> None:
        if name:
            self.update_user(user_id, name=name)

    def get_name(self, user_id: str = "default") -> Optional[str]:
        return self.get_user(user_id).get("name")


# Simple name extractor supporting English and Hebrew patterns
def extract_name(text: str) -> Optional[str]:
    if not text:
        return None
    # English patterns: "my name is X", "I'm X", "I am X", "call me X"
    en_patterns = [
        r"\bmy name is\s+([A-Za-z\u0590-\u05FF'\-\s]+)",
        r"\bI'm\s+([A-Za-z\u0590-\u05FF'\-\s]+)",
        r"\bI am\s+([A-Za-z\u0590-\u05FF'\-\s]+)",
        r"\bcall me\s+([A-Za-z\u0590-\u05FF'\-\s]+)"
    ]
    # Hebrew patterns: "קוראים לי X" or "שמי X"
    he_patterns = [
        r"קוראים לי\s+([\u05D0-\u05EA'\-\s]+)",
        r"שמי\s+([\u05D0-\u05EA'\-\s]+)"
    ]
    for p in en_patterns + he_patterns:
        m = re.search(p, text, flags=re.IGNORECASE)
        if m:
            name = m.group(1).strip()
            # Clean trailing punctuation
            name = re.sub(r"[^\w\u0590-\u05FF'\- ]+$", "", name).strip()
            if name:
                return name
    return None

