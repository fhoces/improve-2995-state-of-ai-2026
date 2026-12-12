# Input layout (row 2995, "The state of AI in 2026: On the road to ROI", McKinsey)

Line numbers refer to the text of the 31-page report PDF of August 2026 (census file database/text/2995/2.txt).

## Respondent file (CSV; McKinsey's survey answers, not public)

| column | type | meaning | source in the report |
|---|---|---|---|
| respondent_id | integer | one row per respondent | 1,719 participants (line 1825) |
| survey_year | integer | 2026 (or 2025 for the 2025 columns, a separate survey) | lines 165, 1825 |
| iso3 | text | respondent's nation, ISO 3166 alpha-3 | "97 nations", "each respondent's nation" (lines 1825 to 1826) |
| revenue_musd | number or empty | organization's annual revenue, millions of US dollars; empty = no answer | size cut lines 155, 164, 177, 1825; assumed numeric: if the questionnaire uses bands, map the band edges to a number first |
| ai_regular | 0, 1 or empty | organization regularly uses AI in at least one business function | lines 108 to 109, 163 |
| agent_use | none, experimenting, piloting, scaling, fully_scaled, dont_know, or empty (not asked) | extent of AI agent use | phase labels only (lines 170 to 173); the answer options are assumed, not in the report |

## GDP file (public)

inputs/wdi_gdp.csv: iso3, name, year, gdp_usd. World Bank, World Development Indicators, NY.GDP.MKTP.CD (GDP,
current US dollars), countries only, years 2024 and 2025. Fetched by code/00_fetch_gdp.py; address, date and
sha256 in inputs/SOURCES.tsv.

## Printed counts a run on the real answers must meet

1,719 respondents (line 1825); 1,521 asked the AI questions in 2026 (line 1407); 595 at organizations with
revenues of 1 billion dollars or more and 1,035 at smaller ones (line 164).
