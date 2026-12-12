"""Weights by nation's share of global GDP (report, 2.txt line 1826: "the data are weighted by the contribution of
each respondent's nation to global GDP").

Input: a respondent file (see out/layout.md) and inputs/wdi_gdp.csv.
Output: the respondent table with a column `weight`.

Switches (see out/choices.tsv):
  --form poststrat (default): weight = GDP share of nation among nations present / respondent share of nation,
         so each nation's weights sum to its GDP share times N.
  --form gdpshare: weight proportional to the nation's GDP share, not divided by its respondent count.
  --gdp-year 2025 (default) or 2024; a nation with no value for that year takes its latest earlier value.
  --within full (default: weights computed on the full sample) or size (computed within each size group).
"""
import argparse, sys
import pandas as pd

def gdp_table(gdp_path, year):
    g = pd.read_csv(gdp_path, comment="#")
    g = g[g["year"] <= year].sort_values("year").groupby("iso3").tail(1)
    return g.set_index("iso3")["gdp_usd"]

def add_weights(df, gdp, form="poststrat", within="full", size_col="size_group"):
    df = df.copy()
    missing = sorted(set(df["iso3"]) - set(gdp.index))
    if missing:
        raise SystemExit(f"no GDP value for nations: {missing}")
    groups = [("all", df.index)] if within == "full" else list(df.groupby(size_col).groups.items())
    df["weight"] = float("nan")
    for _, idx in groups:
        sub = df.loc[idx]
        n = len(sub)
        nations = sub["iso3"].unique()
        gshare = gdp.loc[nations] / gdp.loc[nations].sum()
        if form == "poststrat":
            rshare = sub["iso3"].value_counts() / n
            w = sub["iso3"].map(gshare / rshare)
        elif form == "gdpshare":
            w = sub["iso3"].map(gshare)
        else:
            raise SystemExit(f"unknown form {form}")
        df.loc[idx, "weight"] = w * n / w.sum()
    return df

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("respondents")
    p.add_argument("--gdp", default="inputs/wdi_gdp.csv")
    p.add_argument("--form", default="poststrat", choices=["poststrat", "gdpshare"])
    p.add_argument("--gdp-year", type=int, default=2025)
    p.add_argument("--within", default="full", choices=["full", "size"])
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    df = pd.read_csv(a.respondents, comment="#")
    if a.within == "size":
        from importlib import import_module
        sys.path.insert(0, __import__("os").path.dirname(__file__))
        df["size_group"] = import_module("02_exhibit2").size_group(df, "ge").fillna("no size answer")
    out = add_weights(df, gdp_table(a.gdp, a.gdp_year), a.form, a.within)
    out.to_csv(a.out, index=False)
    print(f"wrote {a.out}: {len(out)} respondents, weights sum {out['weight'].sum():.1f}")

if __name__ == "__main__":
    main()
