"""The selection of a stage repeated with orders of N contracts on each instrument (the cost model charges what the
size adds): does a capacity-oriented choice differ from the one-contract choice?   python3 capsel.py <bot> <stage> <N> ..."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import nbfinal  # noqa: E402
import sel      # noqa: E402
import study    # noqa: E402

if __name__ == "__main__":
    bot, stage = sys.argv[1], sys.argv[2]
    for n in map(int, sys.argv[3:]):
        o = nbfinal.stage_study(bot, stage, size={"NQ": n, "ES": n})
        d = {k: v for k, v in o.items() if not k.startswith("_")}
        json.dump(d, open(f"{sel.S}/opt/reports/{bot}_{stage}_size{n}.json", "w"), indent=1, default=str)
        open(f"{sel.S}/opt/reports/{bot}_{stage}_size{n}.txt", "w").write(study.text(o) + "\n")
        b = o["per"]["NQ"]["best"]
        e = o["per"]["ES"]["best"]
        print(f"{bot} {stage} size {n}: #{o['best']} score {o['score']:.2f}  NQ Sharpe {b['sharpe']:.2f} ${b['usd_per_day']:.0f}/day/contract {b['per_trade']:.1f} t/trade "
              f"(sets positive {o['per']['NQ']['sets_positive']:.0%}) ES {e['sharpe']:.2f} ${e['usd_per_day']:.0f}  {study._f(o['best_settings'])}", flush=True)
        for t in o["top"][:3]:
            print(f"     #{t['i']} score {t['score']:.2f} NQ {t['sh_NQ']:.2f}/{t['shR_NQ']:.2f} ES {t['sh_ES']:.2f}/{t['shR_ES']:.2f} {study._f(t['settings'])}", flush=True)
