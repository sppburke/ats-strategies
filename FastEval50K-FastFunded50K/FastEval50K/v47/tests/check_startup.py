"""Check the complete stub-generated startup stream with the read-only evaluator."""
from datetime import datetime
from check_telemetry import check
from pathlib import Path
import re
import subprocess
import sys

watch = Path(__file__).resolve().parents[2] / "impl_livewatch" / "live_watch"
sys.path.insert(0, str(watch / "tests"))
from fixture import LiveFixture, ct_to_utc, fmt_utc7

bot, build = {"Eval": ("FastEval50K", "v47"), "Funded": ("FastFunded50K", "v8")}[sys.argv[2]]
fx = LiveFixture(bot=bot, build=build, raw_account="DEMO1", start_balance=50000, max_micros=5,
                 verified_fee=1.0, start_ct="2026-12-21T09:15:00")
directory = Path(sys.argv[1]).parent
check(directory, bot, build)
lines = Path(sys.argv[1]).read_text().splitlines()
# Exercise every event type following the actual startup preamble.
for name in ("multi", "safety"):
    lines.extend((directory / (name + ".log")).read_text().splitlines())
assert sum("extra settings:" in row for row in lines) == 1
assert not any("warning:" in row for row in lines)
fx.rid = re.search(r"run=([a-f0-9]{32}),", lines[3])[1]
fx.mvid = re.search(r"module ([a-f0-9-]+),", lines[2])[1]
# Only map the stub's wall clock and Linux heartbeat path to the synthetic Windows host.
fx.log.clear()
for row in lines:
    body = re.sub(r"(?<=watchdog started, heartbeat ).+?(?=, run=)", lambda _: fx._win_hb_path(), row[24:])
    fx.note(fx.start_dt, body)
now = datetime(2026, 12, 21, 11, 20)
result = subprocess.run([
    sys.executable, "-B", "-W", "error", str(watch / "live_eval.py"), "--bot", bot,
    "--slot", "open", "--now-utc", fmt_utc7(ct_to_utc(now)), "--expected-build", build,
    "--expected-mvid", fx.mvid, "--expected-max-micros", "5", "--expected-start-balance", "50000",
    "--expected-verified-fee", "1", "--expected-cost-per-micro", "2",
], input=fx.render_state_read(now), text=True, capture_output=True)
assert result.returncode == 0 and not result.stderr and result.stdout.strip() == f"LIVE OK {bot} open", (
    result.returncode, result.stdout, bool(result.stderr))
print(f"PASS live_eval.py {bot} {build} startup exit=0")
