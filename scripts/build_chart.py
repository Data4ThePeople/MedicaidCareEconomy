"""Build dist/index.html from data/. Standard library only. The build stops if a number published in the essay does not match.

    python3 scripts/build_chart.py
"""
import json
from method import ALL, CODES, ROOT, change, load
from shapes import states

SHORT = {"District of Columbia": "DC"}


def path(rings):
    return "".join("M" + "L".join(f"{x:g} {y:g}" for x, y in r) + "Z" for r in rings)


def main():
    care, total = load()
    names = sorted({k[0] for k in total})
    quarters = sorted({k[1] for k in total})
    q4 = {s: change(care, total, s, "2025Q4") for s in names}
    kinds = [v[0] for v in q4.values()]
    assert (kinds.count("only"), kinds.count("over")) == (30, 9), kinds
    assert q4["California"][2] == 14467 and q4["Maryland"][2] == -60100, (q4["California"], q4["Maryland"])
    shapes = states()
    codes = CODES[ALL]
    data = {"q": quarters, "codes": codes, "groups": {g: [codes.index(c) for c in v] for g, v in CODES.items()},
            "s": [{"n": s, "d": path(shapes[s]), "t": [total[s, q] for q in quarters],
                   "c": [[None if care[s, q, c] is None else round(care[s, q, c], 1) for q in quarters] for c in codes]} for s in names]}
    html = (ROOT / "src/template.html").read_text()
    for k, v in {"/*__D4CSS__*/": (ROOT / "src/d4tp_chart.css").read_text(), "__DATA__": json.dumps(data, separators=(",", ":")).replace(".0,", ",").replace(".0]", "]")}.items():
        assert html.count(k) == 1, (k, html.count(k))
        html = html.replace(k, v)
    out = ROOT / "dist/index.html"
    out.write_text(html)
    print("wrote", out, f"{out.stat().st_size:,} bytes, {quarters[0]} to {quarters[-1]}")


if __name__ == "__main__":
    main()
