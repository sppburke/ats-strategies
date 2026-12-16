# timeout=60
# Read-only (15 Dec 2026): column names of NinjaTrader's Executions, Orders, Positions and AccountItems tables, and the distinct
# ItemType values with the DEMO account's latest AccountItems; prints the account as DEMO.
import os, re, sqlite3
from pathlib import Path
db = (Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve()
con = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=2)
m = lambda t: re.sub(r"DEMO\d+", "DEMO", str(t))
acc = [r for r in con.execute("SELECT Id, Name FROM Accounts") if re.fullmatch(r"DEMO\d+", r[1] or "")]
aid, aname = acc[0]
for t in ("Executions", "Orders", "OrderUpdates", "Positions", "AccountItems"):
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    print(t, cols)
    key = "Account" if "Account" in cols else None
    if key:
        n = con.execute(f"SELECT COUNT(*) FROM {t} WHERE {key}=? OR {key}=?", (aid, aname)).fetchone()[0]
        print(f"   rows for DEMO: {n}")
        if t in ("Positions", "AccountItems") and n:
            for r in con.execute(f"SELECT * FROM {t} WHERE {key}=? OR {key}=? LIMIT 12", (aid, aname)): print("   ", [m(x) for x in r])
print("DEMO id type:", type(aid).__name__)
con.close()
