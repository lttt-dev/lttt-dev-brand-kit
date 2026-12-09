# AGENTS.md

Source of truth for any AI or human working in this repo. Keep it short.

## What this is

The lttt.dev logo (a 16 x 16 cell seal, "r7b d1b"), its icons, social images and wallpapers, plus the Python scripts that build all of them. `README.md` has the long version.

## File map

- `src/cellmap.py` the approved mark as a cell map. `src/core.py` variants, colours, SVG/bitmap helpers.
- `src/wall.py` wallpapers (themed set and the `mono-black` set). `src/guide.py` guide and contact sheet.
- `src/check.py` self-check. `src/build.py` entry point: builds `kit/`, checks, writes the manifest.
- `kit/` generated output (primary/, inverted/, wallpapers/, guide, contact sheet, `manifest.json`, `self-check.txt`).
- `fonts/` Geist + OFL text. `requirements.txt` pinned versions.

## Rules

- Never hand-edit `kit/`. Change `src/`, then rebuild.
- The d1b cell map is the approved mark. Never alter its geometry.
- Colours come only from the brand guide (`src/core.py` constants). No new colours.
- Generated text files are written with LF (`newline="\n"`).
- Build: `python -I src/build.py` (venv: `python -m venv .venv`, `pip install -r requirements.txt`). It must end with `RESULT: ALL PASS`. Then check `git diff kit/` shows only intended changes.
- The manifest must stay reproducible: two runs give identical sha256 values. No timestamps, no randomness, no absolute paths.
- `mono-black` wallpapers are exactly two colours, #000000 and #FFFFFF: no grey, no dot grid, no anti-aliasing. Draw them on the cell grid with whole pixels; `check.py` enforces it.

## Add an asset or a wallpaper variant

1. Add the generator in `src/` (a function in `core.py` for icons, `wall.py` for wallpapers).
2. Call it from `build.py` through `put_png` / `put_text` so it lands in `EXPECT` and the manifest.
3. For wallpapers, add a record to a registry list (like `wall.REG` / `wall.MONO`) and a check in `check.py` (size, colours, placement).
4. Mention it in `guide.py` (and the contact sheet if it matters) and in the README file map.
5. Rebuild twice; confirm ALL PASS and an identical manifest.

## Release

1. Rebuild, ALL PASS, commit, push `main`.
2. Upload: `cdn upload public -Path <file or folder> -Tags brand` (wallpapers: `-Tags brand,wallpaper`).
3. Re-point aliases from an owner browser session (the CLI token cannot write aliases). `POST /api/aliases/rollback` undoes the last change.

| Alias | Kit file |
|---|---|
| `icon/svg` | `primary/svg/favicon.svg` |
| `icon/svg/inverted` | `inverted/svg/favicon.svg` |
| `icon/svg/mark` | `primary/svg/mark.svg` |
| `icon/ico` | `primary/web/favicon.ico` |
| `icon/png/16`, `32`, `48` | `primary/extension/icon-{16,32,48}.png` |
| `icon/png/180/apple-touch` | `primary/web/apple-touch-icon.png` |
| `icon/png/192` | `primary/web/android-chrome-192.png` |
| `icon/png/256` | `primary/png/mark-256-light.png` flattened on white |
| `icon/png/512` | `primary/web/android-chrome-512.png` |
| `icon/png/512/maskable` | `primary/web/maskable-512.png` |
| `og`, `og/light` | `primary/social/og-{dark,light}.png` |

## Licences

- Scripts: MIT (`LICENSE`).
- The mark and every image in `kit/`: (c) lttt.dev, all rights reserved, not MIT.
- Geist: SIL OFL 1.1 (`fonts/OFL.txt`).

## Do not

- No exploration or history rounds (r1-r7b) in this repo; only the final kit.
- No absolute paths anywhere; everything is relative to the repo root.
- No secrets, no `.env*`.
