import csv, datetime
from collections import Counter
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
day_order = sorted(sessions)
# total session days in window
print("total session days in local window:", len(day_order))

# first entry per session day
entries = {}
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        if not (min(bars) <= et <= max(bars) + datetime.timedelta(hours=2)): continue
        i = close_idx.get(et - H1)
        if i is None: continue
        d = sessday(B[i][0])
        pos = sessions[d].index(i)
        if d not in entries or pos < entries[d]:
            entries[d] = pos
n_days = len(day_order)
n_enter = len(entries)
print(f"first entries: {n_enter} / {n_days} session days ({n_enter/n_days:.1%})")
print("first-entry position:", dict(Counter(entries.values())))
# full-run check: does the whole 2019-2026 run enter every day?
full_entries = {}
full_positions = Counter()
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        i = close_idx.get(et - H1)
        if i is None:
            # out of local window; just count the stamp hour
            continue
        d = sessday(B[i][0])
        pos = sessions[d].index(i)
        if d not in full_entries or pos < full_entries[d]:
            full_entries[d] = pos
print("in-window first-entry hours (run ET): 10:00->pos15, 19:00->pos0; re-entries on later bars")

# ---- two-candidate battery: predict globex(pos0) vs rth1(pos15) vs none ----
def C(i): return closes[i]
def O(i): return B[i][1]
def prev_sess_close(d):
    k = day_order.index(d) if d in day_order else -1
    if k <= 0: return None
    return C(sessions[day_order[k-1]][-1])

def battery(name, rule):
    # rule(i0, i15, d) -> 'globex' | 'rth' | 'none'
    mat = Counter()
    for d, p in entries.items():
        s = sessions[d]
        if len(s) < 16: continue
        i0, i15 = s[0], s[15]
        pred = rule(i0, i15, d)
        actual = 'g' if p == 0 else ('r' if p == 15 else 'x')
        mat[(actual, pred)] += 1
    tot = sum(mat.values())
    agree = mat[('g','g')] + mat[('r','r')] + mat[('x','x')] + mat[('n','none')]
    print(f"\n{name}")
    print("                  pred:   globex   rth     none   (x=other)")
    for a in ('g','r','x','n'):
        print(f"  actual {a:4s}      {mat[(a,'g')]:5d} {mat[(a,'r')]:5d} {mat[(a,'none')]:5d}  {mat[(a,'x')]:5d}")
    print(f"  agreement: {agree}/{tot} ({agree/tot:.1%})")

battery("E1: globex if overnight up (C0>prevsessclose) else rth if RTH up (C15>C14) else none",
    lambda i0,i15,d: 'g' if (prev_sess_close(d) is not None and C(i0) > prev_sess_close(d))
                else ('r' if C(i15) > C(i15-1) else 'none'))
battery("E2: globex if overnight up else rth if RTH up else none (i15-1 = 08:00 bar)",
    lambda i0,i15,d: 'g' if (prev_sess_close(d) is not None and C(i0) > prev_sess_close(d))
                else ('r' if C(i15) > C(i15-1) else 'none'))
battery("E3: always rth unless overnight up",
    lambda i0,i15,d: 'g' if (prev_sess_close(d) is not None and C(i0) > prev_sess_close(d)) else 'r')
battery("E4: globex if overnight UP by >5pts else rth",
    lambda i0,i15,d: 'g' if (prev_sess_close(d) is not None and C(i0) - prev_sess_close(d) > 5) else 'r')
battery("E5: globex if overnight range big (globex bar range > prior session last-bar range) else rth",
    lambda i0,i15,d: 'g' if (B[i0][2]-B[i0][3]) > (B[i0-1][2]-B[i0-1][3]) else 'r')
battery("E6: globex if overnight gap (|C0 - prevsessclose| > 0.3*ATR0) else rth",
    lambda i0,i15,d: 'g' if (prev_sess_close(d) is not None and abs(C(i0)-prev_sess_close(d)) > 0.3*(B[i0][2]-B[i0][3])) else 'r')
