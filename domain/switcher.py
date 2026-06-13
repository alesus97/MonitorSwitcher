from __future__ import annotations

class Switcher:
    """Toggle helper between two integer values."""

    def __init__(self, value_a: int, value_b: int, last_value: int = 0):
        self.value_a = int(value_a)
        self.value_b = int(value_b)
        self.last_value = int(last_value)

    def next(self) -> int:
        return self.value_b if self.last_value == self.value_a else self.value_a

    def update(self, value: int):
        self.last_value = int(value)
