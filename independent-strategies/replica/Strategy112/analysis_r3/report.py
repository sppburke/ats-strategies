"""Package the selected fixed reading and verify the source-level transcription."""
from collections import deque
import csv
from math import sqrt
from pathlib import Path

from coordinates import WARMUP, rising, sign
from experiment import RUN_INFO, Track, mask, trade_key
from market import OFFSET, POINT_VALUE, TICK, entry_origins
from panel import read_panel, source_check

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "Strategy112Indep.cs"


def source_formula(bars, panel):
    """Transcribe C# in price units using fixed-size NT indicator histories."""
    p = {name: value for (group,name),value in panel.items() if group == "Strategy"}
    names = ("CompressionLookback","ATRAvgLookback","VolumeLookback","OBVSmaPeriod",
             "BarStructureLookback","RegimePeriod","StateSmoothBars")
    lengths = {name: int(p[name]) for name in names}
    r, a, v, ob, body, regime, m = (deque(maxlen=lengths[name]) for name in names)
    smooth = lengths["StateSmoothBars"]
    alpha = 2/(smooth+1)
    warmup = max(lengths[name] for name in names if name != "RegimePeriod")
    warmup = max(warmup,int(p["ATRLookback"]),int(p["ROCPeriod"]))
    warmup += int(panel["Analyzer","BarsRequiredToTrade"])
    atr = obv = energy = direction = plain_sum = weighted_sum = raw_magnitude = 0
    out = []
    for i,b in enumerate(bars):
        o,h,l,c = (getattr(b,name)*TICK for name in ("open","high","low","close"))
        prev_close = bars[max(0,i-1)].close*TICK
        r.append(h-l)
        r_mean = sum(r)/len(r)
        cr = (h-l)/r_mean if r_mean > 0 else 1
        compression = float(cr < float(p["CompressionThreshold"]))
        true_range = max(h-l,abs(h-prev_close),abs(l-prev_close))
        n_atr = min(i+1,int(p["ATRLookback"]))
        atr = ((n_atr-1)*atr+true_range)/n_atr
        a_old = sum(a)/len(a) if a else atr
        v_old = sum(v)/len(v) if v else b.volume
        a.append(atr)
        v.append(b.volume)
        expansion = max(0,atr/a_old-1) if a_old > 0 else 0
        surge = max(0,b.volume/v_old-1) if v_old > 0 else 0
        previous_raw = raw_magnitude
        raw_magnitude = sqrt((compression**2+expansion**2+surge**2)/3)
        if len(m) == smooth:
            weighted_sum -= plain_sum
            plain_sum -= m[0]
        period = min(i+1,smooth)
        plain_sum += raw_magnitude
        weighted_sum += period*raw_magnitude
        previous_energy = energy
        energy = weighted_sum/(period*(period+1)/2)
        m.append(raw_magnitude)

        reference = bars[max(0,i-int(p["ROCPeriod"]))].close*TICK
        roc = 100*(c-reference)/reference if reference > 0 else 0
        roc = max(-1,min(1,roc))
        body.append(sign(c-o))
        obv += sign(c-prev_close)*b.volume
        ob.append(obv)
        raw_direction = (roc+sign(obv-sum(ob)/len(ob))+sum(body)/len(body))/3
        direction = raw_direction if i == 0 else alpha*raw_direction+(1-alpha)*direction
        regime.append(c)
        v_mean = sum(v)/len(v)
        relative_volume = b.volume/v_mean if v_mean > 0 else 1
        if (i < warmup or relative_volume <= 1 or energy <= float(p["MagnitudeThreshold"])
                or abs(direction) <= float(p["DirectionThreshold"])
                or (energy <= previous_energy and raw_magnitude <= previous_raw)):
            out.append(0)
            continue
        side = sign(direction)
        if p["EnableRegimeFilter"] and i >= lengths["RegimePeriod"]:
            gap = c-sum(regime)/len(regime)
            if gap == 0 or (gap > 0) != ((side == 1) == p["RegimeTrendFollow"]):
                out.append(0)
                continue
        out.append(2 if side == 1 else 1)
    return out


def serialize(trades):
    def date(stamp):
        return stamp.isoformat(" ",timespec="milliseconds")

    def price(value):
        return f"{value*TICK:.2f}".rstrip("0").rstrip(".")

    lines = []
    for i,t in enumerate(trades):
        fields = (str(i), '"NQ DEC26"', 'Long' if t.side == 1 else 'Short', str(t.quantity),
                  price(t.entry_price),price(t.exit_price),date(t.entry),date(t.exit),
                  f'"{t.entry_name}"', f'"{t.exit_name}"', f"{t.pnl:g}", "0", f"{abs(t.mae):g}",
                  f"{t.mfe:g}", f"{t.pnl/POINT_VALUE:g}", '"Backtest"')
        lines.append(",".join(fields)+"\r\n")
    return "".join(lines).encode("ascii")


