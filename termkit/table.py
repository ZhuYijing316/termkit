"""Text tables with borders, alignment and ANSI-aware width calculation."""
from .style import strip_ansi, color, supports_color

ALIGN_LEFT, ALIGN_RIGHT, ALIGN_CENTER = "left", "right", "center"


def display_width(text):
    """Width of *text* ignoring ANSI sequences (CJK chars count as 2)."""
    import unicodedata
    clean = strip_ansi(str(text))
    w = 0
    for ch in clean:
        w += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return w


def align_cell(text, width, alignment=ALIGN_LEFT, fill=" "):
    """Pad *text* to *width* display columns according to *alignment*."""
    text = str(text)
    pad = max(0, width - display_width(text))
    if alignment == ALIGN_RIGHT:
        return fill * pad + text
    if alignment == ALIGN_CENTER:
        left = pad // 2
        return fill * left + text + fill * (pad - left)
    return text + fill * pad


class Table:
    """A simple bordered table.

        t = Table(["Name", "Lang", "Stars"])
        t.align("Stars", ALIGN_RIGHT)
        t.row(["termkit", "Python", "42"])
        print(t.render())
    """

    STYLES = {
        "ascii": ("+", "-", "|"),
        "rounded": ("┌─┬┐│", None, "│"),  # handled specially
        "minimal": ("", "-", " "),
    }

    def __init__(self, headers=None, border="ascii", theme=None):
        self.headers = list(headers or [])
        self.rows = []
        self.alignments = {}
        self.border = border
        self.theme = theme

    def row(self, cells):
        if self.headers and len(cells) != len(self.headers):
            raise ValueError(f"expected {len(self.headers)} cells, got {len(cells)}")
        self.rows.append([str(c) for c in cells])
        return self

    def align(self, column, alignment):
        if alignment not in (ALIGN_LEFT, ALIGN_RIGHT, ALIGN_CENTER):
            raise ValueError("alignment must be left/right/center")
        self.alignments[column] = alignment
        return self

    def _widths(self):
        cols = len(self.headers) if self.headers else (len(self.rows[0]) if self.rows else 0)
        widths = [0] * cols
        for i in range(cols):
            if i < len(self.headers):
                widths[i] = max(widths[i], display_width(self.headers[i]))
            for row in self.rows:
                if i < len(row):
                    widths[i] = max(widths[i], display_width(row[i]))
        return widths

    def render(self):
        widths = self._widths()
        if not widths:
            return ""
        if self.border == "rounded":
            left, sep, right = "│", "│", "│"
            top = "┌" + "┬".join("─" * (w + 2) for w in widths) + "┐"
            mid = "├" + "┼".join("─" * (w + 2) for w in widths) + "┤"
            bot = "└" + "┴".join("─" * (w + 2) for w in widths) + "┘"
        elif self.border == "minimal":
            left = sep = right = " "
            top = mid = bot = ""
        else:
            left = sep = right = "|"
            top = mid = bot = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

        def fmt(cells, header=False):
            parts = []
            for i, text in enumerate(cells):
                al = ALIGN_LEFT if header else self.alignments.get(i, self.alignments.get(
                    self.headers[i] if i < len(self.headers) else "", ALIGN_LEFT))
                cell = align_cell(text, widths[i], al)
                if self.theme and supports_color() and header:
                    cell = color(self.theme.get("accent", "cyan")) + cell + "\033[0m"
                parts.append(" " + cell + " ")
            return left + sep.join(parts) + right

        lines = []
        if top:
            lines.append(top)
        if self.headers:
            lines.append(fmt(self.headers, header=True))
            if mid:
                lines.append(mid)
        for row in self.rows:
            lines.append(fmt(row))
        if bot:
            lines.append(bot)
        return "\n".join(lines)

    def __str__(self):
        return self.render()
