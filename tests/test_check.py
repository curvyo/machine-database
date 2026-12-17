"""Tests for scripts/check.py beyond tests/bad/. Run: python3 -I -m unittest discover -s tests"""
import importlib.util
import pathlib
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check", ROOT / "scripts" / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

PLACEHOLDER = """schema = 1
id     = "acme-l10"
name   = "Acme L10"
vendor = "Acme"
status = "placeholder"
note   = "Product page blocked; no manual found."

[[sources]]
id    = "page"
title = "Acme L10 product page"
url   = "https://example.com/l10"

[machine]
kind = { v = "laser", src = "page", at = "title" }
"""


def problems(text, name="acme-l10"):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / f"{name}.toml"
        path.write_text(text, encoding="utf-8")
        return check.check(path)


class Placeholder(unittest.TestCase):
    def test_a_placeholder_needs_no_controller_or_work_area(self):
        self.assertEqual(problems(PLACEHOLDER), [])

    def test_a_complete_entry_still_needs_them(self):
        text = PLACEHOLDER.replace('status = "placeholder"\n', "")
        self.assertEqual(sorted(p.split(": ")[1] for p in problems(text)), ["machine.controller", "machine.work_area"])

    def test_any_controller_name_in_slug_form(self):
        text = PLACEHOLDER + 'controller = { v = "linuxcnc", src = "page", at = "specs" }\n'
        self.assertEqual(problems(text), [])


CNC = PLACEHOLDER.replace('status = "placeholder"\n', "").replace('note   = "Product page blocked; no manual found."\n', "").replace(
    'kind = { v = "laser", src = "page", at = "title" }\n',
    'kind = { v = "cnc", src = "page", at = "title" }\n'
    'controller = { v = "grbl", src = "page", at = "specs" }\n'
    'work_area = { v = [560, 910], src = "page", at = "specs" }\n',
)


class Table(unittest.TestCase):
    def test_a_mill_may_state_its_clamping_surface(self):
        self.assertEqual(problems(CNC + '[cnc]\ntable = { v = [800, 1200], src = "page", at = "specs" }\n'), [])

    def test_the_table_is_two_positive_lengths(self):
        for bad in ("800", "[800, 0]", "[800, 1200, 20]", '"800x1200"'):
            text = CNC + f'[cnc]\ntable = {{ v = {bad}, src = "page", at = "specs" }}\n'
            self.assertTrue(any("cnc.table" in p for p in problems(text)), bad)

    def test_a_laser_has_no_table(self):
        text = CNC.replace('"cnc"', '"laser"') + '[cnc]\ntable = { v = [800, 1200], src = "page", at = "specs" }\n'
        self.assertNotEqual(problems(text), [])


if __name__ == "__main__":
    unittest.main()
