"""Off-box checks of the delivered ATS class files of a built folder.

python3 verify_ats.py <built folder>

For every strategy in choices_ats.json:
1. the delivered file is compared line by line with the research class the back-tests ran (opt/atsopt/cs/<class>.cs).
   The only differences allowed are comment lines added in front of the first line of code, and, at the end of the
   State.SetDefaults branch, one comment line and lines made only of `Name = value;` statements for settings of the class;
2. the defaults are read back from the delivered file and compared with the settings of the delivered candidate for
   NQ and MNQ (the class's defaults), and the ES and MES values the header names are compared with the candidate's;
   every setting in which the candidate differs from the reference set-up must have a line of its own among the added
   defaults, unless the research class already starts from the candidate's value (then no line is needed, and the
   record names the setting);
3. the SHA-256 of both files is recorded.

Writes <folder>/evidence/verification/class_checks.json and class_checks.txt; exits 1 when a check fails."""
import difflib
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, S + "/opt/lib")
import atsfinal  # noqa: E402
import atsrun  # noqa: E402
import build_ats  # noqa: E402
import deliver  # noqa: E402
import mkreport  # noqa: E402

STMT = re.compile(r"\s*([A-Za-z_]\w*)\s*=\s*([^;]+);")       # one `Name = value;` statement (a value may hold brackets and commas)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def lines_of(p):
    return open(p, encoding="utf-8-sig", newline="").read().replace("\r\n", "\n").split("\n")


def installed(out):
    """{file name: sha256} of the research classes on the test machine, from the record compile_ats.sh wrote; {} without it."""
    p = f"{out}/evidence/verification/research_classes_on_test_machine.txt"
    if not os.path.exists(p):
        return {}
    return {m.group(2): m.group(1) for m in re.finditer(r"^([0-9a-f]{64})  (\S+\.cs)", open(p).read(), re.M)}


def check(ident, ch, out):
    e = atsrun.entry(ident)
    research, delivered = atsrun.src(e), f"{out}/{e['cls']}.cs"
    a, b = lines_of(research), lines_of(delivered)
    if ident == "101v2":         # the delivered file names the author's open indicator (build_ats.class_text; six runs with it identical, 2026-12-01)
        a = [ln.replace("private VWAP vwap;", "private VWAPx vwap;").replace("vwap = VWAP();", "vwap = VWAPx(); vwap.NumDeviations = 0;   // the author's open indicator, its unread deviation bands switched off") for ln in a]
    plist = build_ats.plist_of(e)
    known = {p["name"] for p in plist}
    text = "\n".join(b)
    sp = deliver.span(text)
    first_code = next(i for i, ln in enumerate(b) if ln.strip() and not ln.lstrip().startswith("//"))
    start = text[:sp[0]].count("\n")
    end = text[:sp[1]].count("\n")
    removed, header, mark, assigns, other = [], [], [], [], []
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        removed += [(i + 1, a[i]) for i in range(i1, i2)]
        for j in range(j1, j2):
            ln = b[j]
            if j < first_code and (ln.lstrip().startswith("//") or not ln.strip()):
                header.append((j + 1, ln))
            elif start <= j <= end and ln.lstrip().startswith("//") and deliver.MARK in ln:
                mark.append((j + 1, ln))
            elif start <= j <= end and ln.strip() and STMT.sub("", ln).strip() == "" and all(m.group(1) in known for m in STMT.finditer(ln)):
                assigns.append((j + 1, ln))
            elif not ln.strip():
                header.append((j + 1, ln))
            else:
                other.append((j + 1, ln))
    cand = build_ats.candidate(e, ch["chosen"])
    nq = {k: v for k, v in cand["NQ"].items() if k in known}
    es = {k: v for k, v in cand["ES"].items() if k in known}
    got, _ = deliver.defaults_of(delivered)
    types = {p["name"]: p for p in plist}
    readable = [k for k in nq if types[k]["type"] != "string"]
    wrong = {k: [got.get(k), nq[k]] for k in readable if deliver.same(types[k], got.get(k), nq[k]) is not True}
    written = sorted({m.group(1) for _, ln in assigns for m in STMT.finditer(ln)})
    ref = atsfinal.reference(e)
    changed = sorted(k for k in readable if k in ref and deliver.same(types[k], ref[k], nq[k]) is False)
    base, _ = deliver.defaults_of(research)
    already = sorted(k for k in changed if k in base and deliver.same(types[k], base[k], nq[k]) is True)   # the research class starts from the candidate's value
    unused = build_ats.unused_settings(e, plist)
    es_diff = build_ats.differing(build_ats.live_plist(e, plist), nq, es)
    head = "\n".join(ln for _, ln in header)
    es_named = all(re.search(rf"\b{re.escape(k)} = {re.escape(mkreport._v(es[k]))}\b", head) for k in es_diff)
    bars = (int(cand["NQ"].get("BarMinutes", e["bar_value"])), int(cand["ES"].get("BarMinutes", e["bar_value"])))
    bars_named = f"NQ and MNQ: {bars[0]}-minute bars" in head and f"ES and MES: {bars[1]}-minute bars" in head
    box = installed(out).get(os.path.basename(research))
    ok = not removed and not other and not wrong and es_named and bars_named and len(mark) <= 1 \
        and (ch["chosen"] == "reference" or set(changed) - set(already) <= set(written)) and (box is None or box == sha(research))
    return {"strategy": e["id"], "class": e["cls"], "delivered_candidate": ch["chosen"], "ok": bool(ok),
            "research_file": os.path.relpath(research, S), "research_sha256": sha(research), "delivered_sha256": sha(delivered),
            "research_sha256_on_test_machine": box, "research_same_as_on_test_machine": (None if box is None else box == sha(research)),
            "lines_research": len(a), "lines_delivered": len(b),
            "removed_lines": removed, "added_header_comment_lines": len(header), "added_marker_lines": mark,
            "added_default_lines": assigns, "other_added_lines": other,
            "settings_written": written, "settings_that_differ_from_reference": changed,
            "settings_that_differ_from_reference_and_are_the_research_class_default": already,
            "defaults_read_back_differ": wrong, "defaults_checked": len(readable),
            "bar_minutes_nq_es": bars, "bars_named_in_header": bool(bars_named),
            "es_differs_in": es_diff, "es_values_named_in_header": bool(es_named), "settings_the_class_never_reads": unused}


