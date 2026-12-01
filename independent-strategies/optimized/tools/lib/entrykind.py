"""Classes whose entries are resting limit orders (2026-12-01, found by review b05): the cost model prices their entries as limit orders, as the grids' logs already count them, and not as market orders.
89 and 89_Enhanced are not among them: their limits lie at the other side of the market (a buy at the ask plus an offset), so they take. Nothing changes for any other class.
Since 02:45 (found by review b11) also the exits of 48a and 48d: they leave with ExitLongLimit/ExitShortLimit without a name, which NinjaTrader lists as "Sell", "Buy to cover" and, when the
opposite limit entry turns the position, "Close position"."""
import numpy as np

import multi

LIMIT = {"oStrategy108", "oStrategy108v2AEnh", "oStrategy108v2BEnh", "oStrategy48a", "oStrategy48d", "oStrategy36", "oStrategy71Equities", "oStrategy103TheDog", "oStrategy105TheCat"}
EXITS = {t: {"Sell": "limit", "Buy to cover": "limit", "Close position": "limit"} for t in ("oStrategy48a", "oStrategy48d")}



def exit_kinds(run_id, names):
    """Order types of a run's exits: by the names, and for the classes of EXITS by the class's own names (also used by the worked-order replay)."""
    import capacity
    kinds, own = capacity.exit_kind(names), EXITS.get(multi.tag_of(run_id))
    return kinds if own is None else np.array([own.get(str(n), k) for n, k in zip(names, kinds)], dtype=str)


def install():
    import capacity
    if getattr(capacity.Trades, "_entry_kind_installed", False):
        return
    old, kinds = capacity.Trades.__init__, capacity.exit_kind

    def init(self, run_id, *a, **kw):
        tag = multi.tag_of(run_id)
        if "entry_kind" not in kw and len(a) < 7 and tag in LIMIT:
            kw["entry_kind"] = "limit"
        own = EXITS.get(tag)
        if own is None:
            return old(self, run_id, *a, **kw)
        capacity.exit_kind = lambda names: np.array([own.get(str(n), k) for n, k in zip(names, kinds(names))], dtype=str)
        try:
            old(self, run_id, *a, **kw)
        finally:
            capacity.exit_kind = kinds
    capacity.Trades.__init__ = init
    capacity.Trades._entry_kind_installed = True
