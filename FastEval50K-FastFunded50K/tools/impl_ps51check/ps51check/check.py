"""Dispatch synthetic PowerShell compatibility cases. Only run via run_ps51check.sh."""
import base64
import datetime as dt
import hashlib
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
BOT = HERE.parents[1]
TOOLS = Path("/mnt/data/orderflox-research")
SCRATCH = Path("/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/a7")
MASK = TOOLS / "playback/mask.py"
BASE = r"C:\ats\tmp\ps51check"
SOURCES = {
    "swap": (BOT / "impl_recswap/recswap/record_swap_fe.ps1", BOT / "rehearsal_fe/box_ps.sh",
             "1e3bdeedea5564956503d74a6cf7d9227f163da73298252f0947e8b3aad84863"),
    "install": (BOT / "impl_drillrec/drillrec/record_install_drill.ps1", BOT / "drills/box_ps.sh",
                "ee6b9f7299a1eb69adba669dae1934ef1b740cfebfc531dddcd3aeec53694048"),
}
# 12 ordinary calls and one concurrent holder per payload. Budget them serially.
# Include the a7 timeout recovery (40 s), wrapper overhead, kill grace, local
# guard and mask time. Keep an additional three minutes for local work.
CALL, HOLDER = 30, 120
RESERVE = 2 * (12 * (CALL + 60) + HOLDER + 60) + 180
TAG = "cal_recovery_20261218"
DAY = "2026-12-18"
RUN = "1234abcd" + "7" * 24
STEM = "DEMO12345678"
OLD = f"""format=9
account={STEM}
mode=evaluation
FundedVersion=10
start=50000
floor=-2000
status=RECOVERY
lastEod={DAY}
confirmedProfit=0
confirmedDate={DAY}
modelProfit=0
modelDate={DAY}
dayPnl=0
dayPnlDate={DAY}
recoveryRequired=1
pendingSignal=FPL1_{'a'*32}
pendingDate={DAY}
""".encode("ascii")
LOG = b"ps51check synthetic log\n"
HEARTBEAT = f"""dispatchUtc={DAY}T01:00:00.0000000Z
lastCompletedAuditUtc={DAY}T01:00:00.1000000Z
completed=True
held=False
run={RUN}
manualHold=False
stateOk=True
validated=True
recoveryRequired=True
""".encode("ascii")


