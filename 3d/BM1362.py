"""Rebuild BM1362.step with Python 3.11, CadQuery 2.7.0 and Arial Bold.

Visual model in mm. Preserve the original 8 x 8 x 0.61 envelope, with pad 1
at (-X, +Y) viewed from above. Marking and die proportions come from a
BM1362AC photo. The contact pattern follows the project footprint and
underside photo. Film thicknesses and edge radii are illustrative.
"""
from pathlib import Path

import cadquery as cq


def legend(text, width, y):
    """Space individual glyphs across the measured line width."""
    letters = [cq.Compound.makeText(c, 0.755, 0.005, font="Arial", kind="bold")
               for c in text]
    boxes = [glyph.BoundingBox() for glyph in letters]
    gap = (width - sum(box.xlen for box in boxes)) / (len(text) - 1)
    assert gap > 0
    x = -width / 2
    line = []
    for glyph, box in zip(letters, boxes):
        line.append(glyph.translate((x - box.xmin, y - box.center.y, 0.60)))
        x += box.xlen + gap
    return cq.Compound.makeCompound(line)


def package():
    part = cq.Assembly(name="BM1362AC")
    body = (cq.Workplane("XY", origin=(0, 0, 0.02))
            .box(8, 8, 0.58, centered=(True, True, False))
            .edges("|Z").fillet(0.055).edges("#Z").fillet(0.025))
    part.add(body, name="Mold", color=cq.Color("#19191E"))

    top = cq.Workplane("XY", origin=(0, 0, 0.60))
    die = (top.center(0, 0.65).rect(4.66, 2.03).extrude(0.01)
           .edges("|Z").fillet(0.018).faces(">Z").edges().chamfer(0.004))
    part.add(die, name="Die", color=cq.Color("#999AA1"))
    ink = cq.Color("#CCC9C1")
    part.add(top.center(-3.28, 3.32).circle(0.11).extrude(0.005),
             name="Pin 1", color=ink)
    part.add(legend("BM1362AC", 4.15, -1.84), name="Part number", color=ink)
    part.add(legend("E01256FLFG", 5.18, -2.52), name="Lot code", color=ink)

    # Two rows on 0.64 mm pitch and two broad lands, keyed beside pad 1.
    xy = [(x, 3.52 - i * 0.64) for x in (-3.75, 3.75) for i in range(12)]
    pins = (cq.Workplane("XY").pushPoints(xy).rect(0.40, 0.30)
            .extrude(0.02).edges("|Z").fillet(0.015))
    plating = cq.Color("#CCAB69")
    part.add(pins, name="Contacts", color=plating)
    part.add(cq.Workplane("XY").center(0, 3).rect(6.44, 1.85).extrude(0.02),
             name="Land 25", color=plating)
    land = [(-3.22, 1.24), (-2.82, 1.64), (3.22, 1.64),
            (3.22, -3.85), (-3.22, -3.85)]
    part.add(cq.Workplane("XY").polyline(land).close().extrude(0.02),
             name="Land 26", color=plating)
    return part


if __name__ == "__main__":
    model = package()
    shape = model.toCompound()
    assert shape.isValid() and len(shape.Solids()) == 47
    path = Path(__file__).with_suffix(".step")
    model.export(str(path), write_pcurves=False)
    # Open CASCADE leaves trailing spaces on wrapped records.
    path.write_text("".join(line.rstrip() + "\n" for line in path.read_text().splitlines()))
