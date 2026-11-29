"""Build the NinjaBot deliverable 'Optimized Strategies': the six NinjaBotAI Optimized classes with the chosen settings
as their defaults, and the per-bot sections of the README (generated from the saved studies and result folders).

python3 build_nb.py <output dir> [--classes-only]
The choices and the verdict texts are in choices_nb.json beside this file:
  {"<Bot>": {"chosen": "<candidate name or vendor>", "stage": "<stage whose study chose it>", "verdict": "<markdown>",
             "notes": ["<markdown bullet>", ...]}}"""
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
import deliver   # noqa: E402
import grids     # noqa: E402
import mkqueue   # noqa: E402
import mkreport  # noqa: E402
import nbfinal   # noqa: E402

BOTS = ("Trend", "Momentum", "Impulse", "Range", "Volatility", "TS4")
INSTR = ("NQ", "MNQ", "ES", "MES")
DATE = "2026-11-29"


def choices():
    return json.load(open(HERE + "/choices_nb.json"))


def candidate(bot, name):
    if name == "vendor":
        v = mkreport.vendor_settings(bot)
        return {"NQ": dict(v), "ES": dict(v)}
    return nbfinal.load(bot)[name]


def class_text(bot, ch):
    """The Optimized class with the chosen settings as defaults (NQ's; ES's are the same for every range-scaled choice)."""
    src = grids.OSRC[bot][-1]
    text = open(src, encoding="utf-8-sig").read()
    cand = candidate(bot, ch["chosen"])
    if any(mkreport._v(cand["NQ"][k]) != mkreport._v(cand["ES"].get(k, cand["NQ"][k])) for k in cand["NQ"]):
        raise ValueError(f"{bot}: NQ and ES settings differ; one set of defaults cannot hold both")
    plist = mkqueue.parse_all(grids.OSRC[bot])
    note = (f"chosen {DATE}; hours on the US Central clock; see README.md in Optimized Strategies" if ch["chosen"] != "vendor"
            else f"{DATE}: the vendor's own settings, hours on the US Central clock; no tested change improved on them")
    new, _ = deliver.patch_defaults(text, plist, cand["NQ"], note)
    old_tail = re.compile(r"// Clock: all hours are the platform's clock, as in the original\. The vendor's defaults are US Eastern; the defaults\r?\n// here are stated in the Settings section of the README beside this file\.")
    repl = ("// Clock: all hours are the platform's clock, as in the original. THE DEFAULTS OF THIS CLASS ARE FOR A PLATFORM ON\n"
            "// US CENTRAL TIME (the last block of SetDefaults; add one hour to every hour setting on an Eastern-time platform).\n"
            "// They are the settings chosen in the optimization study: see README.md in the Optimized Strategies folder.")
    new, n = old_tail.subn(repl, new)
    return new, n, cand["NQ"]


def write_classes(out):
    ch = choices()
    os.makedirs(f"{out}/NinjaBotAI/_common", exist_ok=True)
    shutil.copy(grids.BASE, f"{out}/NinjaBotAI/_common/OpenOptimizedBase.cs")
    rep = {}
    for bot in BOTS:
        text, n, cand = class_text(bot, ch[bot])
        d = f"{out}/NinjaBotAI/{bot}"
        os.makedirs(d, exist_ok=True)
        p = f"{d}/Open{bot}Optimized.cs"
        open(p, "w", encoding="utf-8").write(text)
        got, _ = deliver.defaults_of(([f"{out}/NinjaBotAI/_common/OpenOptimizedBase.cs"] if bot != "Volatility" else []) + [p])
        bad = {k: (got.get(k), v) for k, v in cand.items() if mkreport._v(got.get(k)) != mkreport._v(v)}
        if bad:
            raise ValueError(f"{bot}: defaults written do not read back: {bad}")
        rep[bot] = {"file": p, "header_note_replaced": n, "settings": len(cand)}
    return rep


SCALED = ("A distance in ticks is in fixed ticks in the reference column. With `RangeScaled` on in the delivered column the distance is per 1000 ticks of the average "
          "daily range of up to the last `RangeLookback` (20) qualifying sessions, as described in \"Installing and running\".")
UNITS = {"Trend": SCALED, "Momentum": SCALED, "Impulse": SCALED, "TS4": SCALED,
         "Range": ("The reference `FilteATR` is 100 price points. With `RangeScaled` on, the delivered threshold is 1000 ticks per 1000 ticks of average daily range. "
                   "With scaling on, Range suppresses signals during warm-up and then whenever the ATR exceeds that threshold. This includes opposite signals that would otherwise close an open position. "
                   "Its stop and target are ATR multiples in both columns. Both runs used `BeTrailUpdateMode` set to `OnBar` with break-even and trailing disabled. "
                   "The source starting value was `Realtime`."),
         "Volatility": ("Volatility has no distance in ticks and no `RangeScaled` setting. It exits at an ATR-based price threshold, when the trend differs from the position direction, "
                        "after a set number of bars or when open profit falls far enough from its best. The platform can also close the position at session end.")}
