"""Tile-based map and collision helpers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import pygame

TILE_SIZE = 32


@dataclass
class TileMap:
    """Represents a simple tile map with collision tiles."""

    tiles: List[List[int]]

    def get_collision_rects(self) -> List[pygame.Rect]:
        rects = []
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                if tile == 1:
                    rects.append(pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE))
        return rects

    def draw(self, screen: pygame.Surface) -> None:
        for y, row in enumerate(self.tiles):
            for x, tile in enumerate(row):
                color = (60, 120, 60) if tile == 0 else (80, 80, 80)
                pygame.draw.rect(
                    screen,
                    color,
                    pygame.Rect(x * TILE_SIZE, y * TILE_SIZE, TILE_SIZE, TILE_SIZE),
                )


DEFAULT_MAP = TileMap(
    tiles=[
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    ]
)


def map_size(map_data: TileMap) -> Tuple[int, int]:
    width = len(map_data.tiles[0]) * TILE_SIZE
    height = len(map_data.tiles) * TILE_SIZE
    return width, height
