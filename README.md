# NHANES survey design: high blood pressure and diabetes in US adults

Survey-weighted estimates, with correct error margins, from the US NHANES 2017 to 2018 data, written in Python and tested. Built by Mubarak Adedeji. The data is public and comes from the US CDC.

![CI](https://github.com/Mubydeji/nhanes-survey-design/actions/workflows/ci.yml/badge.svg)

**Read the result first:** [docs/brief.md](docs/brief.md) (one page, plain language).

| | High blood pressure | Diabetes |
|---|---|---|
| All US adults | 34.0% (95% CI 30.6 to 37.6) | 13.4% (95% CI 12.1 to 14.8) |

## Run it

    make test        # lint, then 22 tests, on the stored data
    make outputs     # rebuild the three tables in outputs/

The data files are stored in `data/raw` with their SHA-256 checksums. `python scripts/fetch_data.py` downloads them again from the CDC and checks them. Python 3.12 or newer.

## What is in here

| Path | What it does |
|---|---|
| `src/nhanes_design/survey.py` | The estimator: weighted proportion, linearised standard error, logit confidence interval, design effect |
| `src/nhanes_design/prepare.py` | Joins the five NHANES files and defines the two outcomes |
| `src/nhanes_design/run.py` | Writes the three output tables and their checksums |
| `scripts/fetch_data.py` | Downloads and verifies the raw files |
| `outputs/` | Stored result tables (overall, by sex, by age group) and `CHECKSUMS.sha256` |
| `docs/brief.md` | The plain-language brief |

## Method

The sample is stratified and clustered, so the standard error cannot come from the usual formula. The code uses Taylor linearisation with PSUs (the sampling areas) treated as drawn with replacement inside strata, which is the NHANES convention. Subgroups keep the full design, so the degrees of freedom stay at 15 (30 PSUs minus 15 strata). The confidence interval is built on the logit scale, so it stays between 0 and 100%. The design effect is the design variance divided by p(1 - p) / n.

## How it is checked

- Hand-worked case: a tiny sample whose answer I worked out on paper (estimate 0.375, standard error 0.125) must match.
- Second calculation of the estimate: a weighted regression must give the same prevalence within 0.001 for both outcomes on the real data.
- Second calculation of the error: a delete-one-PSU jackknife must give a standard error within 10% of the linearised one. On the real data the two agree to the fourth decimal.
- Rules for the two outcomes are tested on small made-up cases, including the 140/90 boundary.
- The stored outputs must match a fresh run, byte for byte, and the raw files must match their checksums.

CI runs lint and the tests on Python 3.12 and 3.13, scans the whole history for secrets, and checks the author of every commit.

## What this does not do

I did not compare my numbers with Stata or R's survey package, because I have no Stata licence. The two internal cross-checks above test the code against itself and against standard formulas, not against another program. Someone with R can compare the tables in `outputs/` with `survey::svyciprop` using the same design (strata `SDMVSTRA`, PSU `SDMVPSU`, weight `WTMEC2YR`).

## Data and licence

NHANES data is published by the US National Center for Health Statistics and is in the public domain. Code: MIT, see `LICENSE`.
