"""Exchange calendars and instrument terms, read from the pinned JSON under configs/.

Minutes count from the session open: the bar at minute `m` closes `m` minutes after it. No Numba here, because data.py
needs this module in the Databento interpreter too.
"""
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Literal
from zoneinfo import ZoneInfo

CONFIG_ROOT = Path(__file__).resolve().parents[2] / 'configs'


@dataclass(frozen=True, slots=True)
class CalendarSpec:
    """The session hours of one exchange, verified from first_date to last_date."""
    schema_version: str
    calendar_name: str
    description: str
    timezone: str
    session_open_hhmm: str
    overnight_session: bool                             # the session opens on the evening before its trading date
    regular_session_length_min: int
    first_date: str
    last_date: str
    full_holidays: frozenset[str]
    early_closes: dict[str, int]                        # trading date: minutes from the open to the early close

    def open_minute_of_day(self) -> int:
        hours, minutes = map(int, self.session_open_hhmm.split(':'))
        return hours * 60 + minutes

    def session_end(self, day: str) -> int:
        """Minutes from the open to the close of one trading date. A date without a session is an error."""
        if not self.first_date <= day <= self.last_date:
            raise ValueError(f'{day} is outside {self.calendar_name}, {self.first_date} to {self.last_date}')
        if day in self.full_holidays:
            raise ValueError(f'{day} is a full holiday in {self.calendar_name}')
        return self.early_closes.get(day, self.regular_session_length_min)

    def is_shortened(self, day: str) -> bool:
        return self.session_end(day) < self.regular_session_length_min

    def zoneinfo(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)


@dataclass(frozen=True, slots=True)
class InstrumentSpec:
    """Price terms and default costs of one instrument. A unit is one contract or one share."""
    schema_version: str
    effective_date: str
    symbol: str
    asset_class: Literal['futures', 'equities']
    calendar_name: str
    tick_size: float
    point_value: float                                  # dollars per unit when the price moves by 1.0
    fee_per_unit_rt: float                              # dollars per unit for the round trip
    fee_bps_notional_rt: float                          # basis points of notional for the round trip, half on each side
    stress_fee_per_unit_rt: float
    default_slippage_ticks: float
    margin_per_unit: float
    margin_notional_frac: float

    def __post_init__(self):
        # Phrased so that NaN fails every test.
        if self.asset_class not in ('futures', 'equities'):
            raise ValueError(f"{self.symbol}: asset_class must be 'futures' or 'equities', not {self.asset_class!r}")
        if not (self.tick_size > 0 and self.point_value > 0):
            raise ValueError(f'{self.symbol}: tick_size and point_value must be positive')
        costs = (self.fee_per_unit_rt, self.fee_bps_notional_rt, self.stress_fee_per_unit_rt,
                 self.default_slippage_ticks, self.margin_per_unit, self.margin_notional_frac)
        if not all(cost >= 0 for cost in costs):
            raise ValueError(f'{self.symbol}: fees, slippage and margins must not be negative')
        if self.stress_fee_per_unit_rt < self.fee_per_unit_rt:
            raise ValueError(f'{self.symbol}: stress_fee_per_unit_rt must be >= fee_per_unit_rt')
        if not float(self.default_slippage_ticks).is_integer():
            raise ValueError(f'{self.symbol}: default_slippage_ticks must be whole ticks')


def _config_path(folder: str, name: str | Path) -> Path:
    """A path ending in .json as it is, anything else as a short name under configs/<folder>."""
    path = Path(name)
    return path if path.suffix == '.json' else CONFIG_ROOT / folder / f'{name}.json'


def load_calendar(name: str | Path) -> CalendarSpec:
    """Load a calendar by short name, such as 'cme_equity_index', or by path."""
    fields = json.loads(_config_path('calendars', name).read_text(encoding='utf-8'))
    return CalendarSpec(**fields | {'full_holidays': frozenset(fields['full_holidays'])})


def load_instrument(symbol: str | Path) -> InstrumentSpec:
    """Load an instrument by symbol or by path. 'SPY' finds SPY_EQUITY.json as long as there is no SPY.json."""
    path, equity = (_config_path('instruments', name) for name in (symbol, f'{symbol}_EQUITY'))
    if equity.exists() and not path.exists():
        path = equity
    return InstrumentSpec(**json.loads(path.read_text(encoding='utf-8')))


def to_ticks(price: float, tick_size: float, *, allow_off_tick: bool = False) -> int:
    """The price in whole ticks. A price between ticks is an error unless allow_off_tick rounds it to the nearest."""
    ticks = round(price / tick_size)
    if not allow_off_tick and abs(price - ticks * tick_size) > 1e-6 * tick_size:
        raise ValueError(f'{price} is not a multiple of the {tick_size} tick')
    return ticks


def round_trip_fee(instrument: InstrumentSpec, entry_px: float, exit_px: float, qty: int, *,
                   fee_per_unit_rt: float | None = None, fee_bps_notional_rt: float | None = None) -> float:
    """Dollars to open and close `qty` units. The basis points cover both sides, so each side's notional pays half."""
    per_unit = instrument.fee_per_unit_rt if fee_per_unit_rt is None else fee_per_unit_rt
    bps = instrument.fee_bps_notional_rt if fee_bps_notional_rt is None else fee_bps_notional_rt
    notional = (abs(entry_px) + abs(exit_px)) * instrument.point_value * qty
    return qty * per_unit + notional * (bps / 20_000.0)
