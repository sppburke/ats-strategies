"""Read the specified NT8 bars and trade exports, with no Analyzer metadata access."""
import csv
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2].parent
AUDIT = ROOT.parent / "2026-11-17/runs"
RESULTS = Path("/tmp/claude-1000/-mnt-data-ats-strategies/"
               "009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results")
BARS = ROOT / "_data/bardump"
FIT = "fit_Strategy3_Enhanced_LIC"
MARKETS = "6B 6E 6J CL ES GC HG NG NQ RTY SI YM ZB ZC ZN ZS ZW".split()
TICKS = {"6B": .0001, "6E": .00005, "6J": .0000005, "CL": .01, "ES": .25,
         "GC": .1, "HG": .0005, "NG": .001, "NQ": .25, "RTY": .1, "SI": .005,
         "YM": 1, "ZB": 1/32, "ZC": .25, "ZN": 1/64, "ZS": .25, "ZW": .25}
POINTS = {"6B": 62500, "6E": 125000, "6J": 12500000, "CL": 1000, "ES": 50,
          "GC": 100, "HG": 25000, "NG": 10000, "NQ": 20, "RTY": 50, "SI": 5000,
          "YM": 5, "ZB": 1000, "ZC": 50, "ZN": 1000, "ZS": 50, "ZW": 50}


@dataclass(frozen=True)
class Run:
    number: int
    market: str
    minutes: int
    oracle: Path

    @property
    def name(self):
        return f"rep_Strategy3EnhancedIndep_Min{self.minutes}_v3_{self.number}"

    @property
    def native(self):
        return RESULTS / self.name / "trades.csv"

    @property
    def bars(self):
        start = "20190102" if self.market == "ZW" else "20190101"
        return BARS / f"{self.market}_Minute{self.minutes}_{start}.csv"

    @property
    def label(self):
        return f"{self.market}{self.minutes}/{self.number}"


RUNS = [
    Run(0, "NQ", 88, AUDIT / "doc_Strategy3_Enhanced_LIC"),
    Run(1, "NQ", 30, RESULTS / "cmp_S3Enh_LIC_NQ30_key2"),
    Run(2, "NQ", 60, RESULTS / "cmp_S3Enh_LIC_NQ60_key2"),
    Run(3, "NQ", 88, AUDIT / "key_Strategy3_Enhanced_LIC_key"),
    Run(4, "NQ", 88, AUDIT / FIT),
] + [Run(i, market, 88, AUDIT / f"{FIT}__{market}")
     for i, market in enumerate(MARKETS, 5)]

STOP, TARGET, REVERSAL, SESSION = (
    "Stop loss", "Profit target", "Close position", "Exit on session close")


class Bar(NamedTuple):
    time: datetime
    open: float
    high: float
    low: float
    close: float


class Trade(NamedTuple):
    entry: datetime
    exit: datetime
    side: int
    price_in: float
    price_out: float
    reason: str
    pnl: float

    @property
    def decision(self):
        return self.entry, self.side

    @property
    def currency(self):
        return self._replace(pnl=round(self.pnl, 2))


def trades(path):
    with path.open(newline="") as handle:
        return [Trade(datetime.fromisoformat(row[6]), datetime.fromisoformat(row[7]),
                      1 if row[2] == "Long" else -1, float(row[4]), float(row[5]),
                      row[9], float(row[10])) for row in csv.reader(handle)]


def bars(path):
    with path.open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        return [Bar(datetime.fromisoformat(row[1]), *map(float, row[2:6])) for row in reader]


def difference(native, oracle):
    extra = Counter(trade.currency for trade in native) - Counter(trade.currency for trade in oracle)
    missing = Counter(trade.currency for trade in oracle) - Counter(trade.currency for trade in native)
    return extra, missing


def common_payload_differences(native_path, native, oracle_path, oracle):
    def payloads(path, rows):
        lines = path.read_bytes().splitlines(keepends=True)
        return {t.currency: line.split(b",", 1)[1] for t, line in zip(rows, lines)}

    left, right = payloads(native_path, native), payloads(oracle_path, oracle)
    return sum(left[row] != right[row] for row in left.keys() & right.keys())


def report():
    for run in RUNS:
        native, oracle = trades(run.native), trades(run.oracle / "trades.csv")
        exact = run.native.read_bytes() == (run.oracle / "trades.csv").read_bytes()
        extra, missing = difference(native, oracle)
        print(run.label, "byte-identical" if exact else "different",
              len(native), len(oracle), extra.total(), missing.total())
        if exact:
            continue
        payloads = common_payload_differences(run.native, native, run.oracle / "trades.csv", oracle)
        print(" common execution rows differing anywhere after index", payloads)
        all_bars = bars(run.bars)
        indices = {bar.time: i for i, bar in enumerate(all_bars)}
        stamp = min(t.entry for t in extra | missing)
        print(" first entry divergence", stamp, "bar", indices.get(stamp))
        print(" extras", Counter(t.reason for t in extra.elements()))
        print(" missing", Counter(t.reason for t in missing.elements()))
        print(" native exits", Counter(t.reason for t in native))
        print(" oracle exits", Counter(t.reason for t in oracle))
        n, o = (min((t.entry for t in delta), default=None) for delta in (extra, missing))
        print(" first native only", n, "first oracle only", o)
        print(" calendar around first trade differences")
        days = {stamp.date()}
        for label, rows in (("N", native), ("O", oracle)):
            for t in rows:
                if t.entry.date() in days:
                    print(label, t.entry, t.exit.time(), t.side, t.price_in, t.price_out,
                          t.reason, round(t.pnl, 2))
        for bar in all_bars[max(0, indices[stamp] - 7):indices[stamp] + 6]:
            print("bar", *bar)
        print()


if __name__ == "__main__":
    report()
