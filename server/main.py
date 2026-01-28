"""Entry point for the MMO RPG server."""
from __future__ import annotations

import argparse
import asyncio

from network.server import GameServer


def load_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MMO RPG Server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8765)
    return parser.parse_args()


def main() -> None:
    args = load_args()
    server = GameServer(host=args.host, port=args.port)
    print(f"Starting server on {args.host}:{args.port}")
    asyncio.run(server.start())


if __name__ == "__main__":
    main()
