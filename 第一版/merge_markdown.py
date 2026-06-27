#!/usr/bin/env python3
"""CLI entry point for the Markdown merge tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from core import collect_markdown_files, merge_markdown
else:
    from .core import collect_markdown_files, merge_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Recursively merge Markdown files into one output file."
    )
    parser.add_argument("input_dir", help="Root directory to scan for .md files.")
    parser.add_argument("-o", "--output", required=True, help="Output Markdown file.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    input_dir = Path(args.input_dir).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()

    if not input_dir.exists():
        raise SystemExit(f"Input directory does not exist: {input_dir}")
    if not input_dir.is_dir():
        raise SystemExit(f"Input path is not a directory: {input_dir}")

    files = collect_markdown_files(input_dir, output=output)
    merged = merge_markdown(files)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(merged, encoding="utf-8")
    print(f"Merged {len(files)} Markdown files into {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
