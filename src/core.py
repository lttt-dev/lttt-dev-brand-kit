"""Shared pieces for the kit: the d1b cell map (cellmap.py, never edited), the two variants, colours, drawing helpers."""
import io
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent          # src/
ROOT = HERE.parent                               # repo root; every path in the kit is relative to it
sys.path.insert(0, str(HERE))
import resvg_py                                  # noqa: E402
import wordmark                                  # noqa: E402
from cellmap import D1B                          # noqa: E402
from geom import rect, svg_d, union              # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

U = 60
BLACK, WHITE, DARK = "#000000", "#FFFFFF", "#141414"
MUTED_L, MUTED_D = "#71717A", "#A1A1AA"
DOT_L, DOT_D = "#E9E9EB", "#2B2B2E"
TAGLINE = "Small web tools. Short links first."
FONT = ROOT / "fonts" / "Geist.ttf"

assert len(D1B) == 16 and all(len(r) == 16 for r in D1B)


def inv16(rows):
    return ["".join("#" if c == "." else "." for c in r) for r in rows]


# '.' = ink cell, '#' = paper cell.  primary: the field is ink, letters are paper.
# inverted: 18 cells = 1-cell ink border + the exact cell inverse of d1b (letters ink, field + ring paper).
VAR = {
    "primary": {"cells": 16, "rows": D1B, "rows16": D1B},
    "inverted": {"cells": 18, "rows": ["." * 18] + ["." + r + "." for r in inv16(D1B)] + ["." * 18], "rows16": inv16(D1B)},
}
VARIANTS = list(VAR)


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def solid_of(rows):
    cells = [rect(x * U, y * U, (x + 1) * U, (y + 1) * U) for y, r in enumerate(rows) for x, c in enumerate(r) if c == "."]
    return union(*cells)


def png(svg, w, h):
    return Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg, width=w, height=h)))).convert("RGBA")


def side(v):
    return VAR[v]["cells"] * U


def path_d(v):
    return svg_d(solid_of(VAR[v]["rows"]))


def mark_svg(v, fill="currentColor"):
    s = side(v)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" role="img"><title>lttt.dev</title>'
            f'<path fill="{fill}" fill-rule="evenodd" d="{path_d(v)}"/></svg>\n')


def seal(v, theme, x=0, y=0, size=None):
    """SVG fragment of the seal at (x, y), `size` wide. primary = ink seal (black on light, white on dark), letters are holes.
    inverted = light tile (white field, black border and letters) in both themes."""
    s = side(v)
    k = (size or s) / s
    inner = ""
    if v == "inverted":
        inner = f'<rect width="{s}" height="{s}" fill="{WHITE}"/>'
        ink = BLACK
    else:
        ink = WHITE if theme == "dark" else BLACK
    return (f'<g transform="translate({x:g} {y:g}) scale({k:.5f})">{inner}'
            f'<path fill="{ink}" fill-rule="evenodd" d="{path_d(v)}"/></g>')


def word_width(cap):
    return wordmark.placed("lttt.dev", 0, 0, "#000", cap=cap)[1]


def lockup_h(v, theme):
    s = side(v)
    fill = WHITE if theme == "dark" else BLACK
    word, right = wordmark.placed("lttt.dev", x=s + 260, baseline=s / 2 + 209, fill=fill, cap=418)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {right:.0f} {s}" role="img"><title>lttt.dev</title>'
            f'{seal(v, theme)}{word}</svg>\n')


def lockup_s(v, theme):
    s = side(v)
    fill = WHITE if theme == "dark" else BLACK
    ww = 1.3 * s
    cap = 418 * ww / word_width(418)
    gap = 0.2 * s
    W = max(s, ww)
    word, _ = wordmark.placed("lttt.dev", x=(W - ww) / 2, baseline=s + gap + cap, fill=fill, cap=cap)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {s + gap + cap:.0f}" role="img"><title>lttt.dev</title>'
            f'{seal(v, theme, (W - s) / 2, 0)}{word}</svg>\n')


def favicon_svg(v):
    s = side(v)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}"><title>lttt.dev</title>'
            f'<style>path{{fill:{BLACK}}}@media (prefers-color-scheme:dark){{path{{fill:{WHITE}}}}}</style>'
            f'<path fill-rule="evenodd" d="{path_d(v)}"/></svg>\n')


def render(svg, w, h=None):
    return png(svg, w, h or w)


# ---------------------------------------------------------------- bitmaps (whole pixels)
def cells_img(rows, ink, paper=None, k=1):
    """k px per cell, nearest. paper None = transparent."""
    n = len(rows)
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0) if paper is None else hexrgb(paper) + (255,))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c == ".":
                im.putpixel((x, y), hexrgb(ink) + (255,))
    return im.resize((n * k, n * k), Image.NEAREST) if k > 1 else im


def mono_png(v, n, ink):
    """Transparent mark in one ink. 16/32/48: the 16-cell grid at 1/2/3 px per cell. Larger: from the vector."""
    if n in (16, 32, 48):
        return cells_img(VAR[v]["rows16"], ink, None, n // 16)
    return render(mark_svg(v, ink), n)


def tile_png(v, n):
    """Opaque self-contained tile (black ink on white paper), same convention as the vector tile."""
    if n in (16, 32, 48):
        return cells_img(VAR[v]["rows16"], BLACK, WHITE, n // 16)
    s = side(v)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}"><rect width="{s}" height="{s}" fill="{WHITE}"/>'
           f'<path fill="{BLACK}" fill-rule="evenodd" d="{path_d(v)}"/></svg>')
    return render(svg, n)


def padded_tile(v, n, inner):
    """Tile at `inner` px centred on an n px square of the tile's edge colour (black for primary, white for inverted)."""
    bg = BLACK if v == "primary" else WHITE
    out = Image.new("RGBA", (n, n), hexrgb(bg) + (255,))
    t = tile_png(v, inner)
    off = (n - inner) // 2
    out.alpha_composite(t, (off, off))
    return out


def font(size, wght=600):
    f = ImageFont.truetype(str(FONT), size)
    f.set_variation_by_axes([wght])
    return f


def social_svg(v, theme, w, h):
    bg = DARK if theme == "dark" else WHITE
    ink = WHITE if theme == "dark" else BLACK
    muted = MUTED_D if theme == "dark" else MUTED_L
    s = round(0.42 * h)
    gap = round(0.11 * h)
    cap = 0.17 * h
    tsize = 0.052 * h
    ww = word_width(cap)
    tag_w = wordmark.placed(TAGLINE, 0, 0, "#000", size=tsize, wght=400)[1]
    gw = s + gap + max(ww, tag_w)
    x0 = (w - gw) / 2
    cy = h / 2
    wx = x0 + s + gap
    base = cy - 0.02 * h
    word, _ = wordmark.placed("lttt.dev", wx, base, ink, cap=cap)
    tag, _ = wordmark.placed(TAGLINE, wx, base + 0.115 * h, muted, size=tsize, wght=400)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{bg}"/>'
            f'{seal(v, theme, x0, cy - s / 2, s)}{word}{tag}</svg>')
