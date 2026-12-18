"""Read only the deployed, masked calibration and dated flat receipts. Never print them."""
import ast
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import re

BOT = Path(__file__).resolve().parents[2]
CAL = BOT/"cal_fe/run_20261217"
MODULE = "76b30173-b3d8-4d23-94a7-fe98901423aa"


def install(directory):
    directory.mkdir()
    source = b"// Synthetic reviewed v45 source for offline fixtures\n"
    digest = hashlib.sha256(source).hexdigest()
    (directory/"FastEval50K_v45_1218.cs").write_bytes(source)
    (directory/"pins.env").write_text("V45="+digest+"\n")
    (directory/"target.env").write_text(f"NEW={digest}\nCHECK='FastEval50K v45, module '\nBUILD=v45\nTAG=1218\n")
    (directory/"10_loaded_mvid.txt").write_text(MODULE+"\n")
    (directory/"10_seed_attempt.txt").write_text("fasteval_eval_base_1218_20261218161009452\n")
    for attempt in ("seed", "eval_base", "eval_extreme"):
        (directory/f"10_{attempt}_output_verified.txt").write_text(
            f"FastEval50K v45, module {MODULE}, Calculate=OnBarClose\n")


def log_rows(path):
    return [line[5:] for line in path.read_text().splitlines() if line.startswith("log: ")]


def accepted():
    flat, = (BOT/"rehearsal_fe").glob("1217_sr_a12_*.txt")
    prefix = log_rows(flat)
    rows = log_rows(CAL/"morning_sr_201827_final.txt")
    state = json.loads((CAL/"state.json").read_text())
    assert prefix and rows[:len(prefix)] == prefix and sum(" watchdog stopped," in row for row in prefix) == 2
    current = rows[len(prefix):]
    assert current[-1].endswith("run="+state["run"]) and "FastEval50K v44, module " in current[3]
    assert len([row for row in current if " USD CashValue " in row]) == 9
    return rows, current, state


def inventory():
    receipt, = CAL.glob("1217_reconcile_CAL_*.txt")
    rows = receipt.read_text().splitlines()
    assert "RESULT: RECONCILED" in rows and rows[-1] == "[exit 0]"
    orders, fills = [], []
    for line in rows:
        if line.startswith("   order "):
            o = ast.literal_eval(line[9:])
            orders.append((o[0], o[1], *map(int,o[2:7]), o[7], *map(float,o[8:10]), *map(int,o[10:12]), float(o[12])))
        if line.startswith("   exec "):
            body, tick = line[8:].split(" | time ")
            x = ast.literal_eval(body)
            fills.append((int(tick), *map(int,x[:3]), *map(float,x[3:6]), *x[6:9], *map(int,x[9:])))
    assert len(orders) == 3 and len(fills) == 2 and all(x[5:7] == (0.,0.) for x in fills)
    return orders, fills


def components():
    _, rows, state = accepted()
    postings = [re.fullmatch(r"USD CashValue #(\d+) (\S+) UTC (\S+)", line[24:])
                for line in rows if " USD CashValue " in line]
    assert [int(m[1]) for m in postings] == list(range(1,10))
    deltas = [round(float(m[2])-50565.08, 2) for m in postings]
    assert deltas == [-.35,-.54,-.55,-.94,-1.29,-1.48,-1.49,-1.88,-22.38]
    assert [s[1] for s in state["cash_series"][-2:]] == [50564.14,50542.70]
    return deltas


def shifted_events():
    """Keep both measured fee bursts and the gross delay. Move the close inside a D1 cut."""
    _, current, _ = accepted()
    result = []
    for line in current:
        if " USD CashValue " not in line:
            continue
        prefix, utc = line.rsplit(" UTC ", 1)
        delta = timedelta(days=1, seconds=147 if len(result)>=4 else 0)
        written = datetime.fromisoformat(prefix[:23])+delta
        posted = datetime.fromisoformat(utc[:-2])+delta
        result.append(written.isoformat(" ", timespec="milliseconds")+prefix[23:]+" UTC "+posted.isoformat(
            timespec="microseconds")+utc[-2:])
    return result


def evidence_lines(change=""):
    _, rows, _ = accepted()
    evidence = []
    for row in rows:
        text = row[24:]
        if not text.startswith(("entry return ", "order ", "retaining account evidence ",
                                "waiting: unresolved account evidence ", "execution ")):
            continue
        delay = 147 if row[11:19] > "18:30:10" else 0
        stamp = datetime.fromisoformat(row[:23])+timedelta(days=1, seconds=delay)
        evidence.append(stamp.isoformat(" ", timespec="milliseconds")+" "+text.replace(
            "2026-12-17T18:30:13", "2026-12-18T18:32:40").replace("2026-12-17T","2026-12-18T"))
    orders, fills = inventory()
    stop_id, target_id = orders[1][0], orders[2][0]
    retained = next(i for i,line in enumerate(evidence) if "retaining account evidence Stop loss " in line)
    target = next(i for i,line in enumerate(evidence) if "retaining account evidence Profit target " in line)
    temp = evidence[retained].split()[-4]
    callback = next(i for i,line in enumerate(evidence) if f" order {stop_id} Stop loss (" in line)
    original = evidence[callback]
    variants = {
        "parent": (orders[0][1],"FPL1_"+"f"*32), "side": ("Sell", "Buy"), "quantity": ("qty 1","qty 2"),
        "stop": (str(orders[1][9]),"21000"), "limit": ("limit 0","limit 1"), "oco": (fills[0][9],"999999_1"),
        "provider": (stop_id,"999999"), "ambiguous": (stop_id,target_id), "wrong name": ("Stop loss","Profit target"),
        "filled callback": ("filled 0","filled 1"), "missing oco": (fills[0][9],""),
    }
    if change in variants:
        evidence[callback] = original.replace(*variants[change])
        assert evidence[callback] != original
    elif change == "reused":
        evidence[target] = evidence[target].replace(evidence[target].split()[-4],temp)
    elif change in ("numeric", "uppercase", "execution", "db"):
        bad = {"numeric":"999999","uppercase":temp.upper(),"execution":fills[0][9],"db":target_id}[change]
        evidence = [line.replace(temp,bad) for line in evidence]
    elif change == "late":
        evidence.insert(callback+1,evidence[retained])
    elif change == "backdated":
        evidence[callback] = evidence[retained][:11]+"18:30:00.000"+original[23:]
    elif change == "execution parent":
        evidence = [line.replace(orders[0][1],"FPL1_"+"f"*32)
                    if " execution " in line and " Stop loss " in line else line for line in evidence]
    elif change == "unknown status":
        evidence[callback] = original.replace("Submitted","Unknown")
        assert evidence[callback] != original
    elif change == "early":
        evidence.insert(retained,evidence[retained][:24]+original[24:])
    elif change == "duplicate":
        evidence.insert(retained,evidence[retained])
    elif change == "filled":
        evidence[retained] = evidence[retained].replace("filled 0","filled 1")
    elif change == "state":
        evidence[retained] = evidence[retained].replace("Initialized","Submitted")
    elif change == "missing target":
        evidence = [line for line in evidence if f" order {target_id} Profit target (" not in line]
    elif change == "orphan":
        evidence[target] = evidence[target].replace("Profit target", "Other")
    elif change == "no return":
        evidence = [line for line in evidence if not ("entry return " in line or
                    "retaining account evidence "+orders[0][1] in line and " Initialized " in line)]
    return evidence
