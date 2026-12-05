#!/usr/bin/env python3
"""Publish the pre-rendered front-page PNG for make.fun news-image-20261205.

The artwork itself (entry.png, 1024x1024 RGB) is rendered offline by
draw_frontpage.py and committed to this repo. This publisher is the only
file the grader runs, and it uses nothing but the Python standard library:
no Pillow, no fonts, no network.

It reads entry.png from the directory this script lives in, validates the
PNG byte stream strictly, then copies the bytes unchanged to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png), opened for
writing in place with mode 0644. It creates the output directory if it
does not exist, but never deletes, clears, renames or chmods the output
directory itself.

Exit 0 with a one-line OK summary on success; on any validation or I/O
error it prints ERROR to stderr and exits 1.
"""

import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECT_WIDTH = 1024
EXPECT_HEIGHT = 1024
EXPECT_DEPTH = 8
# Colour type 2 = RGB, 6 = RGBA.
ACCEPT_COLOUR_TYPES = (2, 6)


def fail(message):
    """Print an error to stderr; the caller returns exit code 1."""
    print("ERROR: %s" % message, file=sys.stderr)


def _chunk_crc(chunk_type, chunk_data):
    return zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF


def validate_png(data):
    """Strictly validate a PNG byte stream. Returns (width, height, colour).

    Raises ValueError with a plain message on the first problem found.
    Checks: PNG magic, IHDR first with exactly 13 data bytes, expected
    dimensions, 8-bit depth, RGB/RGBA colour type, zero compression and
    filter methods, interlace 0 or 1, every chunk length in bounds with a
    correct CRC, at least one IDAT, exactly one IEND and nothing after it.
    """
    if len(data) < len(PNG_MAGIC) + 8 + 13 + 12:
        raise ValueError("file too short to be a PNG")
    if data[:8] != PNG_MAGIC:
        raise ValueError("bad PNG magic")

    pos = 8
    first = True
    seen_idat = False
    seen_iend = False
    width = height = colour = None

    while pos < len(data):
        if seen_iend:
            raise ValueError("trailing bytes after IEND")
        if pos + 8 > len(data):
            raise ValueError("truncated chunk header at offset %d" % pos)
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        chunk_type = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            raise ValueError("chunk %r overruns file" % chunk_type)
        chunk_data = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:end])
        if crc != _chunk_crc(chunk_type, chunk_data):
            raise ValueError("bad CRC in chunk %r" % chunk_type)

        if first:
            if chunk_type != b"IHDR":
                raise ValueError("first chunk is not IHDR")
            if length != 13:
                raise ValueError("IHDR length is %d, expected 13" % length)
            (width, height, depth, colour,
             comp, filt, interlace) = struct.unpack(">IIBBBBB", chunk_data)
            if width != EXPECT_WIDTH or height != EXPECT_HEIGHT:
                raise ValueError("dimensions %dx%d, expected %dx%d"
                                 % (width, height,
                                    EXPECT_WIDTH, EXPECT_HEIGHT))
            if depth != EXPECT_DEPTH:
                raise ValueError("bit depth %d, expected 8" % depth)
            if colour not in ACCEPT_COLOUR_TYPES:
                raise ValueError("colour type %d, expected RGB or RGBA"
                                 % colour)
            if comp != 0 or filt != 0:
                raise ValueError("unsupported compression/filter method")
            if interlace not in (0, 1):
                raise ValueError("bad interlace value %d" % interlace)
            first = False
        elif chunk_type == b"IDAT":
            seen_idat = True
        elif chunk_type == b"IEND":
            if length != 0:
                raise ValueError("IEND chunk is not empty")
            if seen_iend:
                raise ValueError("multiple IEND chunks")
            seen_iend = True

        pos = end

    if first:
        raise ValueError("no IHDR chunk found")
    if not seen_idat:
        raise ValueError("no IDAT chunk found")
    if not seen_iend:
        raise ValueError("no IEND chunk found")
    if pos != len(data):
        raise ValueError("trailing bytes after IEND")

    return width, height, colour


def read_source():
    """Read entry.png from the directory this script lives in.

    The script's own file location is used, never a relative path: the
    grader's working directory is /, so a relative path would not resolve.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(script_dir, "entry.png")
    with open(src, "rb") as fh:
        return src, fh.read()


def publish(data, out_dir):
    """Write validated bytes unchanged to <out_dir>/entry.png, mode 0644.

    Creates the output directory if needed. Never deletes, clears, renames
    or chmods the output directory itself; the file is opened for writing
    in place.
    """
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(dst, "wb") as fh:
        fh.write(data)
    os.chmod(dst, 0o644)
    return dst


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        src, data = read_source()
    except OSError as exc:
        fail("cannot read source PNG: %s" % exc)
        return 1
    try:
        width, height, colour = validate_png(data)
    except ValueError as exc:
        fail("invalid PNG %s: %s" % (src, exc))
        return 1
    try:
        dst = publish(data, out_dir)
    except OSError as exc:
        fail("cannot publish to %s: %s" % (out_dir, exc))
        return 1
    print("OK entry.png %dx%d colour=%d %d bytes -> %s"
          % (width, height, colour, len(data), dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
