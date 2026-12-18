#!/usr/bin/env python3
"""Static policy & box-hygiene gate for drills/: checks selected hygiene patterns, not runtime behavior."""
import base64, os, pathlib, py_compile, re, subprocess, sys, tempfile

D = pathlib.Path(__file__).resolve().parent.parent
failures = []


def check(name, cond, detail=""):
    if not cond:
        failures.append(f"FAIL {name}: {detail}")
    else:
        print(f"ok   {name}")


# 1. Every .py and .sh compiles / parses cleanly
py_files = sorted(D.glob("*.py")) + sorted((D / "tests").glob("*.py"))
sh_files = sorted(D.glob("*.sh")) + sorted((D / "tests").glob("*.sh"))
with tempfile.TemporaryDirectory() as _td:
    for p in py_files:
        try:
            py_compile.compile(str(p), cfile=os.path.join(_td, p.name + "c"), doraise=True)
        except Exception as e:
            check(f"py_compile {p.name}", False, str(e))
check(f"py_compile all {len(py_files)} python files", not any("py_compile" in f for f in failures))

for s in sh_files:
    r = subprocess.run(["bash", "-n", str(s)], capture_output=True, text=True)
    if r.returncode != 0:
        check(f"bash -n {s.name}", False, r.stderr.strip())
check(f"bash -n all {len(sh_files)} shell scripts", not any("bash -n" in f for f in failures))

# 2. # timeout=N on line 1 of every box Python job
BOX_JOBS = [
    "fp_1_configure_drill.py", "fp_2_press_ok_drill.py", "fp_3_enable_drill.py",
    "conn_state_drill.py", "conn_disconnect_sim_drill.py", "conn_sim_connect_drill.py",
    "nt_exit_drill.py", "close_announcement_drill.py", "chart_close_paper_drill.py",
    "drill_reconcile.py", "tabs_full_drill.py", "conf_ok_drill.py",
]
for name in BOX_JOBS:
    p = D / name
    first = p.read_text(encoding="utf-8").splitlines()[0] if p.exists() else ""
    check(f"# timeout=N line 1: {name}", bool(re.fullmatch(r"# timeout=[1-9]\d*", first)), repr(first))

# 3. Every .ps1 UTF-16LE base64 length strictly < 8100 chars
for ps in sorted(D.glob("*.ps1")):
    b64_len = len(base64.b64encode(ps.read_text(encoding="utf-8").encode("utf-16-le")).decode("ascii"))
    check(f"PS1 base64 < 8100: {ps.name} ({b64_len} chars)", b64_len < 8100, str(b64_len))

# 4. No pkill -f, no notify-send, no literal DEMO<digits> in production scripts/docs
prod_files = sorted(D.glob("*.py")) + sorted(D.glob("*.sh")) + sorted(D.glob("*.ps1")) + sorted(D.glob("*.md"))
for f in prod_files:
    txt = f.read_text(encoding="utf-8")
    if re.search(r"\bpkill\s+-f\b", txt):
        # Allow documentation mentioning the rule ("never use `pkill -f`") in markdown only
        if f.suffix != ".md":
            check(f"no pkill -f in {f.name}", False, "found pkill -f")
    if re.search(r"\bnotify-send\b", txt) and f.suffix != ".md":
        check(f"no notify-send in {f.name}", False, "found notify-send")
    if re.search(r"\bDEMO\d+\b", txt):
        check(f"no literal DEMO<digits> in {f.name}", False, "found literal DEMO<digits>")
check("no pkill -f / notify-send / literal DEMO<digits> in production scripts", not any(
    any(k in fl for k in ("pkill", "notify-send", "DEMO<digits>")) for fl in failures))

# 5. Every box-touching .sh checks guard.sh and masks with mask.py + DEMO[0-9]+
BOX_SH = [
    "row_setup_drill.sh", "enable_drill.sh", "drill_conn.sh",
    "nt_recover_drill.sh", "nt_restart_drill.sh", "charts_drill.sh",
    "drill_watch.sh", "drill_reconcile.sh", "drill_post.sh", "check_rows.sh", "bracket_watch.sh",
]
def source(name):
    p = D/name
    return p.read_text() if p.exists() else ""
transport = source("transport.sh")
for name in BOX_SH+["box_ps.sh"]:
    txt=source(name)
    check("central transport "+name, ('"$D/transport.sh"' in txt or '"$D/nt_recover_drill.sh"' in txt)
          and '"$T/job.sh"' not in txt and '"$T/run.sh"' not in txt)
