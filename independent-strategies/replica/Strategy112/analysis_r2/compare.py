"""Select and independently replay a fixed signal with both opening fills."""
import csv
import json
from dataclasses import replace
from itertools import chain

from audit import BASELINE, RUNS, load_market
from excursions import excursions
from features import DIR_THRESHOLD, MAG_THRESHOLD, REGIME, build
from market import TICK, load_trades, session_ends
from readings import direction_bank, magnitude_bank, momentum_pass
from refine import EXTRA_SMOOTHERS, refine_magnitude
from release import release_scores
from replay import conditional, overlap, simulate
from score import BASE_D, BASE_M, DEFAULT_WARMUP, HERE, NO_D, NO_M

SCORE_FILES = ("scores.json", "refine_scores.json", "release_scores.json", "state_scores.json")


def joint(row):
    return sum(row[label]["f1"] for label, _, _ in RUNS)


def coordinate_state(row):
    return (row.get("state_smoothing", "coordinates") == "coordinates"
            and not row["state_transition"])


def choose_reading():
    rows = []
    for file in SCORE_FILES:
        rows.extend(json.loads((HERE/file).read_text()))
    base = next(r for r in rows if tuple(r["magnitude"]) == BASE_M and tuple(r["direction"]) == BASE_D
                and r["warmup"] == DEFAULT_WARMUP and coordinate_state(r))
    pool = [r for r in rows if tuple(r["magnitude"]) != NO_M and tuple(r["direction"]) != NO_D
            and "ablation" not in r["direction"][0] and "omitted" not in r["direction"][0]
            and "only" not in r["magnitude"][0]]
    candidates = [r for r in pool if coordinate_state(r)
                  and all(r[l]["first_exact"] and r[l]["f1"] > base[l]["f1"] for l, _, _ in RUNS)]
    return max(candidates, key=joint), base, max(pool, key=joint), rows


def compute_signal(bars, f, winner):
    mn, ms, mode = winner["magnitude"]
    dn, ds = winner["direction"]
    mags = chain(magnitude_bank(bars,f), refine_magnitude(bars,f), release_scores(bars,f))
    raw = next(values for name, values in mags if name == mn)
    m_state = EXTRA_SMOOTHERS[ms](raw)
    d_state = EXTRA_SMOOTHERS[ds](next(values for name, values in direction_bank(bars,f) if name == dn))
    signals, why = [], []
    vs = f["volume"]
    for i, (v, m, d) in enumerate(zip(vs,m_state,d_state)):
        side = (d > 0) - (d < 0)
        if i < winner["warmup"]:
            reason = "warm-up"
        elif v <= 1:
            reason = "volume at/below mean"
        elif m <= MAG_THRESHOLD:
            reason = "magnitude at/below threshold"
        elif abs(d) <= DIR_THRESHOLD:
            reason = "absolute direction at/below threshold"
        elif i >= REGIME and f["sma"][i] != side:
            reason = "regime"
        elif not momentum_pass(mode,i,raw,m_state,vs):
            reason = "momentum"
        else:
            reason = "passes"
        signals.append(side if reason == "passes" else 0)
        why.append(reason)
    return raw, m_state, d_state, signals, why


def format_reading(row):
    state = row.get("state_smoothing","coordinates")
    return (f"M={' / '.join(row['magnitude'])}; D={' / '.join(row['direction'])}; "
            f"warm-up={row['warmup']}; smoothing={state}; joint crossing={row['state_transition']}")


def format_score(row):
    result = []
    for label, _, _ in RUNS:
        run = row[label]
        result.append(f"{label} {run['execution_matches']}/{run['oracle']} exact executions, "
                      f"{run['conditional']}/{run['oracle']} conditional, {run['trades']} simulated, "
                      f"F1 {run['f1']:.4%}, first {'exact' if run['first_exact'] else run['first']}, "
                      f"last exit {run['last']}")
    return " | ".join(result)


def write_trades(path, executions, bars, idx, expected):
    with path.open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("index","entry_time","exit_time","side","entry_price","exit_price","entry_name",
                         "exit_name","profit","mae","mfe","matching_oracle_index"))
        for t in executions:
            mae,mfe = excursions(bars,idx[t.entry],idx[t.exit],t,"full","omit")
            oracle = expected.get(t.execution_key)
            full = oracle is not None and (mae,mfe) == (oracle.mae,oracle.mfe)
            writer.writerow((t.n,t.entry,t.exit,t.side,t.entry_price*TICK,t.exit_price*TICK,
                             t.entry_name,t.exit_name,t.pnl,mae,mfe,oracle.n if full else ""))


