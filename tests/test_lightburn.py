"""Tests for scripts/lightburn.py: import, export and the round trip. Run: python3 -I -m unittest discover -s tests"""
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import tomllib
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("lightburn", ROOT / "scripts" / "lightburn.py")
lightburn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lightburn)
spec = importlib.util.spec_from_file_location("check", ROOT / "scripts" / "check.py")
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

EXAMPLE = ROOT / "tests" / "lightburn" / "example.lbdev"
SOURCE = {"id": "lightburn", "title": "Example profile", "url": "https://example.com/example.lbdev"}


def draft(device_index=0):
    name, device = lightburn.read_devices(EXAMPLE)[device_index]
    return lightburn.to_entry(name, device, "Example", SOURCE)


class Import(unittest.TestCase):
    def test_takes_only_machine_facts(self):
        entry_id, text, ignored = draft()
        entry = tomllib.loads(text)
        self.assertEqual(entry_id, "example-diode-10w")
        self.assertEqual(entry["machine"]["controller"]["v"], "grbl")
        self.assertEqual(entry["machine"]["work_area"]["v"], [400, 300.5])
        self.assertEqual(entry["laser"]["s_max"]["v"], 1000)
        self.assertEqual(entry["connection"]["baud"]["v"], 115200)
        self.assertNotIn("max_speed", entry["machine"])  # Sim_* values are LightBurn's, not the vendor's
        self.assertTrue(any("origin" in n for n in ignored))
        self.assertTrue(any("G-code" in n for n in ignored))

    def test_draft_passes_the_checker(self):
        entry_id, text, _ = draft()
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / f"{entry_id}.toml"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(check.check(path), [])

    def test_grbl_variants_are_grbl(self):
        self.assertEqual([lightburn.controller_of(n) for n in ("GRBL", "GRBL-M3", "GRBL-LPC", "grblHAL", "Ruida")],
                         ["grbl", "grbl", "grbl", "grblhal", None])

    def test_refuses_a_controller_outside_schema_1(self):
        with self.assertRaisesRegex(lightburn.Problem, "BSLFiber"):
            draft(1)

    def test_reads_a_bundle(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as bundle:
            bundle.writestr("A.lbdev", EXAMPLE.read_bytes())
            bundle.writestr(lightburn.MANIFEST, "{}")
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "b.lbzip"
            path.write_bytes(buffer.getvalue())
            self.assertEqual([d["DisplayName"] for _, d in lightburn.read_devices(path)],
                             ["Example Diode 10W", "Example Fiber"])


class Export(unittest.TestCase):
    def entry(self):
        return tomllib.loads(draft()[1])

    def test_round_trip_keeps_every_value(self):
        for suffix in (".lbdev", ".lbzip"):
            with self.subTest(suffix), tempfile.TemporaryDirectory() as tmp:
                out = pathlib.Path(tmp) / f"out{suffix}"
                lightburn.write_devices([self.entry()], out)
                [(name, device)] = lightburn.read_devices(out)
                again = tomllib.loads(lightburn.to_entry(name, device, "Example", SOURCE)[1])
                for table in ("laser", "connection"):
                    self.assertEqual({k: v["v"] for k, v in again[table].items()},
                                     {k: v["v"] for k, v in self.entry()[table].items()}, table)
                self.assertEqual({k: v["v"] for k, v in again["machine"].items()},
                                 {k: v["v"] for k, v in self.entry()["machine"].items()})

    def test_bundle_has_a_manifest_naming_each_device(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "out.lbzip"
            lightburn.write_devices([self.entry()], out)
            with zipfile.ZipFile(out) as bundle:
                manifest = json.loads(bundle.read(lightburn.MANIFEST))["LightBurnSoftware"]["manifest"]
                self.assertEqual([m["name"] for m in manifest], ["Example Diode 10W"])
                self.assertIn(manifest[0]["filename"], bundle.namelist())

    def test_export_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = pathlib.Path(tmp) / "a.lbzip", pathlib.Path(tmp) / "b.lbzip"
            lightburn.write_devices([self.entry()], a)
            lightburn.write_devices([self.entry()], b)
            self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_unstated_values_stay_unstated(self):
        entry = self.entry()
        del entry["laser"]
        self.assertNotIn("S_Scale", lightburn.to_device(entry)["Settings"])

    def test_refuses_a_placeholder_and_other_controllers(self):
        entry = self.entry()
        entry["machine"]["controller"]["v"] = "ruida"
        self.assertIn("only GRBL", lightburn.not_exportable(entry))
        entry = self.entry()
        entry["status"] = "placeholder"
        self.assertEqual(lightburn.not_exportable(entry), "a placeholder")

    def test_refuses_a_mill(self):
        entry = tomllib.loads((ROOT / "data" / "machines" / "sienci-longmill-mk2-12x30.toml").read_text())
        with self.assertRaisesRegex(lightburn.Problem, "lasers"):
            lightburn.to_device(entry)

    def test_every_laser_entry_exports(self):
        lasers = [e for e in (tomllib.loads(p.read_text()) for p in (ROOT / "data" / "machines").glob("*.toml"))
                  if not lightburn.not_exportable(e)]
        self.assertTrue(lasers)
        with tempfile.TemporaryDirectory() as tmp:
            lightburn.write_devices(lasers, pathlib.Path(tmp) / "all.lbzip")


if __name__ == "__main__":
    sys.exit(unittest.main())