check("guard rc 1 and full local cap", 'bash "$GUARD"' in transport and '"$guard_rc" -eq 1' in transport and transport.count("guard_clear ")>=2)
check("both masks", "mask.py" in transport and "s/DEMO[0-9]+/DEMO/g" in transport)
check("suite-wide override", 'export DRILL_TEST_T="$TD/T"' in source("tests/test_wrappers.sh") and "exit 78" in transport)
recovery = source("nt_recover_drill.sh")
check("D2 uses only the install login hand-over and job", all(t in recovery for t in (
    '${ATS_NT_LOGIN:-$HOME/.config/ats/ninjatrader-login.json}', '"$T/put.sh" "$LOGIN" C:/ats/secret/nt-login.json',
    '"$R/nt_login.py"', 'welcome_login)')) and recovery.count("put.sh") == 1 and
    not any(t in recovery for t in ("secret_check.ps1", "oobe_remind.py")))
check("login path only used for presence and hand-over", recovery.count("$LOGIN") == 2 and
      '[ ! -f "$LOGIN" ]' in recovery and '"$T/put.sh" "$LOGIN"' in recovery)
check("no announcement fallback", "btns[-1]" not in source("close_announcement_drill.py") and "w.close()" not in source("close_announcement_drill.py"))
check("only exact enable notice","== [NOTE]" in source("conf_ok_drill.py") and "TabItem" not in source("conf_ok_drill.py"))
check("generic other-account label",'account == ACCOUNT or account.startswith("Playback")' not in source("fp_3_enable_drill.py"))
check("single Simulation menu",all("sim, =" in source(f) and "[:6]" not in source(f) for f in ("conn_state_drill.py","conn_disconnect_sim_drill.py")))
check("same blank name exception",all("MANUAL_IDS.get" in source(f) for f in ("tabs_full_drill.py","drill_reconcile.py")))
check("no credential or automatic removal instructions",all(v not in source("RUNBOOK_drills_fe.md") for v in ("ninjatrader-login","nt-login.json","ATS_NT_LOGIN","fp_5_remove_old_remove.py","touch R/owner_restart_consent.ok")))
check("scope disclosure",all("F"+str(i)+" " in source("DELTA_drills.md") for i in range(1,13)))
check("owner decisions",all("Q"+str(i)+"." in source("QUESTIONS_drills.md") for i in range(1,13)))

delta=source("DELTA_drills.md")
questions=source("QUESTIONS_drills.md")
book=source("RUNBOOK_drills_fe.md")
for name,phrases in {
    "late exit": ("R139 late-exit","LATE_EXIT"),
    "blank names": ("exempted all PRE/POST names","narrow manual ID"),
    "history and intervals": ("fixed history and interval","archived history"),
    "posting and averages": ("weakened average and posting","charges and debit"),
    "shared lock and controller": ("shared recovery lock","NT_RECOVER_PENDING","BOXCTL_OFF","resume that controller"),
    "reader changes": ("complete account reader","drill copies"),
    "static limits": ("selected source patterns","cannot certify"),
    "comparison limits": ("fourteen","nineteen","absent","UTC−6","MAR27","calibration modes"),
}.items():
    check("scope "+name,all(t in delta for t in phrases))

solo = "“Run them without me (Recommended)”"
off = "“Yes, session switches DEMO off (Recommended)”"
extra = "Pre-authorize one more"
restoration = "only after saving the workspace and confirming restoration is possible"
login = "logs in as the 16:00 installs do"
for name,phrases in {
    "Q1–5 scheduling": ("two eligible","18:30 CT","90 seconds","60 seconds","30 seconds","T minus 5 minutes","T plus 30 minutes"),
    "Q6 fees": ("Which side?","Unverified posting blocks","independent of the side"),
    "Q7 exposure": ("session is the designated operator with exclusive authority", "read-only",
                    "never cancels", "never closes", "manual switch", "specific owner request", off,
                    "no open position and no working order", "session_off_fe.sh", "session_remove_fe.sh",
                    "Unattended overnight exposure is unresolved"),
    # Only the session records the conditional D2 allowance.
    "Q8 authority": ("one request per CT evening", "including fallback", "independent exclusive authority",
                     "Sections 2–4", extra, "D1 used", "fully settled", "D2-0",
                     "one extra HOLD", "session", "by hand", "owner_extra_hold.ok", "owner_extra_hold.decision.txt"),
    "Q9 observation": ("Defer it","own marker, heartbeat"),
    # Q10 changes the source of consent, preserving workspace and dialog safeguards.
    "Q10 consent": (solo, "standing consent", "Monday's DEMO NinjaTrader restart", "D2-0",
                    "session writes `owner_restart_consent.ok`", restoration, login, "Auto-login like installs (Recommended)", "once", "STOP",
                    "unexpected exit dialog", "fixed refusal", "exceptional observation"),
    # Q11 keeps coverage and independent access.
    "Q11 access": ("session supervises continuously from about 17:45 CT", "through exposure resolution and restoration",
                   "tested independent emergency route", "inspect and control orders and exposure", "disconnection or downtime"),
    "Q12 repeat": ("repeat on another eligible evening","reconcile the actual outcome"),
    "workspace": ("saving the workspace","preserved_ct="),
    "qualification": ("purchase decision is separate","Callback overlap","collection contention"),
}.items():
    # Check the changed decisions in their own rows. Fee evidence still follows the table.
    key = name.split()[0]
    scope = questions
    if key in ("Q7", "Q8", "Q10", "Q11"):
        scope = next((line for line in questions.splitlines() if line.startswith(f"| {key}.")), "")
    check("owner "+name, all(t in scope or (name=="workspace" and t in book) for t in phrases))
