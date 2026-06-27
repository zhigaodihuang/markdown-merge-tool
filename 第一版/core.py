"""Core Markdown merging logic."""

from __future__ import annotations

import re
from pathlib import Path


TOKEN_RE = re.compile(r"(\d+)")


def natural_key(text: str) -> list[tuple[int, object]]:
    parts: list[tuple[int, object]] = []
    for token in TOKEN_RE.split(text):
        if not token:
            continue
        if token.isdigit():
            parts.append((0, int(token)))
        else:
            parts.append((1, token.lower()))
    return parts


def collect_markdown_files(root: Path, output: Path | None = None) -> list[Path]:
    files: list[Path] = []
    output_resolved = output.resolve() if output else None

    for path in root.rglob("*.md"):
        if output_resolved is not None:
            try:
                if path.resolve() == output_resolved:
                    continue
            except FileNotFoundError:
                pass
        if path.is_file():
            files.append(path)

    files.sort(key=lambda p: natural_key(p.relative_to(root).as_posix()))
    return files


def merge_markdown(files: list[Path]) -> str:
    chunks: list[str] = []
    for file_path in files:
        text = file_path.read_text(encoding="utf-8")
        chunks.append(text.rstrip("\n"))
    return "\n\n".join(chunks)

