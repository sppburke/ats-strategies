"""Offline entry. No target code is loaded before both isolation checks pass."""

import ctypes as C
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from datetime import date, timedelta, datetime
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
BOX = Path("/mnt/data/orderflox-research/box")
# session match 16 Dec — pin the two non-path switches too. CT fixes the
# projected guard interval, while the consent and watch clocks still run.
SWITCHES = dict(CT="2026-12-16T18:32:00", MODE="offline", SLEEP="0", DOWN_SEC="0")
OVERRIDES = set("T H R0 W GUARD MASK FIND DOCS VIEW_JSON".split()) | SWITCHES.keys()
TRAPS = [
    BOX / "guard.sh",
    *(BOX / "a7" / x for x in ("job.sh", "run.sh", "put.sh", "get.sh")),
    *(Path("/usr/bin") / x for x in ("ssh", "scp", "sftp", "systemctl")),
]


def refuse(reason):
    print("REFUSED: " + reason, file=sys.stderr)
    sys.exit(2)


def offline():
    interfaces = [row.partition(":")[0].strip() for row in Path("/proc/net/dev").read_text().splitlines()[2:]]
    if interfaces != ["lo"] or len(Path("/proc/net/route").read_text().splitlines()) != 1:
        refuse("need a loopback-only network namespace without routes (bwrap --unshare-net)")
    ipv6 = Path("/proc/net/ipv6_route")
    if ipv6.exists() and any(row.split()[-1] != "lo" for row in ipv6.read_text().splitlines() if row.strip()):
        refuse("found non-loopback IPv6 route")


def enter():
    if len(sys.argv) != 2:
        refuse("usage: verify/run.sh <path to drills/>")
    offline()
    if BOX.is_symlink() or (BOX.exists() and (not BOX.is_dir() or any(BOX.iterdir()))):
        refuse("mask the entire box folder before running")
    kit = Path(sys.argv[1]).resolve()
    if not kit.is_dir() or not (kit / "drill_eval.py").is_file():
        refuse("expected a drills folder")
    # Only bind the interpreter/toolchain, the suite, and the requested kit.
    # No host /tmp, HOME, /run, real transport, guard or other project tree.
    cmd = [
        "/usr/bin/bwrap",
        "--die-with-parent",
        "--new-session",
        "--unshare-pid",
        "--unshare-ipc",
        "--ro-bind",
        "/usr",
        "/usr",
        "--symlink",
        "usr/bin",
        "/bin",
        "--symlink",
        "usr/lib",
        "/lib",
        "--symlink",
        "usr/lib64",
        "/lib64",
        "--proc",
        "/proc",
        "--dev",
        "/dev",
        "--tmpfs",
        "/tmp",
        "--ro-bind",
        str(HERE),
        "/verify",
        "--ro-bind",
        str(kit),
        "/kit",
        "--chdir",
        "/tmp",
    ]
    for path in TRAPS:
        cmd += ["--ro-bind", str(HERE / "forbidden.sh"), str(path)]
    cmd += ["/usr/bin/python3", "-I", "-B", "/verify/suite.py", "--inside"]
    os.execv(cmd[0], cmd)


def isolate():
    offline()
    if HERE != Path("/verify") or Path.cwd() != Path("/tmp"):
        refuse("missing private test filesystem")
    # Inherited by every child. Never make a probe connection.
    sc = C.CDLL("libseccomp.so.2")
    sc.seccomp_init.restype = C.c_void_p
    ctx = C.c_void_p(sc.seccomp_init(0x7FFF0000))  # SCMP_ACT_ALLOW
    if not ctx:
        refuse("seccomp unavailable")
    for name in (b"socket", b"connect", b"setns", b"io_uring_setup"):
        nr = sc.seccomp_syscall_resolve_name(name)
        if nr < 0 or sc.seccomp_rule_add(
            ctx, 0x50001, nr, 0
        ):  # SCMP_ACT_ERRNO(EPERM), including local NSS socket probes
            refuse("cannot block " + name.decode())
    if sc.seccomp_load(ctx):
        refuse("cannot install syscall filter")
    sc.seccomp_release(ctx)
    # Detect even a swallowed error, a read or an absolute bash invocation.
    libc = C.CDLL(None)
    fd = libc.inotify_init1(os.O_NONBLOCK | os.O_CLOEXEC)
    if fd < 0:
        refuse("inotify unavailable")
    for path in TRAPS:
        if (
            not path.samefile(HERE / "forbidden.sh")
            or libc.inotify_add_watch(fd, os.fsencode(path), 0x20) < 0
        ):
            refuse("missing tripwire " + str(path))
    # Exercise detection with our own inert inode, without opening a helper.
    with (HERE / "forbidden.sh").open("rb"):
        pass
    if not touched(fd):
        refuse("tripwire self-check failed")
    return fd


