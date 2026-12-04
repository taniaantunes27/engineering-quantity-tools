"""Create a synthetic drawing in metres; no real project data."""
from pathlib import Path
import ezdxf

output = Path("demo.dxf")
doc = ezdxf.new()
doc.header["$INSUNITS"] = 6
msp = doc.modelspace()
msp.add_line((0, 0), (3, 4), dxfattribs={"layer": "PATHS"})
msp.add_lwpolyline([(0, 0), (4, 0), (4, 2), (0, 2)], close=True,
                   dxfattribs={"layer": "ROOMS"})
with output.open("x", encoding="utf-8") as stream:
    doc.write(stream)
print(output)
