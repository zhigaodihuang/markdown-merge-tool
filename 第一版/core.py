"""Core Markdown merging logic."""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path


TOKEN_RE = re.compile(r"(\d+)")
HEADING_RE = re.compile(r"^(#{1,2})\s+(.+?)\s*#*\s*$")
FENCE_RE = re.compile(r"^(```+|~~~+)")
INLINE_LINK_RE = re.compile(r"!\[([^\]]*)\]\([^)]+\)|\[([^\]]+)\]\([^)]+\)")
DECORATION_RE = re.compile(r"[`*_~]")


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


def _normalize_heading_text(text: str) -> str:
    text = INLINE_LINK_RE.sub(lambda match: match.group(1) or match.group(2) or "", text)
    text = DECORATION_RE.sub("", text)
    return text.strip()


def _heading_slug(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).strip().lower()
    normalized = _normalize_heading_text(normalized)
    pieces: list[str] = []
    for char in normalized:
        if char.isalnum() or "\u4e00" <= char <= "\u9fff":
            pieces.append(char)
        else:
            pieces.append(" ")
    slug = re.sub(r"-+", "-", "".join(pieces).strip().replace(" ", "-"))
    return slug.strip("-") or "section"


def _collect_markdown_headings(text: str) -> list[tuple[int, str]]:
    headings: list[tuple[int, str]] = []
    in_fence = False
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        fence_match = FENCE_RE.match(line.lstrip())
        if fence_match:
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        match = HEADING_RE.match(line.lstrip())
        if not match:
            continue

        level = len(match.group(1))
        title = _normalize_heading_text(match.group(2))
        if title:
            headings.append((level, title))
    return headings


def build_markdown_toc(files: list[Path]) -> str:
    lines: list[str] = ["## 目录", ""]
    used_slugs: dict[str, int] = {}
    has_entries = False

    for file_path in files:
        text = file_path.read_text(encoding="utf-8")
        for level, title in _collect_markdown_headings(text):
            slug_base = _heading_slug(title)
            suffix = used_slugs.get(slug_base, 0)
            used_slugs[slug_base] = suffix + 1
            slug = slug_base if suffix == 0 else f"{slug_base}-{suffix}"
            indent = "  " if level == 2 else ""
            lines.append(f"{indent}- [{title}](#{slug})")
            has_entries = True

    if not has_entries:
        return ""

    return "\n".join(lines)


def merge_markdown(files: list[Path], *, include_toc: bool = False) -> str:
    chunks: list[str] = []
    for file_path in files:
        text = file_path.read_text(encoding="utf-8")
        chunks.append(text.rstrip("\n"))
    merged = "\n\n".join(chunks)
    if not include_toc:
        return merged

    toc = build_markdown_toc(files)
    if not toc:
        return merged
    return f"{toc}\n\n{merged}"
