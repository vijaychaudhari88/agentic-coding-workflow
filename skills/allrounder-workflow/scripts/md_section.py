#!/usr/bin/env python3
"""Heading-scoped Markdown section reader (token-economy alternative to reading whole docs)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def extract_section(text: str, heading_query: str) -> str | None:
    """Return the matching Markdown heading and its body until next heading of >= level."""
    lines = text.splitlines()
    q = heading_query.strip().lstrip("#").strip().lower()
    start_idx = None
    start_level = 0
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if not m:
            continue
        lvl = len(m.group(1))
        title = m.group(2).strip().lower()
        if start_idx is None:
            if q in title:
                start_idx = idx
                start_level = lvl
        elif lvl <= start_level:
            return "\n".join(lines[start_idx:idx]).rstrip()
    if start_idx is not None:
        return "\n".join(lines[start_idx:]).rstrip()
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read a single Markdown heading section cleanly.")
    parser.add_argument("file", type=Path)
    parser.add_argument("heading", help="Substring of heading to extract")
    args = parser.parse_args(argv)
    out = extract_section(args.file.read_text(encoding="utf-8"), args.heading)
    if out is None:
        print(f"Section not found: {args.heading}", file=sys.stderr)
        return 1
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
