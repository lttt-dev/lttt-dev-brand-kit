"""Wallpapers. One quiet idea: the seal sits on a faint dot grid whose pitch is one seal cell, so the mark is built from the
same unit as the texture. Hero = seal at ~34% of the height; corner-tl/tr/bl/br = small seal in that corner (on dual: that corner of each screen).
Span (dual only) = one large seal centred on the seam, so each screen shows one half and the two halves join into the whole mark;
the seam falls exactly on a cell edge. Whole-pixel cells only."""
from core import *

SIZES = [("phone", 1179, 2556), ("phone", 1440, 3200), ("pc", 1920, 1080), ("pc", 2560, 1440), ("pc", 3840, 2160),
         ("dual", 5120, 1440), ("dual", 7680, 2160)]
REG = []
HALVES = []  # dual span split into -left / -right
MONO = []  # the pure black / white set  # layout records for the self-check
# Wallpapers the owner removed (2026-12-10). The build never writes these; check.py confirms they stay absent.
SKIP = frozenset(
    [f"dual-5120x1440-{v}-{m}.png" for v in ("mono-black", "primary-light")
     for m in ("hero", "corner-tl", "corner-tr", "corner-bl", "corner-br")]
    + [f"dual-5120x1440-primary-dark-{m}.png" for m in ("hero", "corner-tl", "corner-tr", "corner-bl")]
    + [f"dual-7680x2160-{v}-{m}.png" for v in ("mono-black", "primary-light", "primary-dark")
       for m in ("hero", "corner-tl", "corner-tr", "corner-bl", "corner-br")]
    + [f"dual-7680x2160-inverted-{t}-hero.png" for t in ("light", "dark")])
CORNERS = ("tl", "tr", "bl", "br")
MODES = ("hero",) + tuple(f"corner-{k}" for k in CORNERS)
DUAL_MODES = MODES + ("span",)


def modes(device):
    return DUAL_MODES if device == "dual" else MODES


def seal_img(v, theme, c):
    rows = VAR[v]["rows"]
    n = len(rows)
    ink = hexrgb(WHITE if theme == "dark" and v == "primary" else BLACK)
    mask = Image.new("L", (n, n), 0)
    mask.putdata([255 if ch == "." else 0 for r in rows for ch in r])
    big = mask.resize((n * c, n * c), Image.NEAREST)
    im = Image.new("RGBA", big.size, (255, 255, 255, 255) if v == "inverted" else ink + (255,))
    if v == "inverted":
        ink_layer = Image.new("RGBA", big.size, ink + (255,))
        im.paste(ink_layer, (0, 0), big)
        return im
    im.putalpha(big)
    return im


def layout(device, mode, W, H):
    if device == "phone":
        if mode == "hero":
            c = round(0.46 * W / 16)
            return c, [((W - 16 * c) // 2, round(0.58 * H) - 8 * c)]
        c = round(0.13 * W / 16)
        mx = round(0.08 * W)                       # side margin
        top, bottom = round(0.14 * H), round(0.895 * H) - 16 * c   # inside the 12%..92% safe band
        k = mode[-2:]
        return c, [(mx if k[1] == "l" else W - mx - 16 * c, top if k[0] == "t" else bottom)]
    if mode == "span":                             # dual: seam on the cell edge between columns 8 and 9
        c = round(0.6 * H / 16)
        return c, [(W // 2 - 8 * c, round(0.5 * H) - 8 * c)]
    halves = [(0, W)] if device == "pc" else [(0, W // 2), (W // 2, W)]
    if mode == "hero":
        c = round(0.34 * H / 16)
        cy = round(0.46 * H)
        out = []
        ox = None
        for a, b in halves:
            x = (a + b) // 2 - 8 * c
            if ox is None:
                ox = x
            x = ox + round((x - ox) / c) * c
            out.append((x, cy - 8 * c))
        return c, out
    c = max(2, round(0.05 * H / 16))
    m = round(0.05 * H)
    k = mode[-2:]
    y = m if k[0] == "t" else H - m - 16 * c
    return c, [((a + m) if k[1] == "l" else (b - m - 16 * c), y) for a, b in halves]


def build_mono(device, W, H, mode):
    """Pure two-colour wallpaper: the inverted seal (white outline, black inside, white letters) on #000000. No grid, no grey.
    Drawn on the cell grid with whole-pixel cells and no resampling, so only #000000 and #FFFFFF occur."""
    c, marks = layout(device, mode, W, H)
    im = Image.new("RGB", (W, H), (0, 0, 0))
    dr = ImageDraw.Draw(im)
    rows = VAR["inverted"]["rows"]
    boxes = []
    for x, y in marks:
        x0, y0 = x - c, y - c                      # the 18-cell tile reaches one cell beyond the 16-cell seal
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch == ".":
                    dr.rectangle([x0 + i * c, y0 + j * c, x0 + (i + 1) * c - 1, y0 + (j + 1) * c - 1], fill=(255, 255, 255))
        boxes.append((x0, y0, x0 + 18 * c, y0 + 18 * c))
    return im, boxes


def build(device, W, H, v, theme, mode):
    bg = DARK if theme == "dark" else WHITE
    dot = hexrgb(DOT_D if theme == "dark" else DOT_L)
    c, marks = layout(device, mode, W, H)
    im = Image.new("RGB", (W, H), hexrgb(bg))
    dr = ImageDraw.Draw(im)
    ox, oy = marks[0][0] % c, marks[0][1] % c
    d = max(2, round(c / 9))
    for gy in range(oy, H, c):
        for gx in range(ox, W, c):
            dr.rectangle([gx - d // 2, gy - d // 2, gx - d // 2 + d - 1, gy - d // 2 + d - 1], fill=dot)
    boxes = []
    off = 1 if v == "inverted" else 0
    for x, y in marks:
        s = seal_img(v, theme, c)
        im.paste(s, (x - off * c, y - off * c), s if v == "primary" else None)
        n = VAR[v]["cells"] * c
        boxes.append((x - off * c, y - off * c, x - off * c + n, y - off * c + n))
    return im, boxes
