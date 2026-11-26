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
PANEL_FIELDS = set("""
CompressionLookback CompressionThreshold ATRLookback ATRAvgLookback VolumeLookback
ROCPeriod OBVSmaPeriod BarStructureLookback MagnitudeThreshold DirectionThreshold
AdaptiveEnabled AdaptiveWindow AdaptiveMinWinRate EnableRotation RotationWindow
ErrorCorrectionMode ErrorBufferSize StateSmoothBars EnableLongs EnableShorts LongStopTicks
ShortStopTicks LongLimitOffsetTicks ShortLimitOffsetTicks LongCancelBars ShortCancelBars
MaxHoldMinutes BreakevenMinutes Contracts MaxDailyTrades ProfitTargetTicks BreakevenAtMFETicks
CooldownBarsAfterLoss EnableSessionFilter SessionStartHour SessionEndHour EnableRegimeFilter
RegimePeriod RegimeTrendFollow
""".split())


def read_capture(directory):
    settings, analyzer, status = {}, {}, None
    requested, mismatch, count = {}, None, None
    section = None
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
                section = name
                if name == "status":
                    status = json.loads(line[match.end():].strip().rstrip(b","))
                elif name == "param_mismatch":
                    mismatch = []
                elif name == "trades_dumped":
                    count = int(line[match.end():].strip().rstrip(b","))
            if len(indent) != 2:
                continue
            if section == "param_mismatch":
                mismatch.append(name)
            if section == "params" and name in PANEL_FIELDS:
                requested[name] = json.loads(line[match.end():].strip().rstrip(b","))
            if section != "settings_actual":
                continue
            if name.startswith(STRATEGY) and name[len(STRATEGY):] in PANEL_FIELDS:
                settings[name[len(STRATEGY):]] = json.loads(line[match.end():].strip().rstrip(b","))
            else:
                for prefix in ANALYZER:
                    if name.startswith(prefix) and name[len(prefix):] in ANALYZER_FIELDS:
                        analyzer[name[len(prefix):]] = json.loads(line[match.end():].strip().rstrip(b","))
    return settings, analyzer, status, requested, (mismatch, count)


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
    requested: dict
    mismatch: list | None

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
        panel, analyzer, status, requested, (mismatch, count) = read_capture(path)
        if mismatch is None:
            raise ValueError(f"Missing probe mismatch check: {path.name}")
        trades = []
        if status in ("ok", "no_trades") and not mismatch:
            assert panel.keys() == PANEL_FIELDS, path
            if status == "ok":
                trades = load_trades(path)
            assert len(trades) == count, path
        elif status == "error" or mismatch:
            status = "parameter_refused" if mismatch else "error"
        else:
            raise ValueError(path)
        runs[frame, variant] = Run(path.name, frame, variant, path, panel, analyzer,
                                   status, trades, histories[frame], requested, mismatch)
    for frame, name in RECORDS.items():
        path = RECORDED / name
        panel, analyzer, status, requested, (mismatch, count) = read_capture(path)
        assert panel.keys() == PANEL_FIELDS and status == "ok", path
        assert not mismatch
        trades = load_trades(path)
        assert len(trades) == count
        runs[frame, "recorded"] = Run(name, frame, "recorded", path, panel, analyzer, status,
                                     trades, histories[frame], requested, mismatch)
    return runs
