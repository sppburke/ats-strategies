"""A fill stamped inside a minute is located in that minute, whatever the chart's period (2026-12-01)."""
import numpy as np, pandas as pd, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capacity
m = capacity.matrices("NQ")
day = pd.Timestamp("2025-12-05")
t = [pd.Timestamp("2025-12-05 09:55:30.250"), pd.Timestamp("2025-12-05 09:56:00")]
d = int(np.searchsorted(m["days"], np.datetime64("2025-12-05")))
px = [float(m["L"][d, int((16 * 60 + 55))]), float(m["O"][d, int(16 * 60 + 50)])]      # minute 16:55 of the session is the one that ends at 09:56 (17:00 + 16:56)
for per in (1, 11):
    di, k, ok = capacity.locate("NQ", pd.DatetimeIndex(t[:1]), px[:1], per, ["market"])
    assert k[0] == 16 * 60 + 55, (per, k)
print("inside-minute stamps ok")
