#!/usr/bin/env python3
"""Cutest Cat Photo Contest — entry program (stdlib only).

Writes the pre-rendered illustration entry.png (shipped in this
repository) to the output directory as /output/entry.png.

The picture was drawn with Pillow at build time and is copied here
byte-for-byte, so the program is fully deterministic and needs no
third-party library at run time.

Before and after the copy the file is verified four ways: its
SHA-256 must match the pinned value recorded below, every PNG
chunk's CRC-32 must check out, the file must end with a proper
IEND chunk, and the dimensions must be exactly 1024x1024 under
the 1 MiB cap. The copy itself is written atomically (temp file
+ fsync + os.replace) and re-validated from disk, so a crash can
never leave a half-written file behind.
"""
import hashlib
import os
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


EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def read_png_bytes(path):
    """Read *path*; reject anything that is not a plausible PNG.

    Checks, in order: the file is readable, it is not empty, it
    fits under the 1 MiB cap, and its first eight bytes are the PNG
    magic. The SHA-256 pin is checked by the caller after the chunk
    walk, so a truncated file fails here with a clear message.
    """
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        raise ValueError("cannot read %s: %s" % (path, exc)) from exc
    if len(data) < 8:
        raise ValueError("file too short to be a PNG: %d bytes" % len(data))
    if data[:8] != PNG_SIGNATURE:
        raise ValueError("bad PNG magic: first bytes are %r" % data[:8])
    if len(data) > MAX_BYTES:
        raise ValueError(
            "over the 1 MiB cap: %d bytes (limit %d)" % (len(data), MAX_BYTES)
        )
    return data


def _check_chunk_crc(data, start, length, ctype):
    """Verify one chunk's CRC-32; return the offset just past it.

    A chunk is: 4-byte big-endian length, 4-byte type, *length*
    bytes of data, 4-byte CRC over type+data. ``start`` points at
    the length field. Raises ValueError on truncation or mismatch.
    """
    header_end = start + 8
    body_end = header_end + length
    chunk_end = body_end + 4
    if chunk_end > len(data):
        raise ValueError(
            "truncated %s chunk at offset %d: needs %d bytes, file has %d"
            % (ctype.decode("latin-1"), start, chunk_end, len(data))
        )
    stored = struct.unpack(">I", data[body_end:chunk_end])[0]
    computed = zlib.crc32(data[start + 4:body_end]) & 0xFFFFFFFF
    if stored != computed:
        raise ValueError(
            "bad CRC-32 in %s chunk at offset %d: stored %08x, computed %08x"
            % (ctype.decode("latin-1"), start, stored, computed)
        )
    return chunk_end


def _parse_ihdr(payload):
    """Decode a 13-byte IHDR payload; return (width, height, depth,
    colour type). Anything else is a malformed header."""
    if len(payload) != 13:
        raise ValueError("IHDR must be 13 bytes, got %d" % len(payload))
    width, height, bit_depth, colour_type = struct.unpack(
        ">IIBB", payload[:10]
    )
    if width <= 0 or height <= 0:
        raise ValueError("IHDR has non-positive size %dx%d" % (width, height))
    return width, height, bit_depth, colour_type


def walk_chunks(data):
    """Walk every chunk after the 8-byte signature.

    Returns (width, height, chunk_names) with chunk types in file
    order. Enforces: exactly one IHDR, first; exactly one IEND,
    last and zero-length; every chunk CRC-32 must match; no
    trailing bytes after IEND and no chunk may overrun EOF.
    """
    offset = 8
    chunk_names = []
    width = height = None
    seen_ihdr = False
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % offset)
        length, ctype = struct.unpack(">I4s", data[offset:offset + 8])
        name = ctype.decode("latin-1")
        if not seen_ihdr and ctype != b"IHDR":
            raise ValueError("first chunk must be IHDR, got %s" % name)
        if seen_ihdr and ctype == b"IHDR":
            raise ValueError("duplicate IHDR chunk at offset %d" % offset)
        chunk_end = _check_chunk_crc(data, offset, length, ctype)
        if ctype == b"IHDR":
            seen_ihdr = True
            width, height, _depth, _colour = _parse_ihdr(
                data[offset + 8:offset + 8 + length]
            )
        if ctype == b"IEND":
            if length != 0:
                raise ValueError("IEND must be zero-length, got %d" % length)
            if chunk_end != len(data):
                raise ValueError(
                    "trailing %d byte(s) after IEND" % (len(data) - chunk_end)
                )
            chunk_names.append(name)
            return width, height, chunk_names
        chunk_names.append(name)
        offset = chunk_end
    raise ValueError("missing IEND chunk: file ends mid-stream")


def validate_png(path):
    """Full gate for one PNG file on disk.

    Returns a dict with width, height, size in bytes, the SHA-256
    hex digest, and the ordered chunk inventory. Raises ValueError
    with a specific reason on the first failed check.
    """
    data = read_png_bytes(path)
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(
            "sha256 mismatch for %s: got %s, expected %s"
            % (path, digest, EXPECTED_SHA256)
        )
    width, height, chunks = walk_chunks(data)
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "expected %dx%d, got %dx%d"
            % (EXPECTED_WIDTH, EXPECTED_HEIGHT, width, height)
        )
    return {
        "width": width,
        "height": height,
        "size": len(data),
        "sha256": digest,
        "chunks": chunks,
    }


def write_atomic(src, dst):
    """Copy *src* to *dst* atomically, then re-verify the copy.

    The bytes are written to a temporary file in the destination
    directory, flushed and fsynced, then moved into place with
    os.replace, so a crash can never leave a half-written
    entry.png behind. Afterwards the copy is validated from disk
    (length + SHA-256 + chunk CRCs + IEND) and compared against
    the source report; any difference raises ValueError.
    """
    data = read_png_bytes(src)
    tmp_path = dst + ".tmp"
    try:
        with open(tmp_path, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, dst)
    except OSError as exc:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise ValueError("failed to write %s: %s" % (dst, exc)) from exc
    report = validate_png(dst)
    if report["size"] != len(data) or report["sha256"] != hashlib.sha256(
        data
    ).hexdigest():
        raise ValueError("copy verification failed: %s differs from %s"
                         % (dst, src))
    return report


def main():
    src = os.path.join(HERE, "entry.png")
    source = validate_png(src)
    print(
        "source OK: %s (%d bytes, %dx%d PNG, %d chunks: %s, sha256 %s)"
        % (
            src,
            source["size"],
            source["width"],
            source["height"],
            len(source["chunks"]),
            ", ".join(source["chunks"]),
            source["sha256"],
        )
    )
    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, "entry.png")
    copied = write_atomic(src, dst)
    print(
        "wrote %s (%d bytes, %dx%d PNG, sha256 %s, gate OK)"
        % (dst, copied["size"], copied["width"], copied["height"],
           copied["sha256"])
    )
    print(
        "summary: entry.png %dx%d, %d bytes, %d PNG chunks, "
        "copy byte-identical to source (sha256 match), cap %d bytes"
        % (
            copied["width"],
            copied["height"],
            copied["size"],
            len(copied["chunks"]),
            MAX_BYTES,
        )
    )


if __name__ == "__main__":
    main()
