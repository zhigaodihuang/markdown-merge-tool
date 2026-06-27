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


if __name__ == "__main__":
    unittest.main()
