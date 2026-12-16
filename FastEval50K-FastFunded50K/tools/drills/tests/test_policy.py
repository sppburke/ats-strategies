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
    "drill_watch.sh", "drill_reconcile.sh", "drill_post.sh", "check_rows.sh",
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
check("no login transfer",not any(v in source("nt_recover_drill.sh") for v in ("LOGIN","nt_login.py","put.sh","secret_check.ps1")))
check("no announcement fallback", "btns[-1]" not in source("close_announcement_drill.py") and "w.close()" not in source("close_announcement_drill.py"))
check("only exact enable notice","== [NOTE]" in source("conf_ok_drill.py") and "TabItem" not in source("conf_ok_drill.py"))
check("generic other-account label",'account == ACCOUNT or account.startswith("Playback")' not in source("fp_3_enable_drill.py"))
check("single Simulation menu",all("sim, =" in source(f) and "[:6]" not in source(f) for f in ("conn_state_drill.py","conn_disconnect_sim_drill.py")))
check("same blank name exception",all("MANUAL_IDS.get" in source(f) for f in ("tabs_full_drill.py","drill_reconcile.py")))
check("no credential or automatic removal instructions",all(v not in source("RUNBOOK_drills_fe.md") for v in ("ninjatrader-login","fp_5_remove_old_remove.py","touch R/owner_restart_consent.ok")))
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
for name,phrases in {
    "Q1–5 scheduling": ("two eligible","18:30 CT","90 seconds","60 seconds","30 seconds","T minus 5 minutes","T plus 30 minutes"),
    "Q6 fees": ("Which side?","Unverified posting blocks","independent of the side"),
    "Q7 exposure": ("specific owner request","Unattended overnight exposure is unresolved"),
    "Q8 authority": ("one request","independent exclusive authority","Sections 2–4"),
    "Q9 observation": ("Defer it","own marker, heartbeat"),
    "Q10 consent": ("explicit consent","unexpected exit dialog","fixed refusal","exceptional observation"),
    "Q11 access": ("independent emergency route","log in locally"),
    "Q12 repeat": ("repeat on another eligible evening","reconcile the actual outcome"),
    "workspace": ("saving the workspace","preserved_ct="),
    "qualification": ("purchase decision is separate","Callback overlap","collection contention"),
}.items():
    check("owner "+name,all(t in questions or (name=="workspace" and t in book) for t in phrases))
template=re.search(r"^DRILL_KIND=D1\n(.*?)^AUTO_HANDOFF_OPEN=yes$",book,re.M|re.S)
check("environment assignments",bool(template and all(re.fullmatch(r"[A-Z_]+=[^#\s]+",l) for l in template[1].splitlines())))
check("prior startup only", "PRIOR_STARTUP" in book and '"$PREV_RUN"' in book)
steps=("exclusive authority","pending cancellation remains live","order_cancel_any.py","Recompute the residual","pos_close_dryrun.py","pos_close_close.py","after switch-off")
ix=[book.find(k) for k in steps]
check("emergency order and switch retention",min(ix)>=0 and ix==sorted(ix) and "Never delete .manual by hand" in book)
check("verify installation before release",0<=book.find('verify "$R/installed.state"')<book.find("manual_release.ps1"))

# 6. No script reads C:\ats\secret or .env or ninjatrader-login.json contents
for f in sorted(D.glob("*.py")) + sorted(D.glob("*.sh")) + sorted(D.glob("*.ps1")):
    txt = f.read_text(encoding="utf-8")
    bad_secret = bool(re.search(r"(?:cat|Get-Content|open\(|ReadAllText|ReadAllLines|read_text).*(?:secret|ninjatrader-login|nt-login\.json|(?<![a-zA-Z0-9_])\.env\b)", txt, re.IGNORECASE))
    check(f"no secret/key file read in {f.name}", not bad_secret, "suspicious secret read")

# 7. Containment: no script invokes disable_row.sh, fp_4_disable.py, order_cancel_any.py, pos_close_close.py, manual_release.ps1
FORBIDDEN_AUTO = ("disable_row.sh", "fp_4_disable.py", "order_cancel_any.py", "pos_close_close.py", "manual_release.ps1")
for f in sorted(D.glob("*.py")) + sorted(D.glob("*.sh")) + sorted(D.glob("*.ps1")):
    txt = f.read_text(encoding="utf-8")
    hits = [tok for tok in FORBIDDEN_AUTO if tok in txt]
    check(f"containment (no auto off/cancel/close/release) in {f.name}", not hits, str(hits))

# 8. drill_box_state.ps1 never reads NinjaTrader log.*.txt
bs_txt = (D / "drill_box_state.ps1").read_text(encoding="utf-8")
check("drill_box_state.ps1 reads zero NinjaTrader log files", "log." not in bs_txt.lower() and "select-string" not in bs_txt.lower(), "references log files")

if failures:
    print("\n".join(failures))
    sys.exit(1)
print("policy checks PASSED")
