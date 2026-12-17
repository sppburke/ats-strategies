"""Private, offline P8 arithmetic only. All USD inputs are integer cents.

Read one redacted JSON object on stdin. Never supply a raw record or identifiers.
No state access, posting, eligibility decision, or restart authorization.
"""
import json
import sys
from datetime import date


BASE = 5_000_000
LOCK = 10_000
MINIMUM = 50_000
BUFFER = 210_000
RESERVE = 200_000
DATES = ("lastEod", "confirmedDate", "modelDate", "dayPnlDate")
FIXED = {
    "format": 9, "mode": "funded", "FundedVersion": 11,
    "start": BASE, "floor": LOCK, "status": "", "recoveryRequired": 0,
    "pendingSignal": "", "pendingDate": "",
}
MONEY = ("confirmedProfit", "modelProfit", "dayPnl")
PLAN = {"phase", "payout", "request", "cycle_open", "daily",
        "firm_before", "nt_before", "before"}
POST = {"posted_debit", "firm_after", "nt_after", "after"}


class Hold(Exception):
    """A numeric or record discrepancy, with a fixed non-identifying reason."""


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def integer(value):
    if type(value) is not int:  # JSON booleans must not stand in for 0 or 1.
        raise ValueError
    return value


def trading_date(value):
    if (type(value) is not str or date.fromisoformat(value).isoformat() != value
            or value < "2019-01-01"):
        raise ValueError
    return value


def record(r):
    # The owner compares the private account field separately and omits it here.
    if type(r) is not dict or set(r) != set(FIXED).union(DATES, MONEY):
        raise ValueError
    for key, expected in FIXED.items():
        require(type(r[key]) is type(expected) and r[key] == expected,
                "record identity, baseline, lock or recovery")
    for key in MONEY:
        integer(r[key])
    require(len({trading_date(r[k]) for k in DATES}) == 1, "record dates")


def check(data):
    if type(data) is not dict or data.get("phase") not in ("plan", "posted"):
        raise ValueError
    posted = data["phase"] == "posted"
    if set(data) != (PLAN | POST if posted else PLAN):
        raise ValueError
    before = data["before"]
    record(before)
    n = integer(data["payout"])
    amount = integer(data["request"])
    opening = integer(data["cycle_open"])
    require(1 <= n <= 5, "payout sequence")
    require(MINIMUM <= amount <= (200_000 if n == 1 else 250_000), "request bounds")
    require(opening == BASE if n == 1 else opening >= BASE + BUFFER + RESERVE,
            "cycle opening")
    cash = BASE + before["confirmedProfit"]
    require(integer(data["firm_before"]) == integer(data["nt_before"]) == cash,
            "opening cash")

    days = data["daily"]
    if type(days) is not list or not days:
        raise ValueError
    last, total, best = "", 0, 0
    for row in days:
        if type(row) is not list or len(row) != 2:
            raise ValueError
        day, net = trading_date(row[0]), integer(row[1])
        require(day > last, "duplicate or unordered dates")
        last, total, best = day, total + net, max(best, net)
    require(last == before["lastEod"], "cycle end")
    require(opening + total == cash, "cycle cash bridge")
    # At BeginDay the model starts at the prior confirmed close. Only the
    # final day's modeled net may differ from the final day's posted net.
    require(before["modelProfit"] == before["confirmedProfit"] - net + before["dayPnl"],
            "model versus daily result")
    require(total >= MINIMUM, "cycle profit")
    require(5 * best <= 2 * total, "best day")
    require(min(before["confirmedProfit"], before["modelProfit"]) - amount
            >= BUFFER + RESERVE, "buffer and reserve")
    if not posted:
        return "PLAN arithmetic matches"

    # Only the simple, independently verified single gross debit is supported.
    debit = integer(data["posted_debit"])
    require(debit == amount, "debit differs from request")
    require(integer(data["firm_after"]) == integer(data["nt_after"]) == cash - debit,
            "posted cash")
    record(data["after"])
    expected = before.copy()
    for key in ("confirmedProfit", "modelProfit"):
        expected[key] -= debit
    require(data["after"] == expected, "candidate record")
    return "POSTED arithmetic matches"


def unique_fields(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError
        obj[key] = value
    return obj


def main(stream):
    try:
        result = check(json.load(stream, object_pairs_hook=unique_fields))
    except Hold as error:
        print("HOLD -", error)
        return 1
    except (ValueError, TypeError, RecursionError, OSError):
        print("HOLD - invalid input")
        return 2
    print(result + " only. Verify rules, days, identity, stop and owner decision separately.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.stdin))
