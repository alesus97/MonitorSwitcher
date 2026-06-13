import json
from pathlib import Path


class StateStore:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> dict:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding='utf-8'))

    def apply(self, state: dict):
        self.path.write_text(json.dumps(state, indent=2), encoding='utf-8')
