import csv, datetime
def parse_dt(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")
H1 = datetime.timedelta(hours=1)
bars = {}
with open("NQ_1min.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        ts = parse_dt(row[0]); bars[ts] = (float(row[1]),float(row[2]),float(row[3]),float(row[4]))
def close_of_60(label):
    return label if label.minute == 0 else label.replace(minute=0) + H1
buckets, order = {}, []
for t in sorted(bars):
    o,h,l,c = bars[t]
    key = close_of_60(t)
    if key not in buckets:
        buckets[key] = [o,h,l,c]; order.append(key)
    else:
        b = buckets[key]; b[1]=max(b[1],h); b[2]=min(b[2],l); b[3]=c
B = [(k,*buckets[k]) for k in order]
n = len(B)
closes = [b[4] for b in B]
def parse_ts(s): return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M:%S.%f")
close_idx = {b[0]: i for i, b in enumerate(B)}
def sessday(c):
    d = c.date()
    return d + datetime.timedelta(days=1) if c.hour >= 17 else d
sessions = {}
for i, b in enumerate(B):
    sessions.setdefault(sessday(b[0]), []).append(i)
# oracle entry bar (file clock) and its within-session position
entries = {}   # session_day -> (entry_bar_idx, position)
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        if not (min(bars) <= et <= max(bars) + datetime.timedelta(hours=2)): continue
        i = close_idx.get(et - H1)
        if i is None: continue
        d = sessday(B[i][0])
        pos = sessions[d].index(i)
        if d in entries and entries[d][1] <= pos:
            continue
        entries[d] = (i, pos)
from collections import Counter
poscount = Counter(v[1] for v in entries.values())
print(f"sessions with an entry (local window): {len(entries)}")
print("entry position within session (0=globex 17:01-18:00 ... 15=first RTH 09:00-10:00 ... 22=15:00-16:00):")
order_hours = {0:18,1:19,2:20,3:21,4:22,5:23,6:0,7:1,8:2,9:3,10:4,11:5,12:6,13:7,14:8,15:9,16:10,17:11,18:12,19:13,20:14,21:15,22:16}
for p in sorted(poscount):
    print(f"  pos {p:2d} (bar {order_hours[p]:02d}:00-{(order_hours[p]+1)%24:02d}:00 CT = run {(order_hours[p]+1)%24:02d}:00 ET): {poscount[p]:4d}  ({poscount[p]/len(entries):5.1%})")
