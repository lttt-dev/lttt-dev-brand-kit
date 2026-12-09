"""Self-check. Returns the text for self-check.txt."""
import re
import struct
from core import *
from PIL import ImageChops

def run(out, expect, svgs, reg, mono):
    lines, bad = [], 0

    def ok(cond, msg):
        nonlocal bad
        lines.append(("PASS  " if cond else "FAIL  ") + msg)
        if not cond:
            bad += 1

    # 1. raster files exist, exact size
    miss = [r for r in expect if not (out / r).exists()]
    wrong = [r for r, s in expect.items() if (out / r).exists() and Image.open(out / r).size != tuple(s)]
    ok(not miss and not wrong, f"{len(expect)} PNG files exist with the exact pixel size (missing {len(miss)}, wrong {len(wrong)})")
    # required list
    req = []
    for v in VARIANTS:
        req += [f"{v}/svg/{n}.svg" for n in ("mark", "mark-black", "mark-white", "lockup-horizontal-light", "lockup-horizontal-dark",
                                              "lockup-stacked-light", "lockup-stacked-dark", "favicon", "mask-icon")]
        req += [f"{v}/png/mark-{n}-{t}.png" for n in (16, 32, 48, 64, 96, 128, 192, 256, 512, 1024) for t in ("light", "dark")]
        req += [f"{v}/web/{n}" for n in ("favicon.ico", "apple-touch-icon.png", "android-chrome-192.png", "android-chrome-512.png",
                                          "maskable-512.png", "mstile-150.png", "site.webmanifest", "head-snippet.html")]
        req += [f"{v}/social/{n}-{t}.png" for n in ("og", "twitter", "github-social") for t in ("light", "dark")] + [f"{v}/social/avatar-500.png"]
        req += [f"{v}/extension/icon-{n}.png" for n in (16, 32, 48, 128)]
    req += ["brand-guide.md", "brand-guide.png", "contact-sheet.png"]
    ok(all((out / r).exists() for r in req), f"all {len(req)} required kit files present")
    want = {"og": (1200, 630), "twitter": (1200, 600), "github-social": (1280, 640)}
    sz_ok = all(Image.open(out / v / "social" / f"{n}-{t}.png").size == s for v in VARIANTS for n, s in want.items() for t in ("light", "dark"))
    sz_ok &= all(Image.open(out / v / "web" / n).size == s for v in VARIANTS for n, s in
                 (("apple-touch-icon.png", (180, 180)), ("android-chrome-192.png", (192, 192)), ("android-chrome-512.png", (512, 512)),
                  ("maskable-512.png", (512, 512)), ("mstile-150.png", (150, 150))))
    ok(sz_ok, "social, apple-touch, android, maskable, mstile sizes are exact")
    # 2. inverted = exact cell inverse inside the border
    iv = VAR["inverted"]["rows"]
    inner = all((iv[y + 1][x + 1] == ".") != (D1B[y][x] == ".") for y in range(16) for x in range(16))
    border = all(iv[0][i] == iv[17][i] == iv[i][0] == iv[i][17] == "." for i in range(18))
    ok(inner and border, "inverted master = 1-cell ink border + exact cell inverse of d1b (all 256 inner cells differ, border all ink)")
    # rasterise the shipped SVGs and compare to the cell maps
    for v in VARIANTS:
        n = VAR[v]["cells"]
        im = render((out / v / "svg" / "mark-black.svg").read_text(encoding="utf-8"), n * 20)
        good = all((im.getpixel((x * 20 + 10, y * 20 + 10))[3] > 128) == (VAR[v]["rows"][y][x] == ".") for y in range(n) for x in range(n))
        ok(good, f"{v}/svg/mark-black.svg rasterises to its cell map ({n}x{n})")
    # 3. svg colours, text
    for rel in svgs:
        t = (out / rel).read_text(encoding="utf-8")
        cols = set(c.upper() for c in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", t)) | set(re.findall(r"currentColor", t))
        if "<text" in t or len(cols) > 3:
            ok(False, f"{rel}: {len(cols)} colours, text={'<text' in t}")
    ok(not any("<text" in (out / r).read_text(encoding="utf-8") for r in svgs), f"{len(svgs)} SVGs: no <text>, wordmark outlined")
    over = [r for r in svgs if len(set(c.upper() for c in re.findall(r"#[0-9a-fA-F]{6}\b", (out / r).read_text(encoding="utf-8")))) > 3]
    ok(not over, f"{len(svgs)} SVGs: at most 3 colours each")
    # 4. whole pixels at 16/32/48
    bad_snap = []
    for v in VARIANTS:
        for t in ("light", "dark"):
            for n in (16, 32, 48):
                im = Image.open(out / v / "png" / f"mark-{n}-{t}.png").convert("RGBA")
                k = n // 16
                px = im.load()
                for cy in range(16):
                    for cx in range(16):
                        c0 = px[cx * k, cy * k]
                        if any(px[cx * k + i, cy * k + j] != c0 for i in range(k) for j in range(k)):
                            bad_snap.append((v, t, n, cx, cy))
                if {a for *_, a in im.getdata()} - {0, 255}:
                    bad_snap.append((v, t, n, "alpha"))
    ok(not bad_snap, "16/32/48 px mono PNGs: every cell is a k x k block of one colour, alpha only 0/255 (k = 1/2/3)")
    # 5. ico
    for v in VARIANTS:
        data = (out / v / "web" / "favicon.ico").read_bytes()
        _, typ, cnt = struct.unpack("<HHH", data[:6])
        sizes = [data[6 + 16 * i] for i in range(cnt)]
        ok(typ == 1 and sorted(sizes) == [16, 32, 48], f"{v}/web/favicon.ico has {cnt} sizes {sizes}")
    # 6. wallpapers
    wbad = []
    for r in reg:
        im = Image.open(out / r["path"]).convert("RGB")
        W, H = im.size
        if (W, H) != (r["w"], r["h"]):
            wbad.append((r["path"], "size"))
        ink = hexrgb(WHITE if r["theme"] == "dark" and r["variant"] == "primary" else BLACK)
        if r["variant"] == "inverted" and r["theme"] == "dark":
            ink = hexrgb(WHITE)
        from PIL import ImageChops
        diff = ImageChops.difference(im, Image.new("RGB", im.size, ink)).convert("L").point(lambda v: 255 if v == 0 else 0)
        if r["device"] == "dual":
            seam = W // 2
            for half, (a, b) in enumerate(((0, seam), (seam, W))):
                bb = diff.crop((a, 0, b, H)).getbbox()
                if bb is None:
                    wbad.append((r["path"], f"half {half} has no mark"))
                    continue
                if bb[2] >= (b - a) - 1 and half == 0 or bb[0] <= 0 and half == 1:
                    wbad.append((r["path"], f"half {half} mark touches the seam"))
            bb = diff.crop((seam - 2, 0, seam + 2, H)).getbbox()
            if bb:
                wbad.append((r["path"], "ink on the seam"))
            # each declared box lies wholly in one half
            for x0, y0, x1, y1 in r["boxes"]:
                if x0 < seam < x1:
                    wbad.append((r["path"], "box crosses seam"))
        if r["device"] == "phone":
            bb = diff.getbbox()
            if bb is None or bb[1] < 0.12 * H or bb[3] > 0.92 * H:
                wbad.append((r["path"], f"phone mark {bb} outside safe band"))
    ok(not wbad, f"{len(reg)} wallpapers: exact size; dual: one mark per half, none on the seam; phone: mark within 12%..92% of the height" + ("" if not wbad else f" {wbad[:4]}"))
    # mono wallpapers: exactly two colours, mark inside the frame, one mark per half on dual
    mbad = []
    for r in mono:
        im = Image.open(out / r["path"]).convert("RGB")
        if im.size != (r["w"], r["h"]):
            mbad.append((r["path"], "size"))
        cols = {c for _, c in im.getcolors(maxcolors=4)} if im.getcolors(maxcolors=4) else None
        if cols is None or not cols <= {(0, 0, 0), (255, 255, 255)} or len(cols) != 2:
            mbad.append((r["path"], f"colours {cols}"))
        for x0, y0, x1, y1 in r["boxes"]:
            if x0 < 0 or y0 < 0 or x1 > r["w"] or y1 > r["h"]:
                mbad.append((r["path"], "mark outside canvas"))
        if r["device"] == "dual":
            seam = r["w"] // 2
            if any(b[0] < seam < b[2] for b in r["boxes"]) or len(r["boxes"]) != 2:
                mbad.append((r["path"], "dual layout"))
        if r["device"] == "phone" and r["mode"] == "hero":
            bb = ImageChops.difference(im, Image.new("RGB", im.size, (0, 0, 0))).getbbox()
            if bb is None or bb[1] < 0.12 * r["h"] or bb[3] > 0.92 * r["h"]:
                mbad.append((r["path"], f"phone mark {bb} outside safe band"))
    ok(bool(mono) and not mbad, f"{len(mono)} mono wallpapers: exact size, only #000000 and #FFFFFF pixels (no anti-aliasing, no grey)" + ("" if not mbad else f" {mbad[:4]}"))
    lines.append("")
    lines.append(f"RESULT: {'ALL PASS' if bad == 0 else str(bad) + ' FAIL'}")
    return "\n".join(lines) + "\n"
