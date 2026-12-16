# aside_mk.py <home> <case>: a mock box layout for install_1216/12_state_aside_v31.py (isolated HOME, sqlite Accounts, FastPass50K files)
# with the exact v31 bytes of the 15 Dec 20:41 state, or one mutation; prints the mock log's sha256 for the test copy's LOG_SHA.
import sqlite3, sys, hashlib
from pathlib import Path
home, case = Path(sys.argv[1]), sys.argv[2]
d = home / "Documents" / "NinjaTrader 8"; (d / "db").mkdir(parents=True); fp = d / "FastPass50K"; fp.mkdir()
con = sqlite3.connect(d / "db" / "NinjaTrader.sqlite"); con.execute("CREATE TABLE Accounts (Name TEXT, DisplayName TEXT)")
con.execute("INSERT INTO Accounts VALUES ('DEMO1234567','DEMO1234567')"); con.execute("INSERT INTO Accounts VALUES ('Sim101','Sim101')"); con.commit(); con.close()
A = "DEMO1234567"; RUN = "72dda778fd5f4a3c8fcc59a9de9cd9e2"
rec = ("format=9\naccount=%s\nmode=evaluation\nFundedVersion=10\nstart=50565.08\nfloor=-2000\nstatus=\nlastEod=2026-12-16\n"
       "confirmedProfit=0\nconfirmedDate=2026-12-16\nmodelProfit=0\nmodelDate=2026-12-16\ndayPnl=0\ndayPnlDate=2026-12-16\n"
       "recoveryRequired=0\npendingSignal=\npendingDate=\n" % A)
hb = ("dispatchUtc=2026-12-16T02:38:45.9929454Z\nlastCompletedAuditUtc=2026-12-16T02:38:45.9929454Z\ncompleted=True\nheld=True\n"
      "run=%s\nmanualHold=False\nstateOk=True\nvalidated=True\nrecoveryRequired=False\n" % RUN)
if case == "rec_blank_line": rec = rec.replace("status=\n", "status=\n\n")
if case == "rec_crlf": rec = rec.replace("\n", "\r\n")
if case == "rec_dup": rec = rec + "floor=-2000\n"
if case == "rec_recovery": rec = rec.replace("recoveryRequired=0", "recoveryRequired=1")
if case == "rec_bom": rec = "﻿" + rec
if case == "hb_recovery": hb = hb.replace("recoveryRequired=False", "recoveryRequired=True")
if case == "hb_time": hb = hb.replace("dispatchUtc=2026-12-16T02:38:45.9929454Z", "dispatchUtc=2026-12-16T02:40:45.9929454Z")
if case == "hb_truncated": hb = hb[:hb.index(RUN) + len(RUN)]
if case == "hb_other_run": hb = hb.replace("run=" + RUN, "run=" + "1" * 32 + "\nnote=" + RUN)
(fp / (A + ".txt")).write_bytes(rec.encode("utf-8"))
(fp / (A + ".txt.heartbeat")).write_bytes(hb.encode("ascii"))
hb2 = hb.replace("held=True", "held=False") if case == "hb_changes" else hb
(fp / "hb2.mock").write_bytes(hb2.encode("ascii"))
log = "".join(f"2026-12-15 20:36:5{i}.000 line {i}\n" for i in range(9)) + \
      "2026-12-15 20:38:47.855 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=%s\n" % RUN
good_log = log
if case == "log_changed": log = log.replace("line 3", "line X")
(fp / (A + ".log")).write_bytes(log.encode())
if case != "no_lock": (fp / (A + ".lock")).write_bytes(b"")
if case == "manual": (fp / (A + ".manual")).write_text("x")
if case == "dst_exists": (fp / (A + ".log.v31_1216")).write_text("x")
(fp / (A + ".log.diag_172639")).write_text("old"); (fp / (A + ".txt.v3_1215")).write_text("old")
print(hashlib.sha256(good_log.encode()).hexdigest())
