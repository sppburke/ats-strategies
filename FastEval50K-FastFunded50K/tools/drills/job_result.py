"""Filter masked job output before it is stored. Preserve the real final status."""
import re, sys

name=sys.argv[1]
lines=[line.rstrip("\r\n") for line in sys.stdin if line.strip()]
allowed=re.compile(
    r"(?:SIM_CONNECTED=(?:yes|no)|ACTION=(?:connect_clicked|already_connected|disconnect_clicked)"
    r"|INVENTORY paper=[01] ES=[01] NQ=[01]|INDICATOR=[01]|ROLLOVER_WARNINGS \d+"
    r"|announcement remaining: \d+|windows \d+|acknowledged; still open: (?:True|False)"
    r"|STAGE=(?:none|welcome_mode|welcome_login|control_center)|OVERLAY=[01]"
    r"|(?:missing|mismatched): \[\]|Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled \| total grid rows 271"
    r"|INSPECTION OK: 271 rows, FastEval50K row 1 (?:on|off), every other row off"
    r"|DEMO (?:FastPass50K|FastEval50K) rows: 0 \| rows 270|enabled accounts: \[\]"
    r"|REFUSED DIALOG: STOP|new dialogs: \d+|pressed Yes|done)"
)
for line in lines[:-1]:
    if line.startswith("[job.sh] still running") or line.startswith("[exit "):
        sys.exit(9)
    if allowed.fullmatch(line):
        print(line)
    elif name=="nt_stage.py" and line.lstrip().startswith(("STAGE=", "OVERLAY=")):
        # Preserve ambiguity without retaining arbitrary desktop text.
        print("STAGE=invalid")
    elif name=="hello.py" and re.match(r"^job agent ok(?: |$)",line):
        print("job agent ok")
    elif name=="check.py" and line.endswith("still open: False"):
        print("still open: False")
    elif name=="fp_3_enable_drill.py":
        # Exact notice sequence checked privately in enable_drill.sh. Preserve unexpected lines as a refusal.
        if line.startswith(("Before switch | rows read ","After switch | rows read ","After rollback | rows read ")) and re.fullmatch(
                r"(?:Before switch|After switch|After rollback) \| rows read \d+ of \d+ \| DEMO rows observed \[\(1, (?:True|False)\), \(2, False\)\] \| enabled (?:\[\]|\[\(1, 'DEMO'\)\]) \| unreadable \[\] \| scan complete",line):
            print(line)
        elif line in ("Checking click point for one DEMO enable attempt","Dispatched one DEMO enable click",
             "Switch could not be confirmed: new NinjaTrader window(s) left open: ['Order Confirmation']",
             "DEMO final observed state: True","Rollback could not be confirmed: drill copy: no automated switch-off",
             "Rollback could not be confirmed: NinjaTrader dialog blocks the switch: ['Order Confirmation']",
             "DEMO after rollback: True","STOP: enable validation failed; see the observed states above","enabled accounts: ['DEMO']"):
            print(line)
        else:
            print("unrecognized enable detail")
    elif name=="drill_reconcile.py" and (
            line in ("fee_check_ok=True", "fee_check_ok=False") or
            line.startswith(("BASELINE_JSON: ","REPLACEMENT_JSON: ","HISTORY_JSON: ","drill arithmetic: ","RESULT: RECONCILED"))):
        print(line)
    elif name=="tabs_full_drill.py" and line.startswith(("Orders: grid rows ","Positions: grid rows ","Executions: grid rows ","Accounts: grid rows ","    {","SUMMARY: DEMO orders ","RESULT: COMPLETE")):
        print(line)
    elif line.startswith("STOP"):
        print("STOP")
if not lines or not re.fullmatch(r"\[exit \d+\]",lines[-1]):
    sys.exit(9)
print(lines[-1])
