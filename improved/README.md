# Row 2995: code for Exhibit 2 of "The state of AI in 2026: On the road to ROI" (McKinsey, August 2026)

Code written from the report, not by its authors. McKinsey published no code and no survey answers. This code
builds the weights by nation's share of global GDP and the shares of respondents by phase of AI agent use and by
organization size, in the layout of Exhibit 2 (report page 6). It cannot run on the real answers: they are
McKinsey's and not public. It was tested only on made-up files.

## Scripts

- code/00_fetch_gdp.py: fetches GDP in current US dollars (World Bank, World Development Indicators,
  NY.GDP.MKTP.CD), countries only, 2024 and 2025, to inputs/wdi_gdp.csv; writes inputs/SOURCES.tsv.
- code/01_weights.py RESPONDENTS --out WEIGHTED [--form poststrat|gdpshare] [--gdp-year 2025|2024]
  [--within full|size] [--gdp inputs/wdi_gdp.csv]: adds a column `weight` to the respondent file.
- code/02_exhibit2.py WEIGHTED --out TABLE.csv [--rebase full|asked5] [--cut ge|gt] [--dontknow drop|none]:
  writes the four phases by size group, unrounded and rounded (TABLE_rounded.csv).
- test/run_test.py: makes made-up files (header "MADE UP, FOR EXECUTION ONLY"), runs the scripts, writes only
  passed or failed to test/RESULT.txt, then deletes the made-up files.

## Input layout

out/layout.md. Every choice the report does not settle is in out/choices.tsv with its options and the report line.

## How to run

    python3 code/00_fetch_gdp.py
    python3 code/01_weights.py answers_2026.csv --out weighted_2026.csv
    python3 code/02_exhibit2.py weighted_2026.csv --out exhibit2_2026.csv

Run once per survey year (the 2025 columns of Exhibit 2 come from the 2025 survey). Python 3 with pandas and numpy.

## Getting the inputs

- GDP: public, World Bank API (code/00_fetch_gdp.py).
- Survey answers (2025 and 2026 McKinsey Global Surveys on the state of AI): not public. Only McKinsey can grant
  access. The questionnaire is not published either; the answer codes in out/layout.md are assumed.

## What would be a match

The 2026 share "At least scaling" for organizations with revenues of 1 billion dollars or more rounds to the
printed 40 (or lies within 4 percent of it in levels); the printed counts in out/layout.md are the first checks.
