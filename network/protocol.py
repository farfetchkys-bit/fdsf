"""Shared protocol helpers for client/server communication."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict

MESSAGE_DELIMITER = "\n"


@dataclass
class Message:
    """Represents a structured message on the wire."""

    type: str
    payload: Dict[str, Any]

    def to_line(self) -> str:
        """Serialize message into a JSON line."""
        return json.dumps({"type": self.type, "payload": self.payload}) + MESSAGE_DELIMITER


def parse_message(line: str) -> Message:
    """Parse a JSON line into a Message instance."""
    data = json.loads(line)
    return Message(type=data["type"], payload=data.get("payload", {}))
