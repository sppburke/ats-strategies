# timeout=240
# Owner-approved manual order-control test (15 Dec 2026, AskUserQuestion "Yes, both"; review R100 section 8 (b)), DEMO (Simulation) only:
# one manual BUY LIMIT of 1 MNQ 03-27 about 300 points below the market, from a Basic Entry window, with no ATM strategy.
# MODE "DRYRUN": fill and read back every field, print them, close the window WITHOUT pressing any Buy/Sell button.
# MODE "SUBMIT": the same, then press "Buy" once (automation id BasicEntryControlBuyButton), answer NinjaTrader's order
# confirmation only if its text names Buy, 1, MNQ and the limit price, read the window's order grid, close the window.
MODE = "__MODE__"
DISTANCE = 300.0
import os, re, sqlite3, sys, time
from pathlib import Path
def _demo():
    con = sqlite3.connect((Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8" / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    rows = [r for r in con.execute("SELECT Name, DisplayName FROM Accounts") if re.fullmatch(r"DEMO\d+", r[0] or "")]
    con.close()
    if len(rows) != 1 or rows[0][0] != rows[0][1]:
        sys.exit("STOP: exactly one demo account with an unchanged display name expected")
    return rows[0][0]
ACCOUNT = _demo()
class _Mask:
    def __init__(self, f): self._f = f
    def write(self, x): return self._f.write(re.sub(r"DEMO\d+", "DEMO", x.replace(ACCOUNT, "DEMO")) if isinstance(x, str) else x)
    def flush(self): return self._f.flush()
    def __getattr__(self, n): return getattr(self._f, n)
sys.stdout = _Mask(sys.stdout); sys.stderr = _Mask(sys.stderr)
sys.path.insert(0, r"C:\ats")
import ntui, sa as S
from pywinauto.keyboard import send_keys

class Stop(RuntimeError): pass
def label(e): return e.element_info.name or ""
def aid(e): return e.element_info.automation_id or ""
def one(items, what):
    if len(items) != 1: raise Stop("%s: expected one, found %d" % (what, len(items)))
    return items[0]
def by_aid(win, prefix, ctype=None):
    return one([d for d in win.descendants(control_type=ctype) if aid(d).startswith(prefix)], prefix)
def num(t):
    try: return float(t.replace(",", ""))
    except Exception: return None

def open_window(cc, pid):
    before = {ntui.handle(x) for x in ntui.nt_windows(pid)}
    ntui.click_menu_path(cc, ["New", "Basic Entry"])
    for _ in range(20):
        time.sleep(0.5)
        wins = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible() and x.window_text().startswith("Basic Entry")]
        if wins: return one(wins, "new Basic Entry window"), before
    raise Stop("Basic Entry did not open")

def prices(win):
    vals = [num(label(t)) for t in win.descendants(control_type="Text")]
    return sorted(v for v in vals if v is not None and 15000 <= v <= 40000)

def fill(win):
    ed = by_aid(win, "BasicEntryControlInstrumentEdi", "Edit")
    ed.set_focus(); ed.click_input(); time.sleep(0.4); send_keys("^a"); send_keys("MNQ{SPACE}03-27", pause=0.05); time.sleep(0.8); send_keys("{ENTER}"); time.sleep(2.0)
    inst = S.get_value(by_aid(win, "BasicEntryControlInstrumentEdi", "Edit"))
    if " ".join(str(inst).upper().split()) not in ("MNQ 03-27", "MNQ MAR27"): raise Stop("instrument reads %r" % inst)
    acc = S.set_combo(by_aid(win, "BasicEntryControlAccountSelect", "ComboBox"), ACCOUNT)
    if acc != ACCOUNT: raise Stop("account not selected")
    typ = S.set_combo(by_aid(win, "BasicEntryControlOrderType", "ComboBox"), "Limit")
    if typ != "Limit": raise Stop("order type reads %r" % typ)
    atm_el = by_aid(win, "BasicEntryControlATMStrategySe", "ComboBox")
    atm = S.get_value(atm_el)
    if atm not in ("None", "<None>"):
        for want in ("<None>", "None"):
            try:
                atm = S.set_combo(atm_el, want); break
            except RuntimeError:
                continue
    if atm not in ("None", "<None>"): raise Stop("ATM strategy reads %r" % atm)
    tif = S.get_value(by_aid(win, "BasicEntryControlTIFComboBox", "ComboBox"))
    if tif not in ("Day", "DAY", "GTC", "Gtc"): raise Stop("TIF reads %r" % tif)
    qty = S.set_text(by_aid(win, "BasicEntryControlQuantityEdit", "Edit"), "1")
    if str(qty).strip() != "1": raise Stop("quantity reads %r" % qty)
    time.sleep(1.5)
    p = prices(win)
    if len(p) < 2 or p[-1] - p[0] > 25: raise Stop("market prices not readable or not consistent: %r" % p[:8])
    limit = int((p[0] - DISTANCE) / 0.25) * 0.25
    got = S.set_text(by_aid(win, "BasicEntryControlLimitPriceEdi", "Edit"), "%.2f" % limit)
    if num(str(got)) != limit: raise Stop("limit price reads %r, wanted %.2f" % (got, limit))
    return dict(instrument=inst, account="DEMO", type=typ, atm=atm, tif=tif, quantity=qty, market_low=p[0], market_high=p[-1], limit=limit)

def check(win, f):
    again = dict(instrument=S.get_value(by_aid(win, "BasicEntryControlInstrumentEdi", "Edit")),
                 account=S.get_value(by_aid(win, "BasicEntryControlAccountSelect", "ComboBox")),
                 type=S.get_value(by_aid(win, "BasicEntryControlOrderType", "ComboBox")),
                 atm=S.get_value(by_aid(win, "BasicEntryControlATMStrategySe", "ComboBox")),
                 quantity=S.get_value(by_aid(win, "BasicEntryControlQuantityEdit", "Edit")),
                 limit=num(str(S.get_value(by_aid(win, "BasicEntryControlLimitPriceEdi", "Edit")))))
    p = prices(win)
    ok = (again["account"] == ACCOUNT and again["type"] == "Limit" and again["atm"] in ("None", "<None>") and str(again["quantity"]).strip() == "1"
          and again["limit"] == f["limit"] and " ".join(str(again["instrument"]).upper().split()) in ("MNQ 03-27", "MNQ MAR27")
          and p and again["limit"] <= p[0] - (DISTANCE - 50))   # at least 250 points below the lowest shown price at the moment of the check
    if not ok: raise Stop("fields changed before submission: %r / market %r" % ({k: v for k, v in again.items() if k != "account"}, p[:3]))

def grid_rows(win):
    out = []
    for item in win.descendants(control_type="DataItem"):
        out.append(" | ".join(label(t) for t in item.descendants(control_type="Text") if label(t)))
    return out

def run():
    if MODE not in ("DRYRUN", "SUBMIT"): raise Stop("MODE must be DRYRUN or SUBMIT")
    cc = ntui.control_center(); cc.set_focus(); time.sleep(0.4)
    pid = ntui.nt_pid()
    win, before = open_window(cc, pid)
    try:
        win.set_focus(); time.sleep(0.5)
        f = fill(win)
        print("filled:", f, flush=True)
        check(win, f)
        print("checked: Buy Limit 1 MNQ at %.2f, %.2f points below the lowest shown price %.2f, account DEMO, no ATM" % (f["limit"], f["market_low"] - f["limit"], f["market_low"]), flush=True)
        if MODE == "DRYRUN":
            print("RESULT: dry run, nothing submitted", flush=True)
            return
        buy = one([b for b in win.descendants(control_type="Button") if aid(b) == "BasicEntryControlBuyButton" and label(b) == "Buy"], "Buy button")
        base = {ntui.handle(x) for x in ntui.nt_windows(pid)}
        check(win, f)
        buy.iface_invoke.Invoke()
        print("Buy pressed once at", time.strftime("%H:%M:%S"), flush=True)
        for _ in range(12):
            time.sleep(0.5)
            dlg = [x for x in ntui.nt_windows(pid) if ntui.handle(x) not in base and x.is_visible()]
            if not dlg: continue
            d = dlg[0]
            words = [label(t) for t in d.descendants(control_type="Text") if label(t)]
            text = " ".join(words + [d.window_text()])
            print("dialog:", repr(d.window_text()), words[:12], flush=True)
            digits = ("%.2f" % f["limit"]).rstrip("0").rstrip(".")
            good = ("Buy" in text or "BUY" in text) and "MNQ" in text and (digits in text.replace(",", ""))
            yes = [b for b in d.descendants(control_type="Button") if label(b) in ("Yes", "OK", "Submit", "Confirm", "Place")]
            if good and len(yes) >= 1:
                yes[0].iface_invoke.Invoke(); print("confirmed with", label(yes[0]), flush=True)
            else:
                no = [b for b in d.descendants(control_type="Button") if label(b) in ("No", "Cancel")]
                if no: no[0].iface_invoke.Invoke()
                else: send_keys("{ESC}")
                raise Stop("unexpected confirmation text; declined")
            break
        time.sleep(3.0)
        print("Basic Entry orders:", grid_rows(win)[:6], flush=True)
        print("RESULT: submitted once; check the Orders tab (tabs_full.py) for the Working order and its ID", flush=True)
    finally:
        try:
            win.iface_window.Close(); time.sleep(1.0)
        except Exception as exc:
            print("window close failed:", type(exc).__name__, flush=True)
        left = [x.window_text() for x in ntui.nt_windows(pid) if ntui.handle(x) not in before and x.is_visible()]
        print("windows left open:", left, flush=True)
        st = [t for t in cc.descendants(control_type="TabItem") if label(t).startswith("Strategies")]
        if st: st[0].select()

if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        sys.exit("STOP: " + (str(exc) if isinstance(exc, Stop) else type(exc).__name__ + ": " + str(exc)[:200]))
