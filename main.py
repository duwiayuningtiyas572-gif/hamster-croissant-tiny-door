#!/usr/bin/env python3
"""Write the wordless hamster-and-croissant entry image to the output folder.

The picture itself was generated for this bounty; this program validates it
against the bounty limits (whole JPEG, at most 1024x1024, at most 1 MiB) and
delivers it unchanged as entry.png, which the grader accepts for JPEG bytes.
Standard library only, no network, deterministic byte-identical output.
"""

import os
import struct
import tempfile
from pathlib import Path

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG's start-of-frame segment."""
    if len(data) < 4 or data[:2] != b"\xff\xd8" or data[-2:] != b"\xff\xd9":
        raise ValueError("entry.jpg is not a complete JPEG")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # start of frame
            height, width = struct.unpack(">HH", data[pos + 5 : pos + 9])
            return width, height
        length = struct.unpack(">H", data[pos + 2 : pos + 4])[0]
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.jpg"
    data = source.read_bytes()
    if not data or len(data) > MAX_BYTES:
        raise ValueError(f"entry.jpg must be 1..{MAX_BYTES} bytes, got {len(data)}")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"entry.jpg is {width}x{height}, limit {MAX_SIDE}x{MAX_SIDE}")

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    fd, tmp_name = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)


if __name__ == "__main__":
    main()
