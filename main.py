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
    print(f"copied entry.png ({size} bytes) to {dst}")
    if size > 1048576:
        raise SystemExit("entry.png is over the 1 MiB gate limit")


if __name__ == "__main__":
    main()
