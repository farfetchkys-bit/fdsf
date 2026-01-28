"""Asyncio-based server with basic MMO state synchronization."""
from __future__ import annotations

import asyncio
import json
import uuid
from dataclasses import dataclass, field
from typing import Dict, Optional

from entities.player import PlayerState
from network.protocol import MESSAGE_DELIMITER, Message


@dataclass
class ClientConnection:
    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter
    player_id: str


@dataclass
class GameState:
    players: Dict[str, PlayerState] = field(default_factory=dict)


class GameServer:
    """Minimal MMO server handling logins and state updates."""

    def __init__(self, host: str = "0.0.0.0", port: int = 8765) -> None:
        self.host = host
        self.port = port
        self.state = GameState()
        self.clients: Dict[str, ClientConnection] = {}
        self.server: Optional[asyncio.AbstractServer] = None
        self.running = False

    async def start(self) -> None:
        self.server = await asyncio.start_server(self.handle_client, self.host, self.port)
        self.running = True
        async with self.server:
            await asyncio.gather(self.server.serve_forever(), self.broadcast_loop())

    async def handle_client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        player_id = str(uuid.uuid4())
        connection = ClientConnection(reader=reader, writer=writer, player_id=player_id)
        self.clients[player_id] = connection
        buffer = ""
        try:
            while True:
                data = await reader.read(4096)
                if not data:
                    break
                buffer += data.decode("utf-8")
                while MESSAGE_DELIMITER in buffer:
                    line, buffer = buffer.split(MESSAGE_DELIMITER, 1)
                    if line:
                        await self.process_message(player_id, line)
        finally:
            await self.disconnect(player_id)

    async def process_message(self, player_id: str, line: str) -> None:
        data = json.loads(line)
        message_type = data.get("type")
        payload = data.get("payload", {})

        if message_type == "login":
            name = payload.get("username", "Player")
            self.state.players[player_id] = PlayerState(player_id=player_id, name=name)
            await self.send(
                player_id,
                Message(
                    type="login_success",
                    payload={"player_id": player_id, "players": self.serialize_players()},
                ),
            )
            await self.broadcast(Message(type="player_joined", payload={"player": self.state.players[player_id].to_payload()}))
            return

        if player_id not in self.state.players:
            return

        player = self.state.players[player_id]
        if message_type == "move":
            player.position = tuple(payload.get("position", player.position))
            player.facing = payload.get("facing", player.facing)
            player.animation = payload.get("animation", player.animation)
        elif message_type == "attack":
            await self.handle_attack(player)

    async def handle_attack(self, attacker: PlayerState) -> None:
        """Simple melee attack: damage first nearby player."""
        ax, ay = attacker.position
        for target_id, target in self.state.players.items():
            if target_id == attacker.player_id:
                continue
            tx, ty = target.position
            if abs(ax - tx) < 48 and abs(ay - ty) < 48:
                target.stats.hp = max(0, target.stats.hp - 10)
                await self.broadcast(
                    Message(
                        type="combat",
                        payload={
                            "attacker_id": attacker.player_id,
                            "target_id": target.player_id,
                            "target_hp": target.stats.hp,
                        },
                    )
                )
                return

    async def broadcast_loop(self) -> None:
        while self.running:
            await asyncio.sleep(0.05)
            await self.broadcast(Message(type="state", payload={"players": self.serialize_players()}))

    async def broadcast(self, message: Message) -> None:
        dead_clients = []
        for player_id, connection in self.clients.items():
            try:
                connection.writer.write(message.to_line().encode("utf-8"))
                await connection.writer.drain()
            except ConnectionError:
                dead_clients.append(player_id)
        for player_id in dead_clients:
            await self.disconnect(player_id)

    async def send(self, player_id: str, message: Message) -> None:
        connection = self.clients.get(player_id)
        if not connection:
            return
        try:
            connection.writer.write(message.to_line().encode("utf-8"))
            await connection.writer.drain()
        except ConnectionError:
            await self.disconnect(player_id)

    def serialize_players(self) -> Dict[str, dict]:
        return {player_id: player.to_payload() for player_id, player in self.state.players.items()}

    async def disconnect(self, player_id: str) -> None:
        connection = self.clients.pop(player_id, None)
        self.state.players.pop(player_id, None)
        if connection:
            try:
                connection.writer.close()
                await connection.writer.wait_closed()
            except ConnectionError:
                pass
        await self.broadcast(Message(type="player_left", payload={"player_id": player_id}))
