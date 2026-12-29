"""Pictures for the two Medicaid care economy posts, in the new site design. Written to images/v2/ of each post in research-projects.

  medicaid-care-economy-viz    the cover and share picture: the map for the latest quarter
  medicaid-care-economy-post   the cover and share picture (new words beside the first cover's illustration) and the line chart

Needs matplotlib and Pillow, and the shared chart theme in ~/.claude/d4tp-process.

    python scripts/pictures.py <the first cover's illustration>
"""
import csv
import os
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
import d4tp_chart_style as d4  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path as P  # noqa: E402
from PIL import Image  # noqa: E402

from method import ROOT, SHARES, change, load  # noqa: E402
from shapes import states  # noqa: E402

POSTS = ROOT.parent / "research-projects" / "posts"
VIZ = POSTS / "medicaid-care-economy-viz/images/v2"
ESSAY = POSTS / "medicaid-care-economy-post/images/v2"
W, H = 1680, 1080
BLUE, GRAY = d4.ACCENT, "#8a939d"
FILL, DARK = ["#eaf2fa", "#cfe1f3", "#a9cae9", "#7aaddb", "#4587c4", "#0b5cab"], "#052a4e"     # as in src/template.html
d4.use()
plt.rcParams["hatch.linewidth"] = 1.1


def px(n):
    return n * 72 / d4.DPI


def cover(kicker, headline, subline, H=H):
    fig = plt.figure(figsize=(W / d4.DPI, H / d4.DPI), dpi=d4.DPI)
    y = (H - (40 + 62 + 76 * len(headline) + 26 + 48 * len(subline))) // 2 - 20
    fig.add_artist(plt.Rectangle((140 / W, 1 - (y + 8) / H), 64 / W, 8 / H, color=BLUE, transform=fig.transFigure))

    def t(y, s, size, font, c, w):
        fig.text(140 / W, 1 - y / H, s, fontsize=px(size), family=font, color=c, fontweight=w, va="top")
    t(y + 40, kicker, 30, "Inter", BLUE, "semibold")
    y += 102
    for s in headline:
        t(y, s, 64, "Schibsted Grotesk", d4.TEXT, "bold")
        y += 76
    y += 26
    for s in subline:
        t(y, s, 36, "Inter", d4.TEXT_MUTED, "normal")
        y += 48
    t(H - 138, "Data 4 The People", 28, "Inter", d4.TEXT, "semibold")
    return fig


def out(fig, p, share=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    d4.save(fig, p)
    plt.close(fig)
    if share:
        Image.open(p).convert("RGB").resize((1200, 630), Image.LANCZOS).save(p)
    print("wrote", p)


def map_cover(share):
    care, total = load()
    quarter = max(k[1] for k in total)
    h = 882 if share else H
    fig = cover("INTERACTIVE MAP", ["Medicaid-funded", "care and state", "job growth"], ["The year ending in", f"the {['first', 'second', 'third', 'fourth'][int(quarter[5]) - 1]} quarter of {quarter[:4]}"], h)
    w = 900
    ax = fig.add_axes([735 / W, 1 - (h / 2 + w * 496 / 828 / 2) / h, w / W, w * 496 / 828 / h])
    ax.axis("off")
    ax.set_xlim(44, 872)
    ax.set_ylim(501, 5)
    for name, rings in states().items():
        kind, d, t, _ = change(care, total, name, quarter)
        color = DARK if kind in ("only", "over") else "#ffffff" if kind == "fell" else FILL[sum(d / t >= s for s in SHARES[:6]) - 1]
        v, c = [], []
        for r in rings:
            v += r
            c += [P.MOVETO] + [P.LINETO] * (len(r) - 2) + [P.CLOSEPOLY]
        path = P(v, c)
        ax.add_patch(PathPatch(path, fc=color, ec=GRAY if kind == "fell" else "white", lw=.9))
        if kind == "only":
            ax.add_patch(PathPatch(path, fc="none", ec="#a4b3c2", lw=0, hatch="////"))
            ax.add_patch(PathPatch(path, fc="none", ec="white", lw=.9))
    out(fig, VIZ / f"medicaid-care-economy-viz-{'share-1200x630' if share else 'hero-1680x1080'}.png", share)


def essay_cover(picture, share):
    h = 882 if share else H
    fig = cover("JOBS AND AGING", ["How much states", "rely on care jobs", "for growth"], ["Medicaid-funded care,", "state by state"], h)
    im = Image.open(picture).convert("RGB")
    s = im.width
    w = round(s * 780 / h)
    x = min(150, s - w)
    im = im.crop((x, 0, x + w, s))
    ax = fig.add_axes([900 / W, 0, 780 / W, 1])
    ax.axis("off")
    ax.imshow(im, aspect="auto")
    out(fig, ESSAY / f"medicaid-care-economy-post-{'share-1200x630' if share else 'hero-1680x1080'}.png", share)


def line():
    rows = [(int(r["month"][:4]) + (int(r["month"][5:]) - .5) / 12, float(r["jobs_thousands"]) / 1000) for r in csv.DictReader(open(ROOT / "data/elderly_disability_services_jobs.csv")) if r["month"] <= "2026-04"]
    w, h = 1600, 960
    fig = plt.figure(figsize=(w / d4.DPI, h / d4.DPI), dpi=d4.DPI)
    ax = fig.add_axes([100 / w, 80 / h, 1290 / w, (h - 130) / h])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlim(1990, 2026.4)
    ax.set_ylim(0, 3.05)
    ax.set_yticks([0, 1, 2, 3], ["0", "1M", "2M", "3M"])
    ax.set_xticks([1990, 2000, 2010, 2020])
    ax.tick_params(length=0, labelsize=px(36), colors=d4.TEXT_MUTED)
    ax.grid(axis="y", color=d4.GRID if hasattr(d4, "GRID") else "#dde1e5", lw=1)
    ax.grid(axis="x", visible=False)
    ax.set_axisbelow(True)
    ax.plot(*zip(*rows), color=BLUE, lw=3.2, solid_joinstyle="round", clip_on=False)
    ax.plot(*rows[-1], "o", color=BLUE, ms=8, clip_on=False)
    ax.annotate(f"{rows[-1][1]:.2f}M\nApr 2026", rows[-1], (12, -2), textcoords="offset points", fontsize=px(36), color=BLUE, fontweight="semibold", va="center", annotation_clip=False)
    out(fig, ESSAY / "elderly-disability-services-jobs.png")


if __name__ == "__main__":
    line()
    for share in (False, True):
        map_cover(share)
        if len(sys.argv) > 1:
            essay_cover(sys.argv[1], share)
