"""Classes whose entries are resting limit orders (2026-12-01, found by review b05): the cost model prices their entries as limit orders, as the grids' logs already count them, and not as market orders.
89 and 89_Enhanced are not among them: their limits lie at the other side of the market (a buy at the ask plus an offset), so they take. Nothing changes for any other class."""
import multi

LIMIT = {"oStrategy108", "oStrategy108v2AEnh", "oStrategy108v2BEnh", "oStrategy48a", "oStrategy48d", "oStrategy36", "oStrategy71Equities", "oStrategy103TheDog", "oStrategy105TheCat"}


def install():
    import capacity
    if getattr(capacity.Trades, "_entry_kind_installed", False):
        return
    old = capacity.Trades.__init__

    def init(self, run_id, *a, **kw):
        if "entry_kind" not in kw and len(a) < 7 and multi.tag_of(run_id) in LIMIT:
            kw["entry_kind"] = "limit"
        old(self, run_id, *a, **kw)
    capacity.Trades.__init__ = init
    capacity.Trades._entry_kind_installed = True