def main():
    winner, base, best, considered = choose_reading()
    print("SELECTED:", format_reading(winner))
    print("SCORES:  ", format_score(winner))
    print("BASELINE:", format_score(base))
    print("Highest unconstrained aggregate F1:", format_reading(best), format_score(best))
    rows = {format_reading(r): format_score(r) for r in considered}
    print(f"Scored {len(considered)} entries across four passes ({len(rows)} distinct descriptions).")
    report = {"selected": winner, "base": base, "best_unconstrained": best, "runs": {}}
    persistent_scores = []
    for label, oracle_path, native_path in RUNS:
        bars = load_market(label)
        f = build(bars)
        ends = session_ends(bars)
        idx = {b.time:i for i,b in enumerate(bars)}
        oracle = load_trades(oracle_path)
        native = load_trades(native_path)
        expected = {t.execution_key:t for t in oracle}
        m_raw,m_state,d_state,signals,why = compute_signal(bars,f,winner)
        reading = replace(BASELINE,warmup=winner["warmup"])
        executions = simulate(bars,ends,signals,reading)
        shared, matches, net = overlap(executions,oracle)
        coords = [(idx[t.entry],idx[t.exit]) for t in oracle]
        ledger = conditional(bars, ends, signals, reading, oracle, coords)
        actual = winner[label]
        assert len(executions) == actual["trades"], (label,len(executions),actual)
        assert matches == actual["execution_matches"] and shared == actual["fill_matches"]
        assert sum(r[-2] for r in ledger) == actual["conditional"]
        full = ordinal = 0
        for t in executions:
            ref = expected.get(t.execution_key)
            if ref and excursions(bars,idx[t.entry],idx[t.exit],t,"full","omit") == (ref.mae,ref.mfe):
                full += 1
                ordinal += ref.n == t.n
        native_aligned = {t.execution_key for t in native} & set(expected)
        sim_keys = {t.execution_key for t in executions}
        preserved = len(native_aligned & sim_keys)
        live = replace(reading,persistent=True)
        live_trades = simulate(bars,ends,signals,live)
        live_fills,live_exec,_ = overlap(live_trades,oracle)
        live_conditional = sum(r[-2] for r in conditional(bars,ends,signals,live,oracle,coords))
        persistent_scores.append(f"{label}: {live_exec}/{len(oracle)} exact executions, {live_fills} matching fills, "
                                 f"{len(live_trades)} simulated, {live_conditional}/{len(oracle)} conditional")
        print(f"\n{label}: full rows except index {full}/{len(oracle)}, same index {ordinal}/{len(oracle)}, "
              f"net USD {net:g}, individual baseline matches retained {preserved}/{len(native_aligned)}")
        print(f"{label}: selected opener {executions[0]}")

        e0 = coords[0][0]
        for j in range(max(0,e0-5),e0+1):
            b = bars[j]
            print(f"  bar {j:<3d} {b.time} close {b.close*TICK:.2f} raw {m_raw[j]:.8f} "
                  f"M {m_state[j]:.8f} D {d_state[j]:+.8f} v {f['volume'][j]:.8f} "
                  f"signal {signals[j]:+d} ({why[j]})")

        ref_only = [t for t in oracle if t.execution_key not in sim_keys]
        sim_only = [t for t in executions if t.execution_key not in expected]
        for tag, difference in (("Missing oracle execution",ref_only),("Extra simulated execution",sim_only)):
            if difference:
                trade = difference[0]
                j = idx[trade.entry]-1
                print(f"  First {tag.lower()}", trade)
                print(f"  Submission {j} {bars[j].time}: M {m_state[j]:.8f}, D {d_state[j]:+.8f}, "
                      f"volume ratio {f['volume'][j]:.8f}, {why[j]}.")
        print("  Persistent order diagnostic", persistent_scores[-1])

        write_trades(HERE/f"{label}_predicted_trades.csv",executions,bars,idx,expected)
        with (HERE/f"{label}_conditional.csv").open("w",newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("oracle_index","simulation_start_bar","expected_submit_bar","expected_entry_time",
                             "first_feasible_submit_bar","first_feasible_fill_time","first_feasible_side",
                             "first_feasible_price","exact","submit_raw_magnitude","submit_magnitude",
                             "submit_direction","submit_signal","submit_gate"))
            for row,(e,_) in zip(ledger,coords):
                n,start,j,out,exact,_ = row
                predicted = (out[1],bars[out[0]].time,out[2],out[3]*TICK) if out else ("","","","")
                writer.writerow((n,start,j,bars[e].time,*predicted,exact,m_raw[j],m_state[j],
                                 d_state[j],signals[j],why[j]))
        report["runs"][label] = {
            "full_with_excursions":full, "same_index":ordinal, "net":net, "baseline_matches_retained":preserved,
            "baseline_individual_matches":len(native_aligned), "omit":len(oracle)-matches,
            "extra":len(executions)-matches, "first_extra":str(sim_only[0].entry) if sim_only else None,
            "first_missing":str(ref_only[0].entry) if ref_only else None,
            "native_dir":native_path.name, "oracle_dir":oracle_path.name,
        }
    (HERE/"selected.json").write_text(json.dumps(report,indent=2)+"\n")
    rows["Selected coordinates with persistent limits and panel lifetimes of 10/3 bars"] = " | ".join(persistent_scores)
    return report, rows


if __name__ == "__main__":
    main()
