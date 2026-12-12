# Improvement report: The state of AI in 2026 (McKinsey)

| | |
|---|---|
| Study | The state of AI in 2026: On the road to ROI |
| Authors | Dan Tinkoff, Lieven Van der Veken and Michael Chui, with Tara Balakrishnan (McKinsey), 2026 |
| Version used | Report PDF of August 2026, 31 pages, and its web edition, mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code written from the report; mark "our code" |
| Date | 11 December 2026 |
| Done by | Claude Opus 5.5 (search, plan and code) and Claude Opus 5.5 (coordination and checks), under the census project's improvement protocol |
| Cost | About 5 dollars at list prices (search, plan and code 3.07; coordination and filing about 2) |

## 1. Summary

The report gives survey shares weighted by each nation's share of world GDP, but McKinsey published no code and no
survey answers. This repository adds code, written from the report's description of its method, that builds the GDP
weights and the table of Exhibit 2, with every step the report leaves open as a named switch. The new score of 4
means the whole calculation now exists as code; it cannot be run to the report's numbers because the answers are private.

## 2. What the authors published

The report and its web edition. No code, no survey answers, no questionnaire. The places searched on 11 December 2026
and what each returned are in `original/README.md`: the report page and the three authors' pages (opened in a
browser), GitHub, OSF, Harvard Dataverse and Zenodo returned nothing of the authors; openICPSR did not answer.

## 3. What was improved

The main output is Exhibit 2 (report page 6): 40 percent of organizations with revenues of 1 billion dollars or more
were at least scaling AI agents in 2026, up from 27 percent in 2025, with the matching shares for smaller
organizations. `improved/code/01_weights.py` builds one weight per respondent so that each nation's weights add up to
its share of world GDP, as the report's method note describes. `improved/code/02_exhibit2.py` turns weighted answers
into the four phases of agent use by size group, rounded as printed. `improved/code/00_fetch_gdp.py` fetches the
public GDP series. `improved/out/layout.md` gives the answer file the code expects and the printed values to check against.

## 4. How it was checked

A test (`improved/test/run_test.py`) builds made-up answer files, runs the scripts and checks 12 properties: the
weights add up to the sample size and to each nation's GDP share, planted shares come back within 2 points, each
column adds to 100, and each switch changes only what it should. All 12 passed, run once by the code agent and again
from a fresh copy and from this repository by the coordinating agent. No number from the made-up files is kept. The
code has never run on real answers, so there is no comparison with the printed shares.

## 5. What it does not do

It does not reproduce any number of the report. It does not hold or guess the survey answers. It covers Exhibit 2
only, not the other exhibits. The answer codes are assumed, since the questionnaire is not published.

## 6. Choices the paper does not state

Eleven, each a switch with a default, listed in `improved/out/choices.tsv` with the report line it rests on. The
three that matter most: the form of the GDP weight (each nation's weights sum to its GDP share, or weights
proportional to GDP share); respondents without regular AI use counted as "No use of agents" (the report says its data
are rebased to the full sample); and the size cut at "1 billion or more" (the method note once says "more than").

## 7. How to get the data

The survey answers of the 2025 and 2026 McKinsey Global Surveys on the state of AI are held by McKinsey and are not
public; only McKinsey can grant access. None were obtained in the improvement. The GDP series is public (World Bank,
World Development Indicators, NY.GDP.MKTP.CD); its address and hash are in `improved/inputs/SOURCES.tsv`. The
repository holds no data.

## 8. How to run it

Python 3 with pandas and numpy. From `improved/`: `python3 code/00_fetch_gdp.py`, then
`python3 code/01_weights.py answers_2026.csv --out weighted_2026.csv`, then
`python3 code/02_exhibit2.py weighted_2026.csv --out exhibit2_2026.csv`. Run once per survey year. The test:
`python3 -I test/run_test.py`.

## 9. Files

`original/`: a README on what the authors published and where we searched. `improved/`: `code/` (three scripts),
`test/` (the test and its last result), `out/` (the expected answer layout and the table of choices), `inputs/`
(the address and hash of the GDP series, not the data), and `README.md` (scripts, switches, how to run).
