import sys, os, io, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from termkit import (style, strip_ansi, color, Theme, THEMES,
                     ProgressBar, Spinner, Table, align_cell, Tree, TreeNode)


class StyleTests(unittest.TestCase):
    def test_strip_ansi(self):
        self.assertEqual(strip_ansi("\033[31mred\033[0m"), "red")

    def test_color_named_and_rgb(self):
        self.assertEqual(color("red"), "\033[31m")
        self.assertEqual(color("bright_blue"), "\033[94m")
        self.assertEqual(color((1, 2, 3)), "\033[38;2;1;2;3m")
        self.assertEqual(color(5, background=True), "\033[48;5;5m")

    def test_color_rejects_bad(self):
        with self.assertRaises(ValueError):
            color("not-a-color")
        with self.assertRaises(ValueError):
            color(300)

    def test_style_wraps_and_resets(self):
        out = style("hi", fg="red", bold=True)
        self.assertTrue(out.startswith("\033["))
        self.assertTrue(out.endswith("\033[0m"))
        self.assertEqual(strip_ansi(out), "hi")

    def test_style_multiline_resets_each_line(self):
        out = style("a\nb", fg="green")
        self.assertEqual(strip_ansi(out), "a\nb")
        self.assertGreater(out.count("\033[0m"), 1)

    def test_themes(self):
        self.assertIn("dracula", THEMES)
        self.assertEqual(THEMES["dracula"].get("accent"), (189, 147, 249))
        self.assertEqual(THEMES["default"].get("missing", "fallback"), "fallback")


class ProgressTests(unittest.TestCase):
    def test_progress_bar_complete(self):
        buf = io.StringIO()
        bar = ProgressBar("Work", total=10, width=10, stream=buf, show_eta=False)
        for _ in range(10):
            bar.update(1)
        self.assertEqual(bar.count, 10)
        self.assertAlmostEqual(bar.ratio, 1.0)
        self.assertIn("100.0%", buf.getvalue())

    def test_progress_clamps(self):
        bar = ProgressBar(total=5)
        bar.update(99)
        self.assertEqual(bar.count, 5)

    def test_progress_rejects_zero_total(self):
        with self.assertRaises(ValueError):
            ProgressBar(total=0)

    def test_progress_context_manager(self):
        buf = io.StringIO()
        with ProgressBar(total=3, stream=buf) as bar:
            bar.update(3)
        self.assertIn("100.0%", buf.getvalue())

    def test_spinner_context(self):
        buf = io.StringIO()
        with Spinner("Loading", stream=buf):
            pass
        self.assertIn("Loading", buf.getvalue())


class TableTests(unittest.TestCase):
    def test_align_cell(self):
        self.assertEqual(align_cell("ab", 5, "left"), "ab   ")
        self.assertEqual(align_cell("ab", 5, "right"), "   ab")
        self.assertEqual(align_cell("ab", 6, "center"), "  ab  ")

    def test_display_width_uses_double_width_cjk(self):
        from termkit.table import display_width
        self.assertEqual(display_width("中文"), 4)
        self.assertEqual(display_width("\033[31m中文\033[0m"), 4)

    def test_table_render(self):
        t = Table(["Name", "Stars"])
        t.row(["termkit", "42"])
        out = t.render()
        self.assertIn("Name", out)
        self.assertIn("termkit", out)
        self.assertIn("42", out)
        self.assertIn("+", out)

    def test_table_mismatched_row(self):
        t = Table(["A", "B"])
        with self.assertRaises(ValueError):
            t.row(["only one"])

    def test_table_alignment(self):
        t = Table(["x", "y"])
        t.align("y", "right")
        t.row(["1", "2"])
        self.assertIn("y", t.render())


class TreeTests(unittest.TestCase):
    def test_tree_scalars(self):
        out = Tree("root", ["a", "b"]).render()
        self.assertIn("root", out)
        self.assertIn("├── a", out)
        self.assertIn("└── b", out)

    def test_tree_nested_dict(self):
        out = Tree("proj", {"src": ["a.py", "b.py"], "README": []}).render()
        self.assertIn("src", out)
        self.assertIn("a.py", out)
        self.assertIn("README", out)

    def test_tree_ascii_style(self):
        out = Tree("r", ["x", "y"], style="ascii").render()
        self.assertIn("|-- x", out)
        self.assertIn("`-- y", out)

    def test_tree_treenode_api(self):
        root = TreeNode("root")
        root.add("leaf")
        self.assertIn("leaf", Tree(root).render())


if __name__ == "__main__":
    unittest.main(verbosity=2)
