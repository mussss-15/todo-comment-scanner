#!/usr/bin/env python3
"""Scan source trees for TODO, FIXME, HACK, and NOTE comments."""

import argparse
import re
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build", "target"}
DEFAULT_TAGS = ["TODO", "FIXME", "HACK", "NOTE", "XXX"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scan files under a directory for TODO/FIXME/HACK/NOTE tags."
    )
    parser.add_argument("directory", nargs="?", default=".", help="Directory to scan (default: .).")
    parser.add_argument("--tags", default=",".join(DEFAULT_TAGS), help="Comma-separated tags to match.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    pattern = re.compile(r"\b(" + "|".join(re.escape(t) for t in tags) + r")\b[:\s]*(.*)")
    root = Path(args.directory)
    total = 0

    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for lineno, line in enumerate(text.splitlines(), 1):
            m = pattern.search(line)
            if m:
                print(f"{path}:{lineno} [{m.group(1)}] {m.group(2).strip()}")
                total += 1
    print(f"\nFound {total} annotation(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
