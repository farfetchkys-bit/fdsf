"""Network client for connecting to the game server."""
from __future__ import annotations

import json
import queue
import socket
import threading
from typing import Dict, Optional

from network.protocol import MESSAGE_DELIMITER, Message


class NetworkClient:
    """Handles outgoing/incoming messages in a background thread."""

    def __init__(self, host: str, port: int, username: str) -> None:
        self.host = host
        self.port = port
        self.username = username
        self.socket: Optional[socket.socket] = None
        self.running = False
        self.receive_queue: "queue.Queue[Dict]" = queue.Queue()
        self.send_queue: "queue.Queue[Message]" = queue.Queue()
        self.thread: Optional[threading.Thread] = None

    def connect(self) -> None:
        self.socket = socket.create_connection((self.host, self.port))
        self.socket.setblocking(False)
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
        self.send(Message(type="login", payload={"username": self.username}))

    def send(self, message: Message) -> None:
        self.send_queue.put(message)

    def poll(self) -> Optional[Dict]:
        try:
            return self.receive_queue.get_nowait()
        except queue.Empty:
            return None

    def close(self) -> None:
        self.running = False
        if self.socket:
            self.socket.close()

    def _run(self) -> None:
        buffer = ""
        while self.running and self.socket:
            try:
                data = self.socket.recv(4096)
                if not data:
                    self.running = False
                    break
                buffer += data.decode("utf-8")
                while MESSAGE_DELIMITER in buffer:
                    line, buffer = buffer.split(MESSAGE_DELIMITER, 1)
                    if line:
                        payload = json.loads(line)
                        self.receive_queue.put(payload)
            except BlockingIOError:
                pass
            except OSError:
                self.running = False
                break

            while not self.send_queue.empty() and self.socket:
                message = self.send_queue.get()
                try:
                    self.socket.sendall(message.to_line().encode("utf-8"))
                except OSError:
                    self.running = False
                    break