# Monday choreography and the independent D8 insertion point.
prep = book.partition("## D1-0 or D2-0")[2].partition("## Common steps")[0]
chain = ('mkdir "$R"', 'D1="$R"', 'Write `$R/drill.env`',
         'cat "$ONE/2026-12-21_midday/history.before.json" > "$R/history.before.json"',
         'cat "$D1/history.json" > "$R/history.before.json"',
         'bash "$D/check_rows.sh" "$R"', 'bash "$D/drill_reconcile.sh" PRE "$R/drill.env" -')
positions = [prep.find(line) for line in chain]
check("one D1 folder, exclusive archive copy, P6 then first PRE", min(positions)>=0 and positions==sorted(positions)
      and all(prep.count(line)==1 for line in chain) and prep.count('set -C; cat')==2
      and 'run_D1_20261221' in prep and 'run_20261220_one' in prep)
# 17 Dec: the D8 installer section (bot/impl_drillrec/drillrec, review R160 READY) replaced the insertion marker.
installer = 'bash "$B/impl_drillrec/drillrec/record_install_drill.sh" "$R"'
check("one D8 installer step between POST and the installed record read", "<!-- D8 INSERT HERE -->" not in book and
      book.count(installer)==1 and "DRILL INSTALL VERIFIED" in book and
      0 < book.find('bash "$D/drill_post.sh"') < book.find(installer) < book.find('> "$R/installed.state"'))
check("Monday completion and admission commands", 'python3 -IB "$D/monday.py" "$R" start' in prep and
      'python3 -IB "$D/monday.py" "$D1" complete' in book and all(f"D1-{i}=PASS" in book for i in range(11)))
check("watch follows actual ROW READY", "Only after ROW READY" in book and "18:06" not in book and "19:36" not in book)
check("fractional CT observation clock", '--now "$(TZ=America/Chicago date +%T.%6N)"' in source("drill_watch.sh"))
check("D1_OPEN_HANDOFF only names the HOLD", "D1_OPEN_HANDOFF is the HOLD code" in book and
      all("D1_OPEN_UNHELD, D1_OPEN_HANDOFF" not in doc and "or D1_OPEN_HANDOFF" not in doc for doc in (book,questions)))

template=re.search(r"^DRILL_KIND=D1\n(.*?)^AUTO_HANDOFF_OPEN=yes$",book,re.M|re.S)
check("environment assignments",bool(template and all(re.fullmatch(r"[A-Z_]+=[^#\s]+",l) for l in template[1].splitlines())))
check("prior startup only", "PRIOR_STARTUP" in book and '"$PREV_RUN"' in book)
monday = {
    "EVENING": ("2026-12-21", "2026-12-21"), "DAY": ("2026-12-22", "2026-12-22"),
    "BUILD": ("v45", "v45"), "PREV_ROUTE": ("ordinary", "post_drill"), "DRILL": ("18:30", "20:00"),
    "START_BY": ("18:24:30", "19:54:30"), "PACE_UNTIL": ("18:27", "19:57"),
    "WINDOW_OPEN": ("18:29:30", "19:59:30"), "ENTRY_LATEST": ("18:33:00", "20:03:00"),
    "EXIT_LATEST": ("18:45:00", "20:15:00"), "END_BY": ("19:00:00", "20:30:00"),
    "FAULT_MAX_SEC": ("180", "600"),
}
check("Monday settings and matching D1 template", all(
    f"| {key} | {one} | {two} |" in book and template and f"{key}={one}" in template[1].splitlines()
    for key, (one, two) in monday.items()) and "v43" not in book and "2026-12-20" not in book)
