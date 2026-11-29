"""s1_report.py <label> <run_id_NQ[,more]> <run_id_ES[,more]> [slip]   Selection study of one grid on NQ and ES; text
to opt/reports/<label>.txt, the dict (without the arrays) to opt/reports/<label>.json."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import sel    # noqa: E402
import study  # noqa: E402


def run(label, ids_nq, ids_es, slip="sel", baseline=None, quiet=False, prior=()):
    """prior: run ids (NQ) of grids tried on the same data before this one was laid out; their sets count as trials."""
    g = {"NQ": sel.load(ids_nq, quiet=quiet), "ES": sel.load(ids_es, quiet=quiet)}
    seen = 0
    for ids in prior:
        seen += sel.load(ids, quiet=True).n
    o = study.study(g, slip=slip, baseline=baseline, label=label, verbose=False, prior_trials=seen)
    t = study.text(o)
    with open(f"{sel.S}/opt/reports/{label}.txt", "w") as fh:
        fh.write(t + "\n")
    with open(f"{sel.S}/opt/reports/{label}.json", "w") as fh:
        json.dump({k: v for k, v in o.items() if not k.startswith("_")}, fh, indent=1, default=str)
    return o, t


if __name__ == "__main__":
    label, nq, es = sys.argv[1], sys.argv[2].split(","), sys.argv[3].split(",")
    slip = sys.argv[4] if len(sys.argv) > 4 else "sel"
    try:
        slip = float(slip)
    except ValueError:
        pass
    print(run(label, nq, es, slip)[1])
