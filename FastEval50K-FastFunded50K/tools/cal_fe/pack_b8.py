"""Build a private, checked R149 pack from the accepted run. No remote operations."""
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cal_fe.check_env import settings
from cal_fe.evidence import Stop, accepted, affirmative, cal_detail, field, job, normal, read, require, watch

BOT = Path(__file__).resolve().parents[1]


def copy(src, dest):
    src, dest = Path(src), Path(dest)
    require(src.is_file() and not src.is_symlink(), f"missing or invalid {src.name}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    require(src.read_bytes() == dest.read_bytes(), f"copy failed for {src.name}")


def required(path):
    require(read(path).strip(), f"empty {path.name}")
    return path


def unique(folder, pattern):
    files = list(folder.glob(pattern))
    require(len(files) == 1, "missing or ambiguous " + pattern)
    return required(files[0])


def end_finding(find, env, state):
    matches = []
    for folder in (find, find / "handled"):
        for path in folder.glob("FINDING_cal_*_END"):
            body = read(path)
            m = re.fullmatch(re.escape(env["EVENING"]) + r" (\d\d:\d\d:\d\d) CT calibration watch: "
                             + re.escape(state["end"]) + r"\n", body)
            if m:
                datetime.strptime(m[1], "%H:%M:%S")
                matches.append(path)
    require(len(matches) == 1, "missing or ambiguous matching END finding")
    return matches[0]


def validate_run(run, state):
    normal(state)
    accepted(run, state["run"])
    require((run / "morning_done").is_file() and not (run / "morning_failed").exists(), "B7 incomplete")
    require((run / "enable.ok").is_file() and not (run / "enable.failed").exists(), "enable not confirmed")
    require(any(line.endswith(" END " + state["end"]) for line in read(run / "watch.log").splitlines()),
            "watch log END mismatch")
    for pattern in ("sr_*.txt", "tf_*.txt"):
        require(any(f.is_file() and f.stat().st_size for f in run.glob(pattern)), f"missing {pattern}")
    final = unique(run, "morning_sr_*_final.txt")
    required(Path(str(final) + ".stopped.txt"))
    unique(run, "morning_inspect_*.txt")
    unique(run, "morning_tf_*.txt")
    for mode, pattern in (("CAL", "morning_reconcile_*.txt"), ("FLAT", "recon_flat_*.txt")):
        # B3 may have a failed first FLAT. Resolve only the successful reference.
        short = [f for f in run.glob(pattern) if "RESULT: RECONCILED" in read(f).splitlines()]
        require(len(short) == 1, f"missing or ambiguous {mode} reconciliation")
        ref = Path(field(read(short[0]).splitlines(), "evidence: ").removeprefix("evidence: ")).name
        require(re.fullmatch(r"[0-9]{4}_reconcile_" + mode + r"_[0-9]{6}_[0-9]+\.txt", ref),
                f"invalid {mode} receipt")
        if mode == "CAL":
            require(unique(run, "*_reconcile_CAL_*.txt").name == ref and unique(run, pattern) == short[0],
                    "ambiguous CAL evidence")
        data = [s for s in read(run / ref).splitlines() if s.strip()]
        if mode == "CAL":
            cal_detail(data)
        job(data)
        require(field(data, "RESULT:") == "RESULT: RECONCILED", f"missing {mode} detail")


def pack(run, dest, find):
    require(not dest.exists() and not dest.is_symlink(), "review pack already exists")
    stage = Path(tempfile.mkdtemp(prefix=".review_calev-", dir=dest.parent))
    ref = stage / "ref"
    shutil.copytree(run, stage / "run", copy_function=copy, ignore=shutil.ignore_patterns("b7_attempts"))
    saved = stage / "run"
    env = settings(saved / "cal.env")
    state = watch(saved)
    validate_run(saved, state)
    build = env["BUILD"]
    src = BOT / ("impl_" + build)
    pin = field(read(BOT / "install_fe/pins.env").splitlines(), build.upper() + "=")
    strategy = ref / f"FastEval50K_{build}.cs"
    copy(required(src / "FastEval50K.cs"), strategy)
    require(pin == build.upper() + "=" + sha256(strategy.read_bytes()).hexdigest(), "BUILD pin mismatch")
    copy(required(src / "CHANGES.md"), ref / f"CHANGES_{build}.md")
    guide = BOT / "impl_vpskit/docs/RECOVERY.md"
    copy(required(guide if guide.exists() else src / "RECOVERY.md"), ref / "RECOVERY.md")
    copy(required(BOT / "install_1215/12_reconcile.txt"), ref / "demo_reconcile_1215.txt")
    for name in ("R139_calfe.md", "R132_fasteval_tools43.md", "R134_fasteval_tools44.md"):
        copy(required(Path("reports") / name), stage / "reviews" / name)
    shutil.copytree(BOT / "cal_fe", ref / "cal_fe", copy_function=copy,
                    ignore=shutil.ignore_patterns("run_*", ".run_*", "__pycache__"))
    end = end_finding(find, env, state)
    copy(end, saved / end.name)
    day = env["EVENING"].replace("-", "")[-4:]
    for step in ("configure", "press_ok", "enable", "conf_ok", "inspect_on"):
        src = required(Path(env["H"]) / f"{day}_cal_{step}.txt")
        data = [s for s in read(src).splitlines() if s.strip()]
        if step == "enable" and data[-1] == "[exit 1]":
            require("DEMO after rollback: True" in data and "Dispatched one DEMO enable click" in data
                    and any("Order Confirmation" in line for line in data), "unexpected enable interruption")
        else:
            job(data)
        copy(src, saved / src.name)

    draft = read(required(Path("prompts/R149_cal_evidence.md")))
    require(draft.startswith("DRAFT") and "RESULT: FEE MODEL VERIFIED:" in draft, "unexpected R149 draft")
    prompt = "\n".join(draft.splitlines()[2:]).strip()
    prompt = re.sub(r"FastEval50K([ _])v[0-9]+", rf"FastEval50K\g<1>{build}", prompt)
    prompt = prompt.replace("16 Dec 2026", "17 Dec 2026").replace("nine historical orders", "eight historical orders")
    prompt = prompt.replace("beside `run/`", "inside `run/`")
    intro = f"""Review R3 {state['run']} on {env['EVENING']} CT, trading date {env['DAY']}.
Read run/{end.name} and run/{day}_cal_*.txt for END, setup and enable.
Use the full run/*_reconcile_FLAT_*.txt and run/*_reconcile_CAL_*.txt database rows.
Resolve each evidence: reference by basename inside run/. The eight historical orders
plus the later cancelled manual limit give nine at B3. Verify against FLAT and the pre-entry view.

"""
    final = stage / "R149_cal_evidence.final.md"
    final.write_text(intro + prompt + "\n")
    require(read(final) == intro + prompt + "\n", "prompt write failed")
    stage.rename(dest)


if __name__ == "__main__":
    try:
        if sys.argv[1] == "--verdict":
            affirmative(Path(sys.argv[2]))
        else:
            pack(*map(Path, sys.argv[1:]))
    except (Stop, OSError, ValueError) as exc:
        sys.exit("B8 STOP: " + str(exc))
