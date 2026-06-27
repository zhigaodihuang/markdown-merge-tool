from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import core


class CoreTests(unittest.TestCase):
    def test_collects_markdown_files_recursively_in_natural_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "10.md").write_text("ten\n", encoding="utf-8")
            (root / "2.md").write_text("two\n", encoding="utf-8")
            nested = root / "sub"
            nested.mkdir()
            (nested / "1.md").write_text("one\n", encoding="utf-8")

            files = core.collect_markdown_files(root)

            self.assertEqual([p.as_posix() for p in files], [
                (root / "2.md").as_posix(),
                (root / "10.md").as_posix(),
                (nested / "1.md").as_posix(),
            ])

    def test_merges_files_with_two_blank_lines_between_each_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "1.md"
            second = root / "2.md"
            first.write_text("alpha\n", encoding="utf-8")
            second.write_text("beta\n", encoding="utf-8")

            merged = core.merge_markdown([first, second])

            self.assertEqual(merged, "alpha\n\nbeta")

    def test_merge_markdown_can_prepend_toc_from_headings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "1.md"
            second = root / "2.md"
            first.write_text("# Alpha\n\n## Detail\nbody\n", encoding="utf-8")
            second.write_text("## Beta\n\n# Gamma\n", encoding="utf-8")

            merged = core.merge_markdown([first, second], include_toc=True)

            self.assertTrue(
                merged.startswith(
                    "## 目录\n\n  - [Alpha](#alpha)\n    - [Detail](#detail)\n    - [Beta](#beta)\n  - [Gamma](#gamma)\n\n"
                )
            )
            self.assertIn("\n\n# Alpha\n\n## Detail\nbody\n\n## Beta\n\n# Gamma", merged)

    def test_merge_markdown_toc_skips_headings_inside_code_blocks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "1.md"
            first.write_text(
                "# Visible\n\n```md\n## Hidden\n```\n\n## Also Visible\n",
                encoding="utf-8",
            )

            merged = core.merge_markdown([first], include_toc=True)

            self.assertIn("- [Visible](#visible)", merged)
            self.assertIn("- [Also Visible](#also-visible)", merged)
            self.assertNotIn("Hidden", merged.split("\n\n", 1)[0])

    def test_merge_markdown_toc_deduplicates_anchor_slugs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / "1.md"
            second = root / "2.md"
            first.write_text("# Title\n", encoding="utf-8")
            second.write_text("# Title\n", encoding="utf-8")

            merged = core.merge_markdown([first, second], include_toc=True)

            self.assertIn("- [Title](#title)", merged)
            self.assertIn("- [Title](#title-1)", merged)


if __name__ == "__main__":
    unittest.main()
