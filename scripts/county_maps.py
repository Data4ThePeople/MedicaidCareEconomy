"""The two county maps in medicaid-care-economy-post: 20-year labor force change, April 2010 and April 2026.

Uses the data, county shapes and colors of the public repo Data4ThePeople/laus, which must sit beside this one.

    ../laus/.venv/bin/python scripts/county_maps.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "laus/scripts"))
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from charts_v2_maps import COLORS, DATA, NAMES, NODATA, band_table, d4, shapes  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

OUT = ROOT.parent / "research-projects/posts/medicaid-care-economy-post/images/v2/labor-force-change-by-county-2010-and-2026.png"
W, H = 1600, 2160
k = 72 / d4.DPI
d4.use()
bands = band_table(pd.read_parquet(DATA / "classified.parquet"))
fig = plt.figure(figsize=(W / d4.DPI, H / d4.DPI), dpi=d4.DPI)
for i, month in enumerate(("2010-04-01", "2026-04-01")):
    row = bands.loc[pd.Timestamp(month)].dropna().astype(int)
    print(month, len(row), "counties;", {n: int((row == j).sum()) for j, n in enumerate(NAMES)})
    top = 20 + i * 960
    fig.text(20 / W, 1 - (top + 12) / H, f"{pd.Timestamp(month):%B %Y}", fontsize=42 * k, fontweight="semibold", color=d4.TEXT, va="top")
    ax = fig.add_axes([130 / W, 1 - (top + 60 + 890) / H, 1340 / W, 884 / H])
    ax.set_xlim(35, 1000)
    ax.set_ylim(650, 13.5)
    ax.set_aspect("equal")
    ax.set_axis_off()
    patches, colors = [], []
    for f, _, _, rings in shapes():
        for r in rings:
            patches.append(Polygon(r, closed=True))
            colors.append(COLORS[row[f]] if f in row.index else NODATA)
    ax.add_collection(PatchCollection(patches, facecolor=colors, edgecolor=d4.BG, linewidth=.25))
for i in range(6):
    j = 5 - i
    x, y = 60 + 790 * (i // 3), 1985 + 58 * (i % 3)
    fig.add_artist(Rectangle((x / W, 1 - (y + 17) / H), 46 / W, 34 / H, facecolor=COLORS[j], edgecolor="none", transform=fig.transFigure))
    fig.text((x + 62) / W, 1 - y / H, NAMES[j], fontsize=36 * k, va="center", color=d4.TEXT)
OUT.parent.mkdir(parents=True, exist_ok=True)
d4.save(fig, OUT)
print("wrote", OUT)
