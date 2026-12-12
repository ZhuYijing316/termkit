"""Styled terminal text: ANSI colours, attributes and themes.

Colour model
------------
`color()` accepts either a named colour (``red``, ``bright_blue`` ...),
a 0-255 integer (xterm 256-colour palette), or an ``(r, g, b)`` triple
(24-bit truecolour). We degrade gracefully: a truecolour request produces
the 24-bit sequence, which older terminals simply ignore.
"""
import re
import os
import sys

# ---- base palette -------------------------------------------------------
ANSI = {
    "black": 0, "red": 1, "green": 2, "yellow": 3, "blue": 4,
    "magenta": 5, "cyan": 6, "white": 7,
    "bright_black": 8, "bright_red": 9, "bright_green": 10,
    "bright_yellow": 11, "bright_blue": 12, "bright_magenta": 13,
    "bright_cyan": 14, "bright_white": 15,
}
ATTRS = {
    "bold": "1", "dim": "2", "italic": "3", "underline": "4",
    "blink": "5", "reverse": "7", "hidden": "8", "strike": "9",
}
_RESET = "\033[0m"
_ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def strip_ansi(text):
    """Remove all ANSI colour/attribute sequences from *text*."""
    return _ANSI_RE.sub("", text)


def color(value, *, background=False):
    """Return an ANSI colour prefix for *value*.

    ``value`` may be a name, an int (0-255) or an ``(r,g,b)`` tuple.
    Pass ``background=True`` for a background colour.
    """
    base = 40 if background else 30
    if isinstance(value, str):
        key = value.lower()
        if key not in ANSI:
            raise ValueError(f"unknown colour {value!r}")
        code = ANSI[key]
        if code < 8:
            return f"\033[{base + code}m"
        # bright colours use the standard 90-97 / 100-107 ranges
        return f"\033[{base + 60 + (code - 8)}m"
    if isinstance(value, int):
        if not 0 <= value <= 255:
            raise ValueError("colour index must be 0-255")
        return f"\033[{base + 8};5;{value}m" if not background else f"\033[48;5;{value}m"
    if isinstance(value, (tuple, list)) and len(value) == 3:
        r, g, b = value
        if not all(0 <= c <= 255 for c in (r, g, b)):
            raise ValueError("rgb components must be 0-255")
        return f"\033[{'48' if background else '38'};2;{r};{g};{b}m"
    raise TypeError("colour must be a name, int, or (r,g,b) tuple")


def style(text, *, fg=None, bg=None, bold=False, dim=False, underline=False,
          italic=False, reverse=False, strike=False):
    """Wrap *text* in ANSI codes for the requested colours/attributes."""
    codes = []
    if fg is not None:
        codes.append(color(fg))
    if bg is not None:
        codes.append(color(bg, background=True))
    for name, enabled in (("bold", bold), ("dim", dim), ("underline", underline),
                          ("italic", italic), ("reverse", reverse), ("strike", strike)):
        if enabled:
            codes.append(f"\033[{ATTRS[name]}m")
    if not codes:
        return text
    prefix = "".join(codes)
    # Reset after each line so multiline input doesn't leak styles across rows.
    out = text.replace("\n", _RESET + "\n" + prefix)
    return prefix + out + _RESET


class Theme:
    """A named collection of colours used by the widgets."""

    def __init__(self, name, colors):
        self.name = name
        self.colors = dict(colors)

    def get(self, key, default="white"):
        return self.colors.get(key, default)

    def __repr__(self):
        return f"Theme({self.name!r})"


THEMES = {
    "default": Theme("default", {
        "accent": "cyan", "success": "green", "warning": "yellow",
        "error": "red", "muted": "bright_black", "text": "white",
    }),
    "dracula": Theme("dracula", {
        "accent": (189, 147, 249), "success": (80, 250, 123),
        "warning": (241, 250, 140), "error": (255, 85, 85),
        "muted": (98, 114, 164), "text": (248, 248, 242),
    }),
    "solarized": Theme("solarized", {
        "accent": "cyan", "success": "green", "warning": "yellow",
        "error": "red", "muted": "bright_black", "text": "white",
    }),
    "mono": Theme("mono", {
        "accent": "white", "success": "white", "warning": "white",
        "error": "white", "muted": "bright_black", "text": "white",
    }),
}


def terminal_width(default=80):
    """Best-effort terminal width detection (no external deps)."""
    try:
        size = os.get_terminal_size(sys.stdout.fileno())
        if size.columns > 0:
            return size.columns
    except (OSError, ValueError, AttributeError):
        pass
    env = os.environ.get("COLUMNS")
    if env and env.isdigit() and int(env) > 0:
        return int(env)
    return default


def supports_color():
    """Heuristic for whether the current stream should receive colour."""
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    if not sys.stdout.isatty():
        return False
    return True
