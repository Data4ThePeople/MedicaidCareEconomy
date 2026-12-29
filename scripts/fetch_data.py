"""Download the two BLS series and write data/care_jobs.csv and data/state_jobs.csv.

  QCEW   private-sector jobs in the 11 care industries, by state, average of the three months in each quarter
  CES    total nonfarm jobs by state, not seasonally adjusted, average of the three months in each quarter

Run it after each quarterly QCEW release. Standard library only. Needs a free BLS API key in BLS_API_KEY
(https://data.bls.gov/registrationEngine/).

    python3 scripts/fetch_data.py
"""
import concurrent.futures as cf
import csv
import datetime
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, os.path.expanduser("~/.claude/d4tp-process"))
try:
    from d4tp_env import load_env
    load_env()
except ImportError:
    pass

ROOT = Path(__file__).resolve().parents[1]
FIRST = 2015
CODES = ["621420", "623210", "623220", "623110", "623311", "623312", "621610", "624120", "624310", "624190", "624210"]
FIPS = [f"{i:02d}" for i in range(1, 57) if i not in (3, 7, 14, 43, 52)]


def qcew(job):
    year, qtr, code = job
    url = f"https://data.bls.gov/cew/data/api/{year}/{qtr}/industry/{code}.csv"
    for attempt in range(3):
        try:
            text = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return job, None          # not released yet
            err = e
        except OSError as e:
            err = e
    else:
        raise SystemExit(f"{url}: {err}")
    out = {}
    for r in csv.DictReader(text.splitlines()):
        if r["own_code"] == "5" and r["area_fips"][2:] == "000" and r["area_fips"][:2] in FIPS:
            hidden = r["disclosure_code"] == "N"
            out[r["area_fips"][:2]] = "" if hidden else round(sum(int(r[f"month{m}_emplvl"]) for m in (1, 2, 3)) / 3, 2)
    return job, out


def ces():
    ids = {f"SMU{s}000000000000001": s for s in FIPS}
    out, names = {}, list(ids)
    for i in range(0, len(names), 50):
        body = {"seriesid": names[i:i + 50], "startyear": str(FIRST), "endyear": str(datetime.date.today().year), "registrationkey": os.environ["BLS_API_KEY"]}
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://api.bls.gov/publicAPI/v2/timeseries/data/", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=90))
        if r["status"] != "REQUEST_SUCCEEDED":
            raise SystemExit(r["message"])
        for s in r["Results"]["series"]:
            for d in s["data"]:
                m = int(d["period"][1:])
                if m <= 12 and d["value"] not in ("", "-"):
                    out.setdefault((ids[s["seriesID"]], int(d["year"]), (m + 2) // 3), []).append(float(d["value"]) * 1000)
    return {k: round(sum(v) / 3) for k, v in out.items() if len(v) == 3}


def main():
    names = {g["id"]: g["properties"]["name"] for g in json.load(open(ROOT / "src/states-10m.json"))["objects"]["states"]["geometries"]}
    jobs = [(y, q, c) for y in range(FIRST, datetime.date.today().year + 1) for q in (1, 2, 3, 4) for c in CODES]
    with cf.ThreadPoolExecutor(8) as pool:
        got = {j: v for j, v in pool.map(qcew, jobs) if v}
    quarters = sorted({j[:2] for j in got})
    assert all((y, q, c) in got for y, q in quarters for c in CODES), "a quarter is only partly released"
    total = ces()
    with open(ROOT / "data/care_jobs.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["state", "quarter", "naics", "jobs"])
        for s in FIPS:
            for y, q in quarters:
                w.writerows([names[s], f"{y}Q{q}", c, got[y, q, c].get(s, "")] for c in CODES)
    with open(ROOT / "data/state_jobs.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["state", "quarter", "jobs"])
        for s in FIPS:
            w.writerows([names[s], f"{y}Q{q}", total[s, y, q]] for y, q in quarters)
    print(len(quarters), "quarters, through", quarters[-1])


if __name__ == "__main__":
    main()
