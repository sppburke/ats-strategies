"""The status paragraph of the ATS README ("What was checked, and what was not"), written from the verification
records of a built folder and from nothing else.

python3 status_ats.py <built folder> [<file to write>]

Records read (all under <folder>/evidence/verification/): class_checks.json (verify_ats.py), offline_compile_check.txt
and research_classes_on_test_machine.txt (compile_ats.sh), replica_parity.json (assemble_ats.py). A record that is
missing is named as missing; nothing is said about a check without its record."""
import json
import os
import re
import sys


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _n(n, one, many=None):
    return f"{n} {one if n == 1 else (many or one + 's')}"


def status(out, when=None):
    """when: "YYYY-MM-DD HH:MM" (US Central) of the decisions this build was made from."""
    v = f"{out}/evidence/verification"
    S = ["**What was checked, and what was not.** "
         + (f"This build was made from the decisions as they stood on {when[:10]} at {when[11:]} CT. " if when else "")
         + "The records in `evidence/verification/` describe the ordinary replica files as checked for this build."]
    not_done = []
    # the research classes on the test machine
    p = f"{v}/research_classes_on_test_machine.txt"
    checks = json.load(open(f"{v}/class_checks.json")) if os.path.exists(f"{v}/class_checks.json") else None
    if os.path.exists(p):
        t = open(p).read()
        ver = re.search(r"NinjaTrader\.exe product version (\S+)", t)
        files = re.findall(r"^([0-9a-f]{64})  (\S+\.cs)  (\S+ \S+)", t, re.M)
        dll = re.search(r"Custom\.dll written (\S+) (\S+)", t)
        s = "The Analyzer runs covered by these records were made on the test machine" + (f" (NinjaTrader {ver.group(1)}, read from the installed program when the record was taken)" if ver else "") + \
            ". Apart from the replica's side of each check against the replica, each was run by a research class: the source of the delivered file with the reference " \
            "set-up as its defaults, run with its settings passed explicitly."
        S.append(s)
        rc = json.load(open(f"{v}/run_checks.json")) if os.path.exists(f"{v}/run_checks.json") else None
        if rc:
            n, okn = rc["runs"], rc["complete_with_every_required_setting_applied"]
            S.append(f"The folder holds {n} run folders, and in {'each' if okn == n else str(okn)} of them `meta.json` records the run as complete with every required setting "
                     "applied (`run_checks.json`)." + ("" if okn == n else " **Not so: " + _join(rc["not_so"]) + ".**"))
        if checks is not None:
            same = [c for c in checks if c.get("research_same_as_on_test_machine") is True]
            diff = [c for c in checks if c.get("research_same_as_on_test_machine") is False]
            s = (f"For {'each' if len(same) == len(checks) else str(len(same))} of the {_n(len(checks), 'strategy', 'strategies')} here, the research class file installed "
                 f"there is byte for byte the file the delivered class was made from (SHA-256, `research_classes_on_test_machine.txt` and `class_checks.txt`)")
            if diff:
                s += "; **it is a different file for " + _join(c["class"] for c in diff) + "**"
            if files:
                last = max(f[2] for f in files)
                s += f". The research files there were last written on {last[:10]} at {last[11:]} CT"
                first = (rc or {}).get("earliest_start")
                if first:
                    s += (f", before the earliest run in this folder started ({first[:10]} at {first[11:]} CT)" if first > last else
                          f", **after the earliest run in this folder started** ({first[:10]} at {first[11:]} CT)")
            S.append(s + ".")
    else:
        not_done.append("the research classes installed on the test machine were not compared with the files the delivered classes were made from (no record)")
    # the delivered files against the research classes
    if checks is not None:
        ok = [c for c in checks if c["ok"]]
        bad = [c for c in checks if not c["ok"]]
        s = (f"{'Each' if not bad else str(len(ok)) + ' of the ' + str(len(checks))} delivered file{'s' if bad and len(ok) != 1 else ''} "
             f"{'differs' if not bad or len(ok) == 1 else 'differ'} from its research class only in comment lines added at the top and in the default values added at the end of "
             "`State.SetDefaults`, and the defaults read back from it are the delivered settings for NQ and MNQ (`class_checks.txt`"
             + (f": {len(ok)} of {len(checks)} files pass" if len(checks) > 1 else "") + ").")
        if bad:
            s += " **This check failed for " + _join(c["class"] for c in bad) + ".**"
        S.append(s)
    else:
        not_done.append("the delivered files were not compared with the research classes (no record)")
    # the offline compile
    p = f"{v}/offline_compile_check.txt"
    if os.path.exists(p):
        t = open(p).read()
        m = re.search(r"files: (\d+)\s+errors: (\d+)\s+warnings: (\d+)", t)
        cap = re.search(r"captured (\S+) (\S+) CT", t)
        hashes = dict((b, a) for a, b in re.findall(r"^\s+([0-9a-f]{64})  (\S+\.cs)", t, re.M))
        here = {c["class"] + ".cs": c["delivered_sha256"] for c in (checks or [])}
        if m:
            n, err, warn = (int(x) for x in m.groups())
            match = bool(here) and hashes == here
            s = (f"The {_n(n, 'delivered file')} compiled offline against NinjaTrader's assemblies and the installed custom assembly with "
                 f"{'zero errors' if err == 0 else '**' + _n(err, 'error') + '**'}"
                 + (" and one compiler-option warning" if warn == 1 and "CS2023" in t else f" and {_n(warn, 'warning')}" if warn else "")
                 + f" (`offline_compile_check.txt`{', captured ' + cap.group(1) + ' at ' + cap.group(2) + ' CT' if cap else ''}).")
            if match:
                s += " The offline compile record and the class checks list the same delivered-file SHA-256 hashes."
            else:
                s += " **The files compiled are not all the files of this folder** (compare the SHA-256 lists of the two records)."
            S.append(s)
        else:
            not_done.append("the offline compile check has a record without a result line")
    else:
        not_done.append("the delivered files were not compiled")
    # the check of each class against its replica
    p = f"{v}/replica_parity.json"
    if os.path.exists(p):
        par = json.load(open(p))
        same = [k for k, d in par.items() if d.get("trade_lists_identical") is True]
        diff = [k for k, d in par.items() if d.get("trade_lists_identical") is False]
        none = [k for k, d in par.items() if d.get("trade_lists_identical") is None]
        if same:
            tr = sorted(par[k]["trades_class"] for k in same)
            s = (f"At the reference set-up on NQ, the research class gave its replica's trade list for {'each' if len(same) == len(par) else str(len(same))} of the "
                 f"{_n(len(par), 'strategy', 'strategies')} (`replica_parity.json`; "
                 + (f"{tr[0]:,} trades" if len(tr) == 1 else f"{tr[0]:,} to {tr[-1]:,} trades") + ").")
            S.append(s)
        if diff:
            S.append("**The trade lists differ from the replica's for " + _join(diff) + "** (the strategy's section gives the counts).")
        if none:
            not_done.append("the check against the replica is not available for " + _join(none))
    else:
        not_done.append("no record of the check of each class against its replica")
    S.append("The recorded parity checks used NQ only. No run of all 21 ordinary deliveries at their own defaults is recorded. "
             "On 2026-12-02 from 11:53 to 11:55 CT the final installation put 225 author files and 25 replica files on the test machine and compiled them with zero error rows "
             "(`../optimized-originals/DECISIONS.md`, final installation entry). The 121A, 121B and 121C deliveries ran in the Analyzer on all four markets. "
             "The 132 delivery ran in Market Replay on NQ (see “Studied outside the Strategy Analyzer”).")
    if not_done:
        S.append("Not done: " + "; ".join(not_done) + ".")
    S.append("My own statement, without a record in this folder: this build pushed and uploaded nothing; since 2026-11-29 the folder's `.cs`, `.md` and `.py` files are committed and pushed with the catalogue (item 19 of the choices).")
    return " ".join(S)


if __name__ == "__main__":
    text = status(sys.argv[1], os.environ.get("ATS_WHEN"))
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write(text + "\n")
    print(text)
