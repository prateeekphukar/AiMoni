"""Keep the repo's visit counts past GitHub's 14 days.

GitHub only shows the last 14 days of views and clones. Run daily: this merges
those days into a CSV (newer numbers win, since GitHub fills in today's later)
and prints a Markdown summary of the last 14 days and the all-time totals.
Usage: python scripts/traffic.py <views.json> <clones.json> <traffic.csv>"""
import csv, json, sys
from pathlib import Path

views_file, clones_file, csv_file = map(Path, sys.argv[1:4])
FIELDS = ["date", "views", "unique_visitors", "clones", "unique_cloners"]

rows = {}
if csv_file.exists():
    with csv_file.open(newline="") as f:
        rows = {r["date"]: {k: int(v) if k != "date" else v for k, v in r.items()} for r in csv.DictReader(f)}

def merge(path, key, count_field, unique_field):
    for d in json.loads(path.read_text())[key]:
        day = d["timestamp"][:10]
        r = rows.setdefault(day, {"date": day, **{k: 0 for k in FIELDS[1:]}})
        r[count_field], r[unique_field] = d["count"], d["uniques"]

merge(views_file, "views", "views", "unique_visitors")
merge(clones_file, "clones", "clones", "unique_cloners")

days = sorted(rows.values(), key=lambda r: r["date"])
csv_file.parent.mkdir(parents=True, exist_ok=True)
with csv_file.open("w", newline="") as f:
    w = csv.DictWriter(f, FIELDS, lineterminator="\n")
    w.writeheader()
    w.writerows(days)

last = days[-14:]
total = lambda rs, k: sum(r[k] for r in rs)
print(f"### Repo visits: last 14 days\n")
v, c = json.loads(views_file.read_text()), json.loads(clones_file.read_text())   # GitHub's own 14-day totals
print(f"**{v['count']} views** from **{v['uniques']} unique visitors** · **{c['count']} clones** ({c['uniques']} unique)\n")
print("| Day | Views | Unique visitors | Clones |\n|---|---|---|---|")
for r in reversed(last):
    print(f"| {r['date']} | {r['views']} | {r['unique_visitors']} | {r['clones']} |")
print(f"\nAll time since {days[0]['date']}: **{total(days, 'views')} views**, **{total(days, 'clones')} clones** "
      f"over {len(days)} days.")
