#!/usr/bin/env python3
"""Cutest Cat Photo Contest — entry program (stdlib only).

Writes the pre-rendered illustration entry.png (shipped in this
repository) to the output directory as /output/entry.png.

The picture was drawn with Pillow at build time and is copied here
byte-for-byte, so the program is fully deterministic and needs no
third-party library at run time.
"""
import os
import shutil
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT", "/output")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def check_png(path):
    """Stdlib-only check: valid PNG signature and 1024x1024 IHDR."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    assert head[:8] == PNG_SIGNATURE, "not a PNG file"
    assert head[12:16] == b"IHDR", "missing IHDR chunk"
    width, height = struct.unpack(">II", head[16:24])
    assert (width, height) == (1024, 1024), \
        "expected 1024x1024, got %dx%d" % (width, height)
    size = os.path.getsize(path)
    assert size <= MAX_BYTES, "over the 1 MiB cap: %d bytes" % size
    return width, height, size


def main():
    src = os.path.join(HERE, "entry.png")
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, "entry.png")
    shutil.copyfile(src, dst)
    width, height, size = check_png(dst)
    print("wrote", dst, size, "bytes, %dx%d PNG, gate OK"
          % (width, height))


if __name__ == "__main__":
    main()
