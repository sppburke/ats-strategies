"""Decide the delivered settings of the ATS strategies whose finalist runs are complete, and record them.

Rule (fixed in advance, the same as for the NinjaBot strategies): the candidate with the highest final score F on the
one-minute-fill runs of NQ and ES is delivered if it beats the reference set-up; otherwise the class keeps the
reference set-up. The verdict and the notes are generated from the scores and the stage study; notes written by hand
(an entry's "hand_notes") are kept and put first.

python3 decide_ats.py [ident ...]        writes choices_ats.json (entries of other strategies and "_facts" are kept)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
sys.path.insert(0, HERE)
import atsfinal   # noqa: E402
import atsrun     # noqa: E402
import build_ats  # noqa: E402
import mkreport   # noqa: E402

ORDER = tuple(atsrun.tag(e) for e in atsrun.ats_opt.ATS_OPT)   # forward-test rank, best first
PATH = HERE + "/choices_ats.json"


def f2(x):
    return f"{x:.2f}".replace("-", "−")


def edges(e, name, stage="s1"):
    """[(setting, 'smallest'|'largest', value)] of the candidate's settings that sit on the edge of a grid axis with
    at least three values (NQ values)."""
    p = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{stage}.json"
    if not os.path.exists(p):
        return []
    marginal = json.load(open(p)).get("marginal") or {}
    cand = atsfinal.load(e)[name]["NQ"]
    out = []
    for k, m in marginal.items():
        try:
            vals = sorted(float(v) for v in m)
            v = float(cand[k])
        except (KeyError, TypeError, ValueError):
            continue
        if len(vals) < 3:
            continue
        if abs(v - vals[0]) < 1e-9:
            out.append((k, "smallest", v))
        elif abs(v - vals[-1]) < 1e-9:
            out.append((k, "largest", v))
    return out


def decide(ident):
    """(entry for choices_ats.json or None, what is still missing)."""
    e = atsrun.entry(ident)
    try:
        cands = atsfinal.load(e)
    except Exception:
        return None, "no finalists queued yet"
    names = [n for n in cands if n != "reference"]
    sc = build_ats.scores(e)
    missing = [n for n in ["reference"] + names if n not in sc]
    if missing:
        return None, f"runs not here for {missing}"
    ref = sc["reference"]
    best = max(names, key=lambda n: sc[n]["F"])
    b = sc[best]
    detail = (f"on NQ {f2(b['NQ'][0])} over the whole history and {f2(b['NQ'][1])} for 2024-26 (reference set-up: {f2(ref['NQ'][0])} and {f2(ref['NQ'][1])}), "
              f"on ES {f2(b['ES'][0])} and {f2(b['ES'][1])} ({f2(ref['ES'][0])} and {f2(ref['ES'][1])})")
    if b["F"] > ref["F"]:
        chosen = best
        verdict = (f"**Delivered: optimized settings (candidate `{best}`).** On the comparison fixed in advance it scores {f2(b['F'])} against {f2(ref['F'])} "
                   f"for the reference set-up: {detail}.")
    else:
        chosen = "reference"
        verdict = (f"**Delivered: the reference set-up. No tested change beat it.** The best candidate (`{best}`) scores {f2(b['F'])} against {f2(ref['F'])} "
                   f"for the reference set-up: {detail}.")
    notes = []
    ed = edges(e, best)
    if ed:
        notes.append(f"Of candidate `{best}`'s settings, these are on the edge of the grid, so the search did not bracket them: "
                     + "; ".join(f"`{k}` {v:g} (the {w} value tested)" for k, w, v in ed) + ".")
    for n in names:
        if n != best:
            notes.append(f"Candidate `{n}` (the best combination of the same grid that differs from `{best if best != n else 's1'}` in at least two settings) scored {f2(sc[n]['F'])}.")
    micro = [i for i in ("MNQ", "MES") if not mkreport.usable(atsfinal.run_id(e, chosen, i))]
    if micro:
        notes.append("Not run with the delivered settings: " + " and ".join(micro) + ".")
    return {"chosen": chosen, "stage": "s1", "verdict": verdict, "notes": notes,
            "scores": {k: {"F": round(v["F"], 3), "NQ": [round(x, 3) for x in v["NQ"]], "ES": [round(x, 3) for x in v["ES"]]} for k, v in sc.items()}}, None


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def make_facts(ch, old):
    """The generated opening paragraph and the coverage sentence; "status" is written by hand and kept."""
    done = [k for k in ORDER if k in ch]
    name = {k: str(atsrun.entry(k)["id"]) for k in ORDER}
    opt = [k for k in done if ch[k]["chosen"] != "reference"]
    ref = [k for k in done if ch[k]["chosen"] == "reference"]
    if not done:
        return dict(old)
    head = f"**Of the {len(done)} strategies in this folder, {len(opt)} get optimized default settings"
    head += (f" ({_join(name[k] for k in opt)})" if opt else "")
    head += (f" and {len(ref)} keep the reference set-up ({_join(name[k] for k in ref)}), because no tested change beat it" if ref else "") + ".**"
    head += (" A candidate is delivered only when it beats the reference set-up on the comparison fixed in advance (the score of the one-minute-fill back-tests on NQ and ES, "
             "half from the whole history and half from 2024-2026). Three things to hold against the result:")
    pbo = []
    for k in opt:
        p = f"{S}/opt/reports/ATS_{k}_s1.json"
        if os.path.exists(p):
            v = (json.load(open(p)).get("pbo") or {}).get("pbo")
            if v is not None:
                pbo.append((v, name[k]))
    b1 = "- **The settings were chosen on the same 2019-2026 history the tables show.** Each section gives walk-forward and overfitting figures, and they are weaker than the in-sample ones"
    if pbo:
        b1 += ": the probability of backtest overfitting is " + _join(f"{f2(v)} for {n}" for v, n in sorted(pbo, reverse=True))
    b1 += "."
    weak = [(k, ch[k]["scores"][ch[k]["chosen"]]["NQ"][1], ch[k]["scores"]["reference"]["NQ"][1]) for k in opt]
    weak = [(k, a, b) for k, a, b in weak if a <= b + 0.05]
    b2 = "- **One grid per strategy is one look.** The choices were not refined in further stages as the NinjaBot choices were; where a section says a setting sits on the edge of its grid, the search did not bracket it."
    if weak:
        b2 += (" On NQ since 2024 the delivered settings score no higher than the reference set-up for " + _join(f"{name[k]} ({f2(a)} against {f2(b)})" for k, a, b in weak)
               + "; there the gain is in the whole-history figure or on ES.")
    b3 = ("- **The entry rules are the replicas'; bar periods, windows and exits are not.** The table \"How trades end\" shows, for each strategy, how the delivered settings change the way "
          "trades end and how long they last.")
    todo = [k for k in ORDER if k not in ch]
    cov = "Done, in this order: " + ", ".join(name[k] for k in done) + "."
    if todo:
        cov += " Not done when this document was built: " + ", ".join(name[k] for k in todo) + "."
    out = dict(old)
    out["headline"] = "\n".join([head, "", b1, b2, b3])
    out["coverage"] = cov
    return out


if __name__ == "__main__":
    ch = json.load(open(PATH)) if os.path.exists(PATH) else {}
    facts = ch.pop("_facts", {"headline": "PENDING", "status": "PENDING", "coverage": "PENDING"})
    for ident in (sys.argv[1:] or ORDER):
        d, why = decide(ident)
        if d is None:
            print(f"{ident}: pending ({why})")
            continue
        hand = (ch.get(ident) or {}).get("hand_notes", [])
        d["hand_notes"] = hand
        d["notes"] = hand + d["notes"]
        ch[ident] = d
        print(f"{ident}: {d['chosen']}  " + "  ".join(f"{k} {v['F']:.2f}" for k, v in sorted(d["scores"].items(), key=lambda kv: -kv[1]['F'])))
    out = {k: ch[k] for k in ORDER if k in ch}
    out.update({k: v for k, v in ch.items() if k not in out})
    out["_facts"] = make_facts(out, facts)
    json.dump(out, open(PATH, "w"), indent=1, ensure_ascii=False)
