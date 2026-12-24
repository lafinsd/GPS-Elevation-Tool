import csv, json, sys, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

URL = "https://epqs.nationalmap.gov/v1/json"

def query(row):
    params = urllib.parse.urlencode({
        "x": row["lon"], "y": row["lat"], "wkid": 4326,
        "units": "Meters", "includeDate": "false"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{URL}?{params}", timeout=30) as r:
                d = json.load(r)
            v = float(d["value"])*3.28084
#           v = float(d["value"])
            row["elev_f"] = "" if v <= -999999 else v
            row["resolution_m"] = d.get("resolution", "")
            return row
        except Exception:
            time.sleep(2 ** attempt)
    row["elev_f"], row["resolution_m"] = "ERROR", ""
    return row

if len(sys.argv) != 3:
    sys.exit("usage: python3 elev.py input.csv output.csv")

in_path, out_path = sys.argv[1], sys.argv[2]

with open(in_path, newline="") as f:
    reader = csv.DictReader(f)
    in_fields = reader.fieldnames
    rows = list(reader)

with ThreadPoolExecutor(max_workers=4) as ex:
    out = list(ex.map(query, rows))

fields = in_fields + ["elev_f", "resolution_m"]
with open(out_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    w.writerows(out)


errors = sum(1 for r in out if r["elev_f"] == "ERROR")
print(f"Wrote {len(out)} rows to {out_path} ({errors} errors)", file=sys.stderr)
