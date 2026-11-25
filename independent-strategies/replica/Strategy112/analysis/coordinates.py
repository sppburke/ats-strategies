"""Report which textbook readings can hold at the recovered submission bars."""
from features import avg, build, directions, magnitudes, sign, COMP_THRESHOLD, DIR_THRESHOLD, MAG_THRESHOLD, REGIME, SMOOTH
from market import load_bars, load_trades, PRIMARY


def main():
    bars = load_bars()
    trades = load_trades(PRIMARY)
    idx = {b.time:i for i,b in enumerate(bars)}
    signals = [(idx[t.entry]-1,t.side) for t in trades]
    f = build(bars)
    for key,v in f.items():
        vs = [v[i] for i,s in signals]
        sv = sorted(vs)
        print(f"{key}: min/p25/median/p75/max " + "/".join(f"{sv[len(sv)*j//4 if j<4 else -1]:.3f}" for j in range(5)) +
              f" positive={sum(x>0 for x in vs)} >=1={sum(x>=1 for x in vs)} agreement={sum(sign(v[i])==s for i,s in signals)}")
    for nm, p in [
        ("compression cutoff", lambda i,s:f["comp"][i] < COMP_THRESHOLD),
        ("ATR ratio > 1", lambda i,s:f["atr"][i]>1),
        ("volume ratio > 1", lambda i,s:f["volume"][i]>1),
        ("directional ROC change", lambda i,s:s*(f["roc"][i]-f["roc"][i-1])>0),
        ("positive absolute ROC change", lambda i,s:abs(f["roc"][i])>abs(f["roc"][i-1])),
        ("positive signed ROC change", lambda i,s:f["roc"][i]>f["roc"][i-1]),
        ("positive ATR ratio change", lambda i,s:f["atr"][i]>f["atr"][i-1]),
        ("contrarian SMA, ready only",lambda i,s:i<REGIME or f["sma"][i]==s),
        ("contrarian EMA, ready only",lambda i,s:i<REGIME or f["ema"][i]==s),
        ("contrarian lookback, ready only",lambda i,s:i<REGIME or f["lookback"][i]==s),
        ("contrarian SMA, partial start",lambda i,s:f["sma"][i]==s),
        ("contrarian EMA, partial start",lambda i,s:f["ema"][i]==s),
        ("contrarian lookback, partial start",lambda i,s:f["lookback"][i]==s),
        ("trend SMA, ready only",lambda i,s:i<REGIME or f["sma"][i]==-s),
        ("trend EMA, ready only",lambda i,s:i<REGIME or f["ema"][i]==-s),
        ("trend lookback, ready only",lambda i,s:i<REGIME or f["lookback"][i]==-s),
    ]:
        print(f"{nm}: {sum(p(i,s) for i,s in signals)}/{len(signals)}")
    print("\nMagnitude only (raw or its causal 5-bar SMA, and positive change from preceding bar)")
    for name,v in magnitudes(f):
        for smoothed, vals in [("raw",v),("SMA",avg(v,SMOOTH))]:
            print(name, smoothed, "pass/rise/both",
                  sum(vals[i]>MAG_THRESHOLD for i,s in signals),
                  sum(vals[i]>vals[i-1] for i,s in signals),
                  sum(vals[i]>MAG_THRESHOLD and vals[i]>vals[i-1] for i,s in signals))
    print("\nDirection only (raw or its causal 5-bar SMA)")
    for name,v in directions(f):
        print(name, "raw/smooth",
              sum(s*v[i]>DIR_THRESHOLD for i,s in signals),
              sum(s*x[i]>DIR_THRESHOLD for x in [avg(v,SMOOTH)] for i,s in signals))
    print("\nPer-source-bar diagnostics")
    print("row   i   side  range  atr-ratio volume-ratio  roc%   rocATR   obv/vol body rel-body bar-loc regime(SMA/EMA/lag)")
    for t,(i,s) in zip(trades,signals):
        print(f"{t.n:2} {i:5} {s:+} " + " ".join(f"{f[k][i]:7.3f}" for k in
             ("comp","atr","volume","roc","roc_atr","obv_vol","structure_vote","structure_body","structure_location"))+
             " ".join(f" {f[k][i]:+}" for k in ("sma","ema","lookback")))


if __name__ == "__main__":
    main()
