"""Fetch GDP in current US dollars (World Bank WDI, NY.GDP.MKTP.CD) for every country, years 2024 and 2025.
Writes inputs/wdi_gdp.csv (iso3, name, year, gdp_usd) and appends a line to inputs/SOURCES.tsv.
Aggregates (regions, income groups) are dropped using the API's country list (region id "NA")."""
import csv, datetime, hashlib, json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, "..", "inputs")
BASE = "https://api.worldbank.org/v2"

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()

def main():
    os.makedirs(INP, exist_ok=True)
    cl_url = f"{BASE}/country?format=json&per_page=400"
    countries = json.loads(get(cl_url))[1]
    real = {c["id"] for c in countries if c["region"]["id"] != "NA"}
    url = f"{BASE}/country/all/indicator/NY.GDP.MKTP.CD?date=2024:2025&format=json&per_page=1000"
    raw = get(url)
    rows = json.loads(raw)[1]
    out = os.path.join(INP, "wdi_gdp.csv")
    n = 0
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso3", "name", "year", "gdp_usd"])
        for r in rows:
            if r["countryiso3code"] in real and r["value"] is not None:
                w.writerow([r["countryiso3code"], r["country"]["value"], r["date"], r["value"]])
                n += 1
    sha = hashlib.sha256(open(out, "rb").read()).hexdigest()
    src = os.path.join(INP, "SOURCES.tsv")
    new = not os.path.exists(src)
    with open(src, "a") as f:
        if new:
            f.write("address\tdate\tsha256\tfile\tnote\n")
        f.write(f"{url}\t{datetime.date.today()}\t{sha}\twdi_gdp.csv\tcountries only (country list {cl_url}); {n} country-years\n")
    print(f"wrote {out}: {n} country-years")

if __name__ == "__main__":
    sys.exit(main())
