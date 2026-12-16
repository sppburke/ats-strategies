"""compare_full.py <new NinjaTrader chain csv> [reference csv]: the complete, ordered comparison asked for by reviews R87/R90.
Reference by default: the archived NinjaTrader run of the installed v3 (install_1214/nt_chain_2.csv, 3,853 trades). Every row
and every one of the 14 fields is compared as text (no truncation to a common end time); then the files' SHA-256. Prints row
counts, header equality, the number of differing rows and fields, the first differences, and both last rows.
Exit code 0 requires the pinned 3,853-row reference and byte-for-byte equality."""
import sys, csv, hashlib
ref = sys.argv[2] if len(sys.argv) > 2 else '/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214/nt_chain_2.csv'
def rows(p):
    with open(p, newline='') as f:
        r = list(csv.reader(f))
    return r[0], [[c.strip() for c in x] for x in r[1:] if x]
ha, a = rows(sys.argv[1]); hb, b = rows(ref)
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
print(f'new: {len(a)} rows ({sys.argv[1]}) | reference: {len(b)} rows ({ref})')
print('headers equal:', ha == hb, '' if ha == hb else f'\n  new {ha}\n  ref {hb}')
diff_rows = 0; diff_fields = 0; shown = 0
for i in range(max(len(a), len(b))):
    x = a[i] if i < len(a) else None; y = b[i] if i < len(b) else None
    if x == y: continue
    diff_rows += 1
    if x is None or y is None:
        if shown < 10: print(f'  row {i + 1}: only in', 'reference' if x is None else 'new', (y or x)[:3]); shown += 1
        continue
    bad = [(hb[j] if j < len(hb) else j, x[j] if j < len(x) else None, y[j] if j < len(y) else None) for j in range(max(len(x), len(y)))
           if (x[j] if j < len(x) else None) != (y[j] if j < len(y) else None)]
    diff_fields += len(bad)
    if shown < 10: print(f'  row {i + 1} ({x[0]}):', bad[:5]); shown += 1
print(f'differing rows: {diff_rows}, differing fields: {diff_fields}')
print('last new:', a[-1] if a else None); print('last ref:', b[-1] if b else None)
print('sha256 new', sha(sys.argv[1])[:16], '| ref', sha(ref)[:16], '| identical bytes:', sha(sys.argv[1]) == sha(ref))
# R131 §3.1 and the installed v3 reference. Permit CRLF only when identifying the archive.
with open(ref, 'rb') as f:
    known = hashlib.sha256(f.read().replace(b'\r\n', b'\n')).hexdigest()
ok = (known == '43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937'
      and len(a) == len(b) == 3853 and ha == hb and diff_rows == 0 and sha(sys.argv[1]) == sha(ref))
print('RESULT:', 'IDENTICAL' if ok else 'DIFFERENT'); sys.exit(0 if ok else 1)
