#!/usr/bin/env python3
"""Put your sticker pictures on one Avery 22817 sheet (12 round 2" labels), ready to print.

  python3 make_sheet.py my-stickers/*.png
  python3 make_sheet.py my-stickers/*.png --right 0.95 --up 0.28
  python3 make_sheet.py 10=a.png 11=b.png 12=c.png --right 0.95 --up 0.28 --preview
  python3 make_sheet.py --test                      # ring test for plain paper

- Each picture fills a 2.125" circle: the 2" sticker plus a little extra ("bleed").
- Fewer than 12 plain picture paths? They repeat to fill the sheet.
- Want to save unused labels for later? Pass SLOT=FILE pairs (1..12); only those spots
  print, and the script verifies zero ink lands on the rest of the sheet.
  Tip: print the bottom row first (10, 11, 12) so the top labels stay intact when you
  feed the sheet back into a rear-tray printer later.
- --right / --up move everything (in mm) to fix your printer. Get the numbers from the ring test.
Needs Python 3 and Pillow (pip install pillow). Makes print-me.pdf (or ring-test.pdf).
"""
import argparse
import pathlib
import sys

from PIL import Image, ImageDraw, ImageOps

DPI = 600
COLS = [1.625, 4.25, 6.875]            # real label centres on Avery 22817, inches from the left edge
ROWS = [1.625, 4.2083, 6.7917, 9.375]  # inches from the top edge (measured on a real sheet)
LABEL = 2.0                            # the sticker you peel off
ART = 2.125                            # what we print: the sticker + 1/16" bleed all round


def inch(v):
    return round(v * DPI)


def fit_square_rgb(path, size):
    im = Image.open(path).convert("RGBA")
    im = ImageOps.fit(im, (size, size), Image.LANCZOS)    # centre-crop to a square, then scale
    flat = Image.new("RGB", im.size, "white")
    flat.paste(im, mask=im.split()[3])
    return flat


def page_with(draw_one, right_mm, up_mm, bg="white"):
    page = Image.new("RGB", (inch(8.5), inch(11)), bg)
    dx, dy = right_mm / 25.4 * DPI, -up_mm / 25.4 * DPI
    for k in range(12):
        draw_one(page, k, COLS[k % 3] * DPI + dx, ROWS[k // 3] * DPI + dy)
    return page


def sticker_sheet(pictures, right_mm, up_mm):
    size = inch(ART)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    pics = [fit_square_rgb(f, size) for f in pictures]

    def one(page, k, cx, cy):
        page.paste(pics[k % len(pics)], (round(cx - size / 2), round(cy - size / 2)), mask)
    return page_with(one, right_mm, up_mm)


def partial_sheet(slot_map, right_mm, up_mm, show_guides=False):
    size = inch(ART)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size - 1, size - 1), fill=255)
    pics = {slot: fit_square_rgb(path, size) for slot, path in slot_map.items()}

    def one(page, k, cx, cy):
        slot = k + 1
        if slot in pics:
            page.paste(pics[slot], (round(cx - size / 2), round(cy - size / 2)), mask)
        elif show_guides:
            d = ImageDraw.Draw(page)
            r = LABEL / 2 * DPI
            for a in range(0, 360, 8):
                d.arc((cx - r, cy - r, cx + r, cy + r), a, a + 4, fill="#c4bfb6", width=4)
            d.text((cx - 18, cy - 28), str(slot), fill="#9e988e", font_size=64)

    return page_with(one, right_mm, up_mm, bg="#f5f2ec" if show_guides else "white")


def assert_unused_blank(page, used_slots, right_mm, up_mm):
    dx, dy = right_mm / 25.4 * DPI, -up_mm / 25.4 * DPI
    r = round(LABEL / 2 * DPI)
    for slot in range(1, 13):
        if slot in used_slots:
            continue
        k = slot - 1
        cx, cy = round(COLS[k % 3] * DPI + dx), round(ROWS[k // 3] * DPI + dy)
        patch = page.crop((max(0, cx - r), max(0, cy - r), cx + r, cy + r)).convert("L")
        if patch.getextrema()[0] < 254:
            raise AssertionError(f"Unexpected ink on unused label {slot}!")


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


def parse_slots(items):
    slot_map = {}
    for item in items:
        slot_s, path = item.split("=", 1)
        try:
            slot = int(slot_s)
        except ValueError:
            sys.exit(f"Bad slot number in '{item}'. Use 1..12, e.g. 10=sticker.png")
        if not 1 <= slot <= 12:
            sys.exit(f"Slot must be between 1 and 12 (got {slot}).")
        slot_map[slot] = path
    return slot_map


def main():
    ap = argparse.ArgumentParser(description="Make a print-ready Avery 22817 sticker sheet.")
    ap.add_argument("pictures", nargs="*", help="up to 12 pictures (PNG/JPG), or SLOT=FILE pairs (1..12) for a partial sheet")
    ap.add_argument("--right", type=float, default=0.0, help="mm to move everything right (negative = left)")
    ap.add_argument("--up", type=float, default=0.0, help="mm to move everything up (negative = down)")
    ap.add_argument("--test", action="store_true", help="make the ring test instead of stickers")
    ap.add_argument("--preview", action="store_true", help="also save a PNG preview next to the PDF")
    ap.add_argument("-o", "--out", help="output PDF name")
    a = ap.parse_args()

    if a.test:
        page, out = ring_test(a.right, a.up), pathlib.Path(a.out or "ring-test.pdf")
        preview_page = page
    else:
        if not a.pictures:
            sys.exit("Give me some pictures, e.g.  python3 make_sheet.py my-stickers/*.png")
        has_slots = ["=" in p for p in a.pictures]
        if any(has_slots):
            if not all(has_slots):
                sys.exit("Don't mix plain paths and SLOT=FILE pairs. Use SLOT=FILE for every sticker on a partial sheet.")
            slot_map = parse_slots(a.pictures)
            page = partial_sheet(slot_map, a.right, a.up, show_guides=False)
            assert_unused_blank(page, set(slot_map), a.right, a.up)
            preview_page = partial_sheet(slot_map, a.right, a.up, show_guides=True) if a.preview else None
            out = pathlib.Path(a.out or "print-me.pdf")
            unused = sorted(set(range(1, 13)) - set(slot_map))
            print(f"Partial sheet: printing slots {sorted(slot_map)}; verified zero ink on unused slots {unused}.")
        else:
            if len(a.pictures) > 12:
                sys.exit("One sheet holds 12 stickers. Give me 12 pictures or fewer.")
            page = sticker_sheet(a.pictures, a.right, a.up)
            preview_page = page if a.preview else None
            out = pathlib.Path(a.out or "print-me.pdf")

    out.parent.mkdir(parents=True, exist_ok=True)
    if a.preview and preview_page is not None:
        prev = out.with_suffix(".preview.png")
        preview_page.resize((1275, 1650), Image.LANCZOS).save(prev, "PNG")
        print(f"Saved preview: {prev}")
    page.save(out, "PDF", resolution=DPI, quality=95)
    print(f"Made {out}. Print it at 100% size (no 'fit to page').")


if __name__ == "__main__":
    main()