def bar_report(t, title, bit, window_start, chosen):
    i, side = bit//2, 1 if bit%2 else -1
    b, nb = t.bars[i], t.bars[i+1]
    f = t.column
    raw,m,_,d = t.base
    print(f"{title}: {'long' if side == 1 else 'short'}, available from bar {window_start}")
    print(f"  Decision bar {i} {b.time}, OHLC "
          f"{tuple(x*TICK for x in (b.open,b.high,b.low,b.close))}, volume {b.volume}.")
    print(f"  Range ratio {f['range ratio'][i]:.9f}, prior ATR ratio {f['prior ATR ratio'][i]:.9f}, "
          f"inclusive/prior volume ratios {f['volume ratio'][i]:.9f}/{f['prior volume ratio'][i]:.9f}.")
    print(f"  ROC {f['ROC'][i]:.9f}%, OBV gap {f['OBV gap'][i]:.6f}, "
          f"body vote {f['body vote'][i]:.6f}, EMA direction {d[i]:.9f}, "
          f"contrarian SMA gap (points) {f['regime SMA'][i]*TICK:.6f}.")
    print(f"  Raw energy {raw[i-1]:.9f} -> {raw[i]:.9f}, WMA {m[i-1]:.9f} -> {m[i]:.9f}; "
          f"decision eligible {bool(chosen & (1<<bit))}.")
    quote = (b.close-side*OFFSET[side])*TICK
    print(f"  Fill bar {i+1} {nb.time}, high {nb.high*TICK:.2f}, low {nb.low*TICK:.2f}, quote {quote:.2f}.")


def summarize(t):
    panel = read_panel(t.oracle_run.name)
    source_check(panel)
    raw,m,_,_ = t.base
    momentum = [a or b for a,b in zip(rising(raw),rising(m))]
    proposed = t.eligible(energy=t.energy(m,momentum))
    direct = mask(source_formula(t.bars,panel)) & t.mechanical
    actual, independent = t.replay(proposed), t.replay(direct)
    assert actual == independent
    delta = proposed ^ direct

    base = t.replay(t.eligible())
    assert [trade_key(tx) for tx in base] == [trade_key(tx) for tx in t.native]
    base_bytes = serialize(base)
    native_raw = (t.native_run / "trades.csv").read_bytes()
    oracle = (t.oracle_run / "trades.csv").read_bytes()
    revised_bytes = serialize(actual)
    (HERE/f"{t.label}_predicted_trades.csv").write_bytes(revised_bytes)
    old_shared = {trade_key(x) for x in base} & t.ref
    new_shared = {trade_key(x) for x in actual} & t.ref
    assert old_shared <= new_shared

    base_summary, new = t.summary(t.eligible()), t.summary(proposed)
    prefix = new[6]
    raw_prefix = 0
    for old_row,new_row in zip(oracle.splitlines(keepends=True),revised_bytes.splitlines(keepends=True)):
        if old_row != new_row:
            break
        raw_prefix += 1
    print(f"{t.label}: {base_summary} -> {new}")
    print(f"  Source transcription executable-side differences {delta.bit_count()}, identical trade replay."
          f" Round 2 locally serialized bytes equal native: {base_bytes == native_raw}.")
    print(f"  Oracle bytes equal proposed: {oracle == revised_bytes}. Byte-exact opening rows: {raw_prefix}. "
          f"Shared retained {len(old_shared)}; gained {len(new_shared-old_shared)}.")
    e, x = t.index[actual[-1].entry], t.index[actual[-1].exit]
    print(f"  Final entry {t.bars[e].time}, final exit {t.bars[x].time}, "
          f"net USD {sum(r.pnl for r in actual):g}.")

    p = t.conditional(proposed)
    silent = alternate_origins = 0
    with (HERE/f"{t.label}_conditional.csv").open("w",newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("trade_index","side","earliest_submit","keyed_submit","keyed_fill",
                         "prediction_submit","prediction_fill","prediction_side","prediction_price",
                         "status","keyed_volume_ratio","keyed_raw_energy","keyed_prior_raw_energy",
                         "keyed_smoothed_energy","keyed_prior_smoothed_energy","keyed_direction"))
        for tx, (_,target,start), proposed_bit in zip(t.trades,t.windows,p):
            i = target//2
            first = max(start,WARMUP)
            silent += sum(not (t.mechanical & (3 << (2*j))) for j in range(first,i))
            origins = entry_origins(t.bars,i+1,tx,improve=False,clamp_to_bar=True)
            alternate_origins += any(start <= j < i and j not in t.ends for j in origins)
            prediction = ("","","","")
            status = "no fill by target"
            if proposed_bit is not None:
                j = proposed_bit//2
                direction = 1 if proposed_bit%2 else -1
                price = t.fill(j,direction)
                prediction = t.bars[j].time, t.bars[j+1].time, direction, price*TICK
                status = "exact" if proposed_bit == target else "other fill"
            writer.writerow((tx.n,tx.side,t.bars[start].time,t.bars[i].time,tx.entry,
                             *prediction,status,t.column["volume ratio"][i],raw[i],raw[i-1],
                             m[i],m[i-1],t.base[3][i]))
    print(f"  Flat pre-target bars with no executable side: {silent}. "
          f"Keyed executions with an older panel-lifetime quote explanation: {alternate_origins}.")
    print(f"First divergent row {prefix} (zero-based).")
    bar_report(t,"Keyed placement",t.windows[prefix][1],t.windows[prefix][2],proposed)
    first_alt = actual[prefix]
    bit = 2*(t.index[first_alt.entry]-1)+(first_alt.side == 1)
    bar_report(t,"Candidate placement",bit,t.windows[prefix][2],proposed)
    print(f"  Conditioned prediction at this row: {p[prefix]}; "
          f"the targeted bar/side bit is {t.windows[prefix][1]}.")
    print()


if __name__ == "__main__":
    assert "energy <= smoothMagnitude[prior] && magnitude[0] <= magnitude[prior]" in SOURCE.read_text()
    for spec in RUN_INFO:
        summarize(Track(*spec))
