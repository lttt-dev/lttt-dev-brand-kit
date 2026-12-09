"""Geist (OFL) text outlined to SVG paths. The font is fonts/Geist.ttf (SIL OFL 1.1, see fonts/OFL.txt)."""
import io
from functools import lru_cache
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

GEIST = Path(__file__).resolve().parent.parent / "fonts" / "Geist.ttf"


@lru_cache(maxsize=None)
def _font(wght):
    font = instancer.instantiateVariableFont(TTFont(GEIST), {"wght": wght})
    buf = io.BytesIO()
    font.save(buf)
    return font, buf.getvalue()


@lru_cache(maxsize=None)
def outline(text, wght=600, tracking=-0.025):
    """(d, (x0, y0, x1, y1)) for `text` at 1 em = 1 unit, baseline 0, SVG y-down."""
    font, data = _font(wght)
    face = hb.Face(data)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb.Font(face), buf, {"kern": True, "liga": False})
    order, gs, s, x = font.getGlyphOrder(), font.getGlyphSet(), 1.0 / face.upem, 0.0
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.5f}".rstrip("0").rstrip("."))
    bounds = BoundsPen(gs)
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        tf = (s, 0, 0, -s, x + pos.x_offset * s, 0)
        gs[order[info.codepoint]].draw(TransformPen(pen, tf))
        gs[order[info.codepoint]].draw(TransformPen(bounds, tf))
        x += pos.x_advance * s + tracking
    return pen.getCommands(), bounds.bounds


def placed(text, x, baseline, fill, cap=None, size=None, wght=600):
    """Outlined text with its left ink edge at x. Give `cap` (ink height above baseline) or `size` (em).
    Returns (svg, right edge x)."""
    d, (x0, y0, x1, _) = outline(text, wght)
    k = size if size else cap / -y0
    return (f'<path fill="{fill}" transform="translate({x - x0 * k:.2f} {baseline:.2f}) scale({k:.4f})" d="{d}"/>',
            x + (x1 - x0) * k)
