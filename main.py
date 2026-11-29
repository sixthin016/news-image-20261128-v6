#!/usr/bin/env python3
"""Entry point for THE SATURDAY GLOBE v6 (news-image-20261128).

Copies the pre-rendered entry.png into the make.fun output directory
($MAKEFUN_OUTPUT_DIR, falling back to /output) after checking it is a
real 1024x1024 PNG under the 1 MiB cap.

Standard library only. The grader runs this with nothing installed,
so this file must not import Pillow or tools/generate.py: the image
is rendered offline by tools/generate.py (Pillow, dev machine only)
and main.py only copies and checks the committed entry.png.
"""
import hashlib
import os
import shutil
import struct
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "entry.png")
LIMIT = 1024 * 1024
MAGIC = b"\x89PNG\r\n\x1a\n"


def die(message):
    print(f"ERROR: {message}", file=sys.stderr)
    return 1


def check_png(path):
    """Return (width, height, size, sha256) or raise SystemExit."""
    if not os.path.isfile(path):
        raise SystemExit(f"entry.png missing at {path}")
    size = os.path.getsize(path)
    if size == 0:
        raise SystemExit("entry.png is empty")
    if size > LIMIT:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB cap")
    with open(path, "rb") as handle:
        head = handle.read(33)
        handle.seek(0)
        digest = hashlib.sha256(handle.read()).hexdigest()
    if head[:8] != MAGIC:
        raise SystemExit("entry.png has bad PNG magic bytes")
    if head[12:16] != b"IHDR":
        raise SystemExit("entry.png has no IHDR chunk where expected")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.png is {width}x{height}, want 1024x1024")
    return width, height, size, digest


def main():
    try:
        width, height, size, digest = check_png(SRC)
    except SystemExit as exc:
        return die(str(exc))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dest)
    print(f"OK: entry.png {width}x{height}, {size} bytes, "
          f"sha256 {digest} -> {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
