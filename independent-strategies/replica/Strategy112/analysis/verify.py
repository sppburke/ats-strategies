"""Verify the approved panel defaults and the independently transcribed C# rule."""
from collections import deque
import json
from math import sqrt
import re

from features import added_directions, added_magnitudes, avg, build, directions, ema, final_directions, final_magnitudes, later_directions, later_magnitudes, magnitudes
from market import HERE, PRIMARY, SECONDARY, CLOSE, STOP, TARGET, Bar, load_bars, load_trades, entry_origins, limit_fill, replay_exit, session_ends
from replay import Reading, make_signals, simulate

SOURCE = HERE.parent / "Strategy112Indep.cs"
SCORES = HERE / "entry_scores.json"
PANEL_PREFIX = "Strategy112_LICPropertyGridEditorPDEX_"
ANALYZER_PREFIXES = (
    "BarsPeriodPropertyGridEditorPDEX_PDEX_",
    "NinjaScriptBasePropertyGridEditorPDEX_",
    "StrategyBasePropertyGridEditorPDEX_",
)
ANALYZER_FIELDS = {
    "textBox", "PART_editor", "MarketDataType", "Value", "From", "To",
    "TradingHoursInstance", "IsStableSession", "IncludeCommission", "BacktestCommissionTemplate",
    "MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution", "IsFillLimitOnTouch",
    "Slippage", "EntriesPerDirection", "EntryHandling", "IsExitOnSessionCloseStrategy",
    "SetOrderQuantity", "TimeInForce",
}
PROPERTY_PATTERN = re.compile(r"^\s*\"([A-Za-z0-9_]+)\"\s*:\s*")
SOURCE_PROPERTY = re.compile(r'\[NinjaScriptProperty\]\s*(?:\[Range\([^\n]*\)\]\s*)?'
                             r'\[Display\(Name = "([A-Za-z0-9]+)"[^\n]*\)\]\s*'
                             r'public (int|double|bool) ([A-Za-z0-9]+) \{ get; set; \}')


def ui_settings(run):
    """Retain and interpret only whitelisted non-sensitive field types."""
    panel, settings = {}, {}
    with (run / "meta.json").open() as fobj:
        for line in fobj:
            match = PROPERTY_PATTERN.match(line)
            if match is None:
                continue
            field = match[1]
            if any(part in field.lower() for part in ("licen","key","fp")):
                continue
            if field.startswith(PANEL_PREFIX):
                panel[field.removeprefix(PANEL_PREFIX)] = json.loads(line[match.end():].strip().rstrip(","))
                continue
            short_name = field
            for prefix in ANALYZER_PREFIXES:
                if field.startswith(prefix):
                    short_name = field.removeprefix(prefix)
                    break
            if short_name in ANALYZER_FIELDS:
                settings[short_name] = json.loads(line[match.end():].strip().rstrip(","))
    return panel, settings


def panel_check():
    source = SOURCE.read_text()
    panel, doc = ui_settings(PRIMARY)
    other_panel, key = ui_settings(SECONDARY)
    assert panel == other_panel and len(panel) == 39
    exposed = {prop: (label,kind) for label,kind,prop in SOURCE_PROPERTY.findall(source)}
    assert set(panel) == set(exposed)
    values = {}
    for prop, expected in panel.items():
        label, kind = exposed[prop]
        assert prop == label
        literal = re.search(rf"^\s*{prop}\s*=\s*([\d.]+|true|false);\s*$", source, re.M)[1]
        values[prop] = int(literal) if kind == "int" else float(literal) if kind == "double" else literal == "true"
        assert values[prop] == (float(expected) if isinstance(expected,str) else expected), prop
    for name in ("MaximumBarsLookBack","BarsRequiredToTrade","OrderFillResolution","IsFillLimitOnTouch",
                 "Slippage","EntriesPerDirection","EntryHandling","IsExitOnSessionCloseStrategy","TimeInForce"):
        match = re.search(rf"^\s*{name}\s*=\s*(\w+(?:\.\w+)?);",source,re.M)
        expected = doc[name] if isinstance(doc[name],str) else str(doc[name]).lower()
        assert match and match[1].split(".")[-1] == expected, name
    assert 'Calculate = Calculate.OnBarClose;' in source
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert 'public class Strategy112Indep : Strategy' in source and 'Name = "Strategy112Indep";' in source
    assert 'Exit on session close' in source and all(n in source for n in ('PolarLong','PolarShort'))
    print(f"{len(exposed)}/39 NinjaScriptProperty names and defaults match both panels")
    print("Primary/secondary non-panel differences",
          {k:(doc[k],key[k]) for k in sorted(ANALYZER_FIELDS) if doc[k]!=key[k]})
    print("Nine captured SetDefaults plus Calculate.OnBarClose checked in source")
    return values, doc, key


