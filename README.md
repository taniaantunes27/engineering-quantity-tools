# Engineering Quantity Tools

An independent open-source experiment for engineering quantity take-off from DXF drawings.

## Version 0.1.0

A Python command-line utility summarises model-space entities by layer and type. It measures lines, arcs, circles and lightweight polylines (including bulge arcs), calculates circle and closed-polyline areas, and counts top-level block references. Results are exported to CSV in metres and square metres.

## Quick start

Requires Python 3.10 or later.

```sh
python -m pip install .
python examples/make_demo.py
eqt demo.dxf --output report.csv
python -m unittest discover -s tests -v
```

If the drawing units are unknown, use an explicit override, for example `--units mm`. Existing output files are not overwritten.

## Limitations

This is a prototype, not a certified quantity take-off system. Only model space is read. Blocks are counted as top-level INSERT records, without expansion of arrays or nested blocks. Other entities are counted but not measured. Closed polyline area is algebraic; self-intersections, overlaps, duplicates, XREFs, engineering allowances and drawing scale are not independently validated. The software does not read DWG or PDF. Verify units and results before professional use. Treat CSV files from untrusted drawings as untrusted input; text fields may contain spreadsheet formulas.

## Project scope

This repository contains independent, generic code and synthetic examples only. Do not upload client documents, proprietary code, internal business rules, commercial data or credentials. Public adoption and external contributions have not yet been established.

Licensed under MIT.
