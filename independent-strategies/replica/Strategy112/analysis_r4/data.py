"""Read the captured panel, trades, and native bars. Use no fields outside the allowlist."""
import os
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import json

from market import Bar, Trade, load_trades, session_ends, ticks

ROOT = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication"))
PROBES = ROOT / "_data/probes819"
RECORDED = ROOT.parent / "2026-11-17/runs"
RECORDS = {
    "S90": "doc_Strategy_112_LIC_108v2",
    "M2": "key_Strategy_112_LIC_108v2_key",
}
DUMPS = {"S90": "NQ_Second90_20260812.csv", "M2": "NQ_Minute2_20251102.csv"}
FIELD = re.compile(rb'^( +)"([^"]+)":\s*')
STRATEGY = "Strategy112_LICPropertyGridEditorPDEX_"
ANALYZER = (
    "NinjaScriptBasePropertyGridEditorPDEX_",
    "StrategyBasePropertyGridEditorPDEX_",
    "BarsPeriodPropertyGridEditorPDEX_PDEX_",
)
ANALYZER_FIELDS = {
    "From", "To", "BarsRequiredToTrade", "Slippage", "IsFillLimitOnTouch",
    "IsExitOnSessionCloseStrategy", "Value", "OrderFillResolution", "IncludeCommission",
}


def read_panel(directory):
    settings, analyzer, status = {}, {}, None
    in_panel = False
    with (directory / "meta.json").open("rb") as stream:
        for line in stream:
            match = FIELD.match(line)
            if not match:
                continue
            indent, raw_name = match.groups()
            if any(v in raw_name.lower() for v in (b"licen", b"key", b"fp")):
                continue
            name = raw_name.decode("ascii")
            if len(indent) == 1:
                in_panel = name == "settings_actual"
                if name == "status":
                    status = json.loads(line[match.end():].strip().rstrip(b","))
            if not in_panel or len(indent) != 2:
                continue
            if name.startswith(STRATEGY):
                settings[name[len(STRATEGY):]] = json.loads(line[match.end():].strip().rstrip(b","))
            else:
                for prefix in ANALYZER:
                    if name.startswith(prefix) and name[len(prefix):] in ANALYZER_FIELDS:
                        analyzer[name[len(prefix):]] = json.loads(line[match.end():].strip().rstrip(b","))
    return settings, analyzer, status


@dataclass
class History:
    bars: list
    ends: set
    at: dict


@dataclass
class Run:
    name: str
    frame: str
    variant: str
    path: Path
    panel: dict
    analyzer: dict
    status: str
    trades: list
    history: History

    def p(self, name):
        value = self.panel[name]
        if isinstance(value, bool):
            return value
        return float(value) if "." in value else int(value)

    def warmup(self):
        periods = ("CompressionLookback", "ATRLookback", "ATRAvgLookback", "VolumeLookback",
                   "ROCPeriod", "OBVSmaPeriod", "BarStructureLookback", "StateSmoothBars")
        return max(self.p(n) for n in periods) + int(self.analyzer["BarsRequiredToTrade"])

    def market(self):
        return self.p("LongLimitOffsetTicks") == self.p("ShortLimitOffsetTicks") == 0


def read_bars(frame):
    path = ROOT / "_data/bardump" / DUMPS[frame]
    with path.open(newline="") as file:
        bars = [Bar(datetime.fromisoformat(r["time"]), *(ticks(r[n]) for n in ("open", "high", "low", "close")),
                    int(r["volume"])) for r in csv.DictReader(file)]
    return History(bars, session_ends(bars), {b.time: i for i, b in enumerate(bars)})


def load():
    histories = {f: read_bars(f) for f in DUMPS}
    runs = {}
    for path in sorted(PROBES.glob("pr819*_112_*")):
        _, _, frame, variant = path.name.split("_", 3)
        panel, analyzer, status = read_panel(path)
        trades = load_trades(path) if status == "ok" else []
        if status == "ok":
            assert len(panel) == 39, path
        elif status != "error":
            raise ValueError(path)
        runs[frame, variant] = Run(path.name, frame, variant, path, panel, analyzer,
                                   status, trades, histories[frame])
    for frame, name in RECORDS.items():
        path = RECORDED / name
        panel, analyzer, status = read_panel(path)
        assert len(panel) == 39 and status == "ok", path
        runs[frame, "recorded"] = Run(name, frame, "recorded", path, panel, analyzer, status,
                                     load_trades(path), histories[frame])
    return runs
