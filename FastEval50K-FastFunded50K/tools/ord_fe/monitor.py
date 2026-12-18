"""Read-only one-micro receipt monitor. Never take the poll lock or start a job."""
from datetime import datetime
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from controller import LATE, due, finish_by, now, read, require, sunday


def wait_for(folder, through):
    require(through in ("night", "midday"))
    day = sunday.FALLBACK if folder.name == sunday.MONDAY_FOLDER else sunday.DAY
    require(read(folder / "pin.json")["day"] == day)
    checks = [row for row in due(read(folder / "calendar.json")) if row[0] == day]
    require([(s, t.strftime("%H:%M"), m) for _, s, t, m in checks] == [
        ("morning", "08:31", "CHECK"), ("night", "08:35", "CHECK"),
        ("open", "11:20", "CHECK"), ("midday", "14:35", "ORD")])
    for _, slot, when, mode in checks:
        out = folder / (day + "_" + slot)
        end = finish_by(when, slot)
        summary, sent = out / "summary.txt", out / "sent"
        while not sent.is_file():
            if summary.exists():
                require(summary.read_text() == f"ORD OK {slot}\n")
            stamp = now()
            require(stamp < end and (stamp < when + LATE or (out / "due.json").is_file()))
            time.sleep(2)
        claim = read(out / "due.json")
        started = datetime.fromisoformat(claim["observed"])
        require(when <= started < when + LATE and started <= datetime.fromisoformat(sent.read_text().strip()) < end)
        require(claim == dict(day=day, slot=slot, mode=mode, observed=claim["observed"], due=when.isoformat()))
        require(summary.read_text() == f"ORD OK {slot}\n")
        report = read(out / "evidence.json")
        require((report["day"], report["slot"], report["mode"]) == (day, slot, mode)
                and all(report[k] is True for k in ("complete", "running", "paired"))
                and report["issues"] == [] and not any(report[k] for k in ("differences", "working", "positions")))
        if mode == "ORD":
            history = read(out / "history.before.json")
            require(report["reconciled"] is True and sunday.digest(history) == report["archive"]
                    and history["manual_ids"] == sunday.manual_ids(folder / "manual_ids.json", strict=True))
        print(f"ORD OK {slot}", flush=True)
        if slot == through:
            return


if __name__ == "__main__":
    try:
        wait_for(Path(sys.argv[1]), sys.argv[2])
    except Exception:
        print("STOP. Missing, late or inconsistent one-micro receipts.")
        sys.exit(2)
