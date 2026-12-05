#!/usr/bin/env python3
"""news-image-20261204 entrypoint (Python 3.13, standard library only).

The entry is a front page that sums up Friday 4 December 2026 in one
image. The picture itself is drawn by generate.py (Pillow, run at build
time) and shipped beside this file as entry.png; this program only copies
it to the grader's output directory, so the run is deterministic and
needs no network. It never removes the output directory itself, only
writes entry.png inside it.

Local run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    size = os.path.getsize(dst)
    # PNG header check: width and height from the IHDR chunk, so a bad
    # file fails loudly here instead of silently passing the gate.
    with open(dst, "rb") as fh:
        head = fh.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is not a PNG"
    width = int.from_bytes(head[16:20], "big")
    height = int.from_bytes(head[20:24], "big")
    print(f"copied entry.png ({size} bytes, {width}x{height}) to {dst}")
    if size > 1048576 or (width, height) != (1024, 1024):
        raise SystemExit("entry.png is past the gate limits (1 MiB, 1024x1024)")


if __name__ == "__main__":
    main()
