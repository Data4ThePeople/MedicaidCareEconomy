# Datasets

## Quarterly Census of Employment and Wages (BLS)

`data/care_jobs.csv`, from the QCEW open data files (`https://data.bls.gov/cew/data/api/<year>/<quarter>/industry/<code>.csv`). Private ownership (code 5), state level, average of the three months in the quarter. First quarter of 2015 to the second quarter of 2026.

| Group | NAICS codes |
|---|---|
| Home and community-based services | 621610, 624120, 624310 |
| Long-term care facilities | 623110, 623311, 623312 |
| Behavioral health and disability support | 621420, 623210, 623220 |
| Family and community safety net | 624190, 624210 |

BLS hides a count when it could identify an employer. Those cells are blank in the file. For a window, an industry is counted only if BLS published it at both the start and the end, so a hidden count is never read as a loss or a gain. The hidden industry's jobs are still in the state total, so they fall under "all other jobs".

Checked December 29, 2026: filling each hidden count from the nearest published quarters gives the same list of states that would have lost jobs without care, for windows of 1, 2 and 3 years ending in each of the last three quarters. The closest call is Wyoming in the fourth quarter of 2025, where published care jobs rose by 107 and five industries are left out.
 In the second quarter of 2026, nine places had at least one hidden industry: Delaware, the District of Columbia, Hawaii, Maine, Mississippi, North Dakota, South Dakota, Vermont and Wyoming. Government-run care providers are not counted.

## State and Area Employment (BLS)

`data/state_jobs.csv`, series `SMU<state>000000000000001`: total nonfarm jobs, not seasonally adjusted, average of the three months in the quarter. It includes government jobs. It is a survey, and BLS revises it early each year.

## Services for the elderly and persons with disabilities, national (BLS)

`data/elderly_disability_services_jobs.csv`, series CES6562412001, seasonally adjusted, monthly since January 1990.

## How a state is classified

- Care jobs grew and the state lost jobs or was flat: hatched, darkest blue.
- Care jobs grew by more than the state total: darkest blue. All other jobs combined fell.
- Care jobs were part of the state's growth: a shade for the share, with steps at 2%, 5%, 10%, 20% and 30%.
- Care jobs fell or were flat: white, hatched.

The first two groups together are the states that would have lost jobs without the growth in care jobs. There were 39 in the year ending in the fourth quarter of 2025, and 26 in the year ending in the second quarter of 2026.
