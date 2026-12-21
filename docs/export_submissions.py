"""Turn the Kaggle submission list (JSON saved from the API) into docs/submissions.csv.
usage: python docs/export_submissions.py <submissions.json>"""
import csv, json, pathlib, re, sys

rows = sorted(json.load(open(sys.argv[1])), key=lambda x: x["ref"])
out = pathlib.Path(__file__).with_name("submissions.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ref", "date_utc", "public", "private", "description"])
    for x in rows:
        d = re.sub(r"\s+", " ", x.get("description") or "").strip()
        w.writerow([x["ref"], x["date"][:10], x.get("publicScore") or "", x.get("privateScore") or "", d])
print(len(rows), "rows ->", out)
