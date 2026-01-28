"""Player entity shared between client and server."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Tuple

from entities.inventory import Inventory
from entities.stats import Stats


@dataclass
class PlayerState:
    """Authoritative state for a player in the world."""

    player_id: str
    name: str
    position: Tuple[int, int] = (100, 100)
    stats: Stats = field(default_factory=Stats)
    inventory: Inventory = field(default_factory=Inventory)
    facing: str = "down"
    animation: str = "idle"

    def to_payload(self) -> dict:
        return {
            "player_id": self.player_id,
            "name": self.name,
            "position": self.position,
            "stats": {
                "hp": self.stats.hp,
                "mp": self.stats.mp,
                "level": self.stats.level,
                "exp": self.stats.exp,
            },
            "facing": self.facing,
            "animation": self.animation,
        }

    @staticmethod
    def from_payload(payload: dict) -> "PlayerState":
        stats = Stats(
            hp=payload["stats"]["hp"],
            mp=payload["stats"]["mp"],
            level=payload["stats"]["level"],
            exp=payload["stats"]["exp"],
        )
        return PlayerState(
            player_id=payload["player_id"],
            name=payload["name"],
            position=tuple(payload["position"]),
            stats=stats,
            facing=payload.get("facing", "down"),
            animation=payload.get("animation", "idle"),
        )
