import csv, datetime
from collections import Counter
def parse_ts(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f")
H1 = datetime.timedelta(hours=1)
# run session day for a bar that STARTS at run time s (ET):
# session = Sun 18:00 ET .. Fri 17:00 ET.  A bar starting at H:00 ET on weekday wd:
#   Mon-Fri (wd 0-4) with H>=18 (Mon-Thu evening) or any Fri H: belongs to NEXT day's session if H>=18 on Mon-Thu
#   Sun (wd 6) H>=18: next day
def run_session_day(s):
    d = s.date()
    wd = d.weekday()  # Mon=0 .. Sun=6
    if wd in (0, 1, 2, 3) and s.hour >= 18:
        return d + datetime.timedelta(days=1)
    if wd == 6 and s.hour >= 18:
        return d + datetime.timedelta(days=1)
    return d
per_day = Counter()
trades = []
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        d = run_session_day(et - H1)
        per_day[d] += 1
        trades.append((d, et))
print("total trades:", len(trades))
print("distinct run session days:", len(per_day))
print("trades per session day:", dict(sorted(Counter(per_day.values()).items())))
twos = [d for d, c in per_day.items() if c == 2]
threes = [d for d, c in per_day.items() if c >= 3]
print("days with 2 entries:", len(twos), " 3+: ", len(threes), threes[:5])
# show a few 2-entry days: both entry times
two_list = []
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        d = run_session_day(et - H1)
        if d in twos:
            two_list.append((d, et, row[9]))
two_list.sort()
print("sample two-entry session days (day, entry stamps, exit signal of first trade):")
for x in two_list[:10]:
    print("  ", x)
# year-by-year: distinct days with >=1 entry, and trading days
years = Counter(d.year for d in per_day)
print("distinct session days by year:", dict(sorted(years.items())))
# and per-year trading days from the data? (not in this file for 2019-2022) - use 258/yr expectation
for y in sorted(years):
    est = 258 if y < 2022 else None
    print(f"  {y}: {years[y]} entry-days" + (f" / ~{est} trading days" if est else ""))
