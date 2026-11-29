"""Minute bars exported from the box (BarDump): load once, cache as parquet; session-day helpers. Times are US Central."""
import os
import numpy as np
import pandas as pd

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"
FILES = {"NQ": "NQ_Minute1_20190101.csv", "ES": "ES_Minute1_20190101.csv", "MNQ": "MNQ_Minute1_20190505.csv", "MES": "MES_Minute1_20211130.csv"}
TICK = 0.25
TICK_VALUE = {"NQ": 5.0, "MNQ": 0.5, "ES": 12.5, "MES": 1.25}


def load(root):
    pq = os.path.join(S, "opt/bars", root + "_m1.parquet")
    if os.path.exists(pq):
        return pd.read_parquet(pq)
    df = pd.read_csv(os.path.join(S, "opt/bars", FILES[root]), usecols=["time", "open", "high", "low", "close", "volume"])
    df["time"] = pd.to_datetime(df["time"])
    # session day: the CME session that ends at 16:00 CT (bars stamped after 17:00 belong to the next day)
    df["day"] = (df["time"] + pd.Timedelta(hours=7)).dt.normalize()
    df["hm"] = df["time"].dt.hour * 100 + df["time"].dt.minute
    try:
        df.to_parquet(pq)
    except Exception as e:
        print("parquet cache not written:", e)
    return df


def daily(root):
    df = load(root)
    g = df.groupby("day")
    d = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(),
                      "volume": g["volume"].sum(), "bars": g["close"].size()})
    rth = df[(df["hm"] > 830) & (df["hm"] <= 1500)].groupby("day")
    d["rth_high"] = rth["high"].max(); d["rth_low"] = rth["low"].min(); d["rth_volume"] = rth["volume"].sum()
    d["range_ticks"] = (d["high"] - d["low"]) / TICK
    d["rth_range_ticks"] = (d["rth_high"] - d["rth_low"]) / TICK
    return d
