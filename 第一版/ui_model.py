"""Pure helpers for the Markdown merge GUI."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re
from urllib.parse import unquote, urlparse

from core import collect_markdown_files, merge_markdown, natural_key


_MARKDOWN_LINK_RE = re.compile(r"!\[([^\]]*)\]\([^)]+\)|\[([^\]]+)\]\([^)]+\)")
_MARKDOWN_DECORATION_RE = re.compile(
    r"(?m)^(#{1,6}\s*|>\s*|[-*+]\s+|\d+\.\s+)|[`*_~]"
)
_WORD_RE = re.compile(r"[\u4e00-\u9fff]|[A-Za-z0-9]+(?:[\'-][A-Za-z0-9]+)?")


@dataclass(frozen=True)
class MergeStatistics:
    character_units: int
    cjk_characters: int
    latin_words: int
    estimated_reading_seconds: int

    def format_summary(self) -> str:
        if self.character_units <= 0:
            return "本次合并未识别到可统计文本。"

        reading_text = format_reading_time(self.estimated_reading_seconds)
        return f"本次合并共 {self.character_units} 字，预计阅读时间约{reading_text}。"


def _normalize_markdown_text(text: str) -> str:
    text = _MARKDOWN_LINK_RE.sub(lambda match: match.group(1) or match.group(2) or "", text)
    text = _MARKDOWN_DECORATION_RE.sub("", text)
    return text


def format_reading_time(total_seconds: int) -> str:
    total_seconds = max(0, total_seconds)
    minutes, seconds = divmod(total_seconds, 60)
    if minutes <= 0:
        return f"{seconds}秒"
    if seconds <= 0:
        return f"{minutes}分钟"
    return f"{minutes}分{seconds}秒"


def summarize_merge_text(text: str) -> MergeStatistics:
    normalized = _normalize_markdown_text(text)
    tokens = _WORD_RE.findall(normalized)
    cjk_characters = sum(1 for token in tokens if len(token) == 1 and "\u4e00" <= token <= "\u9fff")
    latin_words = sum(1 for token in tokens if len(token) > 1 or token.isascii())
    character_units = cjk_characters + latin_words
    estimated_reading_seconds = round(cjk_characters / 300 * 60 + latin_words / 200 * 60)
    return MergeStatistics(
        character_units=character_units,
        cjk_characters=cjk_characters,
        latin_words=latin_words,
        estimated_reading_seconds=estimated_reading_seconds,
    )


def parse_drop_paths(data: str) -> list[Path]:
    text = data.strip()
    if not text:
        return []

    parts: list[str] = []
    current: list[str] = []
    in_brace = False
    in_quote = False

    for char in text:
        if char == '"':
            in_quote = not in_quote
            continue
        if char == "{" and not in_quote:
            in_brace = True
            continue
        if char == "}" and not in_quote:
            in_brace = False
            if current:
                parts.append("".join(current))
                current = []
            continue
        if char.isspace() and not in_brace and not in_quote:
            if current:
                parts.append("".join(current))
                current = []
            continue
        current.append(char)

    if current:
        parts.append("".join(current))

    cleaned: list[Path] = []
    for part in parts:
        path_text = part.strip('{}"" \n\r\t')
        if not path_text:
            continue

        if path_text.lower().startswith("file://"):
            parsed = urlparse(path_text)
            path_text = unquote(parsed.path or parsed.netloc)
            if path_text.startswith("/") and len(path_text) >= 3 and path_text[2] == ":":
                path_text = path_text.lstrip("/")

        if len(path_text) >= 2 and path_text[1] == ":":
            path_text = path_text.replace("\\\\", "\\")

        cleaned.append(Path(path_text))

    return cleaned


def expand_input_paths(paths: list[Path], output: Path | None = None) -> list[Path]:
    output_resolved = output.resolve() if output else None
    files: list[Path] = []
    seen: set[Path] = set()

    for path in paths:
        if not path.exists():
            continue

        if path.is_dir():
            candidates = collect_markdown_files(path, output=output)
        elif path.is_file() and path.suffix.lower() == ".md":
            candidates = [path]
        else:
            candidates = []

        for candidate in candidates:
            try:
                resolved = candidate.resolve()
            except FileNotFoundError:
                resolved = candidate.absolute()

            if output_resolved is not None and resolved == output_resolved:
                continue
            if resolved in seen:
                continue

            seen.add(resolved)
            files.append(candidate)

    return files


@dataclass
class MergeWorkspace:
    input_paths: list[Path] = field(default_factory=list)
    output_path: Path | None = None

    def add_inputs(self, paths: list[Path]) -> None:
        for path in paths:
            if path not in self.input_paths:
                self.input_paths.append(path)

    def clear_inputs(self) -> None:
        self.input_paths.clear()

    def remove_input(self, path: Path) -> None:
        self.input_paths = [candidate for candidate in self.input_paths if candidate != path]

    def files(self) -> list[Path]:
        return expand_input_paths(self.input_paths, output=self.output_path)

    def merged_text(self) -> str:
        files = self.files()
        return merge_markdown(files, include_toc=True) if files else ""

    def preview_summary(self) -> str:
        files = self.files()
        if not files:
            return "尚未选择 Markdown 文件或文件夹。"
        return f"已识别 {len(files)} 个 Markdown 文件，点击“合并并保存”即可生成结果。"

    def source_display_items(self) -> list[str]:
        return [path.as_posix() for path in self.input_paths]

    def sorted_files_display_items(self) -> list[str]:
        files = self.files()
        return [path.as_posix() for path in files]

    def has_inputs(self) -> bool:
        return bool(self.input_paths)

    def has_output(self) -> bool:
        return self.output_path is not None

    def output_name(self) -> str:
        return self.output_path.name if self.output_path else "未选择输出路径"

    def input_name(self) -> str:
        if not self.input_paths:
            return "未选择输入内容"
        if len(self.input_paths) == 1:
            return self.input_paths[0].name
        return f"{len(self.input_paths)} 个输入项"

    def natural_display_order(self) -> list[str]:
        return [path.as_posix() for path in sorted(self.files(), key=lambda p: natural_key(p.as_posix()))]
