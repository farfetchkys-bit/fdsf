"""Core character statistics and progression."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Stats:
    """Simple RPG stats container."""

    hp: int = 100
    mp: int = 50
    level: int = 1
    exp: int = 0

    def gain_exp(self, amount: int) -> None:
        """Gain experience and level up when thresholds are met."""
        self.exp += amount
        while self.exp >= self.exp_to_next_level():
            self.exp -= self.exp_to_next_level()
            self.level += 1
            self.hp += 10
            self.mp += 5

    def exp_to_next_level(self) -> int:
        """Experience required for next level."""
        return 100 + (self.level - 1) * 50

    def is_alive(self) -> bool:
        return self.hp > 0
