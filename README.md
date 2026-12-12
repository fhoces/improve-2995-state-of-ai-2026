# Improvement of "The state of AI in 2026: On the road to ROI" (McKinsey)

Dan Tinkoff, Lieven Van der Veken and Michael Chui, with Tara Balakrishnan, "The state of AI in 2026: On the road to
ROI", McKinsey Global Survey on AI, QuantumBlack, AI by McKinsey, August 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 11 December 2026. It holds code, notes and a test only. It holds no survey data, real or made up.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code or data, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for the GDP weights and for Exhibit 2, with every unstated choice as a switch, and a test on made-up files | the census project |

## How to get the data

- **Survey answers** of the 2025 and 2026 McKinsey Global Surveys on the state of AI: not public. Only McKinsey can
  grant access. The questionnaire is not published either; the answer codes the code expects are assumed and listed
  in `improved/out/layout.md`.
- **GDP by nation**: public, World Bank World Development Indicators (NY.GDP.MKTP.CD), fetched by
  `improved/code/00_fetch_gdp.py`. Address and hash in `improved/inputs/SOURCES.tsv`.

## Running

Python 3 with pandas and numpy. From `improved/`:

    python3 code/00_fetch_gdp.py
    python3 code/01_weights.py answers_2026.csv --out weighted_2026.csv
    python3 code/02_exhibit2.py weighted_2026.csv --out exhibit2_2026.csv

The test, which builds made-up files, runs the scripts and deletes the files: `python3 -I test/run_test.py`.
