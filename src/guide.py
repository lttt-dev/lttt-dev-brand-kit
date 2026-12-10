"""brand-guide.md, brand-guide.png (one page) and contact-sheet.png."""
import math
from core import *

COLORS = [("Black (seal ink)", BLACK), ("White (paper)", WHITE), ("Dark surface", DARK),
          ("Muted text, light", MUTED_L), ("Muted text, dark", MUTED_D), ("Grid dots, light", DOT_L), ("Grid dots, dark", DOT_D)]


def oklch(h):
    r, g, b = [(v / 255) for v in hexrgb(h)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    r, g, b = lin
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = [math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s)]
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    C = math.hypot(a, bb)
    H = math.degrees(math.atan2(bb, a)) % 360 if C > 0.004 else 0
    return f"oklch({L:.3f} {C:.3f} {H:.0f})"


MD = """# lttt.dev mark: brand guide

The mark is a 16 x 16 cell seal: square corners, 0 and 90 degree strokes only. It comes in two variants. Both are built from the same
cell map (r7b d1b), so the letters never change.

## Variants

| | primary | inverted |
|---|---|---|
| Look | light letters cut into a dark field | dark letters on a light field, dark frame |
| Cells | 16 x 16 | 18 x 18: a 1-cell dark border around the exact cell inverse of primary |
| Vector | `primary/svg/mark.svg` | `inverted/svg/mark.svg` |
| Use | **default everywhere**: site favicon, app icons, social, lockups | dark surfaces (a light tile reads as the seal), stickers, avatars, places that need a bright tile |

Use primary unless you have a reason. Do not mix the two in one layout.

**Favicons.** The site favicons (`favicon.ico`, `favicon.svg`, apple-touch, android) use the **primary** variant by default. The
inverted kit ships the same files for dark surfaces. Its 16 / 32 / 48 px bitmaps are the plain 16-cell inverse (no border cell):
the ring becomes paper, so the tile is a light square with dark letters. That keeps every cell a whole number of pixels. From 64 px up,
the inverted bitmaps carry the 18-cell border and are rendered from the vector (18 does not divide the sizes evenly).

## Clear space

Keep **4 cells** (one quarter of the mark's width) free on every side. For the lockups, keep 4 cells of the mark around the whole lockup.
At favicon sizes, 1 cell is enough.

## Minimum sizes

| Item | Minimum |
|---|---|
| Primary mark, screen | 16 px (1 px per cell) |
| Inverted mark, screen | 16 px (plain 16-cell form); 36 px for the 18-cell form |
| Lockup, screen | 24 px tall |
| Print | 8 mm wide |

Below 48 px use the hand-hinted bitmaps in `png/` (16, 32, 48): one cell is 1, 2 or 3 whole pixels. Do not scale the SVG down to favicon size.

## Colour

| Name | Hex | OKLCH |
|---|---|---|
%s

The mark is black and white only. Seal ink is black on light surfaces and white on dark surfaces (primary), or a white tile with black
ink (inverted). The wordmark is Geist SemiBold, outlined.

## Files

- `svg/`: `mark.svg` (currentColor), `mark-black.svg`, `mark-white.svg`, horizontal and stacked lockups in light and dark, `favicon.svg`
  (follows `prefers-color-scheme`), `mask-icon.svg` (one colour, Safari pinned tab).
- `png/`: transparent marks at 16, 32, 48, 64, 96, 128, 192, 256, 512, 1024. `-light` = black ink for light surfaces, `-dark` = white ink.
- `web/`: favicon.ico (16/32/48), apple-touch-icon (180), android-chrome (192, 512), maskable-512 (mark inside the 80%% safe zone),
  mstile-150, site.webmanifest, head-snippet.html.
- `social/`: og (1200 x 630), twitter (1200 x 600), github-social (1280 x 640) in light and dark, avatar-500.
- `extension/`: icon-16, 32, 48, 128.
- `wallpapers/`: phone, desktop and dual-monitor, light and dark, plus a pure black / white set (`*-mono-black-*`). See below.

## Wallpapers

The seal sits on a faint dot grid whose pitch is one seal cell, so the mark and the texture share a unit. `hero` is the seal at about a
third of the screen height; `corner-tl`, `corner-tr`, `corner-bl` and `corner-br` put a small seal in the top-left, top-right,
bottom-left or bottom-right corner (on dual monitor: that corner of each screen). Phone: mark clear of the top 12%% and bottom 8%%. Dual monitor:
one image across two screens, one seal per screen, nothing on the seam. Dual `span` is the exception: one large seal centred on the
seam, so each screen shows one half and the two screens together show the whole mark; the seam falls exactly on a cell edge.
Each span image also comes split into `-span-left` and `-span-right` (one screen each), for setting a wallpaper per monitor.

The `mono-black` set is two colours only: #000000 and #FFFFFF, no grid, no grey, no anti-aliasing. It uses the inverted seal, so the frame
reads as a white outline, the inside is black and the letters are white. Hero and the four corner layouts, same sizes as above.

## Do not

- Round the corners, add diagonals or change any cell.
- Stretch, skew, rotate or mirror it.
- Recolour it (no brand colour, no gradient, no shadow, no outline, no glow).
- Redraw the letters, or set the wordmark in another font.
- Put it on a busy photo or on a mid-grey where black and white lose contrast.
- Show the primary and inverted marks side by side as if they were two brands.
- Crop it, or place it closer to an edge than 4 cells.
- Use the 18-cell inverted mark below 36 px; use the 16-cell form.
"""


