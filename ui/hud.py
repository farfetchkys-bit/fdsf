"""UI helpers for drawing player stats."""
from __future__ import annotations

import pygame

from entities.player import PlayerState


class HUD:
    """Heads-up display for player stats."""

    def __init__(self, font: pygame.font.Font) -> None:
        self.font = font

    def draw(self, screen: pygame.Surface, player: PlayerState) -> None:
        hp_text = self.font.render(f"HP: {player.stats.hp}", True, (240, 80, 80))
        mp_text = self.font.render(f"MP: {player.stats.mp}", True, (80, 80, 240))
        lvl_text = self.font.render(f"Lvl: {player.stats.level}", True, (240, 240, 240))
        screen.blit(hp_text, (10, 10))
        screen.blit(mp_text, (10, 30))
        screen.blit(lvl_text, (10, 50))
