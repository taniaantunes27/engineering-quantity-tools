import csv
import math
import tempfile
import unittest
from pathlib import Path

import ezdxf
from engineering_quantity_tools.cli import main, summarise


class MeasurementTests(unittest.TestCase):
    def setUp(self):
        self.doc = ezdxf.new()
        self.doc.header["$INSUNITS"] = 4
        self.msp = self.doc.modelspace()

    def test_line_and_circle(self):
        self.msp.add_line((0, 0), (3000, 4000), dxfattribs={"layer": "LINE_TEST"})
        self.msp.add_circle((0, 0), 1000)
        rows = {r["entity"]: r for r in summarise(self.doc)}
        self.assertAlmostEqual(rows["LINE"]["length_m"], 5)
        self.assertAlmostEqual(rows["CIRCLE"]["area_m2"], math.pi)
        self.assertAlmostEqual(rows["CIRCLE"]["length_m"], 2 * math.pi)

    def test_closed_rectangle(self):
        self.msp.add_lwpolyline([(0, 0), (2000, 0), (2000, 1000), (0, 1000)], close=True)
        row = summarise(self.doc)[0]
        self.assertAlmostEqual(row["length_m"], 6)
        self.assertAlmostEqual(row["area_m2"], 2)

    def test_semicircle_bulge(self):
        self.msp.add_lwpolyline([(0, 0, 1), (2000, 0, 0)], format="xyb", close=True)
        row = summarise(self.doc)[0]
        self.assertAlmostEqual(row["length_m"], math.pi + 2)
        self.assertAlmostEqual(row["area_m2"], math.pi / 2)

    def test_arc_crossing_zero(self):
        self.msp.add_arc((0, 0), 1000, 350, 10)
        self.assertAlmostEqual(summarise(self.doc)[0]["length_m"], math.radians(20))

    def test_block_count(self):
        self.doc.blocks.new("SYMBOL").add_circle((0, 0), 10)
        self.msp.add_blockref("SYMBOL", (0, 0))
        self.msp.add_blockref("SYMBOL", (100, 0))
        row = summarise(self.doc)[0]
        self.assertEqual((row["block"], row["count"]), ("SYMBOL", 2))
        self.assertIsNone(row["length_m"])

    def test_units_required(self):
        self.doc.header["$INSUNITS"] = 0
        with self.assertRaises(ValueError):
            summarise(self.doc)
        self.msp.add_line((0, 0), (2, 0))
        self.assertEqual(summarise(self.doc, "m")[0]["length_m"], 2)

    def test_csv_and_no_overwrite(self):
        self.msp.add_line((0, 0), (1000, 0))
        with tempfile.TemporaryDirectory() as folder:
            drawing = Path(folder) / "test.dxf"
            output = Path(folder) / "report.csv"
            self.doc.saveas(drawing)
            self.assertEqual(main([str(drawing), "--output", str(output)]), 0)
            with output.open(encoding="utf-8-sig", newline="") as stream:
                self.assertEqual(float(next(csv.DictReader(stream))["length_m"]), 1)
            with self.assertRaises(SystemExit) as exc:
                main([str(drawing), "--output", str(output)])
            self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
