"""Direct brokerage accounts on precomputed, single-session trade paths."""

from dataclasses import dataclass
from math import floor, isfinite

import numpy as np
from numba import njit


@dataclass(frozen=True)
class DirectAccountConfig:
    """Fees and margin default to the instrument. Cash defaults to full notional."""

    opening_capital: float = 50_000.0
    risk_frac_per_trade: float = 0.01
    max_units: int = 100
    allow_short: bool = True
    account_type: str = "margin"
    tax_rate: float = 0.30
    max_drawdown_frac: float = 0.25
    fee_per_unit_rt: float | None = None
    fee_bps_notional_rt: float | None = None
    margin_per_unit: float | None = None
    margin_notional_frac: float | None = None

    def __post_init__(self):
        if self.account_type not in ("margin", "cash"):
            raise ValueError("account_type must be 'margin' or 'cash'")
        if self.account_type == "cash" and self.allow_short:
            raise ValueError("cash accounts require allow_short=False")
        if self.account_type == "cash" and self.margin_notional_frac is not None and not (
                isfinite(self.margin_notional_frac) and self.margin_notional_frac >= 1.0):
            raise ValueError("cash accounts require full notional margin (margin_notional_frac >= 1.0)")
        if not (isfinite(self.opening_capital) and self.opening_capital > 0):
            raise ValueError("opening_capital must be positive")
        if not (isfinite(self.risk_frac_per_trade) and 0 < self.risk_frac_per_trade <= 1):
            raise ValueError("risk_frac_per_trade must be in (0, 1]")
        if not isinstance(self.max_units, (int, np.integer)) or self.max_units < 1:
            raise ValueError("max_units must be a positive integer")
        if not (0 <= self.tax_rate <= 1 and 0 < self.max_drawdown_frac <= 1):
            raise ValueError("Invalid tax or drawdown fraction")
        for opt in (self.fee_per_unit_rt, self.fee_bps_notional_rt, self.margin_per_unit, self.margin_notional_frac):
            if opt is not None and not (isfinite(opt) and opt >= 0):
                raise ValueError("Fee and margin overrides must be finite and nonnegative")


DIRECT_ACCOUNT_COLUMNS = ("net_after_tax", "ending_equity", "tax_escrow", "max_drawdown",
                          "ruined", "trades", "worst_outlay")


@njit(cache=True)
def simulate_direct_account_batch(session_seqs, eo, E, trade_paths, point_value, opening_capital,
                                  risk_frac, max_units, allow_short, tax_rate, max_dd_frac,
                                  margin_per_unit, margin_notional_frac, fee_per_unit_rt,
                                  fee_bps_notional_rt):
    """Run independent accounts in DIRECT_ACCOUNT_COLUMNS order on validated paths."""
    out = np.empty((len(session_seqs), len(DIRECT_ACCOUNT_COLUMNS)))
    for b, seq in enumerate(session_seqs):
        equity = peak = low = opening_capital
        max_drawdown = 0.0
        trades = 0
        ruined = equity <= 0
        for day in seq:
            if ruined:
                break
            free_at = 0.0
            for k in range(eo[day], eo[day + 1]):
                path = trade_paths[k]
                if E[k, 1] < free_at or not path[0] or (not allow_short and E[k, 3] < 0):
                    continue
                risk = path[6] * point_value
                if risk <= 0:
                    continue
                entry_px, exit_px = abs(path[2]), abs(path[3])
                margin = max(margin_per_unit, margin_notional_frac * entry_px * point_value)
                r_scale = (E[k, 9] / 10000.0) if E.shape[1] >= 10 else 1.0
                q_risk = equity * (risk_frac * r_scale) / risk
                qty = min(max_units, floor(q_risk * (1.0 + 1e-12) + 1e-12))
                if margin > 0:
                    q_margin = equity / margin
                    qty = min(qty, floor(q_margin * (1.0 + 1e-12) + 1e-12))
                if qty < 1:
                    continue

                notional = (entry_px + exit_px) * point_value * qty
                fees = qty * fee_per_unit_rt + notional * (fee_bps_notional_rt / 20_000.0)
                equity += path[4] * point_value * qty - fees
                trades += 1
                free_at = path[1]
                peak, low = max(peak, equity), min(low, equity)
                drawdown = peak - equity
                max_drawdown = max(max_drawdown, drawdown)
                if equity <= 0 or drawdown / peak + 1e-12 >= max_dd_frac:
                    ruined = True
                    break

        profit = equity - opening_capital
        escrow = tax_rate * max(0.0, profit)
        out[b] = (profit - escrow, equity - escrow, escrow, max_drawdown,
                  1.0 if ruined else 0.0, float(trades), max(0.0, opening_capital - low))
    return out


def simulate_direct_account(session_seqs, eo, E, trade_paths, session_end, instrument,
                            config=DirectAccountConfig()):
    """Simulate one horizon per row, escrowing tax once on its positive net profit."""
    session_seqs, eo, session_end = map(np.asarray, (session_seqs, eo, session_end))
    E = np.asarray(E, dtype=np.float64)
    trade_paths = np.asarray(trade_paths, dtype=np.float64)
    if E.ndim != 2 or E.shape[1] not in (7, 10) or trade_paths.shape != (len(E), 8):
        raise ValueError("Expected E (n, 7|10) and aligned trade_paths (n, 8)")
    if (session_end.ndim != 1 or eo.shape != (len(session_end) + 1,) or eo.dtype.kind not in "iu"
            or eo[0] != 0 or eo[-1] != len(E) or np.any(eo[1:] < eo[:-1])):
        raise ValueError("Invalid session ends or event offsets")
    if (session_seqs.ndim != 2 or session_seqs.dtype.kind not in "iu"
            or np.any(session_seqs < 0) or np.any(session_seqs >= len(session_end))):
        raise ValueError("Expected a 2D array of in-bounds session indices")
    eo = eo.astype(np.int64, copy=False)
    days = np.repeat(np.arange(len(session_end)), np.diff(eo))
    if np.any(E[:, 0] != days):
        raise ValueError("Event days must match session offsets")

    filled = trade_paths[:, 0] != 0
    end = session_end[days[filled]]
    decision, scheduled = E[filled, 1], E[filled, 6]
    actual = trade_paths[filled, 1]
    deadline = np.where(scheduled == 0, end, scheduled)
    if not ((decision >= 1) & (decision < deadline) & (decision < actual) & (actual <= end) & (deadline <= end)).all():
        raise ValueError("No overnight positions. Filled trades must exit by session_end")

    def resolve(name):
        value = getattr(config, name)
        return getattr(instrument, name) if value is None else value

    margin_frac = config.margin_notional_frac
    if margin_frac is None:
        margin_frac = 1.0 if config.account_type == "cash" else instrument.margin_notional_frac
    return simulate_direct_account_batch(
        session_seqs.astype(np.int64, copy=False), eo, E, trade_paths, instrument.point_value,
        config.opening_capital, config.risk_frac_per_trade, config.max_units, config.allow_short,
        config.tax_rate, config.max_drawdown_frac, resolve("margin_per_unit"), margin_frac,
        resolve("fee_per_unit_rt"), resolve("fee_bps_notional_rt"))
