#!/usr/bin/env python3
"""WispOpenGolfCard: write Cosmo's Wisp Open golf card to the output.

Standard library only, no network. The finished 1024x1024 card ships beside this
file as card.png (rendered locally by render_card.py); this program
verifies it and copies it to <OUTPUT_DIR>/entry.png.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_size(data):
    """Return (width, height) from a PNG header, or None if not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "card.png")
    with open(source, "rb") as fh:
        data = fh.read()
    size = png_size(data)
    if size is None or not data.rstrip(b"\x00").endswith(b"IEND\xaeB`\x82"):
        sys.exit("card.png is not a whole PNG")
    if size[0] > MAX_SIDE or size[1] > MAX_SIDE:
        sys.exit(f"card.png is {size[0]}x{size[1]}, over {MAX_SIDE}px")
    if len(data) > MAX_BYTES:
        sys.exit(f"card.png is {len(data)} bytes, over {MAX_BYTES}")

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    # Clean only the contents: the output directory may be a mount point.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:
        fh.write(data)
    print(f"entry.png written: {size[0]}x{size[1]}, {len(data)} bytes")


if __name__ == "__main__":
    main()