# Keep 17:45 as the session's start, so a bare time in the setup command cannot satisfy supervision.
check("Monday session supervision and defaults", all(
    all(t in doc for t in ("2026-12-21", "19:15", "20:00", "v45", "owner_extra_hold.ok"))
    and re.search(r"session [^.\n]*supervises continuously from about (?:\*\*)?17:45", doc)
    for doc in (book, questions)) and all(t in book for t in (
        "DRILL_SIDE=1", "FAULT_AFTER_SEC=90", "CUT_DURATION_SEC=60", "RESTART_DOWN_SEC=30",
        "COST=", "B8", "2.00", "no observation-only startup")))
check("Monday P3 and independent history chain", all(t in book for t in (
    "$ONE/startup.state", "sr_*.txt", ".clean_restart.txt", "D1", "pre-fault",
    "history.before.json", "D1’s verified `history.json`", "post_drill", "daily P&L")))
check("Monday independent supervision through recovery", all(t in book for t in (
    "session runs Monday's DEMO drills alone", "| P7 |", "session must have a tested independent route",
    "session supervises recovery under P7", 'supervised_ct=%s', 'owner_recovery.ok')))
check("decision 25 is limited to the Monday DEMO route and retains all eight suites", all(
    "Waive P7 for DEMO (Recommended)" in part and "2026-12-21 DEMO" in part and "only" in part and "tested" in part
    for part in (next(line for line in book.splitlines() if line.startswith("| P7 |")), prep, questions))
    and "ALL 8 TEST SUITES PASSED" in prep and "all eight offline suites" in questions
    and all("supervised_ct=<evening>" in doc for doc in (prep, questions)))
check("standing restart consent at P2 and D2-0", all(
    any(line.startswith(prefix) and solo in line and "standing consent" in line for line in book.splitlines())
    for prefix in ("| P2 |", "**D2-0 only.")) and
    "session writes `owner_restart_consent.ok` "+restoration in book and
    """(set -C; printf 'consented_ct=%s\\n' "$(TZ=America/Chicago date '+%F %T')" > "$R/owner_restart_consent.ok") || exit 3""" in book)
d2_login = book.partition("**D2-7.**")[2].partition("**D2-8.**")[0]
check("failed login cleanup belongs to the owner after STOP", all(t in d2_login for t in (
    "Login job failed", "the owner later checks", "temporary login file was cleared")))
for line in (11, 20, 32):
    check(f"DELTA line {line} superseded for Monday", "superseded for Monday" in delta.splitlines()[line-1])
check("one install login and explicit failure stops", all(t in d2_login for t in (
    "Auto-login like installs (Recommended)", login, "once", "missing", "hand-over fails",
    "job fails", "login window returns", "OVERLAY=1", "STOP", "keep everything",
    "report in the session and ask the owner", "no retry")))
hold = book.partition("## HOLD table")[2].partition("Before chart closure")[0]
check("shared evening HOLD includes failed requests and fallback", all(t in hold for t in (
    "one manual HOLD request per CT evening", "including the evaluator fallback", "Count any `hold.request`",
    "even if dispatch failed or was uncertain", "Release does not reset the allowance")))
check("D2-0 requires a used D1 HOLD and full settlement", all(t in hold for t in (
    "Only if D1 used its one HOLD request", "fully settled", "`drill_post.sh`", "RESULT: ALL CHECKS PASSED",
    "flat with no working order", "reconciled D1", "released the switch under the stopped reconciliation",
    "restored the charts")))
check("D2-0 session records at most one extra HOLD by hand", all(t in hold for t in (
    "at D2-0", "session", "by hand", "one extra HOLD", "for D2", "never otherwise", "at most one",
    "No tool or script creates either file", "never permits a retry", "defer D2")))
check("extra HOLD marker binds the CT evening and D1 request UTC", all(t in hold for t in (
    "one newline-terminated line", "authorize_extra_hold=D2 <EVENING> <D1-request-UTC>", "exact UTC timestamp",
    '[[ "$D1" = "$D/run_D1_${EVENING//-/}" ]] || exit 3', 'request="$(cat "$D1/hold.request")" || exit 3',
    r"""(set -C; printf 'authorize_extra_hold=D2 %s %s\n' "$EVENING" "$request" > "$R/owner_extra_hold.ok") || exit 3""")))
