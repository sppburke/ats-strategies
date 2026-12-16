# timeout=60
# Read-only: the DEMO baseline orders and executions with instrument ids, times (UTC ticks), averages and fees, to freeze them.
import os, re, sqlite3, sys
from pathlib import Path
con = sqlite3.connect((Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
acc = [r for r in con.execute("SELECT Id, Name FROM Accounts") if re.fullmatch(r"DEMO\d+", r[1] or "")]
aid = acc[0][0]
for r in con.execute("SELECT ExecutionId, Instrument, Time, Commission, Fee, Price, Quantity FROM Executions WHERE Account=? ORDER BY Time, Id", (aid,)):
    print("EXEC", [str(x) for x in r])
for r in con.execute("SELECT OrderId, Instrument, Time, AvgFillPrice, Filled FROM Orders WHERE Account=? ORDER BY Time, Id", (aid,)):
    print("ORDER", [str(x) for x in r])
cols = [c[1] for c in con.execute("PRAGMA table_info(Instruments)")]
print("Instruments columns:", cols)
ids = {r[0] for r in con.execute("SELECT DISTINCT Instrument FROM Executions WHERE Account=?", (aid,))}
for i in ids:
    print("INSTRUMENT", i, [str(x) for x in con.execute("SELECT * FROM Instruments WHERE Id=?", (i,)).fetchall()][:1])
con.close()
