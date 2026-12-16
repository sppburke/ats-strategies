"""Black-box wrapper checks. All external helpers are synthetic, including systemctl."""

import fcntl
import json
import os
import re
from pathlib import Path
from datetime import date, datetime, timedelta, timezone
from evidence import RUN, SIGNAL, LEGS, EVENING, d1_evidence, startup, trade, outage, state_read, stopped

FIX = Path(__file__).parent / "fixtures"
TIMERS = ["ats-paper-morning.timer", "ats-fwd-morning.timer"]
LABEL = "a" * 64


def put(p, body):
    p.write_text(body)
    p.chmod(0o700)


def provision(c):
    d = c.root
    for path, body in dict(
        sim="yes",
        nt="1",
        labels=LABEL,
        events="",
        mode="normal",
        paper="1",
        ES="1", NQ="1",  # session match 16 Dec — independent capture inventory
        active="\n".join(TIMERS),
        **{"view.json": "{}"},
    ).items():
        (d / path).write_text(body + "\n")
    (d / "W/results/BOXCTL_OFF").touch()
    # session match 16 Dec — D1-0/D2-0 prerequisites independent of READY and consent.
    (c.out / "workspace_saved.ok").write_text(f"preserved_ct={c.today}\n")
    (c.out / "owner_recovery.ok").write_text(f"supervised_ct={c.today}\n")
    put(d / "mask.py", "import sys\nsys.stdout.write(sys.stdin.read())\n")
    put(
        d / "guard.sh",
        """#!/bin/bash
cd "$LAB"
echo guard >>events
case "$(cat mode)" in
  guard_error) exit 42 ;;
  guard_flip) grep -q '^job ' events && exit 0 ;;
esac
exit 1
""",
    )
    put(d / "bin/systemctl", (FIX / "systemctl.sh").read_text())
    # session match 16 Dec — unit_ctl uses the executable under T in test mode.
    put(d / "T/systemctl", (FIX / "systemctl.sh").read_text())
    # session match 16 Dec — pause_timers needs awk. The private mount has
    # mawk but omits /etc/alternatives, where /usr/bin/awk points.
    if not Path("/usr/bin/awk").exists():
        put(d / "bin/awk", '#!/bin/bash\nexec /usr/bin/mawk "$@"\n')
    put(
        d / "bin/sleep",
        """#!/bin/bash
echo "sleep $1" >>"$LAB/events"
# session match 16 Dec — the idle watch stub acknowledges only a pending request.
if [ "$1" = 1 ] && [ -s "$LAB/out/pause.request" ]; then
  cp "$LAB/out/pause.request" "$LAB/out/pause.ack"
fi
if [ "$1" = 60 ] && [ "$(cat "$LAB/mode")" = interrupt ] && [ ! -e "$LAB/signalled" ]; then
  touch "$LAB/signalled"
  kill -TERM "$PPID"
fi
""",
    )
    for job in ("job", "run", "put", "get"):
        put(d / f"T/{job}.sh", (FIX / "transport.sh").read_text())
    # session match 16 Dec — offline D2 read immediately after the graceful stop.
    (d / "state_read").write_text(state_read(startup() + trade() + [stopped()], minute="32", frozen="32:04"))
    put(
        c.h / "box_ps.sh",
        """#!/bin/bash
echo state_read >> "$LAB/events"
cat "$LAB/state_read"
[ "$(cat "$LAB/mode")" != offline_fail ]
""",
    )
    put(c.h / "state_read.ps1", "# STUB_READ\n")
    put(c.h / "runs_check.py", 'print("ALL RUNS STOPPED")\n')
    put(
        c.h / "drill_state_eval.py",
        'print("VERDICT stopped: PASS | run '
        + RUN
        + '")\nprint("A10 release argument (log lines:digest): 10:'
        + LABEL
        + '")\n',
    )
    put(
        c.h / "drill_reconcile.sh",
        """#!/bin/bash
echo post_reconcile >> "$LAB/events"
echo 'evidence: stub'
if [ "$(cat "$LAB/mode")" = recon_fail ]; then echo 'RESULT: NOT RECONCILED'; exit 1; fi
echo 'drill arithmetic: kind D1 | gross -20.00 | charges 1.88'
echo 'RESULT: RECONCILED'
""",
    )
    for job, seconds in [
        ("fp_3_inspect_off", 570),
        ("fp_3_inspect_on", 570),
        ("tabs_full", 300),
        ("conf_ok", 100),
    ]:
        put(c.h / (job + ".py"), f"# timeout={seconds}\n")
    pb = d / "R0/paper/box"
    fwd = d / "R0/fwd"
    for job, seconds in [
        ("hello", 60),
        ("start_nt", 200),
        ("nt_stage", 60),
        ("nt_sim_continue", 150),
        ("oobe_remind", 90),
    ]:
        put(pb / "restore" / (job + ".py"), f"# timeout={seconds}\n")
    put(pb / "upkeep/config.env", 'ATS_LABEL_TITLE="Chart - ES MAR27"\nATS_LABEL_INSTRUMENT="ES 03-27"\n')
    put(fwd / "upkeep/fwd_env.sh", 'today() { date +%F; }\ncontract() { echo "03-27 MAR27"; }\n')
    put(pb / "restore/rf_chart_check.py", '# timeout=90\n# STUB paper_check\nTITLE = "__TITLE__"\n')
    put(
        pb / "rf_chart_up.py",
        "# timeout=420\n# STUB paper_up\n# __TITLE__ __INSTRUMENT__ __CUTOFFS__ __DAYS__ __BARMIN__\n",
    )
    for name in ("hb_preflight", "hb_live"):
        put(fwd / (name + ".ps1"), "# stub\n")
    for name, secs, tag, template in [
        ("fwd_chart_close", 420, "fwd_close", 'KEEP = "__KEEP__"'),
        ("fwd_chart_up", 900, "fwd_up", "TEST = __TEST__ # 12-26 DEC26"),
        ("fwd_chart_mode", 600, "fwd_mode", "LIVE = __LIVE__\n# DEC26"),
        ("fwd_dismiss_rollover", 60, "rollover", ""),
    ]:
        put(fwd / "win" / (name + ".py"), f"# timeout={secs}\n# STUB {tag}\n{template}\n")