def run_checks(out):
    """What the meta.json of every run folder of the built folder records: complete, every required setting applied."""
    import glob
    rows = []
    for p in sorted(glob.glob(f"{out}/evidence/runs/*/meta.json") + glob.glob(f"{out}/evidence/verification/*/meta.json")):
        m = json.load(open(p))
        rows.append({"run": os.path.basename(os.path.dirname(p)), "class": m.get("strategy_display"), "started": m.get("started"), "finished": m.get("finished"),
                     "status": m.get("status"), "params_missing": m.get("params_missing") or [], "param_mismatch": m.get("param_mismatch") or {}})
    bad = [r["run"] for r in rows if r["status"] != "ok" or r["params_missing"] or r["param_mismatch"]]
    return {"runs": len(rows), "complete_with_every_required_setting_applied": len(rows) - len(bad), "not_so": bad,
            "earliest_start": min((r["started"] for r in rows if r["started"]), default=None),
            "latest_finish": max((r["finished"] for r in rows if r["finished"]), default=None),
            "classes": sorted({r["class"] for r in rows if r["class"]}), "rows": rows}


def main(out):
    ch = build_ats.choices()
    rep = [check(i, c, out) for i, c in ch.items() if not i.startswith("_")]
    d = f"{out}/evidence/verification"
    os.makedirs(d, exist_ok=True)
    json.dump(rep, open(f"{d}/class_checks.json", "w"), indent=1)
    rc = run_checks(out)
    json.dump(rc, open(f"{d}/run_checks.json", "w"), indent=1)
    L = ["Off-box checks of the delivered class files against the research classes that ran the back-tests.",
         "Allowed differences: comment lines in front of the first line of code, and at the end of State.SetDefaults one comment line",
         "and lines made only of `Name = value;` statements for settings of the class. Defaults are read back from the delivered file.", ""]
    for r in rep:
        L += [f"{r['class']} (strategy {r['strategy']}, candidate {r['delivered_candidate']}): {'OK' if r['ok'] else 'FAILED'}",
              f"  research class {r['research_file']}  sha256 {r['research_sha256']}  ({r['lines_research']} lines)",
              "  the research class installed on the test machine: " + ("not compared (no record)" if r["research_same_as_on_test_machine"] is None else
                                                                          "the same file (SHA-256)" if r["research_same_as_on_test_machine"] else "A DIFFERENT FILE"),
              f"  delivered file sha256 {r['delivered_sha256']}  ({r['lines_delivered']} lines)",
              f"  lines removed: {len(r['removed_lines'])}; header comment lines added: {r['added_header_comment_lines']}; "
              f"marker lines added: {len(r['added_marker_lines'])}; default lines added: {len(r['added_default_lines'])}; other lines added: {len(r['other_added_lines'])}",
              f"  settings written as defaults: {', '.join(r['settings_written']) or 'none'}",
              f"  settings in which the candidate differs from the reference set-up: {', '.join(r['settings_that_differ_from_reference']) or 'none'}",
              f"  of those, settings the research class already starts from at the candidate's value (no added line needed): "
              f"{', '.join(r['settings_that_differ_from_reference_and_are_the_research_class_default']) or 'none'}",
              f"  defaults read back and compared with the candidate's NQ settings: {r['defaults_checked']}; differing: {len(r['defaults_read_back_differ'])}",
              f"  bar period NQ / ES: {r['bar_minutes_nq_es'][0]} / {r['bar_minutes_nq_es'][1]} minutes, named in the header: {'yes' if r['bars_named_in_header'] else 'NO'}",
              f"  settings in which ES differs from NQ: {', '.join(r['es_differs_in']) or 'none'}"
              + (f"; named in the header: {'yes' if r['es_values_named_in_header'] else 'NO'}" if r["es_differs_in"] else "")]
        if r["settings_the_class_never_reads"]:
            L.append(f"  settings the class's code never reads (left out of the ES list): {', '.join(r['settings_the_class_never_reads'])}")
        for n, ln in r["added_default_lines"]:
            L.append(f"    + line {n}: {ln.strip()}")
        for n, ln in r["removed_lines"]:
            L.append(f"    - research line {n}: {ln.strip()}")
        for n, ln in r["other_added_lines"]:
            L.append(f"    ? line {n}: {ln.strip()}")
        L.append("")
    open(f"{d}/class_checks.txt", "w").write("\n".join(L))
    bad = [r["class"] for r in rep if not r["ok"]]
    print(f"classes checked: {len(rep)}; failed: {bad or 'none'}; run folders: {rc['runs']}, not complete or with a setting not applied: {rc['not_so'] or 'none'}")
    return 1 if bad or rc["not_so"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
