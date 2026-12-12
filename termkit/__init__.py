"""termkit — zero-dependency ANSI terminal UI components.

A small, dependency-free toolkit for building pleasant command-line
interfaces: styled text, progress bars, spinners, tables, trees, and a
theme system. Everything uses standard ANSI escape sequences, so it works
on macOS/Linux and on modern Windows terminals.

    from termkit import Table, ProgressBar, Spinner, style

Example:
    t = Table(["Name", "Stars"])
    t.row(["termkit", "42"])
    print(t.render())
"""
from .style import style, strip_ansi, color, Theme, THEMES
from .progress import ProgressBar, Spinner
from .table import Table, align_cell
from .tree import Tree, TreeNode

__all__ = [
    "style", "strip_ansi", "color", "Theme", "THEMES",
    "ProgressBar", "Spinner", "Table", "align_cell", "Tree", "TreeNode",
]
__version__ = "0.1.0"
