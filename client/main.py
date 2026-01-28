"""Pygame client for the MMO RPG prototype."""
from __future__ import annotations

import argparse
import time
from typing import Dict

import pygame

from entities.player import PlayerState
from network.client import NetworkClient
from network.protocol import Message
from ui.hud import HUD
from world.map import DEFAULT_MAP, TILE_SIZE, map_size

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PLAYER_SPEED = 120


class PlayerSprite:
    """Client-side rendering and animation state for a player."""

    def __init__(self, state: PlayerState, color: pygame.Color) -> None:
        self.state = state
        self.color = color
        self.animation_timer = 0.0
        self.current_frame = 0
        self.frames = {
            "idle": [self.make_surface(color, 0.9)],
            "walk": [self.make_surface(color, 1.0), self.make_surface(color, 0.8)],
        }

    def make_surface(self, color: pygame.Color, scale: float) -> pygame.Surface:
        surface = pygame.Surface((28, 28))
        adjusted = pygame.Color(
            min(255, int(color.r * scale)),
            min(255, int(color.g * scale)),
            min(255, int(color.b * scale)),
        )
        surface.fill(adjusted)
        return surface

    def update(self, dt: float) -> None:
        self.animation_timer += dt
        if self.animation_timer > 0.3:
            self.animation_timer = 0
            self.current_frame = (self.current_frame + 1) % len(self.frames[self.state.animation])

    def draw(self, screen: pygame.Surface) -> None:
        frame = self.frames[self.state.animation][self.current_frame]
        screen.blit(frame, self.state.position)


def load_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MMO RPG Client")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--name", default="Hero")
    return parser.parse_args()


def main() -> None:
    args = load_args()
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("MMO RPG Prototype")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 18)

    network = NetworkClient(args.host, args.port, args.name)
    network.connect()

    local_player: PlayerState | None = None
    sprites: Dict[str, PlayerSprite] = {}

    hud = HUD(font)
    collision_rects = DEFAULT_MAP.get_collision_rects()

    running = True
    last_send = time.time()

    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and local_player:
                network.send(Message(type="attack", payload={}))

        keys = pygame.key.get_pressed()
        if local_player:
            move_x = (keys[pygame.K_d] - keys[pygame.K_a]) * PLAYER_SPEED * dt
            move_y = (keys[pygame.K_s] - keys[pygame.K_w]) * PLAYER_SPEED * dt
            new_x = int(local_player.position[0] + move_x)
            new_y = int(local_player.position[1] + move_y)

            facing = local_player.facing
            animation = "idle"
            if move_x or move_y:
                animation = "walk"
                if abs(move_x) > abs(move_y):
                    facing = "right" if move_x > 0 else "left"
                else:
                    facing = "down" if move_y > 0 else "up"

            player_rect = pygame.Rect(new_x, new_y, 28, 28)
            if not any(player_rect.colliderect(rect) for rect in collision_rects):
                local_player.position = (new_x, new_y)
                local_player.facing = facing
                local_player.animation = animation

            if time.time() - last_send > 0.05:
                network.send(
                    Message(
                        type="move",
                        payload={
                            "position": local_player.position,
                            "facing": local_player.facing,
                            "animation": local_player.animation,
                        },
                    )
                )
                last_send = time.time()

        message = network.poll()
        while message:
            message_type = message.get("type")
            payload = message.get("payload", {})
            if message_type == "login_success":
                local_player = PlayerState.from_payload(payload["players"][payload["player_id"]])
                for player_id, player_payload in payload["players"].items():
                    sprites[player_id] = PlayerSprite(
                        PlayerState.from_payload(player_payload),
                        pygame.Color(50, 200, 255) if player_id == local_player.player_id else pygame.Color(200, 200, 100),
                    )
            elif message_type == "state":
                for player_id, player_payload in payload["players"].items():
                    state = PlayerState.from_payload(player_payload)
                    if player_id in sprites:
                        sprites[player_id].state = state
                    else:
                        sprites[player_id] = PlayerSprite(state, pygame.Color(200, 200, 100))
                    if local_player and player_id == local_player.player_id:
                        local_player = state
            elif message_type == "player_joined":
                player_payload = payload["player"]
                state = PlayerState.from_payload(player_payload)
                sprites[state.player_id] = PlayerSprite(state, pygame.Color(200, 200, 100))
            elif message_type == "player_left":
                sprites.pop(payload["player_id"], None)
            elif message_type == "combat":
                if payload.get("target_id") in sprites:
                    sprites[payload["target_id"]].state.stats.hp = payload.get("target_hp", 0)
                    if local_player and payload.get("target_id") == local_player.player_id:
                        local_player.stats.hp = payload.get("target_hp", 0)

            message = network.poll()

        screen.fill((20, 20, 20))
        DEFAULT_MAP.draw(screen)

        for sprite in sprites.values():
            sprite.update(dt)
            sprite.draw(screen)

        if local_player:
            hud.draw(screen, local_player)

        map_w, map_h = map_size(DEFAULT_MAP)
        pygame.draw.rect(screen, (200, 200, 200), pygame.Rect(0, 0, map_w, map_h), 2)

        pygame.display.flip()

    network.close()
    pygame.quit()


if __name__ == "__main__":
    main()
