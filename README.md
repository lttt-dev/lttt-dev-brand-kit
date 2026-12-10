# lttt.dev brand kit

The lttt.dev logo, its icon and social images, wallpapers, and the Python scripts that build all of them from one 16 x 16 bitmap.

## The mark

A square seal (a rectilinear Chinese-style *yinzhang*) that spells **L e T U** (Le Tu). It is a 16 x 16 cell bitmap with square corners and only 0 / 90 degree strokes. 16 cells divide 16, 32 and 48 px exactly (1, 2, 3 px per cell), so the favicon sizes are hand-exact pixels, not downscaled art. In the vector, one cell is 60 units in a 960 x 960 viewBox.

Two variants:

- **primary**: the field and ring are ink; the letters are holes (they show the page behind). Black on light, white on dark.
- **inverted**: a light tile with ink letters. It is an 18 x 18 master (a 1-cell ink border around the exact 16 x 16 inverse). Its 16 / 32 / 48 px PNGs and the `.ico` are the plain 16-cell inverse. Favicons use **primary** by default.

The wordmark is "lttt.dev" in Geist SemiBold, outlined to paths (no `<text>` in any SVG).

## File map

AI agents and contributors: read `AGENTS.md` first. `kit/` is generated; do not edit it by hand.

```
kit/
  primary/            same layout in inverted/
    svg/              mark.svg (currentColor), mark-black.svg, mark-white.svg, lockup-horizontal-{light,dark}.svg,
                      lockup-stacked-{light,dark}.svg, favicon.svg (follows prefers-color-scheme), mask-icon.svg
    png/              mark-{16,32,48,64,96,128,192,256,512,1024}-{light,dark}.png (transparent, one ink)
    web/              favicon.ico (16/32/48), apple-touch-icon.png, android-chrome-{192,512}.png, maskable-512.png,
                      mstile-150.png, site.webmanifest, head-snippet.html
    social/           {og,twitter,github-social}-{light,dark}.png, avatar-500.png
    extension/        icon-{16,32,48,128}.png
  inverted/           see above
  wallpapers/         {phone,pc,dual}-<W>x<H>-<variant>-<theme>-{hero,corner-tl,corner-tr,corner-bl,corner-br}.png
                      (corner-*: primary only; span: all variants, dual only, one seal split across the two screens;
                       each span also as -span-left / -span-right, one screen each)
                      {phone,pc,dual}-<W>x<H>-mono-black-{hero,corner-tl,corner-tr,corner-bl,corner-br}.png (only #000000 and #FFFFFF, no grid, no grey)
  brand-guide.md      rules and do / don't
  brand-guide.png     the guide as one image
  contact-sheet.png   everything at a glance
  manifest.json       path, pixel size and sha256 of every file
  self-check.txt      output of the checks in src/check.py
```

```
src/
  build.py     entry point: builds kit/, runs the checks, writes the manifest
  cellmap.py   the 16 x 16 cell map (r7b d1b)
  core.py      variants, colours, SVG and bitmap helpers
  geom.py      rectangles, union and path-to-SVG (skia-pathops)
  wordmark.py  Geist text outlined to SVG paths (uharfbuzz + fontTools)
  wall.py      wallpapers (themed, and the two-colour mono-black set)
  guide.py     brand-guide.md / .png and contact-sheet.png
  check.py     the self-check
fonts/         Geist.ttf and OFL.txt
```

## Rebuild

Python 3.14 was used (3.12+ should work). From the repo root:

```sh
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt     # Linux/macOS: .venv/bin/python
.venv/Scripts/python -I src/build.py
```

The build rewrites `kit/` and ends with `RESULT: ALL PASS` and the file count. Output is deterministic: the same inputs give byte-identical files, so `kit/manifest.json` is a reliable fingerprint and a git diff of `kit/` shows only real changes.

## Use it on a site

Copy what you need from `kit/primary/web/` to the site root and paste `kit/primary/web/head-snippet.html` into `<head>`:

```html
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="mask-icon" href="/mask-icon.svg" color="#000000">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141414" media="(prefers-color-scheme: dark)">
<meta property="og:image" content="/og-light.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="/twitter-light.png">
```

Or point at the CDN aliases below.

## CDN aliases

Hosted on the lttt.dev CDN (`https://cdn.lttt.dev/<alias>`). Each alias points at one kit file:

| Alias | Kit file | Note |
|---|---|---|
| `icon/svg` | `primary/svg/favicon.svg` | follows prefers-color-scheme; use as `<link rel="icon">` |
| `icon/svg/inverted` | `inverted/svg/favicon.svg` | |
| `icon/svg/mark` | `primary/svg/mark.svg` | `currentColor` mark |
| `icon/ico` | `primary/web/favicon.ico` | 16 / 32 / 48 |
| `icon/png/16` | `primary/extension/icon-16.png` | opaque hinted bitmap |
| `icon/png/32` | `primary/extension/icon-32.png` | |
| `icon/png/48` | `primary/extension/icon-48.png` | |
| `icon/png/180/apple-touch` | `primary/web/apple-touch-icon.png` | |
| `icon/png/192` | `primary/web/android-chrome-192.png` | |
| `icon/png/256` | derived: `primary/png/mark-256-light.png` flattened on white | the kit file is a transparent black seal whose letters are holes, so it vanishes on dark pages; the CDN copy is opaque |
| `icon/png/512` | `primary/web/android-chrome-512.png` | |
| `icon/png/512/maskable` | `primary/web/maskable-512.png` | |
| `og` | `primary/social/og-dark.png` | |
| `og/light` | `primary/social/og-light.png` | |

Browsers follow an alias change in about 60-90 s; Google's favicon cache and social crawlers lag by days.

## Roll out a new version

1. Change the cell map or scripts, rebuild, and check that `self-check.txt` says `ALL PASS`.
2. Upload the changed files with the CDN CLI: `cdn upload public -Path <file or folder> -Tags brand` (wallpapers: `-Tags brand,wallpaper`). Uploads are content-addressed: identical bytes share one URL.
3. Re-point the aliases to the new upload URLs from an owner session (the CLI token cannot write aliases): `POST /api/aliases` with `{"name": "icon/svg", "target": "/u/001/<hash>-favicon.svg"}`, one request per alias, from the dashboard at `https://cdn.lttt.dev/dashboard/aliases`.
4. If something is wrong, `POST /api/aliases/rollback` restores the previous target.

## Licences

- **Scripts** (`src/`, `requirements.txt`, build tooling): MIT, see `LICENSE`.
- **The lttt.dev mark, wordmark lockups, and every generated image in `kit/`** (logos, icons, social images, wallpapers, the guide): (c) lttt.dev, all rights reserved. They are not covered by the MIT licence.
- **Geist** (`fonts/Geist.ttf`): SIL Open Font License 1.1, see `fonts/OFL.txt`. The wordmark is Geist outlined to paths.