REST = ("The table lists differences between two runs, not every default: a setting that is not listed has the same value in both, and the complete set is in the class's "
        "`SetDefaults` and in each run's `meta.json` under `evidence/runs/`.")


def rows(bot, name, label):
    return [(label, i, nbfinal.run_id(bot, name, i)) for i in INSTR]


def section(bot, ch):
    """One bot's README section. ch: chosen (a candidate name or 'vendor'), stage (the study behind the candidate shown),
    verdict, notes, and, when the vendor's settings stay, alternative (the best optimized candidate, shown beside them)."""
    name = ch["chosen"]
    alt = ch.get("alternative") if name == "vendor" else None
    L = [f"### {bot}: `Open{bot}Optimized`", "", ch["verdict"], ""]
    if name != "vendor":
        L += ["**What changed against the reference run** (both runs use one contract and the US Central clock):", "",
              mkreport.settings_md(bot, candidate(bot, name), labels=("Reference (vendor's values)", "Delivered")), "", UNITS[bot] + " " + REST, ""]
    else:
        L += ["The class's defaults are the vendor's own settings (hours moved to the US Central clock).", ""]
        if alt:
            L += [f"**The best optimized candidate (`{alt}`): not the default.** It did not beat the vendor's settings on the score fixed in advance. Its settings, should you want to "
                  "run it (hours on the US Central clock; every other setting is the vendor's):", "", mkreport.settings_md(bot, candidate(bot, alt)), ""]
    shown = name if name != "vendor" else alt
    r = rows(bot, "vendor", "Reference (vendor's values)")
    if shown:
        r += rows(bot, shown, "**Delivered**" if name != "vendor" else f"Candidate `{alt}`")
    L += ["**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):", "",
          mkreport.results_md(r), "", "Net profit by calendar year (Sharpe ratio in brackets):", "", mkreport.years_md(r), ""]
    stage = ch.get("stage")
    p = f"{S}/opt/reports/{bot}_{stage}.json"
    if stage and os.path.exists(p):
        head = "**How the settings were chosen**" if name != "vendor" else f"**The search behind candidate `{alt}`**"
        L += [f"{head} (study `{bot}_{stage}`). The optimizer grid used Standard fills and approximate costs, not the one-minute fills of the table above. "
              "The study chose the eligible setting with the highest neighbourhood average.", "",
              mkreport.evidence_md(json.load(open(p)), chosen="the chosen setting" if name != "vendor" else "the study's choice"), ""]
    # A hand-written correction can replace one saved note at its original position.
    hand_notes = ch.get("hand_notes", {})
    for index, note in enumerate(ch.get("notes", [])):
        L.append(f"- {hand_notes.get(str(index), note)}")
    if ch.get("notes"):
        L.append("")
    txt, sc = mkreport.scores_text(bot)
    if sc:
        L += ["**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of "
              "the whole history and of 2024-2026, half each; \"vendor\" is the reference run):", "",
              "| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |", "|---|---:|---:|---:|"]
        for nm, d in sorted(sc.items(), key=lambda kv: -kv[1]["F"]):
            mark = " (delivered)" if nm == name else ""
            L.append(f"| {nm}{mark} | {mkreport._num(d['F'])} | {mkreport._num(d['NQ'][0])} / {mkreport._num(d['NQ'][1])} | {mkreport._num(d['ES'][0])} / {mkreport._num(d['ES'][1])} |")
        L.append("")
    crow = rows(bot, name, "Delivered" if name != "vendor" else "Reference") + (rows(bot, alt, f"Candidate `{alt}`") if alt else [])
    cap = mkreport.capacity_md(crow)
    if cap.count("\n") > 1:
        L += ["**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill "
              "leaves at market and can be spread over later opens.", "", cap, ""]
    return "\n".join(L)


if __name__ == "__main__":
    out = sys.argv[1]
    rep = write_classes(out)
    print(json.dumps(rep, indent=1))
    if "--classes-only" not in sys.argv:
        ch = choices()
        body = "\n\n".join(section(b, ch[b]) for b in BOTS)
        open(f"{out}/_sections_ninjabotai.md", "w").write(body + "\n")
        print("sections:", len(body), "chars")
