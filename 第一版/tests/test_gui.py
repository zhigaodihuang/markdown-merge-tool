from __future__ import annotations

import sys
import unittest
from pathlib import Path
import types

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import gui


class GuiLayoutTests(unittest.TestCase):
    def test_merge_result_message_includes_path_and_summary(self) -> None:
        message = gui._merge_result_message(Path("/tmp/merged.md"), "中文 ABC")

        self.assertIn("/tmp/merged.md", message)
        self.assertIn("本次合并共", message)
        self.assertIn("预计阅读时间约", message)

    def test_update_status_line_updates_control_and_page(self) -> None:
        class FakeTextStyle:
            def __init__(self, color=None, size=None, font_family=None):
                self.color = color
                self.size = size
                self.font_family = font_family

        class FakeStatusLine:
            def __init__(self):
                self.value = ""
                self.color = ""
                self.text_style = FakeTextStyle(color=gui.MUTED, size=13, font_family=gui.FONT_STACK)

        class FakePage:
            def __init__(self):
                self.update_calls = 0

            def update(self):
                self.update_calls += 1

        fake_page = FakePage()
        status_line = FakeStatusLine()

        gui._update_status_line(status_line, fake_page, "已保存", color=gui.SUCCESS)

        self.assertEqual(status_line.value, "已保存")
        self.assertEqual(status_line.text_style.color, gui.SUCCESS)
        self.assertEqual(fake_page.update_calls, 1)

    def test_main_layout_height_uses_window_height_when_available(self) -> None:
        class FakeWindow:
            def __init__(self, height):
                self.height = height

        class FakePage:
            def __init__(self, height):
                self.window = FakeWindow(height)

        self.assertEqual(gui._main_layout_height(FakePage(1000)), 870)

    def test_main_layout_height_falls_back_when_window_height_missing(self) -> None:
        class FakeWindow:
            height = None

        class FakePage:
            window = FakeWindow()

        self.assertEqual(gui._main_layout_height(FakePage()), 770)

    def test_choose_files_dialog_converts_selected_paths(self) -> None:
        fake_tk = types.ModuleType("tkinter")

        class FakeRoot:
            def withdraw(self):
                pass

            def attributes(self, *_args, **_kwargs):
                pass

            def destroy(self):
                pass

        fake_tk.Tk = lambda: FakeRoot()
        fake_filedialog = types.ModuleType("tkinter.filedialog")
        fake_filedialog.askopenfilenames = lambda **_kwargs: ("/tmp/a.md", "/tmp/b.md")
        fake_tk.filedialog = fake_filedialog

        original_tkinter = sys.modules.get("tkinter")
        original_filedialog = sys.modules.get("tkinter.filedialog")
        sys.modules["tkinter"] = fake_tk
        sys.modules["tkinter.filedialog"] = fake_filedialog
        try:
            result = gui._choose_files_dialog(title="选择 Markdown 文件")
        finally:
            if original_tkinter is None:
                sys.modules.pop("tkinter", None)
            else:
                sys.modules["tkinter"] = original_tkinter
            if original_filedialog is None:
                sys.modules.pop("tkinter.filedialog", None)
            else:
                sys.modules["tkinter.filedialog"] = original_filedialog

        self.assertEqual([str(path) for path in result], ["/tmp/a.md", "/tmp/b.md"])

    def test_pill_button_falls_back_to_content_when_text_is_unsupported(self) -> None:
        class FakeControl:
            pass

        class FakeRow:
            def __init__(self, controls, **kwargs):
                self.controls = controls
                self.kwargs = kwargs

        class FakeText(FakeControl):
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeIcon(FakeControl):
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeButtonStyle:
            def __init__(self, **kwargs):
                self.kwargs = kwargs

        class FakeRoundedRectangleBorder:
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeFilledButton:
            calls = []

            def __init__(self, **kwargs):
                self.kwargs = kwargs
                FakeFilledButton.calls.append(kwargs)
                if "text" in kwargs:
                    raise TypeError("text unsupported")

        class FakeMainAxisAlignment:
            CENTER = object()

        class FakeCrossAxisAlignment:
            CENTER = object()

        class FakeFT:
            FilledButton = FakeFilledButton
            Row = FakeRow
            Text = FakeText
            Icon = FakeIcon
            ButtonStyle = FakeButtonStyle
            RoundedRectangleBorder = FakeRoundedRectangleBorder
            MainAxisAlignment = FakeMainAxisAlignment
            CrossAxisAlignment = FakeCrossAxisAlignment
            padding = object()
            Alignment = object()

        original_ft = gui.ft
        gui.ft = FakeFT()
        try:
            button = gui._pill_button("测试", None, lambda: None)
        finally:
            gui.ft = original_ft

        self.assertIn("content", button.kwargs)
        self.assertNotIn("text", button.kwargs)
        self.assertIsInstance(button.kwargs["content"], FakeRow)

    def test_min_height_kwargs_uses_height_fallback(self) -> None:
        result = gui._min_height_kwargs(640)

        self.assertEqual(result, {"height": 640})

    def test_build_border_uses_border_classes_when_available(self) -> None:
        class FakeBorderSide:
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeBorder:
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeFT:
            Border = FakeBorder
            BorderSide = FakeBorderSide
            padding = object()
            alignment = object()

        original_ft = gui.ft
        gui.ft = FakeFT()
        try:
            result = gui._build_border(1, "#D2D2D7")
        finally:
            gui.ft = original_ft

        self.assertIsInstance(result, FakeBorder)
        self.assertEqual(result.kwargs["left"].kwargs, {"width": 1, "color": "#D2D2D7"})
        self.assertEqual(result.kwargs["top"].kwargs, {"width": 1, "color": "#D2D2D7"})

    def test_center_alignment_uses_alignment_class_when_available(self) -> None:
        class FakeAlignment:
            def __init__(self, *args, **kwargs):
                self.args = args
                self.kwargs = kwargs

        class FakeAlignmentModule:
            center = object()

        class FakeFT:
            Alignment = FakeAlignment
            alignment = FakeAlignmentModule()

        original_ft = gui.ft
        gui.ft = FakeFT()
        try:
            result = gui._center_alignment()
        finally:
            gui.ft = original_ft

        self.assertIsInstance(result, FakeAlignment)
        self.assertEqual(result.args, (0, 0))

    def test_padding_symmetric_uses_padding_only(self) -> None:
        class FakePadding:
            def __init__(self):
                self.calls = []

            def __call__(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                if kwargs:
                    return kwargs
                return args

        class FakeFT:
            Padding = FakePadding()
            padding = object()

        original_ft = gui.ft
        gui.ft = FakeFT()
        try:
            fake_padding = gui.ft.Padding
            result = gui._padding_symmetric(horizontal=18, vertical=14)
        finally:
            gui.ft = original_ft

        self.assertEqual(
            result,
            {"left": 18, "right": 18, "top": 14, "bottom": 14},
        )
        self.assertEqual(
            fake_padding.calls,
            [(
                (),
                {"left": 18, "top": 14, "right": 18, "bottom": 14},
            )],
        )

    def test_clamp_left_panel_width_respects_minimum_and_maximum(self) -> None:
        self.assertEqual(gui._clamp_left_panel_width(1280, 420, -200), 340)
        self.assertEqual(gui._clamp_left_panel_width(1280, 420, 900), 820)

    def test_clamp_left_panel_width_uses_default_window_size_when_unknown(self) -> None:
        self.assertEqual(gui._clamp_left_panel_width(None, 420, 100), 520)

    def test_apply_left_panel_drag_updates_state_and_page(self) -> None:
        class FakeLeftPanel:
            def __init__(self):
                self.width = 420

        class FakeWindow:
            def __init__(self):
                self.width = 1280

        class FakePage:
            def __init__(self):
                self.window = FakeWindow()
                self.update_calls = 0

            def update(self):
                self.update_calls += 1

        state = {"left_width": 420, "left_panel": FakeLeftPanel()}
        page = FakePage()

        new_width = gui._apply_left_panel_drag(state, page, 50)

        self.assertEqual(new_width, 470)
        self.assertEqual(state["left_width"], 470)
        self.assertEqual(state["left_panel"].width, 470)
        self.assertEqual(page.update_calls, 1)

    def test_split_drag_delta_x_supports_multiple_event_shapes(self) -> None:
        class Vec:
            def __init__(self, x):
                self.x = x

        self.assertEqual(gui._split_drag_delta_x(types.SimpleNamespace(delta_x=12)), 12.0)
        self.assertEqual(gui._split_drag_delta_x(types.SimpleNamespace(primary_delta=Vec(-8))), -8.0)
        self.assertEqual(gui._split_drag_delta_x(types.SimpleNamespace(delta=(5, 2))), 5.0)
        self.assertEqual(gui._split_drag_delta_x(types.SimpleNamespace(delta=Vec(3))), 3.0)
        self.assertEqual(gui._split_drag_delta_x(types.SimpleNamespace()), 0.0)


if __name__ == "__main__":
    unittest.main()
