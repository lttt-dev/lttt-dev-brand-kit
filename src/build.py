#!/usr/bin/env python3
"""lttt.dev brand kit: primary (r7b d1b) and inverted. Regenerates everything under kit/.
Run from the repo root:  python -I src/build.py   (the self-check runs at the end and writes kit/self-check.txt).
Nothing outside kit/ is written."""
import hashlib
import json
import shutil
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from core import *  # noqa: E402,F403
import core  # noqa: E402
import wall  # noqa: E402
import guide  # noqa: E402
import check  # noqa: E402

OUT = ROOT / "kit"
EXPECT = {}   # relative path -> (w, h) for raster files
SVGS = []


def put_text(rel, text):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    if rel.endswith(".svg"):
        SVGS.append(rel)


def put_png(rel, im, opaque=False):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if opaque:
        im = im.convert("RGB")
    im.save(p, optimize=True)
    EXPECT[rel] = im.size


def head_snippet():
    return """<!-- lttt.dev head tags. Paths are examples: serve the web/ files from the site root. -->
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="mask-icon" href="/mask-icon.svg" color="#000000">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#ffffff" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#141414" media="(prefers-color-scheme: dark)">
<meta name="msapplication-TileColor" content="%s">
<meta property="og:image" content="/og-light.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="/twitter-light.png">
"""