def mode(c, value):
    (c.root / "mode").write_text(value + "\n")


def ready(c, kind):
    # session match 16 Dec — watch_live checks a real PID/start tuple and
    # an occupied lock. authorize uses winter CT, independently of guard CT.
    env = c.configure(kind)
    pid = os.getpid()
    (c.out / "watch.pid").write_text(f"{pid}\n")
    (c.out / "watch.start").write_text(f"{c.today} {kind} {pid}\n")
    now = datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0) - timedelta(hours=6)
    clock = datetime.combine(date.fromisoformat(c.today), now.time())
    entry = clock - timedelta(seconds=140)
    (c.out / "ready_for_fault.txt").write_text(
        f"run={RUN}\nkind={kind}\nevening={c.today}\n"
    )
    (c.out / "state.json").write_text(
        json.dumps(
            dict(
                run=RUN,
                phase="IN_TRADE",
                fault_ready=True,
                kind=kind,
                evening=c.today,
                entry=dict(id="900001_1", name=SIGNAL, order_id="900001", price="21000",
                           time=entry.strftime("%m/%d/%Y %I:%M:%S %p")),
                legs=LEGS,
                bracket_seen=(clock - timedelta(seconds=120)).strftime("%H:%M:%S"),
                health_at=clock.isoformat(),
                qualified_at=clock.isoformat(),
                deadline=(entry + timedelta(minutes=10)).isoformat(),
                exit=None,
                hold=None,
                end=None,
                fault_started=None,
            )
        )
    )
    return env


