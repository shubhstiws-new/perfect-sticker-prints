#!/usr/bin/env python3
"""Put your sticker pictures on one Avery 22817 sheet (12 round 2" labels), ready to print.

  python3 make_sheet.py my-stickers/*.png
  python3 make_sheet.py my-stickers/*.png --right 0.95 --up 0.28
  python3 make_sheet.py --test                      # ring test for plain paper

- Each picture fills a 2.125" circle: the 2" sticker plus a little extra ("bleed").
- Fewer than 12 pictures? They repeat to fill the sheet.
- --right / --up move everything (in mm) to fix your printer. Get the numbers from the ring test.
Needs Python 3 and Pillow (pip install pillow). Makes print-me.pdf (or ring-test.pdf).
"""
import argparse
import sys

from PIL import Image, ImageDraw, ImageOps

DPI = 600
COLS = [1.625, 4.25, 6.875]            # real label centres on Avery 22817, inches from the left edge
ROWS = [1.625, 4.2083, 6.7917, 9.375]  # inches from the top edge (measured on a real sheet)
LABEL = 2.0                            # the sticker you peel off
ART = 2.125                            # what we print: the sticker + 1/16" bleed all round


def inch(v):
    return round(v * DPI)


def page_with(draw_one, right_mm, up_mm):
    page = Image.new("RGB", (inch(8.5), inch(11)), "white")
    dx, dy = right_mm / 25.4 * DPI, -up_mm / 25.4 * DPI
    for k in range(12):
        draw_one(page, k, COLS[k % 3] * DPI + dx, ROWS[k // 3] * DPI + dy)
    return page


def sticker_sheet(pictures, right_mm, up_mm):
    size = inch(ART)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    pics = []
    for f in pictures:
        im = Image.open(f).convert("RGBA")
        im = ImageOps.fit(im, (size, size), Image.LANCZOS)    # centre-crop to a square, then scale
        flat = Image.new("RGB", im.size, "white")
        flat.paste(im, mask=im.split()[3])
        pics.append(flat)

    def one(page, k, cx, cy):
        page.paste(pics[k % len(pics)], (round(cx - size / 2), round(cy - size / 2)), mask)
    return page_with(one, right_mm, up_mm)


def ring_test(right_mm, up_mm):
    def one(page, k, cx, cy):
        d = ImageDraw.Draw(page)
        r = LABEL / 2 * DPI
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline="black", width=5)      # sticker edge
        r2 = ART / 2 * DPI
        for a in range(0, 360, 6):                                                   # dashed: bleed edge
            d.arc((cx - r2, cy - r2, cx + r2, cy + r2), a, a + 3, fill="gray", width=3)
        d.line((cx - 60, cy, cx + 60, cy), fill="black", width=4)
        d.line((cx, cy - 60, cx, cy + 60), fill="black", width=4)
        d.text((cx + 20, cy + 40), str(k + 1), fill="black", font_size=60)
    return page_with(one, right_mm, up_mm)


def main():
    ap = argparse.ArgumentParser(description="Make a print-ready Avery 22817 sticker sheet.")
    ap.add_argument("pictures", nargs="*", help="up to 12 pictures (PNG or JPG)")
    ap.add_argument("--right", type=float, default=0.0, help="mm to move everything right (negative = left)")
    ap.add_argument("--up", type=float, default=0.0, help="mm to move everything up (negative = down)")
    ap.add_argument("--test", action="store_true", help="make the ring test instead of stickers")
    ap.add_argument("-o", "--out", help="output PDF name")
    a = ap.parse_args()

    if a.test:
        page, out = ring_test(a.right, a.up), a.out or "ring-test.pdf"
    else:
        if not a.pictures:
            sys.exit("Give me some pictures, e.g.  python3 make_sheet.py my-stickers/*.png")
        if len(a.pictures) > 12:
            sys.exit("One sheet holds 12 stickers. Give me 12 pictures or fewer.")
        page, out = sticker_sheet(a.pictures, a.right, a.up), a.out or "print-me.pdf"
    page.save(out, "PDF", resolution=DPI, quality=95)
    print(f"Made {out}. Print it at 100% size (no 'fit to page').")


if __name__ == "__main__":
    main()