class Failure(Exception):
    """Fixed public diagnostics only."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def b64(data):
    return base64.b64encode(data).decode("ascii")


def now_ct():
    return dt.datetime.now(ZoneInfo("America/Chicago"))


def guard(seconds):
    try:
        p = subprocess.run(["bash", TOOLS / "box/guard.sh"], capture_output=True, timeout=5)
        if p.returncode != 1 or p.stdout or p.stderr:
            raise Failure("guard not clear")
        start = now_ct()
        # Include both endpoint minutes and any partial minute at either end.
        for offset in range((seconds + start.second) // 60 + 1):
            t = dt.datetime.fromtimestamp(start.timestamp() + offset * 60, start.tzinfo)
            m = 100 * t.hour + t.minute
            if (t.weekday() < 5 and (625 <= m <= 645 or 725 <= m <= 745 or 810 <= m <= 830)
                    or t.weekday() == 5 and 955 <= m <= 1020
                    or str(t.date()) == "2026-12-14" and m <= 640):
                raise Failure("guard overlap")
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        raise Failure("guard unavailable") from None


def writer(kind, root):
    path, _, pin = SOURCES[kind]
    raw = path.read_bytes()
    if sha(raw) != pin:
        raise Failure("payload changed")
    # Both originals check Documents against USERPROFILE. Redirect both inputs,
    # preserving the comparison. Fresh proofs keep all real box clock APIs live.
    text = raw.decode("ascii")
    for old, new in [("$env:USERPROFILE", "'" + root + "'"),
                     ("[Environment]::GetFolderPath('MyDocuments')", r'"$u\Documents"')]:
        if text.count(old) != 1:
            raise Failure("path substitution")
        text = text.replace(old, new)
    if text.count("__SINCE__") != 1 or "USERPROFILE" in text or "GetFolderPath" in text:
        raise Failure("path substitution")
    return text


def expected(kind):
    # Independent, explicit record bytes. Drill daily PnL differs from model.
    values = ("3", "1", "1") if kind == "swap" else ("3.00", "1.00", "-2.00")
    lines = OLD.decode("ascii").splitlines()
    lines[6], lines[8], lines[10], lines[12] = (
        "status=", "confirmedProfit="+values[0], "modelProfit="+values[1], "dayPnl="+values[2])
    lines[14:] = ["recoveryRequired=0", "pendingSignal=", "pendingDate="]
    return values, ("\n".join(lines)+"\n").encode("ascii")


def proof(kind, wrong):
    values, new = expected(kind)
    hashes = ["0"*64 if wrong else sha(OLD), sha(new), sha(LOG), sha(HEARTBEAT)]
    stamp = str(int(time.time()))
    if kind == "swap":
        return ":".join([TAG, stamp, *hashes, *values[:2]])
    # w=0 requires the manual switch to be absent.
    return ":".join(["1", "0", DAY, stamp, "0", *values, "".join(hashes)])


def check_size(kind, text, arg):
    pattern = r"[a-zA-Z0-9:_.-]*" if kind == "swap" else r"[0-9:T.Z+-]*[a-f0-9]*"
    if (not re.fullmatch(pattern, arg) or text.count("__SINCE__") != int(bool(arg))
            or not text.isascii() or "\r" in text or not text.endswith("\n")):
        raise Failure("invalid command")
    sent = text.replace("__SINCE__", arg)
    if not sent.strip() or len(b64(sent.encode("utf-16le"))) >= 8100:
        raise Failure("command size")


def response(proc, line, code=0):
    try:
        raw, err = proc.communicate()
    except KeyboardInterrupt:
        # The outer timeout bounds the wait. Don't race an in-flight setup
        # or writer with the cleanup call on a normal interruption.
        proc.communicate()
        raise Failure("interrupted") from None
    # Both wrappers already mask. Repeat at the receipt boundary and never
    # forward either stream. Exact line, status AND empty stderr are required.
    masked = subprocess.run(["python3", "-I", MASK], input=raw, capture_output=True, timeout=4)
    demo = subprocess.run(["sed", "-E", "s/DEMO[0-9]+/DEMO/g"], input=masked.stdout,
                          capture_output=True, timeout=1)
    if masked.returncode or masked.stderr or demo.returncode or demo.stderr:
        raise Failure("mask failed")
    if err or proc.returncode != code or demo.stdout != (line+"\n").encode("ascii"):
        if proc.returncode == 7:
            raise Failure("transport guard")
        if proc.returncode in (124, 137):
            raise Failure("transport timeout")
        stops = ("proof", "guard", "nt", "paths", "inventory", "lock", "changed",
                 "replacement", "archive", "write", "replace")
        if not err and proc.returncode == 1:
            for stage in stops:
                if demo.stdout == f"STOP: {stage}\n".encode():
                    raise Failure("unexpected stop at "+stage)
            if demo.stdout == b"WRONG PS\n":
                raise Failure("requires Windows PowerShell 5.1")
            if demo.stdout == b"BAD HASH\n":
                raise Failure("record hash mismatch")
        raise Failure("unexpected receipt")


class Fixture:
    def __init__(self, kind, work):
        self.kind, self.work = kind, work
        self.uid, self.owner = str(uuid.uuid4()), uuid.uuid4().hex
        self.root = BASE + "\\" + self.uid
        self.pending = HERE / ("pending-" + self.uid)
        self.copy = writer(kind, self.root)
        self.sent = False
        self.new = sha(expected(kind)[1])
        self.case = kind + "-setup"

    def helper(self, name, mode=""):
        source = (HERE / "common.ps1").read_bytes() + (HERE / (name + ".ps1")).read_bytes()
        fields = dict(UUID=self.uid, OWNER=self.owner, CREATE=name == "setup",
                      RECORD=b64(OLD), LOG=b64(LOG), HEARTBEAT=b64(HEARTBEAT),
                      TAG=TAG if self.kind == "swap" else f"drill_D1_{DAY}_{RUN[:8]}",
                      LG=sha(LOG), HB=sha(HEARTBEAT), OLD=sha(OLD),
                      WANT=self.new if mode == "normal" else sha(OLD),
                      DONE=mode == "normal", MANUAL=mode == "manual", ADD=mode == "held-lock")
        def substitute(match):
            value = fields[match[1]]
            return ("$true" if value else "$false") if isinstance(value, bool) else value
        return re.sub(r"@([A-Z]+)@", substitute, source.decode("ascii"))

    def preflight(self):
        for name in ("setup", "hold", "probe", "release", "cleanup"):
            check_size(self.kind, self.helper(name), "")
        for mode in ("normal", "wrong-hash", "held-lock", "manual"):
            check_size(self.kind, self.helper("verify", mode), "")
            check_size(self.kind, self.copy, proof(self.kind, mode == "wrong-hash"))

    def start(self, name, mode=""):
        cap = HOLDER if name == "hold" else CALL
        # Timeout includes the transport's own recovery call. Leave one final
        # dispatch for cleanup even if the planned sequence falls behind.
        seconds = int(self.deadline - time.monotonic()) + 1
        if name != "cleanup" and seconds < cap + 60 + CALL + 60:
            raise Failure("run budget exhausted")
        dispatch = SOURCES[self.kind][1]
        text = self.copy if name == "writer" else self.helper(name, mode)
        path = self.work / f"{self.kind}-{name}.ps1"
        path.write_bytes(text.encode("ascii"))
        guard(CALL + 60 if name == "cleanup" else seconds)
        arg = proof(self.kind, mode == "wrong-hash") if name == "writer" else ""
        check_size(self.kind, text, arg)
        if name == "setup":
            with self.pending.open("x") as f:
                f.write(f"{self.kind}\n{self.root}\n{self.owner}\n")
            self.sent = True
        return subprocess.Popen(["timeout", "-k", "5", str(cap+45), "bash", dispatch, path,
                                 str(cap), arg], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                stdin=subprocess.DEVNULL, env=dict(os.environ, TMPDIR=str(self.work)))

    def held(self):
        # A second, bounded call owns the real FileShare.None handle. Never wrap
        # the writer, append lock code to it, or depend on a fixed sleep.
        holder = self.start("hold")
        try:
            response(self.start("probe"), "BUSY")
            response(self.start("writer"), "STOP: lock", 1)
        finally:
            try:
                response(self.start("release"), "SIGNALLED")
            finally:
                response(holder, "RELEASED")

    def exercise(self, deadline):
        self.deadline = deadline
        response(self.start("setup"), "SEEDED")
        passed(self.case)
        for mode in ("normal", "wrong-hash", "held-lock", "manual"):
            self.case = self.kind + "-" + mode
            if mode == "held-lock":
                self.held()
            elif mode == "normal":
                response(self.start("writer"), self.kind.upper()+" OK")
            else:
                stop = "changed" if mode == "wrong-hash" else "inventory"
                response(self.start("writer", mode), "STOP: "+stop, 1)
            want = self.new if mode == "normal" else sha(OLD)
            response(self.start("verify", mode), "VERIFIED "+want.upper())
            passed(self.case)

    def cleanup(self):
        response(self.start("cleanup"), "GONE")
        self.pending.unlink()
        passed(self.kind+"-cleanup")


def passed(case):
    print("PS51 PASS "+case, flush=True)


def failed(case, error):
    reason = str(error) if isinstance(error, Failure) else "local or transport error"
    print(f"PS51 FAIL {case}: {reason}", flush=True)


def main():
    stage = "guard"
    try:
        if len(sys.argv) != 1:
            raise Failure("no arguments allowed")
        guard(RESERVE)
        passed(stage)
        stage = "preflight"
        if any(k.startswith("DRILL_TEST_") or k == "A7_NOKILL" for k in os.environ):
            raise Failure("transport override")
        if not (MASK.is_file() and all(p.is_file() for _, p, _ in SOURCES.values())):
            raise Failure("missing transport or mask")
        if not (SCRATCH / "run.sh").is_file() or SCRATCH.resolve() != (TOOLS / "box/a7").resolve():
            raise Failure("rehearsal transport link unavailable")
        with tempfile.TemporaryDirectory(dir=HERE) as work:
            fixtures = [Fixture(kind, Path(work)) for kind in SOURCES]
            for fixture in fixtures:
                fixture.preflight()
            passed(stage)
            deadline = time.monotonic() + RESERVE
            for fixture in fixtures:
                ok = True
                try:
                    fixture.exercise(deadline)
                except (Exception, KeyboardInterrupt) as error:
                    failed(fixture.case, error)
                    ok = False
                finally:
                    if fixture.sent:
                        try:
                            fixture.cleanup()
                        except (Exception, KeyboardInterrupt) as error:
                            failed(fixture.kind+"-cleanup", error)
                            ok = False
                if not ok:
                    return False
            return True
    except (Exception, KeyboardInterrupt) as error:
        failed(stage, error)
        return False


def interrupted(*_):
    raise KeyboardInterrupt


if __name__ == "__main__":
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, interrupted)
    success = main()
    print("PS51 ALL PASS" if success else "PS51 NOT PASSED")
    sys.exit(0 if success else 1)
