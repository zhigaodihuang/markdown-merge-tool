# Markdown Merge Tool

本地 Markdown 合并工具，带 Windows 图形界面（Flet）。

## Features

- Recursive scan for `*.md`
- Natural sort order, so `2.md` comes before `10.md`
- Direct content concatenation
- Two blank lines between files
- 左侧导入区支持选择文件夹、选择多个文件、拖拽导入
- 右侧实时预览合并结果

## Usage

### Windows 图形界面

1. 安装依赖：

```bash
pip install -r requirements.txt
```

2. 启动界面：

```bash
python run_gui.py
```

或者直接双击 `run_gui.bat`。

### 打包成 exe

在 Windows 上运行：

```powershell
.\build_windows.ps1
```

或者双击 `build_windows.bat`。打包完成后，发布目录会生成在 `dist\MarkdownMergeTool\`，里面包含：

- `MarkdownMergeTool.exe`
- `run_gui.bat`
- `README.txt`
- `LICENSE.txt`
- `version.txt`
- `CHANGELOG.txt`

直接把整个文件夹发给用户即可。

### 命令行模式

```bash
python /home/shaoquan_dai/my_project/markdown_merge_tool/merge_markdown.py /path/to/input -o /path/to/output.md
```

## Notes

- Files are read and written as UTF-8.
- The output file is excluded automatically if it lives inside the input tree.
