"""Exhibit 2 (report page 6): extent of AI agent use by organization size, % of respondents, weighted.

Input: the weighted respondent table written by 01_weights.py.
Output: a table with one row per size group and the four phases as columns (percent, unrounded and rounded).

Switches (see out/choices.tsv):
  --rebase full (default): respondents not asked (no regular AI use) count as "No use of agents", so each
           column sums to 100 over the full sample (2.txt line 163: "rebased to the full sample"; the printed
           columns sum to 100).
  --rebase asked5: shares among those asked times the weighted share asked, with a fifth row "not asked".
  --cut ge (default, "1 billion or more", 2.txt lines 155, 164, 177) or gt ("more than", 2.txt line 1825).
  --dontknow drop (default: out of numerator and denominator) or none (counted as "No use of agents").
"""
import argparse
import pandas as pd

PHASES = ["No use of agents", "Experimenting", "Piloting", "At least scaling"]
MAP = {"none": "No use of agents", "experimenting": "Experimenting", "piloting": "Piloting",
       "scaling": "At least scaling", "fully_scaled": "At least scaling"}

def size_group(df, cut):
    r = df["revenue_musd"]
    big = (r >= 1000) if cut == "ge" else (r > 1000)
    g = pd.Series(pd.NA, index=df.index, dtype="object")
    g[r.notna() & big] = "1 billion or more" if cut == "ge" else "more than 1 billion"
    g[r.notna() & ~big] = "under 1 billion" if cut == "ge" else "1 billion or less"
    return g

def phase(df, rebase, dontknow):
    asked = df["ai_regular"] == 1
    ph = df["agent_use"].map(MAP)
    dk = asked & (df["agent_use"] == "dont_know")
    if dontknow == "none":
        ph[dk] = "No use of agents"
    if rebase == "full":
        ph[~asked & df["ai_regular"].notna()] = "No use of agents"
    else:
        ph[~asked & df["ai_regular"].notna()] = "not asked"
    return ph

def exhibit2(df, rebase="full", cut="ge", dontknow="drop"):
    df = df.copy()
    df["size_group"] = size_group(df, cut)
    df["phase"] = phase(df, rebase, dontknow)
    df = df[df["size_group"].notna() & df["phase"].notna()]
    cols = PHASES + (["not asked"] if rebase == "asked5" else [])
    t = df.pivot_table(index="size_group", columns="phase", values="weight", aggfunc="sum", fill_value=0.0)
    t = t.reindex(columns=cols, fill_value=0.0)
    t = 100 * t.div(t.sum(axis=1), axis=0)
    t["n_unweighted"] = df.groupby("size_group").size()
    return t

def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("weighted")
    p.add_argument("--rebase", default="full", choices=["full", "asked5"])
    p.add_argument("--cut", default="ge", choices=["ge", "gt"])
    p.add_argument("--dontknow", default="drop", choices=["drop", "none"])
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    df = pd.read_csv(a.weighted)
    t = exhibit2(df, a.rebase, a.cut, a.dontknow)
    t.to_csv(a.out)
    r = t.copy()
    for c in r.columns:
        if c != "n_unweighted":
            r[c] = r[c].round(0).astype(int)
    r.to_csv(a.out.replace(".csv", "_rounded.csv"))
    print(f"wrote {a.out} and the rounded table")

if __name__ == "__main__":
    main()
