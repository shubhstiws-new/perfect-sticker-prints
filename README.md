# Perfect round stickers at home 🖨️✨

Print 12 shiny round stickers on one sheet, and make every picture land right on its sticker.

<p align="center"><img src="images/wrong-to-right.gif" width="420" alt="First try missed the sticker by 3 mm. A ring test showed how far off it was. We nudged the picture. The second try fit within 0.2 mm."></p>

It took us a few tries. This page is the short version, so your first try works.

## What you need

<img src="images/you-need.png" alt="Canon PIXMA TS3722 printer, Canon 276 color ink, Avery 22817 round sticker sheets">

| | What | Price (about) |
|---|---|---|
| 🖨️ | Canon PIXMA TS3722 printer | $53 |
| 🎨 | Canon 276 **XL** color ink (the starter one runs out fast) | $43 |
| ⭕ | Avery 22817: 2" round, glossy, 12 stickers per sheet | $10 for 5 sheets |

## 4 steps

### 1. Draw your stickers

<img src="images/sheet-map.png" alt="Map of the sticker sheet with the real circle spots">

- Make each sticker a **square** picture with round art in it.
- Let the color go a little **past** the circle (the pink dashed line). Then tiny misses don't show.
- Keep words away from the edge.
- Want a guide? Use [`print-files/template-22817.svg`](print-files/template-22817.svg) (or the [PDF](print-files/template-22817.pdf)).

### 2. Do the ring test (on plain paper)

<img src="images/ring-check.png" alt="How to read the ring test">

Print [`print-files/ring-test.pdf`](print-files/ring-test.pdf) on **normal paper**. Then put it on top of a sticker sheet and hold both up to a window.

### 3. Nudge (only if the rings are off)

Our printer printed **0.95 mm too far left** and **0.28 mm too low**. So we push everything back:

```bash
python3 tools/make_sheet.py my-stickers/*.png --right 0.95 --up 0.28
```

That makes `print-me.pdf` with your 12 stickers on the real spots. (Needs Python and `pip install pillow`.)
Your printer may be different. Use your own ring test numbers. A ruler works fine.

### 4. Print

<img src="images/settings.png" alt="Print settings: Letter, 100%, glossy photo paper, high quality">

<img src="images/load.png" alt="How to load the sticker sheet into the back of the printer">

Let glossy stickers sit for 2–3 minutes before peeling so the ink dries smudge-free.

### Only need a few stickers? (Save the rest of the sheet)

Pass `SLOT=FILE` pairs (`1`–`12`, row by row) to print only the spots you need and keep the rest blank for later. Add `--preview` to inspect the sheet before spending ink:

```bash
python3 tools/make_sheet.py 10=a.png 11=b.png 12=c.png --right 0.95 --up 0.28 --preview
```

The script automatically verifies **zero ink** lands on the unused labels.

> **Tip:** Print the **bottom row first** (`10, 11, 12`). That keeps the top labels (`1–9`) flat and intact at the leading edge when you feed the same sheet back into a rear-tray printer later.

## The 3 secrets 🤫

1. **The circles are not where the internet says.** The published numbers put our stickers 3 mm off. The spots on the map above are measured from a real sheet.
2. **Every printer is a tiny bit off.** Test with rings first. Then nudge.
3. **Color past the edge.** Print the art 1/16" bigger than the sticker, so a small miss stays invisible.

---

<sub>Made by Shub (with help from Claude) after one Halloween + Diwali sticker night. Free to use: see [LICENSE](LICENSE).</sub>
