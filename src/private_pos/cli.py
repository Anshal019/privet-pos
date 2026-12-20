"""Local foundation service entry point."""
import argparse
import sys
from getpass import getpass
from pathlib import Path

import uvicorn

from private_pos.app import create_app


def main():
    parser = argparse.ArgumentParser(description="Private POS local host")
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--key-stdin", action="store_true",
                        help="Read a hexadecimal key from a private input pipe")
    args = parser.parse_args()
    try:
        value = sys.stdin.readline().strip() if args.key_stdin else getpass(
            "Database key (64 hexadecimal characters): ")
        key = bytes.fromhex(value)
        if len(key) != 32:
            raise ValueError()
    except ValueError:
        parser.error("Enter a 32-byte hexadecimal database key")
    uvicorn.run(create_app(args.database, key), host="127.0.0.1",
                port=args.port, access_log=False, proxy_headers=False)


if __name__ == "__main__":
    main()
