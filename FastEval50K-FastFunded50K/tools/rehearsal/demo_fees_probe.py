# timeout=60
# Read-only (15 Dec 2026): does NinjaTrader's database record a commission template for the demo account? Prints table and
# column names, and for the one DEMO account only the commission-related fields; the account name is printed as DEMO.
import os, re, sqlite3
from pathlib import Path
db = (Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve()
con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=2)
tabs = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
print("tables:", [t for t in tabs if re.search(r"(?i)account|commission|fee", t)])
cols = [r[1] for r in con.execute("PRAGMA table_info(Accounts)")]
print("Accounts columns:", cols)
keep = [c for c in cols if re.search(r"(?i)commission|fee|risk|connection|provider|mode|type", c)]
for row in con.execute("SELECT Name, " + ", ".join(keep) + " FROM Accounts") if keep else []:
    if re.fullmatch(r"DEMO\d+", row[0] or ""):
        print("DEMO:", {k: v for k, v in zip(keep, row[1:])})
for t in tabs:
    if re.search(r"(?i)commission", t):
        c2 = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
        print(t, "columns:", c2, "| rows:", con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0])
        for r in con.execute(f"SELECT * FROM {t} LIMIT 12"):
            print("  ", [re.sub(r"DEMO\d+", "DEMO", str(x)) for x in r])
con.close()
