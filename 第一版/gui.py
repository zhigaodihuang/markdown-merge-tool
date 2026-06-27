"""Flet desktop UI for the Markdown merge tool."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from core import merge_markdown
from ui_model import MergeWorkspace, summarize_merge_text

try:  # pragma: no cover - optional dependency in the local environment
    import flet as ft
except Exception:  # pragma: no cover - import availability depends on install
    ft = None


APP_BG = "#F5F5F7"
CARD_BG = "#FFFFFF"
CARD_ALT = "#FBFBFD"
BORDER = "#D2D2D7"
BORDER_SOFT = "#E5E5EA"
ACCENT = "#0071E3"
TEXT = "#1D1D1F"
MUTED = "#86868B"
MUTED_LIGHT = "#A1A1A6"
SUCCESS = "#0A7D38"
FONT_STACK = "SF Pro Display"


def _build_padding(*, left: int = 0, top: int = 0, right: int = 0, bottom: int = 0):
    padding_cls = getattr(ft, "Padding", None)
    if padding_cls is not None:
        for factory in (
            lambda: padding_cls(left=left, top=top, right=right, bottom=bottom),
            lambda: padding_cls(left, top, right, bottom),
        ):
            try:
                return factory()
            except Exception:
                continue

    padding_mod = getattr(ft, "padding", None)
    if padding_mod is not None:
        for factory in (
            lambda: padding_mod.all(max(left, top, right, bottom)),
            lambda: padding_mod.symmetric(horizontal=max(left, right), vertical=max(top, bottom)),
        ):
            try:
                return factory()
            except Exception:
                continue

    return (left, top, right, bottom)


def _build_border(width: int = 1, color: str | None = None):
    border_cls = getattr(ft, "Border", None)
    border_side_cls = getattr(ft, "BorderSide", None)
    if border_cls is not None:
        side = None
        if border_side_cls is not None:
            for factory in (
                lambda: border_side_cls(width=width, color=color),
                lambda: border_side_cls(width, color),
                lambda: border_side_cls(width=width),
                lambda: border_side_cls(width),
            ):
                try:
                    side = factory()
                    break
                except Exception:
                    continue
        if side is not None:
            for factory in (
                lambda: border_cls(left=side, top=side, right=side, bottom=side),
                lambda: border_cls(side, side, side, side),
            ):
                try:
                    return factory()
                except Exception:
                    continue

    border_mod = getattr(ft, "border", None)
    if border_mod is not None:
        for factory in (
            lambda: border_mod.all(width=width, color=color),
            lambda: border_mod.all(width, color),
            lambda: border_mod.all(width),
        ):
            try:
                return factory()
            except Exception:
                continue

    return {"width": width, "color": color}


def _min_height_kwargs(min_height: int | None) -> dict[str, object]:
    if min_height is None:
        return {}
    return {"height": min_height}


def _center_alignment():
    alignment_cls = getattr(ft, "Alignment", None)
    if alignment_cls is not None:
        for factory in (
            lambda: alignment_cls(0, 0),
            lambda: alignment_cls(x=0, y=0),
        ):
            try:
                return factory()
            except Exception:
                continue

    alignment_mod = getattr(ft, "alignment", None)
    if alignment_mod is not None:
        for attr in ("center", "Alignment"):
            value = getattr(alignment_mod, attr, None)
            if value is not None:
                return value

    return (0, 0)


def _padding_symmetric(horizontal: int = 0, vertical: int = 0):
    return _build_padding(left=horizontal, top=vertical, right=horizontal, bottom=vertical)


def _run_tk_dialog(dialog_fn: Callable[..., object], *args, **kwargs):
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception:
        return None

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        return dialog_fn(filedialog, root, *args, **kwargs)
    finally:
        root.destroy()


def _choose_directory_dialog(*, title: str) -> Path | None:
    result = _run_tk_dialog(lambda filedialog, root: filedialog.askdirectory(parent=root, title=title))
    if not result:
        return None
    return Path(result)


def _choose_files_dialog(*, title: str) -> list[Path]:
    result = _run_tk_dialog(
        lambda filedialog, root: filedialog.askopenfilenames(
            parent=root,
            title=title,
            filetypes=[("Markdown files", "*.md *.markdown"), ("All files", "*.*")],
        )
    )
    if not result:
        return []
    return [Path(path) for path in result]


def _choose_save_dialog(*, title: str, default_name: str) -> Path | None:
    result = _run_tk_dialog(
        lambda filedialog, root: filedialog.asksaveasfilename(
            parent=root,
            title=title,
            initialfile=default_name,
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("All files", "*.*")],
        )
    )
    if not result:
        return None
    return Path(result)


def _show_snack(page: "ft.Page", message: str, *, color: str = TEXT) -> None:
    page.snack_bar = ft.SnackBar(
        content=ft.Text(message, color="#FFFFFF", font_family=FONT_STACK, size=13),
        bgcolor=color,
    )
    page.snack_bar.open = True
    page.update()


def _merge_result_message(output_path: Path, merged_text: str) -> str:
    stats = summarize_merge_text(merged_text)
    return f"已保存到 {output_path.as_posix()}；{stats.format_summary()}"


def _update_status_line(status_line, page: "ft.Page", message: str, *, color: str = TEXT) -> None:
    if status_line is None:
        return
    status_line.value = message
    text_style = getattr(status_line, "text_style", None)
    if text_style is not None:
        size = getattr(text_style, "size", 13)
        font_family = getattr(text_style, "font_family", FONT_STACK)
        if ft is not None and hasattr(ft, "TextStyle"):
            status_line.text_style = ft.TextStyle(color=color, size=size, font_family=font_family)
        else:
            text_style.color = color
    else:
        status_line.color = color
    page.update()


def _pill_button(
    label: str,
    icon: "ft.IconData | None",
    on_click,
    *,
    bg_color: str = ACCENT,
    fg_color: str = "#FFFFFF",
) -> "ft.FilledButton":
    style = ft.ButtonStyle(
        shape=ft.RoundedRectangleBorder(radius=999),
        bgcolor=bg_color,
        color=fg_color,
        padding=_padding_symmetric(horizontal=18, vertical=14),
    )

    try:
        return ft.FilledButton(
            text=label,
            icon=icon,
            on_click=on_click,
            style=style,
        )
    except TypeError:
        content_children: list[ft.Control] = []
        if icon is not None:
            content_children.append(ft.Icon(icon, color=fg_color, size=18))
        content_children.append(ft.Text(label, color=fg_color, size=14, font_family=FONT_STACK))
        return ft.FilledButton(
            content=ft.Row(
                content_children,
                spacing=8,
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                tight=True,
            ),
            on_click=on_click,
            style=style,
        )


def _file_rows(paths: list[Path]) -> list["ft.Control"]:
    rows: list[ft.Control] = []
    for path in paths:
        rows.append(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.DESCRIPTION_OUTLINED, color=MUTED, size=18),
                        ft.Text(path.as_posix(), color=TEXT, size=12, font_family=FONT_STACK),
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=_padding_symmetric(horizontal=12, vertical=10),
                border_radius=14,
                bgcolor=CARD_ALT,
                border=_build_border(1, BORDER_SOFT),
            )
        )
    return rows


def _drop_card_content() -> "ft.Control":
    return ft.Container(
        content=ft.Column(
            [
                ft.Icon(ft.Icons.UPLOAD_FILE, color=ACCENT, size=42),
                ft.Text(
                    "点击按钮选择 Markdown 文件或文件夹",
                    color=TEXT,
                    size=18,
                    weight=ft.FontWeight.W_700,
                    font_family=FONT_STACK,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "支持选择文件夹，或直接选择多个 Markdown 文件。",
                    color=MUTED,
                    size=13,
                    font_family=FONT_STACK,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
            tight=True,
        ),
        alignment=_center_alignment(),
        expand=True,
    )


def _make_card(
    content: "ft.Control",
    *,
    expand: bool = False,
    min_height: int | None = None,
    padding: int = 22,
) -> "ft.Container":
    return ft.Container(
        content=content,
        expand=expand,
        padding=padding,
        border_radius=26,
        bgcolor=CARD_BG,
        border=_build_border(1, BORDER),
        shadow=ft.BoxShadow(
            spread_radius=0,
            blur_radius=18,
            color="#14000000",
            offset=ft.Offset(0, 8),
        ),
        **_min_height_kwargs(min_height),
    )


def _build_hint_panel(title: str, body: str) -> "ft.Container":
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    title,
                    color=TEXT,
                    size=24,
                    weight=ft.FontWeight.W_700,
                    font_family=FONT_STACK,
                ),
                ft.Text(
                    body,
                    color=MUTED,
                    size=14,
                    font_family=FONT_STACK,
                    max_lines=4,
                ),
            ],
            spacing=8,
        ),
        padding=_build_padding(bottom=6),
    )


def _set_default_output(workspace: MergeWorkspace, source: Path) -> None:
    if workspace.output_path is not None:
        return

    base = source if source.is_dir() else source.parent
    workspace.output_path = base / "merged.md"


def _clamp_left_panel_width(page_width: float | None, current_width: float, delta_x: float) -> float:
    window_width = page_width or 1280
    min_left = 340
    max_left = max(min_left, window_width - 460)
    return max(min_left, min(max_left, current_width + delta_x))


def _apply_left_panel_drag(layout_state: dict[str, object], page: "ft.Page", delta_x: float) -> float:
    current_width = float(layout_state.get("left_width", 420))
    new_width = _clamp_left_panel_width(page.window.width, current_width, delta_x)
    layout_state["left_width"] = new_width

    left_panel = layout_state.get("left_panel")
    if left_panel is not None:
        left_panel.width = new_width

    page.update()
    return new_width


def _split_drag_delta_x(event) -> float:
    for attr in ("delta_x", "primary_delta"):
        value = getattr(event, attr, None)
        if isinstance(value, (int, float)):
            return float(value)
        if value is not None and hasattr(value, "x"):
            return float(value.x)
        if isinstance(value, (tuple, list)) and value:
            first = value[0]
            if isinstance(first, (int, float)):
                return float(first)

    value = getattr(event, "delta", None)
    if isinstance(value, (int, float)):
        return float(value)
    if value is not None and hasattr(value, "x"):
        return float(value.x)
    if isinstance(value, (tuple, list)) and value:
        first = value[0]
        if isinstance(first, (int, float)):
            return float(first)

    return 0.0


def _main_layout_height(page: "ft.Page") -> int:
    window_height = page.window.height or 0
    if window_height <= 0:
        window_height = 900
    return max(640, window_height - 130)


def run() -> None:
    if ft is None:
        raise RuntimeError(
            "Flet is not installed. Run `pip install -r requirements.txt` before starting the GUI."
        )

    workspace = MergeWorkspace()
    pending_merge = {"value": False}
    page_ref: dict[str, ft.Page] = {}
    layout_state: dict[str, object] = {"left_width": 420, "left_panel": None}
    source_rows = None
    selected_count = None
    source_hint = None
    output_field = None
    output_label = None
    file_count = None
    preview_status = None
    preview_box = None
    status_line = None

    def set_status(message: str, *, color: str = TEXT) -> None:
        _update_status_line(status_line, page_ref["page"], message, color=color)

    def sync_ui() -> None:
        if (
            source_rows is None
            or selected_count is None
            or source_hint is None
            or output_field is None
            or output_label is None
            or file_count is None
            or preview_status is None
            or preview_box is None
        ):
            return

        files = workspace.files()
        source_rows.controls = _file_rows(workspace.input_paths) or [
            ft.Text("还没有添加任何输入。", color=MUTED, size=13, font_family=FONT_STACK)
        ]
        file_count.value = f"{len(files)} 个文件"
        source_hint.value = workspace.preview_summary()
        output_field.value = workspace.output_path.as_posix() if workspace.output_path else ""
        output_label.value = workspace.output_name()
        preview_box.value = workspace.merged_text()
        preview_status.value = workspace.preview_summary()
        selected_count.value = f"已添加 {len(workspace.input_paths)} 个输入项"
        page_ref["page"].update()

    def ensure_output_path() -> None:
        if workspace.output_path is None and workspace.input_paths:
            _set_default_output(workspace, workspace.input_paths[0])

    def update_from_paths(paths: list[Path]) -> None:
        if not paths:
            set_status("没有找到可用的路径。", color="#8A8A8E")
            _show_snack(page_ref["page"], "没有找到可用的路径。", color="#8A8A8E")
            return

        workspace.add_inputs(paths)
        ensure_output_path()
        sync_ui()

    def merge_current_selection() -> None:
        files = workspace.files()
        if not files:
            set_status("请先添加 Markdown 文件或文件夹。", color="#B42318")
            _show_snack(page_ref["page"], "请先添加 Markdown 文件或文件夹。", color="#B42318")
            return

        if workspace.output_path is None:
            pending_merge["value"] = True
            selected = _choose_save_dialog(title="选择合并结果保存位置", default_name="merged.md")
            if selected is None:
                pending_merge["value"] = False
                return
            workspace.output_path = selected
            sync_ui()
            pending_merge["value"] = False
            do_merge()
            return

        do_merge()

    def do_merge() -> None:
        files = workspace.files()
        if not files:
            set_status("没有可合并的 Markdown 文件。", color="#B42318")
            _show_snack(page_ref["page"], "没有可合并的 Markdown 文件。", color="#B42318")
            return
        if workspace.output_path is None:
            set_status("请先选择输出路径。", color="#B42318")
            _show_snack(page_ref["page"], "请先选择输出路径。", color="#B42318")
            return

        output_path = workspace.output_path
        output_path.parent.mkdir(parents=True, exist_ok=True)
        merged_text = merge_markdown(files, include_toc=True)
        output_path.write_text(merged_text, encoding="utf-8")
        message = _merge_result_message(output_path, merged_text)
        set_status(message, color=SUCCESS)
        _show_snack(page_ref["page"], message, color=SUCCESS)
        sync_ui()

    def clear_inputs(_event=None) -> None:
        workspace.clear_inputs()
        workspace.output_path = None
        pending_merge["value"] = False
        sync_ui()

    def choose_folder(_event=None) -> None:
        selected = _choose_directory_dialog(title="选择 Markdown 文件夹")
        if selected is None:
            return
        update_from_paths([selected])

    def choose_files(_event=None) -> None:
        selected = _choose_files_dialog(title="选择 Markdown 文件")
        if not selected:
            return
        update_from_paths(selected)

    def choose_output(_event=None) -> None:
        selected = _choose_save_dialog(title="选择输出文件", default_name="merged.md")
        if selected is None:
            return
        workspace.output_path = selected
        sync_ui()

    def on_split_drag(event) -> None:
        delta_x = _split_drag_delta_x(event)
        if not delta_x:
            return

        _apply_left_panel_drag(layout_state, page_ref["page"], float(delta_x))

    def build_page(page: ft.Page) -> None:
        nonlocal source_rows, selected_count, source_hint, output_field, output_label, file_count, preview_status, preview_box, status_line
        page_ref["page"] = page
        page.title = "Markdown 合并工具"
        page.bgcolor = APP_BG
        page.padding = 24
        page.window.min_width = 1080
        page.window.min_height = 720
        page.theme_mode = ft.ThemeMode.LIGHT
        page.scroll = ft.ScrollMode.AUTO

        title = ft.Text(
            "Markdown 合并工具",
            color=TEXT,
            size=28,
            weight=ft.FontWeight.W_700,
            font_family=FONT_STACK,
        )
        subtitle = ft.Text(
            "自然排序后直接拼贴，每个文件之间空两行。左侧选择输入，右侧预览，拖动中间分割线可调整宽度。",
            color=MUTED,
            size=14,
            font_family=FONT_STACK,
        )

        source_rows = ft.Column(spacing=10, expand=True, scroll=ft.ScrollMode.AUTO)
        selected_count = ft.Text("", color=MUTED, size=13, font_family=FONT_STACK)
        source_hint = ft.Text("", color=MUTED, size=13, font_family=FONT_STACK)
        output_field = ft.TextField(
            value="",
            read_only=True,
            border=ft.InputBorder.NONE,
            filled=True,
            fill_color=CARD_ALT,
            text_style=ft.TextStyle(color=TEXT, size=12, font_family=FONT_STACK),
            content_padding=_padding_symmetric(horizontal=14, vertical=12),
        )
        output_label = ft.Text("未选择输出路径", color=TEXT, size=13, font_family=FONT_STACK)
        file_count = ft.Text("0 个文件", color=MUTED, size=13, font_family=FONT_STACK)
        preview_status = ft.Text("", color=MUTED, size=13, font_family=FONT_STACK)
        preview_box = ft.TextField(
            value="",
            read_only=True,
            multiline=True,
            expand=True,
            min_lines=20,
            max_lines=None,
            border=ft.InputBorder.NONE,
            filled=True,
            fill_color="#FFFFFF",
            text_style=ft.TextStyle(color=TEXT, size=13, font_family=FONT_STACK),
            content_padding=_padding_symmetric(horizontal=18, vertical=16),
        )
        status_line = ft.TextField(
            value="等待合并操作。",
            read_only=True,
            border=ft.InputBorder.NONE,
            filled=False,
            expand=True,
            text_style=ft.TextStyle(color=MUTED, size=13, font_family=FONT_STACK),
            content_padding=_padding_symmetric(horizontal=0, vertical=0),
        )

        drop_zone = ft.Container(
            content=_drop_card_content(),
            alignment=_center_alignment(),
            expand=True,
            border_radius=24,
            bgcolor="#F8F8FA",
            border=_build_border(1, BORDER),
            ink=True,
            on_click=choose_files,
        )

        left_body = ft.Column(
            [
                _build_hint_panel(
                    "输入区",
                    "点击卡片或使用按钮选择文件夹、多个 Markdown 文件，添加后会在这里列出。"
                ),
                _make_card(
                    ft.Container(
                        content=drop_zone,
                        expand=True,
                    ),
                    expand=True,
                    min_height=230,
                ),
                ft.Row(
                    [
                        _pill_button("选择文件夹", ft.Icons.FOLDER_OPEN, choose_folder),
                        _pill_button("选择文件", ft.Icons.UPLOAD_FILE, choose_files),
                        _pill_button("清空", ft.Icons.DELETE_OUTLINE, clear_inputs, bg_color=TEXT),
                    ],
                    spacing=10,
                    wrap=True,
                ),
                _make_card(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(
                                        "已添加内容",
                                        color=TEXT,
                                        size=18,
                                        weight=ft.FontWeight.W_700,
                                        font_family=FONT_STACK,
                                    ),
                                    ft.Container(expand=True),
                                    selected_count,
                                ],
                                alignment=ft.MainAxisAlignment.START,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            source_hint,
                            ft.Divider(height=1, color=BORDER_SOFT),
                            source_rows,
                        ],
                        spacing=12,
                        expand=True,
                    ),
                    expand=True,
                    min_height=180,
                ),
                _make_card(
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(
                                        "输出文件",
                                        color=TEXT,
                                        size=18,
                                        weight=ft.FontWeight.W_700,
                                        font_family=FONT_STACK,
                                    ),
                                    ft.Container(expand=True),
                                    output_label,
                                ],
                                alignment=ft.MainAxisAlignment.START,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                            ),
                            output_field,
                            ft.Row(
                                [
                                    _pill_button("选择输出", ft.Icons.SAVE_OUTLINED, choose_output),
                                    _pill_button("合并并保存", ft.Icons.DOWNLOAD_DONE, merge_current_selection),
                                ],
                                spacing=10,
                                wrap=True,
                            ),
                        ],
                        spacing=12,
                    ),
                    min_height=160,
                ),
            ],
            spacing=18,
            expand=True,
        )

        left_panel = _make_card(left_body, min_height=640)
        left_panel.width = layout_state["left_width"]
        layout_state["left_panel"] = left_panel

        handle_bar = ft.Container(
            width=4,
            height=64,
            border_radius=999,
            bgcolor=BORDER,
            expand=False,
        )
        handle_area = ft.Container(
            width=28,
            expand=True,
            bgcolor=APP_BG,
            alignment=_center_alignment(),
            content=handle_bar,
        )
        gesture_kwargs = {
            "content": handle_area,
            "mouse_cursor": ft.MouseCursor.RESIZE_LEFT_RIGHT,
        }
        gesture_behavior = getattr(ft, "GestureDetectorBehavior", None)
        if gesture_behavior is not None:
            opaque = getattr(gesture_behavior, "OPAQUE", None)
            if opaque is not None:
                gesture_kwargs["behavior"] = opaque

        handle = None
        for drag_name in ("on_horizontal_drag_update", "on_pan_update"):
            try:
                handle = ft.GestureDetector(**gesture_kwargs, **{drag_name: on_split_drag})
                break
            except TypeError:
                continue
        if handle is None:
            handle = ft.GestureDetector(**gesture_kwargs)

        right_panel = _make_card(
            ft.Column(
                [
                    _build_hint_panel(
                        "预览区",
                        "这里显示合并后的 Markdown 原文。你可以直接检查顺序、段落间距和最终输出内容。"
                    ),
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Row(
                                    [
                                        ft.Text(
                                            "实时预览",
                                            color=TEXT,
                                            size=18,
                                            weight=ft.FontWeight.W_700,
                                            font_family=FONT_STACK,
                                        ),
                                        ft.Container(expand=True),
                                        file_count,
                                    ],
                                    alignment=ft.MainAxisAlignment.START,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                preview_status,
                                ft.Divider(height=1, color=BORDER_SOFT),
                                preview_box,
                            ],
                            spacing=12,
                            expand=True,
                        ),
                        expand=True,
                    ),
                ],
                spacing=18,
                expand=True,
            ),
            expand=True,
            min_height=640,
        )

        layout = ft.Container(
            height=_main_layout_height(page),
            content=ft.Row(
                [
                    left_panel,
                    ft.Container(width=28, content=handle, alignment=_center_alignment(), bgcolor=APP_BG),
                    right_panel,
                ],
                spacing=0,
                expand=True,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
        )

        status_bar = _make_card(
            ft.Container(
                content=ft.Row(
                    [
                        ft.Icon(ft.Icons.INFO_OUTLINED, color=ACCENT, size=18),
                        status_line,
                    ],
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                padding=_padding_symmetric(horizontal=18, vertical=14),
            ),
            min_height=64,
        )

        page.add(title, subtitle, ft.Container(height=8), layout, ft.Container(height=12), status_bar)
        sync_ui()
        set_status("等待合并操作。", color=MUTED)

    ft.run(build_page)


if __name__ == "__main__":
    run()
