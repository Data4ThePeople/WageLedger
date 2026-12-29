"""Covers (1680x1080) and share pictures (1200x630) for the two Wage Ledger posts, in the new site design.

  the-wage-ledger      seven common jobs, national pay ranges, drawn from data/national.csv.gz
  turning-over-rocks   new words beside a crop of the first cover's photo; the photo is not changed in any other way

Needs matplotlib and Pillow, and the shared chart theme in ~/.claude/d4tp-process.

    python scripts/pictures.py <folder to write to> [the first cover's photo]
"""
import math
import os
import sys
from pathlib import Path

sys.path[:0] = [os.path.expanduser("~/.claude/d4tp-process"), str(Path(__file__).resolve().parent)]
import d4tp_chart_style as d4  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from PIL import Image  # noqa: E402

from build import ANNUAL, load  # noqa: E402

OUT = Path(sys.argv[1])
W, H = 1680, 1080
WIDE, MID, LINE = "#cfe1f3", "#6fa5d6", "#052a4e"           # as in src/template.html
JOBS = {"15-1252": "Software developers", "29-1141": "Registered nurses", "25-2021": "Elementary school teachers", "47-2111": "Electricians",
        "53-3032": "Heavy truck drivers", "41-2011": "Cashiers", "35-3023": "Fast food workers"}
d4.use()


def px(n):
    return n * 72 / d4.DPI


def cover(kicker, headline, subline, h):
    fig = plt.figure(figsize=(W / d4.DPI, h / d4.DPI), dpi=d4.DPI)
    y = (h - (40 + 62 + 76 * len(headline) + 26 + 48 * len(subline))) // 2 - 20
    fig.add_artist(plt.Rectangle((140 / W, 1 - (y + 8) / h), 64 / W, 8 / h, color=d4.ACCENT, transform=fig.transFigure))

    def t(y, s, size, font, c, w):
        fig.text(140 / W, 1 - y / h, s, fontsize=px(size), family=font, color=c, fontweight=w, va="top")
    t(y + 40, kicker, 30, "Inter", d4.ACCENT, "semibold")
    y += 102
    for s in headline:
        t(y, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
        y += 76
    y += 26
    for s in subline:
        t(y, s, 36, "Inter", d4.TEXT_MUTED, "normal")
        y += 48
    t(h - 138, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")
    return fig


def out(fig, slug, share):
    p = OUT / slug / f"{slug}-{'share-1200x630' if share else 'hero-1680x1080'}.png"
    p.parent.mkdir(parents=True, exist_ok=True)
    d4.save(fig, p)
    plt.close(fig)
    if share:
        Image.open(p).convert("RGB").resize((1200, 630), Image.LANCZOS).save(p)
    print("wrote", p.name, Image.open(p).size)


def ledger(share):
    h = 882 if share else H
    rows = {r["OCC_CODE"]: [float(r[c]) for c in ANNUAL] for r in load("national") if r["OCC_CODE"] in JOBS and r["O_GROUP"] == "detailed"}
    fig = cover("INTERACTIVE TABLE", ["What jobs pay,", "from lowest", "to highest"], ["830 occupations, the U.S.", "and 393 metro areas"], h)
    x0, width = 760, 790
    step = 118 if not share else 98
    top = (h - step * len(JOBS) - 60) / 2
    lo, hi = math.log(18000), math.log(230000)
    X = lambda v: x0 + (math.log(v) - lo) / (hi - lo) * width
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(h, 0)
    ax.axis("off")
    say = lambda x, y, s, size=30, c=d4.TEXT, **k: ax.text(x, y, s, fontsize=px(size), color=c, family="Inter", **k)
    for i, code in enumerate(JOBS):
        a, b, m, c, z = rows[code]
        y = top + i * step
        say(x0, y + 30, JOBS[code], fontweight="semibold", va="baseline")
        say(x0 + width, y + 30, f"${m:,.0f}", fontweight="semibold", va="baseline", ha="right")
        for left, right, color in ((a, z, WIDE), (b, c, MID)):
            ax.add_patch(plt.Rectangle((X(left), y + 46), X(right) - X(left), 28, fc=color, ec="none"))
        ax.add_patch(plt.Rectangle((X(m) - 3, y + 40), 6, 40, fc=LINE, ec="none"))
    y = top + step * len(JOBS) + 40
    say(x0, y, "Bar: 10th to 90th percentile. Line: median.", 27, d4.TEXT_MUTED, va="baseline")
    out(fig, "the-wage-ledger", share)


def essay(photo, share):
    h = 882 if share else H
    fig = cover("DATA 4 THOUGHT", ["What people", "near you", "really earn"], ["Pay for 830 jobs in", "the U.S. and 393 metros"], h)
    im = Image.open(photo).convert("RGB")
    s = im.width
    # a plain crop around the man and the stones, same proportions as the space
    w = round(s * 780 / h)
    x = min(max(0, round(s * .46 - w / 2)), s - w)
    im = im.crop((x, 0, x + w, s)).resize((780, h), Image.LANCZOS)
    ax = fig.add_axes([900 / W, 0, 780 / W, 1])
    ax.axis("off")
    ax.imshow(im, aspect="auto")
    out(fig, "turning-over-rocks", share)


if __name__ == "__main__":
    for share in (False, True):
        ledger(share)
        if len(sys.argv) > 2:
            essay(sys.argv[2], share)
