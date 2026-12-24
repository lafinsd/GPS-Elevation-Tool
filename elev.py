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
            row["elev_f"] = "" if v <= -999999 else v
            row["resolution_m"] = d.get("resolution", "")
            return row
        except Exception as e:
            time.sleep(2 ** attempt)
    row["elev_m"], row["resolution_m"] = "ERROR", ""
    return row

with open(sys.argv[1]) as f:
    rows = list(csv.DictReader(f))

with ThreadPoolExecutor(max_workers=4) as ex:
    out = list(ex.map(query, rows))

w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0].keys()))
w.writeheader()
w.writerows(out)