def source_formula(bars, p, bars_required):
    """Direct rolling windows for the formula in the C# class, computed in price units."""
    ranges = deque(maxlen=p["CompressionLookback"])
    coils = deque(maxlen=p["StateSmoothBars"])
    atr_history = deque(maxlen=p["ATRAvgLookback"])
    volume = deque(maxlen=p["VolumeLookback"])
    obv_history = deque(maxlen=p["OBVSmaPeriod"])
    d_values = deque(maxlen=p["StateSmoothBars"])
    smoothed_m = 0
    atr = obv = 0
    alpha = 2/(p["StateSmoothBars"]+1)
    ready = max(p[k] for k in ("CompressionLookback","ATRLookback","ATRAvgLookback",
                                "VolumeLookback","ROCPeriod","OBVSmaPeriod",
                                "BarStructureLookback","StateSmoothBars")) + bars_required
    signals = []
    for i,b in enumerate(bars):
        pc = bars[max(0,i-1)].close
        current_range = (b.high-b.low)*0.25
        ranges.append(current_range)
        range_mean = sum(ranges)/len(ranges)
        r = current_range/range_mean if range_mean>0 else 1
        c = min(1,p["CompressionThreshold"]/r) if r>0 else 1
        coil = max(coils) if coils else c
        coils.append(c)
        tr = max(current_range,abs(b.high-pc)*0.25,abs(b.low-pc)*0.25)
        count = min(p["ATRLookback"],i+1)
        atr = ((count-1)*atr+tr)/count
        atr_history.append(atr)
        avg_atr = sum(atr_history)/len(atr_history)
        volume.append(b.volume)
        vol_avg = sum(volume)/len(volume)
        relative_volume = b.volume/vol_avg if vol_avg>0 else 1
        m = coil*(atr/avg_atr if avg_atr>0 else 1)*max(0,relative_volume-1)
        smoothed_m = m if i==0 else alpha*m+(1-alpha)*smoothed_m
        denominator = atr*sqrt(p["ROCPeriod"])
        raw_roc = (b.close-bars[max(0,i-p["ROCPeriod"])].close)*0.25/denominator if denominator>0 else 0
        roc = max(-1,min(1,raw_roc))
        obv += b.volume*((b.close>pc)-(b.close<pc))
        obv_history.append(obv)
        avg_obv = sum(obv_history)/len(obv_history)
        flow = (obv>avg_obv)-(obv<avg_obv)
        lookback = bars[max(0,i+1-p["BarStructureLookback"]):i+1]
        span = max(x.high for x in lookback)-min(x.low for x in lookback)
        structure = (b.close-lookback[0].close)/span if span>0 else 0
        d_values.append((roc+flow+structure)/3)
        d = sum(d_values)/len(d_values)
        chosen = 0
        if i>=ready and relative_volume>1 and smoothed_m>p["MagnitudeThreshold"] and abs(d)>p["DirectionThreshold"]:
            side = 1 if d>0 else -1
            if i<p["RegimePeriod"]:
                chosen = side
            else:
                seed = bars[i+1-p["RegimePeriod"]:i+1]
                balance = b.close-sum(x.close for x in seed)/len(seed)
                if balance*side<0:
                    chosen = side
        signals.append(chosen)
    return signals


def boundary_checks(bars, trades):
    the_bar = Bar(bars[0].time, 102, 104, 100, 103, 100)
    assert limit_fill(the_bar,1,100,improve=False) is None
    assert limit_fill(the_bar,1,101,improve=False) == 101
    assert limit_fill(the_bar,-1,104,improve=False) is None
    assert limit_fill(the_bar,-1,103,improve=False) == 103
    assert limit_fill(the_bar,-1,101,improve=False) == 101

    # Known same-bar long, capped short stop, target and session market exit.
    idx = {b.time:i for i,b in enumerate(bars)}
    for n, name in ((1,STOP),(9,STOP),(32,TARGET),(71,CLOSE)):
        t = trades[n]
        assert t.exit_name == name
        e = idx[t.entry]
        assert entry_origins(bars,e,t,improve=False,lifetime=1) == [e-1]
        result = replay_exit(bars,session_ends(bars),e,t.side,t.entry_price)
        assert result == (idx[t.exit],name,t.exit_price)
    print("Boundary fixtures passed: strict long/short limits, marketable limit price, same-bar bracket, capped stop, target and session exit")


def main():
    p, doc, _ = panel_check()
    bars = load_bars()
    trades = load_trades(PRIMARY)
    chosen = Reading(**json.loads(SCORES.read_text())["chosen"])
    f = build(bars)
    magnitude = [v for b in (magnitudes,added_magnitudes,later_magnitudes,final_magnitudes) for _,v in b(f)]
    direction = [v for b in (directions,added_directions,later_directions,final_directions) for _,v in b(f)]
    m,c = chosen.magnitude,chosen.direction
    smooth = {("m",m,"sma"):avg(magnitude[m],p["StateSmoothBars"]),
              ("m",m,"ema"):ema(magnitude[m],p["StateSmoothBars"]),
              ("d",c,"sma"):avg(direction[c],p["StateSmoothBars"])}
    reference = make_signals(chosen,f,magnitude,direction,smooth)
    independent = source_formula(bars,p,int(doc["BarsRequiredToTrade"]))
    assert reference == independent, [i for i,(a,b) in enumerate(zip(reference,independent)) if a!=b][:12]
    print(f"C# signal formula transcribed separately and agrees on {len(reference):,}/{len(reference):,} bars")
    result = simulate(bars,session_ends(bars),independent,chosen)
    assert len(result) == 88 and result[-1].exit == trades[-1].exit and result[-1].exit_name == CLOSE
    boundary_checks(bars,trades)
    print("Verification uses Python and source checks. Native compilation and backtest remain pending.")


if __name__ == "__main__":
    main()