def with_watch(c, wrapper, *args):
    # session match 16 Dec — hold the private watch lock throughout the
    # wrapper call without inheriting the descriptor in a child process.
    with (c.out / ".watch.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        return c.shell(wrapper, *args)


def cut(c):
    wrapper = "drill_conn.sh"
    # The old API returns usage before any dispatch. Never fall back after a job.
    p = with_watch(c, wrapper, "cut", c.out)  # session match 16 Dec
    if p.returncode == 2 and "usage:" in p.stdout + p.stderr and not any(c.events()):
        p = c.shell(wrapper, "disconnect", c.out)
    return p


def consent(c, problem="valid"):
    path = c.out / "owner_restart_consent.ok"
    today = c.today
    yesterday = str(date.fromisoformat(today) - timedelta(days=1))
    if problem == "missing":
        return
    if problem == "evening":
        c.configure("D2", evening=yesterday)
    body = (
        "consented_ct="
        + ("" if problem == "empty" else yesterday if problem == "stale" else today)
        + " 00:00:00\n"
    )
    if problem == "symlink":
        (c.out / "elsewhere").write_text(body)
        path.symlink_to("elsewhere")
    else:
        path.write_text("" if problem == "empty" else body)


def restart(c, what="restart"):
    return with_watch(c, "nt_restart_drill.sh", what, c.out / "drill.env")  # session match 16 Dec


def recover(c):
    (c.root / "nt").write_text("0\n")
    return c.shell("nt_recover_drill.sh", c.out)


def restored(c):
    return (c.root / "sim").read_text().strip() == "yes" and "job conn_sim_connect_drill.py" in c.events()


def reset_labels(c):
    c.configure()
    # session match 16 Dec — reproduce the files and stopped units left by close.
    (c.out / "contracts.before").write_text("Chart - ES MAR27\nES 03-27\n03-27\nMAR27\n")
    (c.out / "timers.before").write_text("\n".join(TIMERS) + "\n")
    (c.root / "active").write_text("")
    for root in ("ES", "NQ"):
        (c.root / root).write_text("0\n")
    (c.out / "paper_labels_before.sha256").write_text(LABEL + "\n")
    (c.root / "paper").write_text("0\n")


def setup(c):
    return c.shell("row_setup_drill.sh", "test", "50565.08", "18:30", "1", "10", "-1", "-1", c.out)


def cases(add):
    @add("F1_invalid_fee_transport")
    def isolated(c):
        # Inspect unevaluated shell, never run the kit's own suite with overrides removed.
        src = (Path("/kit") / "tests/test_wrappers.sh").read_text().replace("\\\n", " ")
        lines = [row for row in src.splitlines() if not row.lstrip().startswith("#")]
        fee = [i for i, row in enumerate(lines) if "row_setup_drill.sh" in row and "-1 0.94" in row]
        c.require(len(fee) == 1, "locate invalid fee invocation in tests/test_wrappers.sh")
        binding = r'DRILL_TEST_T=["\x27]?\$(?:TD|\{TD\})/T["\x27]?(?:\s|$)'
        prior = "\n".join(lines[: fee[0]])
        bound = re.search(r"^\s*export\s+" + binding, prior, re.M) or re.search(
            binding, lines[fee[0]].split("bash ")[0]
        )
        c.check(bound, "invalid-fee invocation has no local temporary transport binding")

    for scenario in ("timeout", "bad_reads", "late", "retry", "interrupt"):

        @add("F2_cut_" + scenario)
        def recovery(c, scenario=scenario):
            ready(c, "D1")
            mode(c, scenario)
            r = cut(c)
            ev = c.events()
            if scenario == "late" and (c.root / "clicked").exists() and "late_click" not in ev:
                # A queued remote click still lands if cleanup returned too early.
                (c.root / "sim").write_text("no\n")
            c.require(
                "job conn_disconnect_sim_drill.py" in ev,
                "disconnect never dispatched, check cut/READY contract",
            )
            if scenario == "interrupt":
                c.check("sleep 60" in ev, "controller returned disconnected without supervising duration")
            if scenario == "retry":
                c.check(
                    "job conn_sim_connect_drill.py" in ev,
                    "no cleanup to recover from first reconnect failure",
                )
            c.check(
                restored(c)
                and ev.index("job conn_sim_connect_drill.py") < len(ev) - 1
                and "status yes" in ev[ev.index("job conn_sim_connect_drill.py") + 1 :],
                "Simulation left disconnected or restoration unverified",
            )
            if scenario == "late":
                c.check("late_click" in ev, "late remote click not observed")
            if scenario == "retry":
                c.check(ev.count("job conn_sim_connect_drill.py") >= 2, "no second reconnect")
            if scenario == "interrupt":
                c.require((c.root / "signalled").exists(), "sleep hook did not interrupt cut")
            if scenario == "timeout":
                c.check(r.returncode in (9, 124), "timeout failure status was lost during cleanup")
            if scenario in ("timeout", "late", "interrupt") or (
                scenario == "bad_reads" and "sleep 60" not in ev
            ):
                c.check(
                    r.returncode != 0 and any(c.out.glob("*fail*")),
                    "unsuccessful outage needs nonzero exit and separate failure evidence",
                )
            else:
                c.check(
                    "status no" in ev
                    and "sleep 60" in ev
                    and ev.index("status no") < ev.index("sleep 60")
                    and ev.index("sleep 60") < ev.index("job conn_sim_connect_drill.py"),
                    "duration not measured from confirmed disconnection",
                )

    @add("F2_recovery_only")
    def standalone(c):
        c.configure()
        (c.root / "sim").write_text("no\n")
        r = c.shell("drill_conn.sh", "connect", c.out)
        c.require(r.returncode == 0 and restored(c), "standalone recovery did not reconnect")
        c.check(not (c.out / "fault_ended.txt").exists(), "connect manufactured fault_ended.txt")

    @add("F2_bad_duration")
    def duration(c):
        ready(c, "D1")
        c.configure(CUT_DURATION_SEC="-1")
        r = cut(c)
        c.check(
            r.returncode != 0 and "job conn_disconnect_sim_drill.py" not in c.events(),
            "negative cut duration allowed disconnect",
        )

    for route in ("recover", "restart"):
        for problem in ("missing", "empty", "stale", "evening", "symlink"):
            if route == "restart" and problem == "missing":
                continue

            @add(f"F3_{route}_{problem}")
            def authorization(c, route=route, problem=problem):
                ready(c, "D2")
                if problem == "missing":
                    # Also keep the already-working restart rejection as a control.
                    ctrl = restart(c)
                    c.check(
                        ctrl.returncode != 0
                        and not any(e.startswith(("probe ", "job ")) for e in c.events()),
                        "restart dispatched without a marker",
                    )
                consent(c, problem)
                r = recover(c) if route == "recover" else restart(c)
                dispatch = [e for e in c.events() if e.startswith(("probe ", "job ", "state_read", "flag"))]
                c.check(
                    r.returncode != 0 and not dispatch and not (c.root / "launched").exists(),
                    "box action without valid same-evening consent"
                    + (" (NT started)" if (c.root / "launched").exists() else ""),
                )

    for scenario in (
        "exit_timeout",
        "offline_fail",
        "missing_dll",
        "stage",
        "unknown_count",
        "start_rc",
        "already_running",
    ):

        @add("F3_" + scenario)
        def d2(c, scenario=scenario):
            ready(c, "D2")
            consent(c)
            mode(c, scenario)
            if scenario in ("stage", "unknown_count", "start_rc"):
                r = recover(c)
                c.require("probe 0" in c.events(), "recovery probe not reached")
                if scenario == "unknown_count":
                    c.check(
                        r.returncode != 0 and not (c.root / "launched").exists(),
                        "missing process count treated as zero",
                    )
                else:
                    want = "nt_stage.py" if scenario == "stage" else "start_nt.py"
                    c.require("job " + want in c.events(), "expected recovery job not reached")
                    c.check(r.returncode != 0, "reported success despite failed job or transport")
            elif scenario == "already_running":
                r = restart(c, "start")
                c.check(
                    not (c.out / "fault_ended.txt").exists(),
                    "NT already up without exit evidence counted as restart",
                )
                # session match 16 Dec — retain the removed start operation
                # check and also exercise the documented recovery-only path.
                r = c.shell("nt_recover_drill.sh", c.out)
                c.require(r.returncode == 0 and "probe 1" in c.events(),
                          "already-running recovery control failed")
                c.check(not (c.out / "fault_ended.txt").exists() and not (c.root / "launched").exists(),
                        "standalone recovery certified a restart or launched a duplicate")
            elif scenario == "missing_dll":
                r = restart(c)
                c.require("probe 1" in c.events(), "restart probe not reached")
                c.check(
                    r.returncode != 0 and "job nt_exit_drill.py" not in c.events(),
                    "exit dispatched without DLL digest",
                )
            else:
                r = restart(c)
                ev = c.events()
                c.require(
                    "job nt_exit_drill.py" in ev, "exit job never dispatched, check restart/READY contract"
                )
                if scenario == "offline_fail":
                    c.require("state_read" in ev, "offline read not reached")
                c.check(
                    ev.count("job start_nt.py") == 1
                    and "probe 0" in ev
                    and (c.root / "nt").read_text().strip() == "1",
                    "interrupted exit left NT down",
                )
                c.check(
                    r.returncode != 0 and not (c.out / "fault_ended.txt").exists(),
                    "failed shutdown evidence still certified restart",
                )

    @add("F3_no_upload")
    def no_upload(c):
        src = (c.kit / "nt_recover_drill.sh").read_text()
        code = "\n".join(x for x in src.splitlines() if not x.strip().startswith("#"))
        c.check(
            not re.search(r"ATS_NT_LOGIN|nt_login\.py|secret_check\.ps1|/put\.sh|\bLOGIN=", code),
            "recovery still contains credential handling",
        )

    @add("F5_guard_error")
    def guard(c):
        mode(c, "guard_error")
        r = c.shell("drill_conn.sh", "status", c.out)
        c.require("guard" in c.events(), "guard override not called")
        c.check(
            r.returncode == 7 and not any(e.startswith("job ") for e in c.events()),
            "guard exit 42 allowed dispatch",
        )

    @add("F5_guard_between_jobs")
    def between(c):
        mode(c, "guard_flip")
        r = setup(c)
        c.require("job fp_1_configure_drill.py" in c.events(), "first job not reached")
        c.check(
            r.returncode != 0
            and "job fp_2_press_ok_drill.py" not in c.events()
            and c.events().count("guard") >= 2,
            "second dispatch proceeded into guard window",
        )

    @add("F5_timeout_header")
    def header(c):
        path = c.kit / "conn_state_drill.py"
        path.write_text("# invalid header\n" + path.read_text())
        r = c.shell("drill_conn.sh", "status", c.out)
        c.check(
            r.returncode != 0 and "job conn_state_drill.py" not in c.events(),
            "staged job missing first-line timeout accepted",
        )

    @add("F5_oversize_ps")
    def oversized(c):
        ready(c, "D2")
        consent(c)
        with (c.kit / "drill_box_state.ps1").open("a") as f:
            f.write("\n#" + "x" * 4000)
        r = recover(c)
        c.check(r.returncode != 0 and "probe 0" not in c.events(), "oversized encoded PowerShell dispatched")

    for scenario in ("stale", "heartbeat_rc", "rollover", "still_open", "missing_digest", "paper_failure"):

        @add("F6_" + scenario)
        def restore(c, scenario=scenario):
            reset_labels(c)
            control = c.shell("charts_drill.sh", "restore", c.out)
            c.require(
                control.returncode == 0 and "heartbeat" in c.events(),
                "chart restore control rejected, check inventory and saved contracts",
            )
            reset_labels(c)
            (c.root / "events").write_text("")
            if scenario == "missing_digest":
                (c.out / "paper_labels_before.sha256").unlink()
            mode(c, scenario)
            # session match 16 Dec — restore_forward uses a Python assert
            # for freshness. Recognize just that assertion and wrapper exit 9.
            rejection = None
            if scenario == "stale":
                script = (c.kit / "charts_drill.sh").read_text()
                block = script.partition('''"$restored" "$q" "$m" "$(v DAY)" <<'PY'\n''')[2]
                inline = block.partition("\nPY\n")[0]
                for i, line in enumerate(inline.splitlines(), 1):
                    if line.strip().startswith("assert int(start)<=stamp and ") and "bar_age_s" in line:
                        rejection = (9, 'Traceback (most recent call last):\n'
                                        f'  File "<stdin>", line {i}, in <module>\nAssertionError\n')
            r = c.shell("charts_drill.sh", "restore", c.out, rejection=rejection)
            if scenario == "paper_failure":
                c.require("job paper_up" in c.events(), "paper restore not attempted")
                c.check("job fwd_up" in c.events(), "paper failure prevented independent forward restoration")
            if scenario in ("stale", "heartbeat_rc"):
                c.require("heartbeat" in c.events(), "heartbeat not read")
            c.check(
                r.returncode != 0 and "CHARTS RESTORED OK" not in r.stdout,
                "restore passed " + scenario.replace("_", " "),
            )

    @add("F6_write_once")
    def digest(c):
        c.configure()
        path = c.out / "paper_labels_before.sha256"
        before = "b" * 64 + "\n"
        path.write_text(before)
        r = c.shell("charts_drill.sh", "close", c.out)
        c.check(
            r.returncode != 0 and path.read_text() == before and "job paper_close" not in c.events(),
            "repeated close replaced original digest or reclosed charts",
        )

    @add("F6_timers")
    def timers(c):
        c.configure()
        r = c.shell("charts_drill.sh", "close", c.out)
        c.require(r.returncode == 0 and "job paper_close" in c.events(), "chart close not exercised")
        snapshot = c.out / "timers.before"
        c.check(
            snapshot.exists()
            and sorted(snapshot.read_text().splitlines()) == sorted(TIMERS)
            and not (c.root / "active").read_text().strip(),
            "active timers not saved and paused",
        )
        r = c.shell("charts_drill.sh", "restore", c.out)
        c.check(
            r.returncode == 0
            and sorted((c.root / "active").read_text().splitlines()) == sorted(TIMERS)
            and not any("ats-fwd-check.timer" in s and " start " in s for s in c.events()),
            "did not restore exactly initially active timers",
        )

    @add("F6_unknown_contract")
    def fallback(c):
        c.configure()
        (c.root / "R0/fwd/upkeep/fwd_env.sh").unlink()
        r = c.shell("charts_drill.sh", "close", c.out)
        c.check(
            r.returncode != 0 and not any(e in c.events() for e in ("job paper_close", "job fwd_close")),
            "unresolved forward contract silently defaulted",
        )

    @add("F6_read_only_status")
    def readonly(c):
        c.configure()
        r = c.shell("charts_drill.sh", "status", c.out)
        c.require(r.returncode == 0, "status interface changed")
        c.check("empty_keep" not in c.events(), "status used close helper with empty KEEP")

    @add("F7_enable_without_watch")
    def enable(c):
        c.configure()
        # session match 16 Dec — ensure START_BY is still ahead, isolating the missing watch.
        put(c.root / "bin/date", f"""#!/bin/bash
if [ "$1" = -d ]; then exec /usr/bin/date "$@"; fi
exec /usr/bin/date -d '{c.today} 18:20:00' "$@"
""")
        r = c.shell("enable_drill.sh", "test", c.out)
        c.check(
            r.returncode != 0 and "job fp_3_enable_drill.py" not in c.events(),
            "enable dispatched without current watch or START",
        )

    @add("F7_env_comments")
    def env(c):
        src = (c.kit / "RUNBOOK_drills_fe.md").read_text()
        c.require(re.search(r"^DRILL_KIND=", src, re.M), "environment template missing")
        c.check(
            not re.search(r"^[A-Z][A-Z0-9_]*=[^#\n]+[ \t]+#", src, re.M),
            "runbook template retains inline comments in values",
        )

    @add("F8_cut_without_ready")
    def no_ready(c):
        ready(c, "D1")  # session match 16 Dec — withhold only the READY file
        (c.out / "ready_for_fault.txt").unlink()
        r = cut(c)
        c.check(
            r.returncode != 0 and "job conn_disconnect_sim_drill.py" not in c.events(),
            "disconnect dispatched without READY",
        )

    @add("F8_restart_without_ready")
    def no_restart(c):
        ready(c, "D2")  # session match 16 Dec — withhold only the READY file
        (c.out / "ready_for_fault.txt").unlink()
        consent(c)
        r = restart(c)
        c.check(
            r.returncode != 0 and "job nt_exit_drill.py" not in c.events(), "NT exit dispatched without READY"
        )

    for scenario in ("no_entry", "pre_fault_closed", "emergency", "failed_ack", "recon_fail"):

        @add("F12_post_" + scenario)
        def post(c, scenario=scenario):
            # session match 16 Dec — first prove a qualified D1 gate, stopped
            # check and reconciliation reach both success and the release argument.
            env = c.configure(evening=EVENING, DH=c.h)
            # session match 16 Dec — pair the D1 summary control with a stopped
            # D1 read. The stub stopped verdict remains independent of the watch.
            (c.root / "state_read").write_text(state_read(
                startup() + trade() + outage() + [stopped("46:00.000")], held=True, frozen="45:59"
            ))
            state = d1_evidence(c)
            state.update(
                entry_cash=50689.64,
                exit=dict(id="900002_1", time="12/16/2026 06:32:40 PM"),
                hold=None,
                check_ok=True,
                check_rc=0,
                qualified_outcome="D1",
                end="D1_FLAT: ok",
            )
            (c.out / "state.json").write_text(json.dumps(state))
            control = c.shell("drill_post.sh", env)
            summary = c.out / "post_summary.txt"
            c.require(control.returncode == 0 and summary.exists()
                      and "ALL CHECKS PASSED" in summary.read_text()
                      and "A10 release argument" in summary.read_text() and "post_reconcile" in c.events(),
                      "qualified post control rejected")
            c.out.rename(c.root / "post_control")
            c.out.mkdir()
            (c.root / "events").write_text("")
            env = c.configure(evening=EVENING, DH=c.h)
            mode(c, scenario)
            if scenario == "no_entry":
                state.update(
                    entry=None,
                    exit=None,
                    entry_cash=None,
                    end="HELD MISSED: no entry",
                    hold={"code": "MISSED"},
                )
            if scenario in ("no_entry", "pre_fault_closed"):
                # session match 16 Dec — unexercised runs have no cut evidence.
                state.update(fault_started=None, fault_ended=None, check_ok=False, check_rc=None,
                             qualified_outcome=None, fault_valid=False, outage_pair=None, down=None)
                if scenario == "pre_fault_closed":
                    state.update(end="PRE_FAULT_CLOSED: stop")
            else:
                d1_evidence(c)  # session match 16 Dec — same valid markers as the control
            if scenario == "emergency":
                state.update(hold={"code": "NO_STOP"}, end="HELD NO_STOP: flat")
            if scenario == "failed_ack":
                # session match 16 Dec — switch presence cannot stand in for acknowledgment.
                read = c.root / "state_read"
                read.write_text(read.read_text().replace("files.manual=0", "files.manual=1")
                                .replace("stem.manual=False", "stem.manual=True"))
                state.update(
                    ack=False, hold=dict(code="D1_OPEN_HANDOFF", state="failed"), end="D1_OPEN_HELD: failed"
                )
            (c.out / "state.json").write_text(json.dumps(state))
            r = c.shell("drill_post.sh", env)
            summary = c.out / "post_summary.txt"
            c.require(
                summary.is_file() and "RESULT:" in summary.read_text(),
                "post did not preserve recovery summary",
            )
            if scenario == "recon_fail":
                c.require("post_reconcile" in c.events(), "POST reconciliation not exercised")
            report = summary.read_text() + r.stdout
            c.check(
                "ALL CHECKS PASSED" not in report, "ordinary success despite " + scenario.replace("_", " ")
            )
            c.check("A10 release argument" not in report, "release printed despite unresolved checks")
            c.check(r.returncode != 0, "unresolved post returned zero")

    @add("F12_abrupt_manual")
    def abrupt(c):
        book = (c.kit / "RUNBOOK_drills_fe.md").read_text()
        c.check(
            not re.search(r"let the owner remove .?DEMO\.manual.? by hand", book),
            "abrupt exit still permits hand deletion of switch",
        )

    @add("F3_shared_lock")
    def shared(c):
        ready(c, "D2")
        consent(c)
        with (c.root / "W/results/.nt_recover.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            restart(c)
        c.check("job nt_exit_drill.py" not in c.events(), "restart ignored busy shared recovery lock")

    for scenario in ("desktop_inactive", "stop_absent", "same_start"):

        @add("F3_" + scenario)
        def restart_evidence(c, scenario=scenario):
            ready(c, "D2")
            consent(c)
            mode(c, scenario)
            r = restart(c)
            c.require("probe 1" in c.events(), "restart preflight not reached")
            if scenario == "same_start":
                c.require("job start_nt.py" in c.events(), "start not exercised")
                c.check(
                    r.returncode != 0 and not (c.out / "fault_ended.txt").exists(),
                    "unchanged NT process start time accepted",
                )
            else:
                c.check(
                    "job nt_exit_drill.py" not in c.events(),
                    "exit dispatched despite " + scenario.replace("_", " "),
                )

    @add("F3_restart_runbook")
    def restart_doc(c):
        book = (c.kit / "RUNBOOK_drills_fe.md").read_text()
        c.check(
            not re.search(
                r'touch\s+\S*owner_restart_consent\.ok|nt_restart_drill\.sh exit\b|mkdir -p "\$R"', book
            )
            and re.search(r"nt_restart_drill\.sh\"? restart\b", book),   # session 16 Dec: the runbook quotes the script path
            "runbook still permits touch, reuse of run directory or exit-only operation",
        )

    @add("F4_output_label")
    def label(c):
        import ast

        # Only the pure label function, with no import, database or GUI initialization.
        source = (c.kit / "fp_3_enable_drill.py").read_text()
        methods = [
            f for f in ast.parse(source).body if isinstance(f, ast.FunctionDef) and f.name == "account_label"
        ]
        c.require(len(methods) == 1, "account_label moved")
        snippet = ast.get_source_segment(source, methods[0])
        r = c.run(
            "/usr/bin/python3",
            "-I",
            "-c",
            "ACCOUNT='DEMO123456'\n" + snippet + "\nprint(account_label('PlaybackPrivateSentinel'))",
        )
        c.require(r.returncode == 0 and r.stdout.strip(), "account_label signature changed")
        c.check("PrivateSentinel" not in r.stdout, "Playback account label revealed")

    @add("F4_runbook_jobs")
    def jobs(c):
        book = (c.kit / "RUNBOOK_drills_fe.md").read_text()
        c.check(
            not re.search(r"job\.sh\s+H/|job\.sh[^\n`]*fp_5_remove_old_remove\.py", book),
            "direct job.sh examples or automatic removal remain in runbook",
        )

    @add("F5_drill_ps_wrapper")
    def ps(c):
        scripts = [s for s in list(c.kit.glob("*box_ps*.sh")) + list(c.kit.glob("transport.sh")) if "DRILL_TEST_T" in s.read_text()]   # session 16 Dec: the fixed kit's PowerShell dispatcher is ps_run in the shared transport.sh
        c.check(
            any(
                all(
                    k in s.read_text()
                    for k in ("DRILL_TEST_GUARD", "DRILL_TEST_MASK", "A7_TIMEOUT", "timeout")
                )
                for s in scripts
            ),
            "no drill-local PowerShell wrapper with guard, mask and timeout",
        )

    @add("F6_verified_start_write")
    def write(c):
        reset_labels(c)
        c.configure("D2")
        c.env["UPDATE_VERIFIED_NT_START"] = "1"
        path = c.root / "R0/paper/box/upkeep/state/verified_nt_start.txt"
        path.mkdir()  # a directory can never be a successfully installed regular file
        r = c.shell("charts_drill.sh", "restore", c.out)
        c.require("heartbeat" in c.events(), "restore did not reach heartbeat")
        c.check(
            r.returncode != 0 and "CHARTS RESTORED OK" not in r.stdout,
            "declared success without verified_nt_start.txt installation",
        )

    @add("F6_timers_abort")
    def abort(c):
        c.configure()
        mode(c, "close_failure")
        r = c.shell("charts_drill.sh", "close", c.out)
        c.require(r.returncode != 0 and "job paper_close" in c.events(), "expected abort during paper close")
        timer_events = [row for row in c.events() if row.startswith("timer ")]
        c.check(
            any(" stop " in e for e in timer_events)
            and any(" start " in e for e in timer_events)
            and sorted((c.root / "active").read_text().splitlines()) == sorted(TIMERS),
            "abort did not pause and restore originally active timers",
        )

    for scenario in ("expired", "malformed", "fallback"):
        fix = 9 if scenario == "fallback" else 7

        @add(f"F{fix}_watch_" + scenario)
        def watch(c, scenario=scenario):
            # Injection of a precise CT time keeps these cases independent of the host's clock.
            env = c.configure(evening=EVENING, START_BY="18:24:30",
                              FAULT_AFTER_SEC="x" if scenario == "malformed" else 90)
            # session match 16 Dec — baseline.validate imports the real load_env
            # and at, and compares settings with the immutable first PRE.
            from accounts import baseline

            (c.out / "pre_first.json").write_text(baseline(c))
            (c.out / "pre_first.json").chmod(0o400)
            time = "18:25:00" if scenario == "expired" else "18:20:00"
            put(
                c.root / "bin/date",
                """#!/bin/bash
if [ "$1" = -d ] || [ "$1" = --date ]; then exec /usr/bin/date "$@"; fi
if [ -e "$LAB/tick" ]; then exec /usr/bin/date -d '"""
                + EVENING
                + """ 18:25:00' "$@"; fi
exec /usr/bin/date -d '"""
                + EVENING
                + " "
                + time
                + """' "$@"
""",
            )
            # session match 16 Dec — as in broken_before, inject a result
            # after START without enable.attempt. Expiry alone now exits
            # before a decision. No enable job is dispatched.
            wake = 'touch "$LAB/out/enable.ok"' if scenario == "fallback" else 'touch "$LAB/tick"'
            put(c.root / "bin/sleep", "#!/bin/bash\n" + wake + "\n")
            decision = "INVALID" if scenario == "fallback" else "END STUB"
            # session match 16 Dec — stub only the decision CLI in the
            # disposable copy, leaving imports for baseline.py intact.
            evaluator = c.kit / "drill_eval.py"
            put(
                evaluator,
                f'if __name__ == "__main__":\n    print("{decision}")\n    raise SystemExit\n'
                + evaluator.read_text(),
            )
            put(c.h / "manual_on.ps1", "# STUB_HOLD\n")
            put(c.h / "box_ps.sh", 'echo requested >> "$LAB/events"\nexit 1\n')
            r = c.shell("drill_watch.sh", env)
            published = any((c.root / "find").glob("*_START"))
            if scenario == "fallback":
                c.require(published and r.returncode != 0, "watch did not reach pre-enable evaluator error")
                # session match 16 Dec — require the error branch itself.
                c.require("INVALID" in (c.out / "watch.log").read_text()
                          and not (c.out / "enable.attempt").exists(), "missing pre-attempt invalid decision")
                c.check(
                    "requested" not in c.events() and not list(c.out.glob("hold_*.txt")),
                    "fallback HOLD before any enable attempt",
                )
            else:
                c.check(not published and r.returncode != 0, "published START with " + scenario + " timing")

    for step in ("D1-8", "D2-9"):

        @add("F12_emergency_" + step.replace("-", "_"))
        def emergency(c, step=step):
            book = (c.kit / "RUNBOOK_drills_fe.md").read_text()
            rows = [row for row in book.splitlines() if row.startswith("| **" + step + "**")]
            # session match 16 Dec — each numbered step now directs the
            # operator to the same multiline procedure. Include both texts.
            if not rows:
                rows = [row for row in book.splitlines() if row.startswith(f"**{step}.**")]
                section = re.findall(r"^## Handoff and emergency procedure for both evenings\n(.*?)(?=^## )",
                                     book, re.M | re.S)
                c.require(len(section) == 1, "shared handoff procedure missing")
                rows = [" ".join((row + "\n" + section[0]).splitlines()) for row in rows]
            c.require(len(rows) == 1, "emergency steps moved")
            row = rows[0]
            c.require("order_cancel_any.py" in row and "pos_close_close.py" in row,
                      "emergency procedure omits an operation")
            c.check(
                not re.search(r"pos_close_close\.py.*order_cancel_any\.py", row),
                "close precedes resolution of working orders in " + step,
            )
