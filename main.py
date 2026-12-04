#!/usr/bin/env python3
"""FIRST NOTE — Detail Passport presentation (make.fun entry).

Copies the pre-rendered passport image (entry.png, next to this file)
to $MAKEFUN_OUTPUT_DIR/entry.png. Standard library only, no network,
no randomness: two runs write identical bytes.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(data: bytes) -> tuple[int, int]:
    """Read width/height from the PNG IHDR chunk (stdlib only)."""
    if len(data) < 33 or not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("not a PNG image")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main() -> int:
    src = os.path.join(HERE, "entry.png")
    if not os.path.isfile(src):
        print(f"error: {src} not found", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")

    shutil.copyfile(src, dst)

    with open(dst, "rb") as fh:
        data = fh.read()
    try:
        width, height = png_dimensions(data)
    except ValueError:
        print("error: entry.png is not a PNG image", file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"error: entry.png is {width}x{height}, over the "
              f"{MAX_SIDE}x{MAX_SIDE} limit", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over the "
              f"{MAX_BYTES} byte limit", file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    print(f"entry.png: {width}x{height}, {len(data)} bytes")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
