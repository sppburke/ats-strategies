"""Compare the visible terms of a fresh tabs_full view to the Monday ORD export."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from cal_fe.evidence import require

CT = ZoneInfo("America/Chicago")


def number(text):
    return 0 if text in ("", "-") else float(text.replace(",", "").replace("$", ""))


def same_time(text, ticks):
    utc = datetime.min.replace(tzinfo=timezone.utc) + timedelta(microseconds=ticks // 10)
    return datetime.strptime(text, "%m/%d/%Y %I:%M:%S %p") == utc.astimezone(CT).replace(tzinfo=None, microsecond=0)


def compare_archive(view, archive):
    require(view["cash"] == archive["cash"], "ORD cash mismatch")
    for name, key in (("orders", "order"), ("execs", "exec")):
        require(sorted(view[name]) == archive[key + "_ids"] == sorted(archive[key + "_terms"]),
                "ORD inventory mismatch")
        for ident, row in view[name].items():
            terms = archive[key + "_terms"][ident]
            require(row["Instrument"].upper() in ("MNQ MAR27", "MNQ 03-27"), "ORD contract mismatch")
            if key == "order":
                label, action, kind, qty, filled, state, oco, limit, stop, ticks, _, average = terms
                require(row["Name"] == label and row["Action"] == ("Buy", "Buy to cover", "Sell", "Sell short")[action]
                        and row["Type"] == ("Limit", "Market", "MIT", "Stop Limit", "Stop Market")[kind]
                        and number(row["Quantity"]) == qty and number(row["Filled"]) == filled
                        and row["State"] == {1: "Cancelled", 2: "Filled"}[state] and row["OCO"] == oco
                        and number(row["Limit"]) == limit and number(row["Stop"]) == stop
                        and abs(number(row["Avg. price"]) - average) <= 0.000001
                        and same_time(row["Time"], ticks), "ORD order mismatch")
            else:
                ticks, entry, exit_, qty, price, commission, fee, label, oid, side, _ = terms
                require(row["Order ID"] == oid and row["Name"] == label and row["Action"] == ("Buy", "Sell")[side]
                        and number(row["Quantity"]) == qty and number(row["Price"]) == price
                        and number(row["Commission"]) == commission + fee
                        and row["E/X"] == {(1, 0): "Entry", (0, 1): "Exit"}[entry, exit_]
                        and same_time(row["Time"], ticks), "ORD execution mismatch")
