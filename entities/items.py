"""Item definitions for the RPG prototype."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    """Base item."""

    name: str
    description: str
    effect: str


HEALTH_POTION = Item(
    name="Health Potion",
    description="Restores 25 HP.",
    effect="restore_hp:25",
)
