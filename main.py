#!/usr/bin/env python3
"""Planet Earth v2.0 Patch Notes — make.fun bounty entry.

A tiny Python 3 (stdlib-only) program that writes one patch-note line for
Planet Earth v2.0 to /output/entry.txt, or to a path given with --output.
It writes exactly the line and nothing else: no trailing newline.
"""

import argparse
import sys
import tempfile
from pathlib import Path

ENTRY = "Fixed: Mondays now ship with a progress bar. Known issue: it stays at 99% until Friday."

DEFAULT_OUTPUT = Path("/output/entry.txt")


def validate(line: str) -> None:
    """Enforce the bounty gate: one line, 1-180 chars, valid UTF-8, non-blank."""
    if not isinstance(line, str):
        raise ValueError("entry must be a string")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line (no newlines)")
    if not 1 <= len(line) <= 180:
        raise ValueError(f"entry must be 1-180 characters, got {len(line)}")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    line.encode("utf-8")  # raises UnicodeEncodeError when the text is not UTF-8


def entry_bytes(line: str) -> bytes:
    """Return the validated entry as UTF-8 bytes."""
    validate(line)
    return line.encode("utf-8")


def write_entry(line: str, output: Path) -> Path:
    """Write exactly the entry bytes to output (no trailing newline)."""
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(entry_bytes(line))
    return output


def self_test() -> int:
    """Round-trip the entry through a temp dir and check bytes and length."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "entry.txt"
        write_entry(ENTRY, out)
        data = out.read_bytes()
        if data != entry_bytes(ENTRY):
            print("FAIL: output bytes differ from entry", file=sys.stderr)
            return 1
        if not 1 <= len(data.decode("utf-8")) <= 180:
            print("FAIL: length out of range", file=sys.stderr)
            return 1
        if data.endswith(b"\n"):
            print("FAIL: output ends with a newline", file=sys.stderr)
            return 1
    print("PASS")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """CLI: --output, --self-test, --verify-only."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="output path (default: /output/entry.txt)")
    parser.add_argument("--self-test", action="store_true",
                        help="write to a temp dir, re-read and verify, then print PASS")
    parser.add_argument("--verify-only", action="store_true",
                        help="validate the entry without writing anything")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.self_test:
            return self_test()
        validate(ENTRY)
        if args.verify_only:
            print(f"entry valid: {len(ENTRY)} chars")
            return 0
        write_entry(ENTRY, args.output)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {len(ENTRY)} chars to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
