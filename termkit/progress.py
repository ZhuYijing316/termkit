"""Progress bars and spinners (single-line, carriage-return refreshed)."""
import sys
import time
import itertools

from .style import strip_ansi, terminal_width, color, supports_color

FULL = "█"
PARTIAL = (" ", "▏", "▎", "▍", "▌", "▋", "▊", "▉")
EMPTY = "─"


class ProgressBar:
    """A determinate progress bar.

    Use :meth:`update` as work completes, or the context-manager form::

        with ProgressBar("Downloading", total=100) as bar:
            for i in range(100):
                bar.update(1)
    """

    def __init__(self, label="", total=100, width=None, theme=None,
                 show_eta=True, stream=None):
        if total <= 0:
            raise ValueError("total must be positive")
        self.label = label
        self.total = total
        self.count = 0
        self.width = width
        self.theme = theme
        self.show_eta = show_eta
        self.stream = stream or sys.stderr
        self._start = time.time()
        self._last_render = 0.0
        self._finished = False

    def update(self, n=1):
        """Advance the bar by *n* units."""
        self.count = min(self.total, max(0, self.count + n))
        self.render(force=False)

    def set(self, count):
        """Set the current count directly."""
        self.count = min(self.total, max(0, int(count)))
        self.render(force=False)

    @property
    def ratio(self):
        return self.count / self.total

    def _eta(self):
        elapsed = time.time() - self._start
        if self.count == 0 or elapsed <= 0:
            return "?"
        remaining = (self.total - self.count) * elapsed / self.count
        if remaining < 60:
            return f"{remaining:.0f}s"
        return f"{int(remaining // 60)}m{int(remaining % 60):02d}s"

    def render(self, force=True):
        now = time.time()
        if not force and now - self._last_render < 0.05 and self.count < self.total:
            return
        self._last_render = now
        width = self.width or max(10, terminal_width() - len(self.label) - 22)
        filled = self.ratio * width
        whole = int(filled)
        frac = int((filled - whole) * len(PARTIAL))
        if whole >= width:
            bar = FULL * width
        elif frac:
            bar = FULL * whole + PARTIAL[frac] + EMPTY * (width - whole - 1)
        else:
            bar = FULL * whole + EMPTY * (width - whole)
        pct = self.ratio * 100
        text = f"{self.label} ".strip() + f"[{bar}] {pct:5.1f}%"
        if self.show_eta:
            text += f" ETA {self._eta()}"
        colored = text
        if self.theme and supports_color():
            colored = text.replace(bar, color(self.theme.get("accent", "cyan")) + bar + "\033[0m")
        # pad to clear leftover characters from a previous, longer frame
        pad = " " * max(0, self._last_len - len(strip_ansi(colored))) if hasattr(self, "_last_len") else ""
        self.stream.write("\r" + colored + pad)
        self.stream.flush()
        self._last_len = len(strip_ansi(colored))
        if self.count >= self.total and not self._finished:
            self._finished = True
            self.stream.write("\n")
            self.stream.flush()

    def __enter__(self):
        self.render()
        return self

    def __exit__(self, exc_type, exc, tb):
        if not self._finished:
            self.render(force=True)


class Spinner:
    """An indeterminate spinner for work with unknown duration.

        with Spinner("Thinking") as s:
            do_work()
    """

    FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
    ASCII = ["-", "\\", "|", "/"]

    def __init__(self, label="Working", stream=None, ascii_only=False, interval=0.1):
        self.label = label
        self.stream = stream or sys.stderr
        self.interval = interval
        self.frames = self.ASCII if ascii_only else self.FRAMES
        self._it = itertools.cycle(self.frames)
        self._running = False
        self._last = 0.0

    def tick(self, force=False):
        now = time.time()
        if not force and now - self._last < self.interval:
            return
        self._last = now
        frame = next(self._it)
        self.stream.write(f"\r{frame} {self.label}   ")
        self.stream.flush()

    def __enter__(self):
        self._running = True
        self.tick(force=True)
        return self

    def __exit__(self, exc_type, exc, tb):
        self._running = False
        self.stream.write("\r\033[2K")  # erase line
        mark = "✗" if exc_type else "✓"
        self.stream.write(f"{mark} {self.label}\n")
        self.stream.flush()
