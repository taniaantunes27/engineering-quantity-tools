"""Summarise model-space DXF entities without editing the drawing."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

import ezdxf

UNITS = {1: 0.0254, 2: 0.3048, 4: 0.001, 5: 0.01, 6: 1.0, 7: 1000.0}
NAMED_UNITS = {"mm": 0.001, "cm": 0.01, "m": 1.0, "in": 0.0254, "ft": 0.3048}
FIELDS = ("layer", "entity", "block", "count", "length_m", "area_m2", "note")


def polyline_metrics(entity):
    points = list(entity.get_points("xyb"))
    if len(points) < 2:
        return 0.0, None
    length = signed_area = 0.0
    pairs = zip(points, points[1:] + (points[:1] if entity.closed else []))
    for (x1, y1, bulge), (x2, y2, _) in pairs:
        chord = math.hypot(x2 - x1, y2 - y1)
        signed_area += (x1 * y2 - x2 * y1) / 2
        if abs(bulge) < 1e-10 or chord == 0:
            length += chord
            continue
        theta = 4 * math.atan(bulge)
        radius = chord * (1 + bulge * bulge) / (4 * abs(bulge))
        length += radius * abs(theta)
        signed_area += radius * radius * (theta - math.sin(theta)) / 2
    return length, abs(signed_area) if entity.closed else None


def summarise(doc, units=None):
    factor = NAMED_UNITS[units] if units else UNITS.get(doc.header.get("$INSUNITS", 0))
    if factor is None:
        raise ValueError("Unknown or unsupported drawing units. Specify --units explicitly.")
    rows = defaultdict(lambda: {"count": 0, "length_m": None, "area_m2": None})
    for e in doc.modelspace():
        kind = e.dxftype()
        block = e.dxf.name if kind == "INSERT" else ""
        length = area = None
        note = ""
        if kind == "LINE":
            length = (e.dxf.end - e.dxf.start).magnitude
        elif kind == "ARC":
            sweep = (e.dxf.end_angle - e.dxf.start_angle) % 360
            length = e.dxf.radius * math.radians(sweep)
        elif kind == "CIRCLE":
            length = 2 * math.pi * e.dxf.radius
            area = math.pi * e.dxf.radius ** 2
        elif kind == "LWPOLYLINE":
            length, area = polyline_metrics(e)
            if e.closed:
                note = "Algebraic area; review self-intersections and overlaps"
        elif kind == "INSERT":
            note = "Top-level INSERT records only; no expansion of arrays or nested blocks"
        else:
            note = "Count only; geometry not supported"
        row = rows[(e.dxf.layer, kind, block, note)]
        row["count"] += 1
        for key, value, scale in (("length_m", length, factor), ("area_m2", area, factor ** 2)):
            if value is not None:
                row[key] = (row[key] or 0.0) + value * scale
    return [dict(layer=k[0], entity=k[1], block=k[2], note=k[3], **v)
            for k, v in sorted(rows.items())]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drawing", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--units", choices=NAMED_UNITS, help="Override drawing units")
    args = parser.parse_args(argv)
    try:
        if args.drawing.resolve() == args.output.resolve():
            raise ValueError("Output must not overwrite the drawing.")
        rows = summarise(ezdxf.readfile(args.drawing), args.units)
        with args.output.open("x", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError, ezdxf.DXFError) as exc:
        parser.exit(2, f"Error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
