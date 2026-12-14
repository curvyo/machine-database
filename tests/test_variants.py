"""Tests for scripts/machines.py and variant checks. Run: python3 -I -m unittest discover -s tests"""
import importlib.util
import pathlib
import sys
import tempfile
import tomllib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import machines  # noqa: E402

spec = importlib.util.spec_from_file_location("check", ROOT / "scripts" / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)
spec = importlib.util.spec_from_file_location("lightburn", ROOT / "scripts" / "lightburn.py")
lightburn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lightburn)

ENTRY = """schema = 1
id     = "acme-l3"
name   = "Acme L3"
vendor = "Acme"

[[sources]]
id    = "page"
title = "Acme L3 support page"
url   = "https://example.com/l3"

[machine]
kind       = { v = "laser", src = "page", at = "title" }
controller = { v = "grbl", src = "page", at = "firmware" }
work_area  = { v = [400, 400], src = "page", at = "area" }

[[variants]]
axis = "module"
id   = "m10"
name = "10 W module"
laser.optical_power_w = { v = 10, src = "page", at = "m10" }

[[variants]]
axis = "module"
id   = "m20"
name = "20 W module"
machine.work_area     = { v = [400, 380], src = "page", at = "m20 area" }
laser.optical_power_w = { v = 20, src = "page", at = "m20" }

[[variants]]
axis = "extension"
id   = "none"
name = "no extension"

[[variants]]
axis = "extension"
id   = "y850"
name = "Y extension"
machine.work_area = { v = [400, 850], src = "page", at = "kit" }
"""


def problems(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "acme-l3.toml"
        path.write_text(text, encoding="utf-8")
        return check.check(path)


class Combinations(unittest.TestCase):
    def combos(self):
        return {i: c for i, _, c in machines.combinations(tomllib.loads(ENTRY))}

    def test_one_per_variant_per_axis(self):
        self.assertEqual(sorted(self.combos()), ["acme-l3--m10--none", "acme-l3--m10--y850",
                                                 "acme-l3--m20--none", "acme-l3--m20--y850"])

    def test_variants_lay_over_the_base(self):
        area = {i: c["machine"].get("work_area", {}).get("v") for i, c in self.combos().items()}
        self.assertEqual(area["acme-l3--m10--none"], [400, 400])
        self.assertEqual(area["acme-l3--m20--none"], [400, 380])
        self.assertEqual(area["acme-l3--m10--y850"], [400, 850])

    def test_disagreeing_variants_leave_the_value_unknown(self):
        self.assertNotIn("work_area", self.combos()["acme-l3--m20--y850"]["machine"])

    def test_names_list_the_chosen_variants(self):
        names = [n for _, n, _ in machines.combinations(tomllib.loads(ENTRY))]
        self.assertIn("Acme L3 (20 W module, Y extension)", names)


class Checks(unittest.TestCase):
    def test_a_valid_entry_passes(self):
        self.assertEqual(problems(ENTRY), [])

    def test_an_axis_needs_two_variants(self):
        text = ENTRY.split('[[variants]]\naxis = "extension"')[0]
        text = text.replace('[[variants]]\naxis = "module"\nid   = "m20"', '[[variants]]\naxis = "other"\nid   = "m20"')
        self.assertTrue(any("at least two" in p for p in problems(text)))

    def test_some_combination_needs_a_work_area(self):
        text = ENTRY.replace('work_area  = { v = [400, 400], src = "page", at = "area" }\n', "")
        self.assertEqual(problems(text), [])   # m20 and y850 still give one
        text = text.replace('machine.work_area     = { v = [400, 380], src = "page", at = "m20 area" }\n', "")
        text = text.replace('machine.work_area = { v = [400, 850], src = "page", at = "kit" }\n', "")
        self.assertTrue(any("machine.work_area" in p for p in problems(text)))

    def test_every_combination_needs_a_controller(self):
        text = ENTRY.replace('controller = { v = "grbl", src = "page", at = "firmware" }\n', "")
        text = text.replace('laser.optical_power_w = { v = 10, src = "page", at = "m10" }',
                            'laser.optical_power_w = { v = 10, src = "page", at = "m10" }\nmachine.controller = { v = "grbl", src = "page", at = "x" }')
        self.assertTrue(any("unknown for combination acme-l3--m20--none" in p for p in problems(text)))

    def test_a_variant_cannot_change_the_kind(self):
        text = ENTRY.replace('name = "no extension"', 'name = "no extension"\nmachine.kind = { v = "cnc", src = "page", at = "x" }')
        self.assertTrue(any("machine.kind" in p for p in problems(text)))


class Export(unittest.TestCase):
    def test_one_device_per_combination_with_a_known_work_area(self):
        ready, skipped = lightburn.devices_of([tomllib.loads(ENTRY)])
        self.assertEqual(len(ready), 3)
        self.assertEqual(skipped, ["acme-l3--m20--y850: skipped, work area not known"])
        self.assertIn("Acme L3 (10 W module, Y extension)", [lightburn.to_device(c)["DisplayName"] for c in ready])


if __name__ == "__main__":
    unittest.main()
