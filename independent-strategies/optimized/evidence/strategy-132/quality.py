"""Replay minutes against NinjaTrader's historical minute bars: per session (17:00-16:00) the minutes recorded, and the share whose close and volume are equal."""
import sys, numpy as np, pandas as pd, json
S="<study folder>/opt"
sys.path.insert(0,S+"/k132/study"); import sim132 as Z
out={}
for root in ("NQ","ES","MNQ","MES"):
    x=Z.load(root,S+"/k132/study/red_box")
    m=pd.read_parquet(f"{S}/bars/{root}_m1.parquet",columns=["time","close","volume"]).set_index("time")
    y=pd.DataFrame({"c":x.c.values,"v":x.v.values},index=x.index+pd.Timedelta(minutes=1)); y=y.join(m,how="left")
    has=y.close.notna(); y["ec"]=(np.round(y.close/0.25)==y.c); y["ev"]=y.volume==y.v
    d=(y.index+pd.Timedelta(hours=7)-pd.Timedelta(minutes=1)).normalize()
    g=pd.DataFrame({"n":y.groupby(d).size(),"in_bars":has.groupby(d).sum(),"close_equal":y.ec[has].groupby(d[has]).mean(),"vol_equal":y.ev[has].groupby(d[has]).mean()})
    bad=g[(g.in_bars>0)&((g.close_equal<0.98)|(g.vol_equal<0.9))]
    print(root,"sessions",len(g),g.index[0].date(),g.index[-1].date(),"with bars",int((g.in_bars>0).sum()),"median close equal %.4f vol equal %.4f"%(g.close_equal.median(),g.vol_equal.median()),"short (<700):",[(str(i.date()),int(n)) for i,n in g.n.items() if n<700]); print(bad.to_string() if len(bad) else "   all days fine")
    out[root]={str(i.date()):[int(r.n),float(r.close_equal) if r.in_bars else None] for i,r in g.iterrows()}
json.dump(out,open(S+"/k132/study/quality.json","w"),indent=1)
