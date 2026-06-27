from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import ui_model


class UiModelTests(unittest.TestCase):
    def test_summarize_merge_text_counts_mixed_content(self) -> None:
        text = "# 标题\n中文 ABC 12\n[链接](https://example.com) and `code`"

        stats = ui_model.summarize_merge_text(text)

        self.assertEqual(stats.cjk_characters, 6)
        self.assertEqual(stats.latin_words, 4)
        self.assertEqual(stats.character_units, 10)
        self.assertEqual(stats.estimated_reading_seconds, 2)
        self.assertEqual(stats.format_summary(), "本次合并共 10 字，预计阅读时间约2秒。")

    def test_parse_drop_paths_strips_wrapping_characters(self) -> None:
        parsed = ui_model.parse_drop_paths('{"C:\\\\temp\\\\a b.md"}')

        self.assertEqual([str(path) for path in parsed], [r"C:\temp\a b.md"])

    def test_parse_drop_paths_handles_file_uri_and_multiple_items(self) -> None:
        parsed = ui_model.parse_drop_paths(
            '\n"file:///C:/temp/test.md" {"C:\\\\temp\\\\other.md"}\r\n'
        )

        self.assertEqual([str(path) for path in parsed], [
            "C:/temp/test.md",
            r"C:\temp\other.md",
        ])

    def test_expand_input_paths_recursively_scans_directory_and_skips_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "10.md").write_text("ten\n", encoding="utf-8")
            (root / "2.md").write_text("two\n", encoding="utf-8")
            nested = root / "sub"
            nested.mkdir()
            (nested / "1.md").write_text("one\n", encoding="utf-8")
            output = root / "merged.md"
            output.write_text("keep me out\n", encoding="utf-8")

            files = ui_model.expand_input_paths([root], output=output)

            self.assertEqual(
                [path.relative_to(root).as_posix() for path in files],
                ["2.md", "10.md", "sub/1.md"],
            )


if __name__ == "__main__":
    unittest.main()
