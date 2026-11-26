"""Load public feed data and allowlisted panel values."""

import csv
import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date, datetime, time
from pathlib import Path
from typing import Optional

from market import DATA, load_trades

PROBES = DATA / "probes819"
RECORDED = DATA / "oracles_vol"
PANEL_TYPES = {
    "EnableTimeFilter": bool, "StartTime": int, "EndTime": int,
    "FlattenAtWindowEnd": bool, "Quantity": int, "Direction": str,
    "InitialStopTicks": int, "TrailTriggerTicks": int, "TrailDistanceTicks": int,
    "ForcePeriod": int, "MacdFast": int, "MacdSlow": int, "MacdSignal": int,
    "AdxPeriod": int, "AdxThreshold": float, "RequireOppositeDelta": bool,
    "BarsRequiredToTrade": int, "IsExitOnSessionCloseStrategy": bool,
}
NAME = re.compile(r'^\s*"([^"]+)"\s*:')
EXCLUDED = re.compile(r"licen|key|fp", re.I)


@dataclass(frozen=True)
class Config:
    EnableTimeFilter: bool = True
    StartTime: int = 213000
    EndTime: int = 13000
    FlattenAtWindowEnd: bool = True
    Quantity: int = 1
    Direction: str = "Both"
    InitialStopTicks: int = 200
    TrailTriggerTicks: int = 200
    TrailDistanceTicks: int = 200
    ForcePeriod: int = 14
    MacdFast: int = 12
    MacdSlow: int = 26
    MacdSignal: int = 9
    AdxPeriod: int = 14
    AdxThreshold: float = 30
    RequireOppositeDelta: bool = True
    BarsRequiredToTrade: int = 40
    IsExitOnSessionCloseStrategy: bool = True

    def inside(self, clock):
        if not self.EnableTimeFilter or self.StartTime == self.EndTime:
            return True
        if self.StartTime < self.EndTime:
            return self.StartTime <= clock < self.EndTime
        return clock >= self.StartTime or clock < self.EndTime


@dataclass
class Run:
    name: str
    series: str
    start: date
    end: date
    config: Optional[Config]
    trades: list
    path: Path
    panel: dict
    trade_file: bool
    status: str


def panel_readback(path):
    """Decode only named scalar fields. Skip restricted field names first."""
    actual = False
    panel = {}
    dates = {}
    reported_count = None
    status = None
    with path.open() as handle:
        for line in handle:
            name = NAME.match(line)
            if not name or EXCLUDED.search(name[1]):
                continue
            field = name[1]
            if field == "settings_actual":
                actual = True
                continue
            if field in ("run_seconds", "dump_files", "trades_dumped"):
                actual = False
            if field in ("from", "to") and field not in dates:
                dates[field] = datetime.strptime(
                    json.loads(line[name.end():].strip().rstrip(",")), "%m/%d/%Y").date()
            if field == "status":
                status = json.loads(line[name.end():].strip().rstrip(","))
            if field == "trades_dumped":
                count = json.loads(line[name.end():].strip().rstrip(","))
                reported_count = int(count)
            if "PDEX_" in field and actual:
                field = field.rsplit("PDEX_", 1)[-1]
                if field in PANEL_TYPES:
                    value = json.loads(line[name.end():].strip().rstrip(","))
                    if PANEL_TYPES[field] is bool:
                        assert isinstance(value, bool)
                    panel[field] = PANEL_TYPES[field](value)
    return panel, dates, reported_count, status


def load_runs():
    runs = []
    for path in sorted(PROBES.glob("*_131_*/meta.json")) + sorted(RECORDED.glob("*131*/meta.json")):
        folder = path.parent
        name = folder.name
        panel, dates, count, status = panel_readback(path)
        missing = set(PANEL_TYPES) - set(panel)
        assert not missing or status == "error", (name, missing)
        trade_path = folder / "trades.csv"
        trades = load_trades(trade_path) if trade_path.is_file() else []
        assert count is None or count == len(trades), (name, count, len(trades))
        series = "OFV5" if "OFV5" in name or name.startswith("vol_") else "M5"
        runs.append(Run(name, series, dates["from"], dates["to"], Config(**panel) if status in ("ok", "no_trades") else None, trades,
                        trade_path, panel, trade_path.is_file(), status))
    return runs


def compare_exports(runs):
    by_name = {r.name: r.path for r in runs}
    originals = DATA.parents[1] / "2026-11-17/runs"
    pairs = [
        ("pr819_131_M5_1926_base", "ofctl_K131_M5_1926"),
        ("pr819_131_M5_2526_base", "ofctl_K131_M5_2526"),
        ("pr819_131_OFV5_2526_base", "vol_K131_2526"),
        ("pr819_131_M5_1926_base", originals / "doc_Strategy131_Enhanced_LIC/trades.csv"),
        ("pr819_131_M5_2526_base", originals / "key_Strategy131_Enhanced_LIC_key/trades.csv"),
        ("pr819_131_M5_1926_base", "pr819_131_M5_1926_noflat"),
        ("pr819_131_M5_2526_notime_nodelta", "pr819_131_M5_1926_long"),
        ("pr819_131_M5_2526_notime_nodelta", "pr819_131_M5_1926_short"),
    ]
    provenance = DATA.parent / "_provenance/results"
    for r in runs:
        if r.path.parent.parent == RECORDED:
            pairs.append((r.name, provenance / r.name / "trades.csv"))
    results = []
    for a, b in pairs:
        p, q = by_name[a], by_name[b] if isinstance(b, str) else b
        first, second = p.read_bytes(), q.read_bytes()
        results.append({"first": str(p), "second": str(q), "byte_equal": first == second,
                        "first_sha256": hashlib.sha256(first).hexdigest(),
                        "second_sha256": hashlib.sha256(second).hexdigest()})
    return results


def clock(stamp):
    return stamp.hour * 10000 + stamp.minute * 100 + stamp.second
