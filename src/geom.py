"""Vector helpers (skia-pathops): axis-aligned rectangles, union, and path to SVG `d` text. Vendored from the logo exploration."""
from functools import reduce

import pathops
from fontTools.pens.svgPathPen import SVGPathPen


def rect(x0, y0, x1, y1):
    p = pathops.Path()
    p.moveTo(x0, y0); p.lineTo(x1, y0); p.lineTo(x1, y1); p.lineTo(x0, y1); p.close()
    return p


def union(*ps):
    return reduce(lambda a, b: pathops.op(a, b, pathops.PathOp.UNION), ps)


def svg_d(path):
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    path.draw(pen)
    return pen.getCommands()