check("D2 decision is dated and verbatim beside the marker",
      r"""(set -C; printf '%s\n' '2026-12-16 Pre-authorize one more' > "$R/owner_extra_hold.decision.txt") || exit 3""" in hold)
check("no superseded HOLD question or manual login rule", all(t not in doc for doc in (book, questions)
      for t in ("extra-HOLD question", "Do you authorize", "verbatim answer", "upload credentials")))
scripts = [p for p in prod_files if p.suffix != ".md"]
# Only the existing checker may reference the marker.
checker = source("hold_request.py")
check("only hold_request.py reads the extra HOLD marker",
      [p.name for p in scripts if "owner_extra_hold" in p.read_text() or "authorize_extra_hold" in p.read_text()]
      == ["hold_request.py"] and checker.count("owner_extra_hold") == 2 and
      'auth = root / "owner_extra_hold.ok"' in checker and 'private(auth)' in checker and
      not re.search(r"auth\.(?:open|write\w*|touch)\(|\bopen\(auth\b", checker))
check("no drill script creates the extra HOLD decision",
      all("owner_extra_hold.decision.txt" not in p.read_text() and extra not in p.read_text()
          for p in scripts if p.name != "hold_request.py") and
      'decision = root / "owner_extra_hold.decision.txt"' in checker and 'private(decision)' in checker and
      not re.search(r"decision\.(?:open|write\w*|touch)\(|\bopen\(decision\b", checker))
check("offline fixtures never create either extra HOLD record", all(
    "owner_extra_hold" not in p.read_text().replace(r'"owner_extra_hold\.ok"/"allowance.fixture"', '').replace(
        r'"owner_extra_hold\.decision\.txt"/"decision.fixture"', '')
    for p in (D/"tests").iterdir()
    if p.suffix in (".py", ".sh", ".ps1") and p.name != "test_policy.py"))
check("session reporting and unexpected STOP in both documents", all(
    all(t in doc for t in ("Report in the session only", "No desktop or push notifications",
        "STOP on anything unexpected", "another instrument or account", "more than one residual",
        "unknown or changed order", "failed or ambiguous tool result", "second attempt",
        "Take no further action", "including the switch", "ask the owner"))
    for doc in (book, questions)))

# Check all Monday instructions and production messages. Exempt only attribution, evidence
# codes and an explicit STOP escalation. Report locations only.
owner_context = re.compile(
    r"Owner decisions|Owner selection|The owner selected|owner's DEMO account|"
    r'`owner` for the session|"owner","emergency"|owner/emergency manual close|'
    r'specific owner request|separate explicit request|the owner later checks|'
    r'"route": "owner"|\["route"\] == "owner"'
)
unexpected = []
for p in scripts + [D/"RUNBOOK_drills_fe.md", D/"QUESTIONS_drills.md"]:
    for n, line in enumerate(p.read_text().splitlines(), 1):
        if "STOP" in line and "report in the session" in line.lower():
            line = line.replace("ask the owner.", "")
        if re.search(r"\bowner\b|\b(?:specific|express|separate explicit) request\b|\blog in locally\b",
                     owner_context.sub("", line), re.I):
            unexpected.append(f"{p.name}:{n}")
check("no routine owner presence or action on Monday", not unexpected, ", ".join(unexpected))

# Normal operation and specifically requested emergency actions are separate.
handoff = book.partition("## Handoff and emergency procedure")[2].partition("## Stopped reconciliation")[0]
normal, _, emergency = handoff.partition("### Exceptional tools")
check("protected handoff never cancels or closes", all(t in normal for t in (
    "D1_OPEN_HELD", "D1_OPEN_UNHELD", "D1_OPEN_HANDOFF", "D2_OPEN_PROTECTED",
    "one DEMO", "MNQ", "never cancels", "never closes", "manual switch", "handoff_ack",
    "ALL RUNS STOPPED", "read-only", "complete account view", "15 seconds", "bracket_watch.sh",
    "BRACKET CLOSED", "Filled", "Cancelled", "zero working orders")) and all(
    t not in normal for t in ("order_cancel_any.py","pos_close_", "session cancels it first")))
check("delegated handoff preserves normal POST", all(t in normal for t in (
    '"route": "owner"', "handoff.json", "never create `$R/emergency`", "authorized_ct", "verified", "exclusive")))
