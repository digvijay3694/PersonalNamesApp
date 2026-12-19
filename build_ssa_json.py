import csv
import io
import json
import os
import urllib.request
import zipfile
from collections import defaultdict

SSA_URL = "https://www.ssa.gov/oact/babynames/names.zip"
ZIP_PATH = "names.zip"
OUT_DIR = "ssa"

if not os.path.exists(ZIP_PATH):
    print("Downloading US SSA baby names dataset...")
    req = urllib.request.Request(SSA_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp, open(ZIP_PATH, "wb") as out:
        out.write(resp.read())

totals = defaultdict(lambda: {"t": 0, "m": 0, "f": 0})
yearly = defaultdict(lambda: defaultdict(int))

with zipfile.ZipFile(ZIP_PATH, "r") as zf:
    for fname in zf.namelist():
        base = os.path.basename(fname)
        if not (base.startswith("yob") and base.endswith(".txt")):
            continue
        year = int(base[3:7])
        with zf.open(fname) as f:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8"))
            for row in reader:
                if len(row) != 3:
                    continue
                name, sex, count_str = row
                key = name.strip().lower()
                count = int(count_str)
                totals[key]["t"] += count
                if sex == "M":
                    totals[key]["m"] += count
                elif sex == "F":
                    totals[key]["f"] += count
                yearly[key][year] += count

by_letter = {chr(c): {} for c in range(ord("A"), ord("Z") + 1)}
for key, stats in totals.items():
    if not key or not ("a" <= key[0] <= "z"):
        continue
    letter = key[0].upper()
    yr_map = yearly[key]
    peak_year = max(yr_map.items(), key=lambda kv: (kv[1], kv[0]))[0]
    latest_year = max(yr_map.keys())
    by_letter[letter][key] = {
        "t": stats["t"],
        "m": stats["m"],
        "f": stats["f"],
        "py": peak_year,
        "ly": latest_year,
        "lc": yr_map[latest_year],
    }

os.makedirs(OUT_DIR, exist_ok=True)
for letter, data in by_letter.items():
    out_file = os.path.join(OUT_DIR, f"{letter}.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, separators=(",", ":"))

print(f"Done! Upload the '{OUT_DIR}/' folder into digvijay3694/baby-names.")
