# termkit

[![CI](https://github.com/ZhuYijing316/termkit/actions/workflows/ci.yml/badge.svg)](https://github.com/ZhuYijing316/termkit/actions/workflows/ci.yml)

零依赖的 ANSI 终端 UI 组件库 —— 用纯标准库构建漂亮的命令行界面。

## 为什么做这个

大多数 Python CLI 工具要么直接 `print()`，要么依赖 `rich` 这类第三方库。termkit 想证明：只用标准库 + ANSI 转义序列，也能做出进度条、Spinner、表格、树形视图这些"看起来很专业"的组件。这既是练习，也能直接用在自己的命令行工具里。

## 特性

- **样式文本** — 前景/背景色（命名色、256 色、24 位真彩色）、粗体、斜体、下划线等
- **主题系统** — default / dracula / solarized / mono，可扩展自定义主题
- **进度条** — 确定性进度、百分比、ETA、上下文管理器用法
- **Spinner** — 不确定性等待动画，Unicode 与 ASCII 两种帧序列
- **表格** — 边框样式、列对齐、ANSI 感知的显示宽度（CJK 字符按 2 列计算）
- **树形视图** — 从嵌套 dict/list 或 `TreeNode` 渲染，ASCII / Unicode 两种风格
- **零依赖** — 只用 Python 标准库，兼容 3.9+

## 安装

```bash
git clone https://github.com/ZhuYijing316/termkit.git
cd termkit
pip install -e .
```

## 快速开始

```python
from termkit import Table, ProgressBar, Spinner, style, Tree

# 样式文本
print(style("成功", fg="green", bold=True))

# 表格
t = Table(["项目", "语言", "星标"])
t.align("星标", "right")
t.row(["termkit", "Python", "42"])
t.row(["aurora", "TypeScript", "128"])
print(t.render())

# 进度条
with ProgressBar("下载中", total=100) as bar:
    for i in range(100):
        bar.update(1)

# Spinner
with Spinner("思考中"):
    do_something()

# 树
print(Tree("项目", {"src": ["main.py", "util.py"], "tests": ["test_main.py"]}).render())
```

## API 概览

| 模块 | 主要对象 |
|------|---------|
| `termkit.style` | `style`, `color`, `strip_ansi`, `Theme`, `THEMES`, `terminal_width`, `supports_color` |
| `termkit.progress` | `ProgressBar`, `Spinner` |
| `termkit.table` | `Table`, `align_cell`, `display_width` |
| `termkit.tree` | `Tree`, `TreeNode` |

## 测试

```bash
python -m unittest discover -s tests -v
```

## 项目结构

```
termkit/
├── termkit/
│   ├── __init__.py
│   ├── style.py       # ANSI 颜色与主题
│   ├── progress.py    # 进度条与 Spinner
│   ├── table.py       # 表格
│   └── tree.py        # 树形视图
├── tests/
│   └── test_termkit.py
└── README.md
```

## License

MIT
