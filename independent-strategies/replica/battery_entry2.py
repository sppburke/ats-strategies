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
lab = {}
with open("/mnt/data/ats-strategies-backtests/2026-11-17/runs/doc_Strategy120a_LIC/trades.csv") as f:
    r = csv.reader(f); next(r)
    for row in r:
        et = parse_ts(row[6])
        if not (min(bars) <= et <= max(bars) + datetime.timedelta(hours=2)): continue
        i = close_idx.get(et - H1)
        if i is None: continue
        h = (et - H1).hour
        lab[i] = "globex" if h == 18 else ("rth1" if h == 9 else "mid")
from collections import Counter
print("modes:", dict(Counter(lab.values())))
uni_globex = [s[0] for s in sessions.values() if s[0] >= 20]
uni_rth1  = [s[15] for s in sessions.values() if len(s) > 15 and s[15] >= 20]
def score(name, fn, uni, mode):
    pos_i = set(i for i, m in lab.items() if m == mode)
    tp = fp = fn_ = 0
    for i in uni:
        p = fn(i); t = i in pos_i
        if p and t: tp += 1
        elif p: fp += 1
        elif t: fn_ += 1
    prec = tp/(tp+fp) if tp+fp else 0
    rec = tp/(tp+fn_) if tp+fn_ else 0
    base = len(pos_i & set(uni))/len(uni) if uni else 0
    f1 = 2*prec*rec/(prec+rec) if prec+rec else 0
    print(f"{name:52s} base={base:5.1%} prec={prec:5.1%} rec={rec:5.1%} F1={f1:5.1%} (n={len(uni)} tp={tp} fp={fp} fn={fn_})")
print("=== RTH1 position (bar 09:00-10:00 F, closes 10:00 F) ===")
score("R1 close>prev close (bullish first hour)", lambda i: closes[i] > closes[i-1], uni_rth1, "rth1")
score("R2 close>globex open", lambda i: closes[i] > B[i-1][1], uni_rth1, "rth1")
score("R3 close>globex high", lambda i: closes[i] > B[i-1][2], uni_rth1, "rth1")
score("R4 close>globex open AND close>prev close", lambda i: closes[i] > B[i-1][1] and closes[i] > closes[i-1], uni_rth1, "rth1")
score("R5 1st-hour range > globex range", lambda i: (B[i][2]-B[i][3]) > (B[i-1][2]-B[i-1][3]), uni_rth1, "rth1")
score("R6 close above globex close by > 10pts", lambda i: closes[i] - closes[i-1] > 10, uni_rth1, "rth1")
score("R7 close above globex close by > 25pts", lambda i: closes[i] - closes[i-1] > 25, uni_rth1, "rth1")
score("R8 1st hour closed at its high", lambda i: closes[i] >= B[i][2] - 0.25, uni_rth1, "rth1")
score("R9 1st hour up AND closed at/near high", lambda i: closes[i] > closes[i-1] and closes[i] >= B[i][2] - 1.0, uni_rth1, "rth1")
score("R10 1st hour up by > 15pts", lambda i: closes[i] - closes[i-1] > 15, uni_rth1, "rth1")
score("R11 1st hour up by > 30pts", lambda i: closes[i] - closes[i-1] > 30, uni_rth1, "rth1")
print("=== GLOBEX position (bar 17:00-18:00 F, closes 18:00 F) ===")
score("G1 prev session up-close", lambda i: closes[i-1] > closes[i-2], uni_globex, "globex")
score("G2 globex open above prev session close", lambda i: B[i][1] > closes[i-1], uni_globex, "globex")
score("G3 globex open above prev close by > 10pts", lambda i: B[i][1] - closes[i-1] > 10, uni_globex, "globex")
score("G4 globex open above prev close by > 25pts", lambda i: B[i][1] - closes[i-1] > 25, uni_globex, "globex")
def gap_tr(i):
    o,h,l,c = (B[i][1], B[i][2], B[i][3], B[i][4])
    pc = closes[i-1]
    return max(h-l, abs(h-pc), abs(l-pc))
score("G5 globex gap-TR > prev bar TR (vol expansion)", lambda i: gap_tr(i) > gap_tr(i-1), uni_globex, "globex")
score("G6 globex range > prev bar range", lambda i: (B[i][2]-B[i][3]) > (B[i-1][2]-B[i-1][3]), uni_globex, "globex")
score("G7 prev session down-close", lambda i: closes[i-1] < closes[i-2], uni_globex, "globex")
