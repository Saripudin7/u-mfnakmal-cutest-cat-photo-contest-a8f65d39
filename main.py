#!/usr/bin/env python3
"""Cutest Cat Photo Contest — entry program (stdlib only).

Writes the pre-rendered illustration entry.png (shipped in this
repository) to the output directory as /output/entry.png.

The picture was drawn with Pillow at build time and is copied here
byte-for-byte, so the program is fully deterministic and needs no
third-party library at run time.

Before and after the copy the file is verified three ways: its SHA-256
must match the pinned value recorded below, every PNG chunk's CRC-32
must check out, and the file must end with a proper IEND chunk.
"""
import hashlib
import os
import shutil
import struct
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT", "/output")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
# SHA-256 of the entry.png shipped in this repository. If the image is
# ever re-rendered, update this pin to the new file's digest.
EXPECTED_SHA256 = (
    "0d8ea19365bd0dcb0a22d3093941258c794b8b0eb029b097821a96303776c86e"
)


def check_png(path):
    """Stdlib-only check: signature, 1024x1024 IHDR, chunk CRCs, IEND."""
    with open(path, "rb") as fh:
        data = fh.read()
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError("over the 1 MiB cap: %d bytes" % len(data))
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError("sha256 mismatch: %s" % digest)
    # Walk every chunk: length + type + data + CRC-32, and require the
    # file to end with a zero-length IEND chunk.
    offset = 8
    seen_ihdr = False
    seen_iend = False
    width = height = None
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % offset)
        length, ctype = struct.unpack(">I4s", data[offset:offset + 8])
        end = offset + 8 + length + 4
        if end > len(data):
            raise ValueError("truncated %s chunk" % ctype.decode("latin-1"))
        stored_crc = struct.unpack(">I", data[end - 4:end])[0]
        actual_crc = zlib.crc32(data[offset + 4:end - 4]) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError("bad CRC in %s chunk" % ctype.decode("latin-1"))
        if ctype == b"IHDR":
            if seen_ihdr or length != 13:
                raise ValueError("bad IHDR chunk")
            seen_ihdr = True
            width, height = struct.unpack(">II", data[offset + 8:offset + 16])
        if ctype == b"IEND":
            if length != 0 or end != len(data):
                raise ValueError("IEND must be the final zero-length chunk")
            seen_iend = True
        offset = end
    if not seen_ihdr or not seen_iend:
        raise ValueError("missing IHDR or IEND chunk")
    if (width, height) != (1024, 1024):
        raise ValueError("expected 1024x1024, got %dx%d" % (width, height))
    return width, height, len(data), digest


def main():
    src = os.path.join(HERE, "entry.png")
    width, height, size, digest = check_png(src)
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, "entry.png")
    shutil.copyfile(src, dst)
    # Verify the copy, not just the source: the bytes on disk must be
    # the exact pinned image.
    width, height, size, digest = check_png(dst)
    print("wrote %s (%d bytes, %dx%d PNG, sha256 %s, gate OK)"
          % (dst, size, width, height, digest))


if __name__ == "__main__":
    main()
