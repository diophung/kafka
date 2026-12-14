"""Check dependency floors without installing packages or importing the application."""
from pathlib import Path
import ast
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


def version(value):
    match = re.fullmatch(r"[~^]?(\d+(?:\.\d+)*)(?:\.Final|\.RELEASE)?", value)
    if not match:
        raise ValueError(f"Expected a numeric release, got {value!r}")
    return tuple(map(int, match[1].split(".")))


def setup_pin(path, package):
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    prefix = package.lower() + "=="
    return [node.value[len(prefix):] for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str)
            and node.value.lower().startswith(prefix)]


class DependencySecurity(unittest.TestCase):
    def test_requests_setup(self):
        values = setup_pin("tests/setup.py", "requests")
        self.assertTrue(values, "Missing requests setup")
        for value in values:
            self.assertGreaterEqual(version(value), version("2.32.5"))


if __name__ == "__main__":
    unittest.main()
