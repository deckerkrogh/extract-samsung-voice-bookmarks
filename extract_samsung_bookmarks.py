#!/usr/bin/env python3
"""Extract bookmarks from Samsung Voice Recorder m4a files."""

import struct
import sys
import json
from pathlib import Path

MARKER = b'bkmk'
SLOT_SIZE = 612          # 4 (marker) + 4 (timestamp ms) + 604 (utf-16be name)
NAME_OFFSET = 8          # bytes into slot where name begins
NAME_SIZE = 604          # bytes reserved for name


def ms_to_timestamp(ms: int) -> str:
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1_000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def extract_bookmarks(path: Path) -> list[dict]:
    data = path.read_bytes()
    bookmarks = []
    pos = 0
    while True:
        idx = data.find(MARKER, pos)
        if idx == -1:
            break
        slot = data[idx: idx + SLOT_SIZE]
        if len(slot) < NAME_OFFSET:
            pos = idx + 1
            continue
        timestamp_ms = struct.unpack_from(">I", slot, 4)[0]
        raw_name = slot[NAME_OFFSET: NAME_OFFSET + NAME_SIZE]
        # decode null-terminated utf-16-be
        name = raw_name.decode("utf-16-be", errors="replace")
        name = name.split("\x00", 1)[0]
        if timestamp_ms != 0:
            bookmarks.append({
                "name": name,
                "timestamp_ms": timestamp_ms,
                "timestamp": ms_to_timestamp(timestamp_ms),
            })
        pos = idx + SLOT_SIZE  # slots are fixed-size, skip ahead
    return bookmarks


def main():
    paths = [Path(p) for p in sys.argv[1:]] if len(sys.argv) > 1 else sorted(Path(".").glob("*.m4a"))
    if not paths:
        print("Usage: extract_bookmarks.py <file.m4a> [...]", file=sys.stderr)
        sys.exit(1)
    results = {}
    for path in paths:
        bms = extract_bookmarks(path)
        results[path.name] = bms
        print(f"\n{path.name} — {len(bms)} bookmark(s)")
        for bm in bms:
            print(f"  [{bm['timestamp']}]  {bm['name']}")
    if len(paths) > 1:
        out = Path("bookmarks.json")
        out.write_text(json.dumps(results, indent=2, ensure_ascii=False))
        print(f"\nWrote {out}")


if __name__ == "__main__":
    main()
