# Medicaid Care Economy

A map of how much of each state's job growth came from 11 care industries where Medicaid is a major source of payment, for every quarter since 2015.

## Links

- Map: https://data4thepeople.github.io/MedicaidCareEconomy/
- How it was built: https://www.data4thepeople.com/p/medicaid-care-economy-viz/
- Post: https://www.data4thepeople.com/p/medicaid-care-economy-post/

## What's here

- `dist/index.html`: the map, one self-contained page. GitHub Pages serves this folder.
- `src/`: the map's template and style sheet, and the state outlines (from the us-atlas project, built from Census Bureau files).
- `data/care_jobs.csv`: private-sector jobs by state, quarter and industry. A blank means BLS did not publish a count.
- `data/state_jobs.csv`: all nonfarm jobs by state and quarter.
- `data/elderly_disability_services_jobs.csv`: national monthly jobs in services for the elderly and persons with disabilities.
- `scripts/fetch_data.py`: downloads the BLS data.
- `scripts/method.py`: the calculation.
- `scripts/build_chart.py`: builds the map. It stops if a number published in the post does not match.
- `scripts/pictures.py`, `scripts/county_maps.py`: draw the pictures and covers for the two posts.
- `DATASETS.md`: what each dataset is and its known limits.

## Data sources

| Source | Used for |
|---|---|
| BLS, Quarterly Census of Employment and Wages (QCEW) | Jobs in the 11 care industries |
| BLS, State and Area Employment (CES) | All nonfarm jobs in each state |
| BLS, Current Employment Statistics, national | Jobs in services for the elderly and persons with disabilities |

## How to rebuild

```sh
export BLS_API_KEY=your-free-key
python3 scripts/fetch_data.py
python3 scripts/build_chart.py
```

New QCEW data comes out about five months after each quarter ends. The scripts that draw pictures also need matplotlib, Pillow and the Data 4 The People chart theme, which is not in this repo. The county maps use the data in the [laus](https://github.com/Data4ThePeople/laus) repo.

## Method notes

- Share of job growth = change in care jobs divided by change in all jobs, from a quarter to the same quarter 1, 2 or 3 years later.
- "Medicaid care economy" is our own grouping. BLS has no official category for it, and these industries have other sources of payment too.
- BLS hides an industry's count in a state when it could identify an employer. An industry counts only if BLS published it at both ends of the window.
