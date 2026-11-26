"""Validate the one-line epitaph entry and write it to /output/entry.txt.

Entry: the funniest epitaph, one line, at most 150 characters.
Validation: exactly one line, 1-150 characters, no control characters.
"""

import hashlib
import sys
from pathlib import Path

ENTRY_FILE = Path(__file__).resolve().parent / "entry.txt"
OUTPUT_FILE = Path("/output/entry.txt")
MAX_CHARS = 150


def main() -> int:
    raw = ENTRY_FILE.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        print("error: entry file starts with a byte-order mark (BOM)", file=sys.stderr)
        return 1
    text = raw.decode("utf-8")
    entry = text.rstrip("\n")
    if entry != entry.strip():
        print("error: entry has leading or trailing whitespace", file=sys.stderr)
        return 1
    if "\n" in entry or "\r" in entry:
        print("error: entry must be exactly one line", file=sys.stderr)
        return 1
    if not entry:
        print("error: entry is empty", file=sys.stderr)
        return 1
    if len(entry) > MAX_CHARS:
        print(f"error: entry is {len(entry)} chars, max {MAX_CHARS}", file=sys.stderr)
        return 1
    if any(ord(ch) < 32 and ch not in ("\t",) for ch in entry):
        print("error: entry contains control characters", file=sys.stderr)
        return 1
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_bytes(raw.rstrip(b"\n"))
    # Byte-level round-trip check: the written output must hash identically
    # to the source entry file, so an encoding/newline translation is caught
    # even when the in-memory strings look the same.
    out_digest = hashlib.sha256(OUTPUT_FILE.read_bytes()).hexdigest()
    src_digest = hashlib.sha256(raw.rstrip(b"\n")).hexdigest()
    if out_digest != src_digest:
        print("error: output digest does not match entry file digest", file=sys.stderr)
        return 1
    digest = out_digest
    print(f"entry: {entry}")
    print(f"chars: {len(entry)}")
    print(f"sha256: {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
