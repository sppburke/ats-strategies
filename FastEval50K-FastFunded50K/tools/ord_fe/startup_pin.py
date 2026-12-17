"""Offline only. Return the full startup ID to the supervising shell."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "impl_readiness/checks"))
from kits import banner, data, evaluator, need, segment, state


def startup_id(root, mvid):
    kv, logs = state(root / "startup.state")
    rid = kv["hb2.run"]
    pin = data(root / "pin.json")
    attempt = data(root / "attempt.json")
    cfg = data(root / "settings.json")
    need(attempt["mvid"] == mvid and attempt["config"] == cfg and pin["day"] == attempt["day"])
    need(pin == data(root / "evidence.json")["pin"])
    api = evaluator(cfg, pin["day"], data(root / "calendar.json"))
    need(api.digest(rid) == pin["run"])
    segment(logs, rid, banner("v44", mvid), False)
    return rid


if __name__ == "__main__":
    try:
        print(startup_id(Path(sys.argv[1]), sys.argv[2]))
    except Exception:
        sys.exit("STOP. Saved startup, loaded module or ordinary pin mismatch.")