def webmanifest(v):
    bg = "#000000" if v == "primary" else "#ffffff"
    return json.dumps({
        "name": "lttt.dev", "short_name": "lttt.dev", "start_url": "/", "display": "standalone",
        "background_color": bg, "theme_color": bg,
        "icons": [
            {"src": "/android-chrome-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "/android-chrome-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=2) + "\n"


def make_ico(images):
    """Minimal .ico with PNG-encoded entries, so the hand-hinted 16/32/48 bitmaps are kept byte for byte."""
    import io
    blobs = []
    for im in images:
        b = io.BytesIO()
        im.save(b, "PNG", optimize=True)
        blobs.append((im.size[0], b.getvalue()))
    out = struct.pack("<HHH", 0, 1, len(blobs))
    off = 6 + 16 * len(blobs)
    for w, data in blobs:
        out += struct.pack("<BBBBHHII", w, w, 0, 0, 1, 32, len(data), off)
        off += len(data)
    return out + b"".join(d for _, d in blobs)


def kit(v):
    k = f"{v}/"
    # ---- svg
    put_text(k + "svg/mark.svg", mark_svg(v))
    put_text(k + "svg/mark-black.svg", mark_svg(v, BLACK))
    put_text(k + "svg/mark-white.svg", mark_svg(v, WHITE))
    for t in ("light", "dark"):
        put_text(k + f"svg/lockup-horizontal-{t}.svg", lockup_h(v, t))
        put_text(k + f"svg/lockup-stacked-{t}.svg", lockup_s(v, t))
    put_text(k + "svg/favicon.svg", favicon_svg(v))
    put_text(k + "svg/mask-icon.svg", mark_svg(v, BLACK))
    # ---- png (transparent mono marks; black ink for light surfaces, white for dark)
    for n in (16, 32, 48, 64, 96, 128, 192, 256, 512, 1024):
        put_png(k + f"png/mark-{n}-light.png", mono_png(v, n, BLACK))
        put_png(k + f"png/mark-{n}-dark.png", mono_png(v, n, WHITE))
    # ---- web
    ico = [tile_png(v, n) for n in (16, 32, 48)]
    (OUT / k / "web").mkdir(parents=True, exist_ok=True)
    (OUT / k / "web" / "favicon.ico").write_bytes(make_ico(ico))
    apple_inner = 176 if v == "primary" else 180
    put_png(k + "web/apple-touch-icon.png", padded_tile(v, 180, apple_inner), True)
    put_png(k + "web/android-chrome-192.png", tile_png(v, 192) if v == "primary" else padded_tile(v, 192, 192), True)
    put_png(k + "web/android-chrome-512.png", tile_png(v, 512), True)
    put_png(k + "web/maskable-512.png", padded_tile(v, 512, 384 if v == "primary" else 396), True)
    put_png(k + "web/mstile-150.png", padded_tile(v, 150, 144), True)
    put_text(k + "web/site.webmanifest", webmanifest(v))
    put_text(k + "web/head-snippet.html", head_snippet() % ("#000000" if v == "primary" else "#ffffff"))
    # ---- social
    for t in ("light", "dark"):
        for name, w, h in (("og", 1200, 630), ("twitter", 1200, 600), ("github-social", 1280, 640)):
            put_png(k + f"social/{name}-{t}.png", render(social_svg(v, t, w, h), w, h), True)
    put_png(k + "social/avatar-500.png", padded_tile(v, 500, 496 if v == "primary" else 486), True)
    # ---- extension
    for n in (16, 32, 48):
        put_png(k + f"extension/icon-{n}.png", tile_png(v, n), True)
    put_png(k + "extension/icon-128.png", padded_tile(v, 128, 128 if v == "primary" else 126), True)


def put_halves(rel, im):
    """Dual span: also ship each screen's half on its own (-left / -right), for per-monitor wallpaper settings."""
    W, H = im.size
    parts = []
    for side, box in (("left", (0, 0, W // 2, H)), ("right", (W // 2, 0, W, H))):
        r = rel[:-4] + f"-{side}.png"
        put_png(r, im.crop(box), True)
        parts.append(r)
    wall.HALVES.append({"span": rel, "left": parts[0], "right": parts[1]})


def wallpapers():
    for device, W, H in wall.SIZES:
        for v in VARIANTS:
            for t in ("light", "dark"):
                for mode in wall.modes(device):
                    if mode.startswith("corner") and v == "inverted":
                        continue
                    rel = f"wallpapers/{device}-{W}x{H}-{v}-{t}-{mode}.png"
                    if rel.split("/")[-1] in wall.SKIP:
                        continue
                    im, boxes = wall.build(device, W, H, v, t, mode)
                    put_png(rel, im, True)
                    if mode == "span":
                        put_halves(rel, im)
                    wall.REG.append({"path": rel, "device": device, "w": W, "h": H, "variant": v, "theme": t, "mode": mode,
                                     "boxes": boxes})


def mono_wallpapers():
    for device, W, H in wall.SIZES:
        for mode in wall.modes(device):
            rel = f"wallpapers/{device}-{W}x{H}-mono-black-{mode}.png"
            if rel.split("/")[-1] in wall.SKIP:
                continue
            im, boxes = wall.build_mono(device, W, H, mode)
            put_png(rel, im, True)
            if mode == "span":
                put_halves(rel, im)
            wall.MONO.append({"path": rel, "device": device, "w": W, "h": H, "mode": mode, "boxes": boxes})


def manifest():
    files = []
    for p in sorted(OUT.rglob("*")):
        if not p.is_file() or "_scratch" in p.parts or p.name in ("manifest.json", "__pycache__") or p.suffix == ".pyc":
            continue
        rel = p.relative_to(OUT).as_posix()
        size = None
        if p.suffix == ".png":
            with Image.open(p) as im:
                size = f"{im.size[0]}x{im.size[1]}"
        elif p.suffix == ".svg":
            import re
            m = re.search(r'viewBox="0 0 (\d+) (\d+)"', p.read_text(encoding="utf-8"))
            size = f"viewBox {m.group(1)}x{m.group(2)}" if m else None
        elif p.suffix == ".ico":
            size = "16x16,32x32,48x48"
        files.append({"path": rel, "pixels": size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    (OUT / "manifest.json").write_text(json.dumps({"files": files, "count": len(files)}, indent=1) + "\n", encoding="utf-8", newline="\n")
    return len(files)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for d in ("primary", "inverted", "wallpapers"):
        shutil.rmtree(OUT / d, ignore_errors=True)
    for v in VARIANTS:
        kit(v)
    wallpapers()
    mono_wallpapers()
    guide.write(OUT, put_png, put_text, EXPECT)
    res = check.run(OUT, EXPECT, SVGS, wall.REG, wall.MONO, wall.HALVES)
    (OUT / "self-check.txt").write_text(res, encoding="utf-8", newline="\n")
    n = manifest() + 1
    print(res)
    print("files (incl. manifest.json):", n)


if __name__ == "__main__":
    main()
