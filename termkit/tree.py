"""ASCII/Unicode tree rendering for nested structures."""

BRANCHES = {
    "ascii": ("|-- ", "`-- ", "|   ", "    "),
    "unicode": ("├── ", "└── ", "│   ", "    "),
}


class TreeNode:
    """A node in a :class:`Tree`."""

    def __init__(self, label, children=None):
        self.label = "" if label is None else str(label)
        self.children = list(children or [])

    def add(self, child):
        node = child if isinstance(child, TreeNode) else TreeNode(child)
        self.children.append(node)
        return node

    def __repr__(self):
        return f"TreeNode({self.label!r}, {len(self.children)} children)"


def _coerce(obj):
    """Convert nested dicts/lists/scalars into :class:`TreeNode` objects.

    - dict keys become node labels, values become children
    - list/tuple elements become children of an unlabelled node
    - scalars become leaf nodes
    """
    if isinstance(obj, TreeNode):
        return obj
    if isinstance(obj, dict):
        return TreeNode("", [TreeNode(str(k), _coerce(v).children) for k, v in obj.items()])
    if isinstance(obj, (list, tuple)):
        return TreeNode("", [_coerce(item) for item in obj])
    return TreeNode(str(obj))


class Tree:
    """Render a tree from nested dicts/lists or :class:`TreeNode` objects.

        Tree("root", {"src": ["main.py", "util.py"], "tests": []}).render()
    """

    def __init__(self, root=None, children=None, style="unicode", show_root=True):
        self.style = style
        self.show_root = show_root
        self.root = TreeNode(root) if not isinstance(root, TreeNode) else root
        if children is not None:
            # A dict passed as children means key -> subtree; a list/tuple
            # means a sequence of children. Both are coerced as one node,
            # then its children are grafted onto the root.
            wrapper = _coerce(children)
            for child in wrapper.children:
                self.root.add(child)

    def _walk(self, node, prefix):
        tee, elbow, pipe, blank = BRANCHES.get(self.style, BRANCHES["unicode"])
        kids = node.children
        for i, child in enumerate(kids):
            last = i == len(kids) - 1
            connector = elbow if last else tee
            yield prefix + connector + child.label
            yield from self._walk(child, prefix + (blank if last else pipe))

    def render(self):
        lines = []
        if self.show_root and self.root.label:
            lines.append(self.root.label)
        lines.extend(self._walk(self.root, ""))
        return "\n".join(lines).rstrip("\n")

    def __str__(self):
        return self.render()