def touched(fd):
    try:
        return bool(os.read(fd, 65536))
    except BlockingIOError:
        return False


class Defect(Exception):
    pass


class Interface(Exception):
    pass


class Case:
    def __init__(self, root):
        self.root = root
        self.kit = root / "drills"
        self.out = root / "out"
        self.h = root / "H"
        self.today = datetime.now(ZoneInfo("America/Chicago")).date().isoformat()
        for name in (
            "drills",
            "out",
            "W/results",
            "R0/paper/box/restore",
            "R0/paper/box/upkeep/state",
            "R0/fwd/win",
            "R0/fwd/upkeep",
            "T",
            "find",
            "H",
            "docs",
            "bin",
            "home",
            "tmp",
        ):
            (root / name).mkdir(parents=True, exist_ok=True)
        for src in Path("/kit").iterdir():
            if src.suffix in (".py", ".sh", ".ps1", ".md") and src.is_file():
                shutil.copyfile(src, self.kit / src.name)
        if not (self.kit / "log_grammar.py").exists():
            shutil.copyfile(HERE / "fixtures/log_grammar.py", self.kit / "log_grammar.py")
        self.env = dict(
            PATH=f"{root}/bin:/usr/bin:/bin",
            HOME=str(root / "home"),
            TMPDIR=str(root / "tmp"),
            LC_ALL="C.UTF-8",
            TZ="America/Chicago",
            LAB=str(root),
            ATS_NT_LOGIN=str(root / "absent"),
            **{"DRILL_TEST_" + k: v for k, v in SWITCHES.items()},
        )
        for key, rel in dict(
            T="T",
            R0="R0",
            W="W",
            H="H",
            GUARD="guard.sh",
            MASK="mask.py",
            FIND="find",
            DOCS="docs",
            VIEW_JSON="view.json",
        ).items():
            self.env["DRILL_TEST_" + key] = str(root / rel)
        from wrappers import provision

        provision(self)
        self.pinned = {k: v for k, v in self.env.items() if k.startswith("DRILL_TEST_")}
        if set(self.pinned) != {"DRILL_TEST_" + key for key in OVERRIDES}:
            refuse("incomplete test overrides")
        for k, v in self.pinned.items():
            if k.removeprefix("DRILL_TEST_") not in SWITCHES:
                if not Path(v).exists() or not Path(v).resolve().is_relative_to(root):
                    refuse("unsafe override " + k)

    def configure(self, kind="D1", evening=None, **changes):
        evening = evening or self.today
        values = dict(
            DRILL_KIND=kind,
            EVENING=evening,
            DAY=date.fromisoformat(evening) + timedelta(days=1),
            H=self.h,
            DH=self.kit,
            PREV_RUN="1" * 32,
            PREV_ROUTE="ordinary",
            BUILD="v43",
            MVID="17a49aca-e19b-4095-94d2-3b0aecb0c445",
            DRILL_SIDE=1,
            DRILL="18:30",
            START_BALANCE=50565.08,
            PRE_FLOOR=-1874.5,
            PRE_CONFIRMED_PROFIT=125.5,
            PRE_MODEL_PROFIT=120,
            PRE_DAY_PNL=40,
            PRE_CASH=50690.58,
            BASE_EXEC=5,
            VERIFIED_RT=1.88,
            CASH_ONLY=-1,
            HOLD_MIN=10,
            START_BY="18:24:30",
            END_BY="19:10:00",
            WINDOW_OPEN="18:29:30",
            ENTRY_LATEST="18:33:00",
            EXIT_LATEST="18:45:00",
            PACE_UNTIL="18:27",  # session match 16 Dec — between START_BY and WINDOW_OPEN
            FAULT_AFTER_SEC=90,
            FAULT_MAX_SEC=180 if kind == "D1" else 600,
            CUT_DURATION_SEC=60,
            RESTART_DOWN_SEC=30,
            AUTO_HANDOFF_OPEN="yes",
        )
        values.update(changes)
        path = self.out / "drill.env"
        path.write_text("".join(f"{k}={v}\n" for k, v in values.items()))
        return path

    def run(self, *cmd, rejection=None):
        if any(self.env.get(k) != v for k, v in self.pinned.items()):
            refuse("override drift")
        p = subprocess.Popen(
            cmd,
            cwd=self.root,
            env=self.env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
            stdin=subprocess.DEVNULL,
        )
        try:
            out, err = p.communicate(timeout=12)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            p.communicate()
            raise Interface("stub run exceeded 12 seconds")
        self.require(not (self.root / "unexpected").exists(), "unrecognized stub dispatch")
        # session match 16 Dec — a shell verdict may carry an exact diagnostic
        # from its inline validator. Keep stderr intact in the returned result.
        diagnostic = "" if rejection and (p.returncode, err) == rejection else err
        self.require(
            p.returncode not in (126, 127)
            and p.returncode >= 0
            and "Traceback (most recent call last)" not in out + diagnostic
            and "syntax error" not in err,
            f"process failed outside verdict protocol, rc={p.returncode}",
        )
        return subprocess.CompletedProcess(cmd, p.returncode, out, err)

    def python(self, name, *args):
        return self.run("/usr/bin/python3", "-I", "-B", self.kit / name, *args)

    def shell(self, name, *args, rejection=None):
        return self.run("/bin/bash", self.kit / name, *args, rejection=rejection)

    @staticmethod
    def check(condition, msg):
        if not condition:
            raise Defect(msg)

    @staticmethod
    def require(condition, msg):
        if not condition:
            raise Interface(msg)

    def events(self):
        return (self.root / "events").read_text().splitlines()