check("uncertain exposure stops and protected wait defers D2", all(t in normal for t in (
    "unprotected", "second position", "unknown", "STOP", "ask the owner", "19:15", "defer D2")))
check("guarded session off with exact receipts", all(t in normal for t in (
    off, "no open position and no working order", 'bash "$B/session_off/session_off_fe.sh" "$R" "$tag"',
    "SESSION OFF OK: <tag>", "ROW OFF: <tag>", "INSPECTION OK: 271 rows", "ALL RUNS STOPPED",
    "second complete flat view", "guard", "exit 1", "exit 0", "Keep the switch and recovery marker")))
remove = book.partition("manual_release.ps1")[2].partition("## Restore")[0]
check("approved removal after checks and release", all(t in remove for t in (
    'bash "$B/session_off/session_remove_fe.sh" "$R" "$tag"', "ROW REMOVED OK: <tag>", "exit 0",
    "270 rows", "VORB Open", "enabled accounts: []", "zero working orders", "ALL RUNS STOPPED",
    "guard", "check_rows.sh")) and all(t not in book+questions for t in ("disable_row.sh", "removes the disabled row manually")))
steps=("specific owner request", "$R/emergency", "independently verified order ID", "order_cancel_any.py",
       "terminal disposition", "Recompute the residual", "no competing orders", "pos_close_dryrun.py` once",
       "zero open orders", "separate explicit request", "pos_close_close.py` once", "pending confirmation")
ix=[emergency.find(k) for k in steps]
check("emergency order and switch retention", min(ix)>=0 and ix==sorted(ix) and "Never delete .manual by hand" in book
      and all(t in emergency for t in ("R104 7.10","Leave any dialog untouched","Never retry","Exit 3","withhold")))
command = emergency.partition("# One requested emergency job")[2].partition("~~~")[0]
check("guarded private full requested-tool command", all(t in command for t in (
    "stage_exposure.py", "guard_clear", "cap+95", "timeout -k 5", 'bash "$T/job.sh"', 'python3 -I "$MASK"',
    "sed -E 's/DEMO[0-9]+/DEMO/g'", "pipefail", "umask 077", "$R/", "job_ok")) and
    all(t not in command for t in ("job_run", "job_result.py", "job_capture")))
check("verify installation before release",0<=book.find('verify "$R/installed.state"')<book.find("manual_release.ps1"))

# 6. No script reads C:\ats\secret or .env or ninjatrader-login.json contents
for f in sorted(D.glob("*.py")) + sorted(D.glob("*.sh")) + sorted(D.glob("*.ps1")):
    txt = f.read_text(encoding="utf-8")
    bad_secret = bool(re.search(r"(?:cat|Get-Content|open\(|ReadAllText|ReadAllLines|read_text).*(?:secret|ninjatrader-login|nt-login\.json|(?<![a-zA-Z0-9_])\.env\b)", txt, re.IGNORECASE))
    check(f"no secret/key file read in {f.name}", not bad_secret, "suspicious secret read")

# 7. Containment: no script invokes disable_row.sh, fp_4_disable.py, order_cancel_any.py, pos_close_close.py, manual_release.ps1
FORBIDDEN_AUTO = ("disable_row.sh", "fp_4_disable.py", "order_cancel_any.py", "pos_close_close.py", "pos_close_dryrun.py",
                  "session_off_fe.sh", "session_remove_fe.sh", "dialog_confirm.py", "manual_release.ps1")
for f in sorted(D.glob("*.py")) + sorted(D.glob("*.sh")) + sorted(D.glob("*.ps1")):
    txt = f.read_text(encoding="utf-8")
    if f.name == "stage_exposure.py":
        # This local renderer may name the three sources, never dispatch or execute them.
        check("staging only reads and writes source", not re.search(
            r"subprocess|job\.sh|transport\.sh|os\.(?:system|popen|exec|spawn)|\b(?:exec|eval|__import__)\(",txt))
        for tool in ("order_cancel_any.py","pos_close_close.py","pos_close_dryrun.py"):
            txt = txt.replace(tool, "")
    hits = [tok for tok in FORBIDDEN_AUTO if tok in txt]
    check(f"containment (no auto off/cancel/close/release) in {f.name}", not hits, str(hits))

# 8. drill_box_state.ps1 never reads NinjaTrader log.*.txt
bs_txt = (D / "drill_box_state.ps1").read_text(encoding="utf-8")
check("drill_box_state.ps1 reads zero NinjaTrader log files", "log." not in bs_txt.lower() and "select-string" not in bs_txt.lower(), "references log files")

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("policy checks PASSED")
