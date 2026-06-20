import json
from pathlib import Path
from typing import Any, Dict


class MemoryStore:
    def __init__(self, path: str):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text(json.dumps({"conversations": [], "tasks": [], "metrics": []}, ensure_ascii=False, indent=2), encoding="utf-8")

    def load(self) -> Dict[str, Any]:
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, data: Dict[str, Any]) -> None:
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    def add_conversation(self, role: str, content: str) -> None:
        data = self.load()
        data["conversations"].append({"role": role, "content": content})
        self.save(data)

    def add_task(self, title: str, status: str = "todo", priority: str = "normal") -> None:
        data = self.load()
        data["tasks"].append({"title": title, "status": status, "priority": priority})
        self.save(data)

    def add_metric(self, payload: Dict[str, Any]) -> None:
        data = self.load()
        data["metrics"].append(payload)
        self.save(data)
