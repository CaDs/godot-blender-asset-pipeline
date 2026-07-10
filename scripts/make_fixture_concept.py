#!/usr/bin/env python3
"""Write a deterministic PNG concept used by the mechanical smoke experiment."""

import math
import struct
import sys
import zlib
from pathlib import Path


def main() -> None:
    target = Path(sys.argv[1]).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    size = 256
    rows = bytearray()
    for y in range(size):
        rows.append(0)
        v = 1.0 - y / (size - 1)
        for x in range(size):
            u = x / (size - 1)
            dx, dy = u - 0.5, v - 0.54
            value = 62
            if dx * dx + dy * dy < 0.18 * 0.18 and v > 0.47:
                value = 205
            for wave in (0.30, 0.38, 0.46):
                if abs(v - wave - math.sin(u * 18.0 + wave * 9.0) * 0.012) < 0.014:
                    value = 178
            left = 0.22 + (v - 0.18) * 0.16
            right = 0.78 - (v - 0.18) * 0.16
            if 0.15 < v < 0.86 and (abs(u - left) < 0.012 or abs(u - right) < 0.012):
                value = 228
            shade = int(12 * (u - 0.5) + 8 * (v - 0.5))
            value = max(0, min(255, value + shade))
            rows.extend((value, value, value))

    def chunk(kind: bytes, body: bytes) -> bytes:
        checksum = zlib.crc32(kind + body) & 0xFFFFFFFF
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", checksum)

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
    png += chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b"")
    target.write_bytes(png)
    print(target)


if __name__ == "__main__":
    main()