def ft(sz, w=600):
    return font(sz, w)


def guide_png():
    W, H = 1600, 2480
    im = Image.new("RGB", (W, H), hexrgb(WHITE))
    d = ImageDraw.Draw(im)
    ink = hexrgb(BLACK)
    mut = hexrgb(MUTED_L)
    d.text((80, 70), "lttt.dev mark", font=ft(64), fill=ink)
    d.text((80, 150), "Brand guide: 16 x 16 cells, square corners, 0 / 90 degree strokes.", font=ft(26, 400), fill=mut)
    # variants
    def block(x, y, v, label, sub):
        s = 400
        k = s // VAR[v]["cells"]
        im.paste(render(seal(v, "light").join(['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">' % (side(v), side(v)), "</svg>"]), s), (x, y), None)
        d.text((x, y + s + 20), label, font=ft(34), fill=ink)
        d.text((x, y + s + 66), sub, font=ft(22, 400), fill=mut)
    def tile_img(v, theme, s):
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side(v)} {side(v)}">{seal(v, theme)}</svg>'
        return render(svg, s)
    y0 = 230
    for i, (v, label, sub) in enumerate((("primary", "Primary (default)", "Light letters cut into a dark field."),
                                         ("inverted", "Inverted", "Dark letters on a light field, dark frame."))):
        x = 80 + i * 760
        im.paste(tile_img(v, "light", 320), (x, y0), tile_img(v, "light", 320))
        dark = Image.new("RGB", (360, 360), hexrgb(DARK))
        t = tile_img(v, "dark", 320)
        dark.paste(t, (20, 20), t)
        im.paste(dark, (x + 340, y0 - 20))
        d.text((x, y0 + 370), label, font=ft(34), fill=ink)
        d.text((x, y0 + 416), sub, font=ft(22, 400), fill=mut)
    # clear space + minimum sizes
    y1 = 780
    d.text((80, y1), "Clear space: 4 cells on every side", font=ft(34), fill=ink)
    c = 20
    box = (80, y1 + 70, 80 + 24 * c, y1 + 70 + 24 * c)
    d.rectangle(box, outline=hexrgb(DOT_L), width=2)
    for i in range(0, 25):
        d.line([(80 + i * c, box[1]), (80 + i * c, box[3])], fill=hexrgb("#F4F4F5"))
        d.line([(80, box[1] + i * c), (box[2], box[1] + i * c)], fill=hexrgb("#F4F4F5"))
    d.rectangle([80 + 4 * c, box[1] + 4 * c, 80 + 20 * c, box[1] + 20 * c], outline=hexrgb("#A1A1AA"), width=2)
    im.paste(render(mark_svg("primary", BLACK), 16 * c), (80 + 4 * c, box[1] + 4 * c), render(mark_svg("primary", BLACK), 16 * c))
    d.text((80, box[3] + 16), "1 cell = 1/16 of the mark", font=ft(22, 400), fill=mut)
    x2 = 700
    d.text((x2, y1), "Minimum sizes", font=ft(34), fill=ink)
    xx = x2
    for n in (16, 32, 48):
        t = mono_png("primary", n, BLACK)
        im.paste(t, (xx, y1 + 80), t)
        d.text((xx, y1 + 80 + n + 10), f"{n} px", font=ft(20, 400), fill=mut)
        xx += n + 50
    xx += 30
    for n in (16, 32, 48):
        t = mono_png("inverted", n, BLACK)
        im.paste(t, (xx, y1 + 80), t)
        d.text((xx, y1 + 80 + n + 10), f"{n} px", font=ft(20, 400), fill=mut)
        xx += n + 50
    for i, line in enumerate(("Screen: 16 px. Below 48 px use the hinted PNGs.", "Inverted 18-cell form: 36 px and up.",
                              "Lockup: 24 px tall.  Print: 8 mm wide.", "",
                              "Primary is the default for favicons and apps.", "Inverted: dark surfaces, stickers, avatars.")):
        d.text((x2, y1 + 220 + i * 36), line, font=ft(24, 400), fill=ink)
    # colours
    y2 = 1420
    d.text((80, y2), "Colour", font=ft(34), fill=ink)
    for i, (name, hx) in enumerate(COLORS):
        x = 80 + (i % 4) * 370
        y = y2 + 70 + (i // 4) * 190
        d.rectangle([x, y, x + 100, y + 100], fill=hexrgb(hx), outline=hexrgb("#D4D4D8"), width=2)
        d.text((x + 120, y + 4), name, font=ft(22), fill=ink)
        d.text((x + 120, y + 38), hx, font=ft(22, 400), fill=mut)
        d.text((x + 120, y + 68), oklch(hx).replace("oklch(", "").rstrip(")"), font=ft(18, 400), fill=mut)
    # don'ts
    y3 = 1890
    d.text((80, y3), "Do not", font=ft(34), fill=ink)
    items = ["round corners, add diagonals", "stretch or skew", "recolour, gradient, shadow",
             "rotate", "put on busy photos or mid-grey", "use both variants as two brands"]
    base = render(mark_svg("primary", BLACK), 120)
    for i, text in enumerate(items):
        x = 80 + (i % 3) * 500
        y = y3 + 70 + (i // 3) * 220
        t = base
        if i == 0:
            t = base.resize((120, 120))
        if i == 1:
            t = base.resize((170, 100), Image.LANCZOS)
        if i == 2:
            t = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
            t.paste(Image.composite(Image.new("RGBA", (120, 120), (37, 99, 235, 255)), Image.new("RGBA", (120, 120), (0, 0, 0, 0)), base.split()[3]))
        if i == 3:
            t = base.rotate(15, expand=True, resample=Image.BICUBIC)
        if i in (4, 5):
            t = base
        im.paste(t, (x, y), t)
        # strike through
        d.line([(x - 4, y + 124), (x + 124, y - 4)], fill=(220, 38, 38), width=5)
        d.text((x, y + 150), text, font=ft(20, 400), fill=ink)
    return im


def contact_sheet(out):
    W = 2600
    im = Image.new("RGB", (W, 3600), hexrgb("#F4F4F5"))
    d = ImageDraw.Draw(im)
    fl = ft(24, 400)
    ink = hexrgb(BLACK)

    def panel(x, y, w, h, theme):
        d.rectangle([x, y, x + w, y + h], fill=hexrgb(DARK if theme == "dark" else WHITE))

    def paste(src, x, y):
        if src.mode == "RGBA":
            im.paste(src, (x, y), src)
        else:
            im.paste(src, (x, y))

    y = 40
    d.text((40, y), "lttt.dev final kit: primary (top) and inverted (bottom)", font=ft(40), fill=ink)
    y = 120
    for v in VARIANTS:
        d.text((40, y), v, font=ft(28), fill=ink)
        panel(40, y + 44, 1260, 500, "light")
        panel(1300, y + 44, 1260, 500, "dark")
        # large marks
        for i, theme in enumerate(("light", "dark")):
            ox = 60 + i * 1260
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {side(v)} {side(v)}">{seal(v, theme)}</svg>'
            paste(render(svg, 280), ox + (0 if i == 0 else 20), y + 70)
            # hinted sizes 16/32/48 on this surface, opaque tile and mono
            xx = ox + 330 + (0 if i == 0 else 20)
            for n in (16, 32, 48):
                m = mono_png(v, n, WHITE if theme == "dark" else BLACK)
                paste(m, xx, y + 90)
                t = tile_png(v, n)
                paste(t, xx, y + 90 + 80)
                d.text((xx, y + 90 + 150), f"{n}", font=ft(18, 400), fill=hexrgb(MUTED_D if theme == "dark" else MUTED_L))
                xx += 90
            # lockups
            for j, kind in enumerate(("h", "s")):
                svg = (lockup_h if kind == "h" else lockup_s)(v, theme)
                im_l = render(svg, 560, 220) if False else None
            lh = render(lockup_h(v, theme), 560, round(560 * side(v) / float(__import__("re").search(r'viewBox="0 0 (\d+) ', lockup_h(v, theme)).group(1))))
            paste(lh, ox + 640, y + 90)
            ls = lockup_s(v, theme)
            vw, vh = [float(a) for a in __import__("re").search(r'viewBox="0 0 (\d+) (\d+)"', ls).groups()]
            hh = 200
            paste(render(ls, round(hh * vw / vh), hh), ox + 640 + 580 if False else ox + 640, y + 90 + lh.size[1] + 20)
        y += 580
    # social
    d.text((40, y), "social", font=ft(28), fill=ink)
    y += 50
    x = 40
    for v in VARIANTS:
        for t in ("light", "dark"):
            im_s = Image.open(out / v / "social" / f"og-{t}.png")
            im_s.thumbnail((600, 400))
            paste(im_s, x, y)
            x += 620
    y += 340
    d.text((40, y), "web icons (apple-touch, android 192/512, maskable, mstile, avatar, extension)", font=ft(28), fill=ink)
    y += 50
    x = 40
    for v in VARIANTS:
        for rel, w in (("web/apple-touch-icon.png", 180), ("web/android-chrome-192.png", 180), ("web/maskable-512.png", 180),
                       ("web/mstile-150.png", 150), ("social/avatar-500.png", 180), ("extension/icon-128.png", 128)):
            t = Image.open(out / v / rel).convert("RGB")
            t = t.resize((w, w), Image.NEAREST if t.size[0] % w == 0 else Image.LANCZOS)
            paste(t, x, y)
            x += w + 20
        x += 40
    y += 240
    d.text((40, y), "wallpapers (hero: primary light / dark, inverted light / dark, mono black; dual: inverted dark / light hero, primary dark span)", font=ft(28), fill=ink)
    y += 50
    x = 40
    for rel in ("pc-2560x1440-primary-light-hero.png", "pc-2560x1440-primary-dark-hero.png", "pc-2560x1440-inverted-light-hero.png",
                "pc-2560x1440-inverted-dark-hero.png", "pc-2560x1440-mono-black-hero.png"):
        t = Image.open(out / "wallpapers" / rel)
        t.thumbnail((600, 340))
        paste(t, x, y)
        x += 620
    y += 360
    x = 40
    for rel in ("dual-5120x1440-inverted-dark-hero.png", "dual-5120x1440-inverted-light-hero.png", "dual-5120x1440-primary-dark-span.png"):
        t = Image.open(out / "wallpapers" / rel)
        t.thumbnail((820, 300))
        paste(t, x, y)
        x += 840
    y += 320
    x = 40
    for rel in ("phone-1179x2556-primary-light-hero.png", "phone-1179x2556-primary-dark-hero.png", "phone-1179x2556-inverted-light-hero.png",
                "phone-1179x2556-inverted-dark-hero.png", "phone-1440x3200-primary-dark-corner-br.png", "phone-1440x3200-primary-light-corner-tl.png"):
        t = Image.open(out / "wallpapers" / rel)
        t.thumbnail((340, 700))
        paste(t, x, y)
        x += 360
    y += 720
    return im.crop((0, 0, W, y))


def write(out, put_png, put_text, expect):
    rows = "\n".join(f"| {n} | `{h}` | `{oklch(h)}` |" for n, h in COLORS)
    put_text("brand-guide.md", MD % rows)
    put_png("brand-guide.png", guide_png(), True)
    put_png("contact-sheet.png", contact_sheet(out), True)
