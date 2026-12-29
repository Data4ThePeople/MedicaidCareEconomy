"""The calculation behind the map, shared by the build script and the pictures.

For a state, a quarter and a window of 1, 2 or 3 years: the change in care jobs and the change in all jobs from the same
quarter that many years before. BLS hides an industry's count in a state when it could identify an employer. An
industry counts only if BLS published it at both ends of the window; a hidden count is never read as zero.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GROUPS = {
    "Home and community-based services": ["621610", "624120", "624310"],
    "Long-term care facilities": ["623110", "623311", "623312"],
    "Behavioral health and disability support": ["621420", "623210", "623220"],
    "Family and community safety net": ["624190", "624210"],
}
ALL = "All 11 care industries"
CODES = {ALL: sum(GROUPS.values(), []), **GROUPS}
SHARES = [0, .02, .05, .10, .20, .30, 1]


def load():
    care, total = {}, {}
    for r in csv.DictReader(open(ROOT / "data/care_jobs.csv")):
        care[r["state"], r["quarter"], r["naics"]] = float(r["jobs"]) if r["jobs"] not in ("", "0") else None
    for r in csv.DictReader(open(ROOT / "data/state_jobs.csv")):
        total[r["state"], r["quarter"]] = int(r["jobs"])
    return care, total


def before(quarter, years):
    return f"{int(quarter[:4]) - years}{quarter[4:]}"


def change(care, total, state, quarter, years=1, group=ALL):
    """(class, change in care jobs, change in all jobs, industries counted)

    only      care jobs grew while the state lost jobs or was flat
    over      care jobs grew by more than the state total, so all other jobs fell
    share     care jobs were part of the state's growth
    fell      care jobs fell or were flat
    hidden    BLS published no industry at both ends"""
    start = before(quarter, years)
    pairs = [(care[state, quarter, c], care[state, start, c]) for c in CODES[group]]
    pairs = [(a, b) for a, b in pairs if a is not None and b is not None]
    d, t = round(sum(a - b for a, b in pairs)), total[state, quarter] - total[state, start]
    kind = "hidden" if not pairs else "fell" if d <= 0 else "only" if t <= 0 else "over" if d > t else "share"
    return kind, d, t, len(pairs)
