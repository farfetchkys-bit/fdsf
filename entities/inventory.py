"""Inventory system for storing items."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from entities.items import Item


@dataclass
class Inventory:
    """Simple inventory list."""

    capacity: int = 20
    items: List[Item] = field(default_factory=list)

    def add_item(self, item: Item) -> bool:
        if len(self.items) >= self.capacity:
            return False
        self.items.append(item)
        return True

    def remove_item(self, item: Item) -> bool:
        if item in self.items:
            self.items.remove(item)
            return True
        return False
