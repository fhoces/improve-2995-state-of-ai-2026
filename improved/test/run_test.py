"""Execution test on MADE-UP files. Writes only "passed" or "failed" per check to test/RESULT.txt.
No share or weight from the made-up files is printed or saved outside test/tmp/."""
import importlib, os, subprocess, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "code"))
W1 = importlib.import_module("01_weights")
E2 = importlib.import_module("02_exhibit2")
TMP = os.path.join(HERE, "tmp"); os.makedirs(TMP, exist_ok=True)
GDP = os.path.join(TMP, "gdp_madeup.csv")
rng = np.random.default_rng(2995)

# made-up GDP for 20 made-up nations (codes X01..X20)
nations = [f"X{i:02d}" for i in range(1, 21)]
with open(GDP, "w") as f:
    f.write("# MADE UP, FOR EXECUTION ONLY\n")
pd.DataFrame({"iso3": nations, "name": nations, "year": 2025,
              "gdp_usd": rng.uniform(1, 50, 20) * 1e11}).to_csv(GDP, mode="a", index=False)

# planted shares by size group among those asked (sum 1); planted AI-use share by size
PLANT = {"big": [0.20, 0.20, 0.20, 0.40], "small": [0.40, 0.25, 0.15, 0.20]}
AIUSE = {"big": 0.9, "small": 0.8}
CODES = ["none", "experimenting", "piloting", "scaling"]

def make(n, one_nation=False):
    iso = np.array(["X01"] * n) if one_nation else rng.choice(nations, n, p=rng.dirichlet(np.ones(20)))
    big = rng.random(n) < 0.36
    rev = np.where(big, rng.uniform(1000, 50000, n), rng.uniform(1, 999, n))
    rev[rng.random(n) < 0.05] = np.nan
    ai = np.array([rng.random() < AIUSE["big" if b else "small"] for b in big]).astype(int)
    use = []
    for b, a in zip(big, ai):
        if not a:
            use.append(np.nan); continue
        c = rng.choice(CODES, p=PLANT["big" if b else "small"])
        if c == "scaling" and rng.random() < 0.3:
            c = "fully_scaled"
        use.append(c)
    use = np.array(use, dtype=object)
    dk = (ai == 1) & (rng.random(n) < 0.03)
    use[dk] = "dont_know"
    return pd.DataFrame({"respondent_id": range(n), "survey_year": 2026, "iso3": iso, "revenue_musd": rev,
                         "ai_regular": ai, "agent_use": use})

res = []
def check(name, ok):
    res.append(f"{name}: {'passed' if ok else 'failed'}")

gdp = W1.gdp_table(GDP, 2025)
df = make(1700)
f_resp = os.path.join(TMP, "resp_madeup.csv")
with open(f_resp, "w") as f:
    f.write("# MADE UP, FOR EXECUTION ONLY\n")
df.to_csv(f_resp, mode="a", index=False)

# 1. the scripts finish from the command line
f_w = os.path.join(TMP, "weighted.csv"); f_e = os.path.join(TMP, "exhibit2.csv")
r1 = subprocess.run([sys.executable, os.path.join(ROOT, "code", "01_weights.py"), f_resp, "--gdp", GDP, "--out", f_w], capture_output=True)
r2 = subprocess.run([sys.executable, os.path.join(ROOT, "code", "02_exhibit2.py"), f_w, "--out", f_e], capture_output=True)
r3 = subprocess.run([sys.executable, os.path.join(ROOT, "code", "01_weights.py"), f_resp, "--gdp", GDP, "--within", "size", "--out", os.path.join(TMP, "w_size.csv")], capture_output=True)
check("scripts finish (01 default, 02 default, 01 within size)", r1.returncode == 0 and r2.returncode == 0 and r3.returncode == 0)

w = pd.read_csv(f_w)
check("weights sum to N", abs(w["weight"].sum() - len(w)) < 1e-6)
present = w["iso3"].unique()
gs = gdp.loc[present] / gdp.loc[present].sum()
tot = w.groupby("iso3")["weight"].sum() / len(w)
check("each nation's weight total equals its GDP share (poststrat)", np.allclose(tot.loc[present].values, gs.values))

# one nation only: weighted equals unweighted
one = make(1700, one_nation=True)
w1 = W1.add_weights(one, gdp)
check("one nation: all weights equal 1", np.allclose(w1["weight"], 1.0))

# planted shares come back (unweighted planted; with weights the expectation is the same because nation is
# independent of size and phase in the made-up draw). Large sample for this check.
big = make(60000)
wb = W1.add_weights(big, gdp)
t = E2.exhibit2(wb)
ok = True
for grp, key in [("1 billion or more", "big"), ("under 1 billion", "small")]:
    # expected full-sample shares: non-users go to "No use"
    a = AIUSE[key]; p = PLANT[key]
    exp = [100 * ((1 - a) + a * p[0]), 100 * a * p[1], 100 * a * p[2], 100 * a * p[3]]
    got = t.loc[grp, E2.PHASES].values
    ok = ok and np.all(np.abs(got - np.array(exp)) < 2.0)
check("planted shares come back within 2 points (default switches, 60,000 made-up rows)", ok)

check("columns sum to 100 (default)", np.allclose(t[E2.PHASES].sum(axis=1), 100))
t5 = E2.exhibit2(wb, rebase="asked5")
check("columns sum to 100 (asked5)", np.allclose(t5[E2.PHASES + ["not asked"]].sum(axis=1), 100))
# asked5: at least scaling share is the same as default; only the No use row changes
check("asked5 moves only the No use row", np.allclose(t5["At least scaling"], t["At least scaling"]) and np.allclose(t5["Experimenting"], t["Experimenting"]))
tdk = E2.exhibit2(wb, dontknow="none")
check("dontknow switch changes the shares", not np.allclose(tdk[E2.PHASES].values, t[E2.PHASES].values))
# size cut: revenue exactly 1000 moves group
edge = make(200); edge.loc[:9, "revenue_musd"] = 1000.0
we = W1.add_weights(edge, gdp)
g1 = E2.size_group(we, "ge"); g2 = E2.size_group(we, "gt")
check("cut switch moves exactly the rows at 1 billion", (g1.iloc[:10] == "1 billion or more").all() and (g2.iloc[:10] == "1 billion or less").all())
wg = W1.add_weights(df, gdp, form="gdpshare")
check("gdpshare form gives other weights than poststrat", abs(wg["weight"].sum() - len(df)) < 1e-6 and not np.allclose(wg["weight"], w["weight"]))
# missing GDP for a nation stops the run
bad = df.copy(); bad.loc[0, "iso3"] = "ZZZ"
try:
    W1.add_weights(bad, gdp); check("missing GDP stops the run", False)
except SystemExit:
    check("missing GDP stops the run", True)

with open(os.path.join(HERE, "RESULT.txt"), "w") as f:
    f.write("Execution test on MADE UP files (test/tmp/, header 'MADE UP, FOR EXECUTION ONLY'). Results only.\n")
    f.write("\n".join(res) + "\n")
print("\n".join(res))

# remove the made-up files and their outputs, so no number from them stays on disk
import shutil
shutil.rmtree(TMP)
