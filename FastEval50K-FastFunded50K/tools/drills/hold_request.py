"""Check the evening allowance, or reserve it before a manual switch dispatch."""
import fcntl
import os
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo


def requests(root, evening):
    # Count attempts, even if dispatch or acknowledgment failed. The documented
    # folders also count if their configuration is no longer readable.
    day = evening.replace("-", "")
    for folder in root.parent.iterdir():
        marker = folder / "hold.request"
        try:
            marker.lstat()
        except (FileNotFoundError, NotADirectoryError):
            continue
        if folder == root:
            raise ValueError("duplicate request")
        if folder.name in (f"run_D1_{day}", f"run_D2_{day}"):
            yield folder.name.split("_")[1], marker
        elif (folder / "drill.env").is_file():
            lines = (folder / "drill.env").read_text().splitlines()
            if f"EVENING={evening}" in lines:
                yield "D1" if "DRILL_KIND=D1" in lines else "D2", marker


def check(root, kind, evening, utc=None):
    if kind not in ("D1", "D2") or date.fromisoformat(evening).isoformat() != evening:
        raise ValueError("invalid drill")
    # Serialize the sibling scan and exclusive creation across both watches.
    lock = os.open(root.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        used = list(requests(root, evening))
        if used:
            (prior, marker), = used
            auth = root / "owner_extra_hold.ok"
            if (kind != "D2" or prior != "D1" or marker.is_symlink() or not marker.is_file()
                    or auth.is_symlink() or not auth.is_file()):
                raise ValueError("no extra allowance")
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from monday import admission, EVENING, private
            decision = root / "owner_extra_hold.decision.txt"
            if (evening != EVENING or marker.parent.name != "run_D1_20261221" or
                    private(decision) != "2026-12-16 Pre-authorize one more\n"):
                raise ValueError("decision mismatch")
            settlement = admission(root)
            stamp = datetime.strptime(private(marker), "%Y-%m-%dT%H:%M:%SZ\n")
            when = stamp.replace(tzinfo=ZoneInfo("UTC")).astimezone(ZoneInfo("America/Chicago"))
            if (when.date().isoformat() != evening or settlement["request"] != stamp.strftime("%Y-%m-%dT%H:%M:%SZ") or
                    private(auth) != f"authorize_extra_hold=D2 {evening} {stamp:%Y-%m-%dT%H:%M:%SZ}\n"):
                raise ValueError("authorization mismatch")
        if utc is not None:
            datetime.strptime(utc, "%Y-%m-%dT%H:%M:%SZ")
            with (root / "hold.request").open("x") as out:
                out.write(utc + "\n")
    finally:
        os.close(lock)


if __name__ == "__main__":
    try:
        check(Path(sys.argv[1]).resolve(strict=True), *sys.argv[2:])
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        sys.exit("HOLD allowance unavailable")
