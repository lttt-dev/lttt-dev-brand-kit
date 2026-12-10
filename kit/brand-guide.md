# lttt.dev mark: brand guide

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
| Black (seal ink) | `#000000` | `oklch(0.000 0.000 0)` |
| White (paper) | `#FFFFFF` | `oklch(1.000 0.000 0)` |
| Dark surface | `#141414` | `oklch(0.191 0.000 0)` |
| Muted text, light | `#71717A` | `oklch(0.552 0.014 286)` |
| Muted text, dark | `#A1A1AA` | `oklch(0.712 0.013 286)` |
| Grid dots, light | `#E9E9EB` | `oklch(0.935 0.003 0)` |
| Grid dots, dark | `#2B2B2E` | `oklch(0.290 0.005 286)` |

The mark is black and white only. Seal ink is black on light surfaces and white on dark surfaces (primary), or a white tile with black
ink (inverted). The wordmark is Geist SemiBold, outlined.

## Files

- `svg/`: `mark.svg` (currentColor), `mark-black.svg`, `mark-white.svg`, horizontal and stacked lockups in light and dark, `favicon.svg`
  (follows `prefers-color-scheme`), `mask-icon.svg` (one colour, Safari pinned tab).
- `png/`: transparent marks at 16, 32, 48, 64, 96, 128, 192, 256, 512, 1024. `-light` = black ink for light surfaces, `-dark` = white ink.
- `web/`: favicon.ico (16/32/48), apple-touch-icon (180), android-chrome (192, 512), maskable-512 (mark inside the 80% safe zone),
  mstile-150, site.webmanifest, head-snippet.html.
- `social/`: og (1200 x 630), twitter (1200 x 600), github-social (1280 x 640) in light and dark, avatar-500.
- `extension/`: icon-16, 32, 48, 128.
- `wallpapers/`: phone, desktop and dual-monitor, light and dark, plus a pure black / white set (`*-mono-black-*`). See below.

## Wallpapers

The seal sits on a faint dot grid whose pitch is one seal cell, so the mark and the texture share a unit. `hero` is the seal at about a
third of the screen height; `corner-tl`, `corner-tr`, `corner-bl` and `corner-br` put a small seal in the top-left, top-right,
bottom-left or bottom-right corner (on dual monitor: that corner of each screen). Phone: mark clear of the top 12% and bottom 8%. Dual monitor:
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
