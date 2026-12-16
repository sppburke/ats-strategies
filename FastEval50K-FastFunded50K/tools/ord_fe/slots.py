"""Trading date and CT minute rules shared with the read-only job (naive Chicago datetimes)."""
from datetime import date, datetime, timedelta

# FastEval50K.cs 35-44, 2605-2614, 2870-2874. Index zero is 17:00 the previous day.
SLOTS = {"night": (1, 900, 930), "open": (945, 1050, 1095), "midday": (1110, 1275, 1290)}
MINUTE = timedelta(minutes=1)


def session(day, close):
    midnight = datetime.strptime(day, "%Y-%m-%d")
    origin = midnight - 420 * MINUTE
    end = datetime.strptime(day + " " + close, "%Y-%m-%d %H:%M")
    windows = {}
    for name, (first, last, flat) in SLOTS.items():
        # The live decision bar uses m + 1 for the intended fill minute.
        start = origin + (first - 1) * MINUTE
        cutoff = min(origin + last * MINUTE, end - 30 * MINUTE)
        if start < cutoff:
            windows[name] = (start, cutoff, min(origin + flat * MINUTE, end - MINUTE))
    return windows


def trading_day(stamp):
    return (stamp + 420 * MINUTE).date().isoformat()


def after_guard(stamp):
    if stamp.weekday() < 5:
        spans = [(625, 645), (725, 745), (810, 830)]
    elif stamp.weekday() == 5:
        spans = [(955, 1020)]
    else:
        spans = []
    for start, end in spans:
        if start <= stamp.hour * 100 + stamp.minute <= end:
            return stamp.replace(hour=end // 100, minute=end % 100, second=0, microsecond=0) + MINUTE
    return stamp


def due(calendar):
    for day, close in sorted(calendar.items()):
        if close == "closed" or date.fromisoformat(day).weekday() >= 5:
            continue
        windows = session(day, close)
        # Morning is at the flat boundary. The inclusive 08:10-08:30 guard moves it to 08:31.
        morning = datetime.fromisoformat(day + "T08:30")
        targets = [(morning, "morning")]
        targets.extend((flat + 5 * MINUTE, slot) for slot, (_, _, flat) in windows.items())
        checks = sorted((after_guard(t), slot) for t, slot in targets)
        for i, (when, slot) in enumerate(checks):
            yield day, slot, when, "ORD" if i == len(checks) - 1 else "CHECK"