def main():
    fd = isolate()
    kit = Path("/kit")
    for name in (
        "drill_conn.sh",
        "nt_restart_drill.sh",
        "nt_recover_drill.sh",
        "nt_exit_drill.py",
        "charts_drill.sh",
        "drill_eval.py",
        "drill_watch.sh",
        "drill_state_eval.py",
        "drill_post.sh",
        "drill_reconcile.sh",
        "drill_reconcile.py",
        "enable_drill.sh",
        "row_setup_drill.sh",
    ):
        if not (kit / name).is_file():
            refuse("missing kit entry point " + name)
    # Explicit box literals are allowed only in reviewed override defaults.
    defaults = {"T": "a7", "GUARD": "guard.sh", "FIND": "watch/findings"}
    for p in kit.rglob("*"):
        if p.is_symlink():
            refuse("symlink in kit " + str(p))
        if p.suffix in (".py", ".sh", ".ps1") and p.is_file():
            src = p.read_text()
            # session 16 Dec: the fixed kit's non-path test switches (guard clock, offline mode)
            extra = set(re.findall(r"\bDRILL_TEST_([A-Z][A-Z_0-9]*)\b", src)) - OVERRIDES
            if p.parent == kit:
                for key, suffix in defaults.items():
                    src = src.replace("$" + "{DRILL_TEST_" + key + ":-" + str(BOX / suffix) + "}", "")
                # session 16 Dec: the fixed kit's transport.sh REFUSES the real box path in test mode; that exact refusal is not a use
                src = src.replace('[[ "$(realpath "$DRILL_TEST_T")" != ' + str(BOX / "a7") + ' ]] || exit 78', "")
                for row in src.splitlines():
                    if row.lstrip().startswith("#"):
                        continue
                    if str(BOX) + "/" in row or re.search(r"(?<![\w.-])(?:ssh|scp|sftp)(?![\w.-])", row):
                        refuse("unredirected transport or guard reference in " + p.name)
            if extra:
                refuse("unmapped test override(s) " + str(sorted(extra)))
    sys.path.insert(0, str(HERE))
    import wrappers
    import ui
    import watch
    import evidence
    import accounts

    cases = {}

    def add(name):
        def register(fn):
            if name in cases:
                refuse("duplicate test " + name)
            cases[name] = fn
            return fn

        return register

    for module in (wrappers, ui, watch, evidence, accounts):
        module.cases(add)
    failures = errors = 0
    for name in sorted(cases, key=lambda n: int(n[1 : n.index("_")])):
        result = "PASS"
        try:
            with tempfile.TemporaryDirectory(dir="/tmp") as td:
                c = Case(Path(td))
                cases[name](c)
        except Defect as e:
            result = "FAIL " + str(e)
        except Interface as e:
            result = "ERROR " + str(e)
        except Exception as e:
            import traceback

            where = traceback.extract_tb(e.__traceback__)[-1]
            result = f"ERROR {type(e).__name__} in {Path(where.filename).name} line {where.lineno}"
        if touched(fd) or Path("/tmp/forbidden").exists():
            result = "FAIL forbidden transport, guard or host command attempted"
            Path("/tmp/forbidden").unlink(missing_ok=True)
        failures += result.startswith("FAIL")
        errors += result.startswith("ERROR")
        print(name, result, flush=True)
    print(f"{len(cases)} cases, {failures} failed, {errors} errors")
    return 2 if errors else int(bool(failures))


if __name__ == "__main__":
    if sys.argv[1:] == ["--inside"] and HERE == Path("/verify"):
        sys.exit(main())
    enter()
