#!/usr/bin/env python3
"""Stage the authorized ThetaData context layers. Run once on the host in a build sandbox."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from harness import context, data, datasets


def _check_space() -> None:
    for path in (data.MARKET_DATA_HUB, data.STATE_ROOT):
        if shutil.disk_usage(path).free < 255 * 2**30:
            raise RuntimeError(f"{path}: less than 255 GiB free")


def _digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _read_year(path: Path, year: int, symbols: tuple[str, ...]) -> pd.DataFrame:
    minute = symbols == ("VIX",)
    clocks = ["timestamp"] if minute else ["created", "last_trade"]
    value = "price" if minute else "close"
    meta = data._read_parquet_metadata_exact(path)
    schema = meta.schema.to_arrow_schema()
    for clock in clocks:
        kind = schema.field(clock).type
        if not pa.types.is_timestamp(kind) or kind.tz is not None:
            raise ValueError(f"{path}: expected naive Eastern {clock}")
        column = meta.schema.names.index(clock)
        for i in range(meta.num_row_groups):
            group = meta.row_group(i)
            stat = group.column(column).statistics
            if (stat is None or not stat.has_min_max or stat.num_values != group.num_rows
                    or stat.min.year != year or stat.max.year != year):
                raise data.QuarantineError(f"{path}: cannot bound {clock} to {year}")

    # Read a single physical file, never a Hive partition with a second inferred symbol column.
    source = pq.ParquetFile(path, metadata=meta)
    if minute:
        frame = source.read(columns=["symbol", *clocks, value]).to_pandas()
        if not frame["symbol"].isin(symbols).all():
            raise ValueError(f"Unexpected symbol in {path}")
        frame = frame.drop(columns="symbol")
    else:
        groups = []
        column = meta.schema.names.index("symbol")
        for i in range(meta.num_row_groups):
            stat = meta.row_group(i).column(column).statistics
            if not stat or not stat.has_min_max or any(stat.min <= s <= stat.max for s in symbols):
                groups.append(i)
        frame = source.read_row_groups(groups, columns=["symbol", *clocks, value]).to_pandas()
        frame = frame[frame["symbol"].isin(symbols)].copy()
        day = frame["last_trade"].dt.normalize()
        # ThetaData generates these reports from 17:15 ET. Actual creation can be hours later.
        if not ((day == frame["created"].dt.normalize()) & (frame["last_trade"] <= frame["created"])
                & (frame["created"] >= day + pd.Timedelta(hours=17, minutes=15))).all():
            raise ValueError(f"{path}: cannot establish same-day report publication after the last trade")
        frame["source_date"] = day
    frame[value] = frame[value].where(np.isfinite(frame[value]) & (frame[value] > 0))
    return frame


def _daily(reports: pd.DataFrame) -> pd.DataFrame:
    cal = data.load_calendar("us_equities_nyse")
    days = pd.bdate_range(cal.first_date, data.TRAIN_CUTOFF[0], freq="C", holidays=sorted(cal.full_holidays))
    # Insert missing sessions before differencing, so a gap never produces a multi-day return.
    closes = reports.pivot(index="source_date", columns="symbol", values="close").reindex(
        index=days, columns=(*context.HUB_STOCKS, *context.HUB_INDICES)
    )
    stocks = closes[list(context.HUB_STOCKS)]
    returns = np.log(stocks / stocks.shift())
    out = pd.DataFrame(index=days[:-1])
    out["date"] = days[1:].strftime("%Y-%m-%d")
    out["prior_hub_eod_date"] = days[:-1].strftime("%Y-%m-%d")
    out["available_et"] = days[1:] + pd.Timedelta(minutes=cal.open_minute_of_day())
    for symbol in context.HUB_STOCKS:
        out[f"ret_{symbol.lower()}"] = returns[symbol]
    for a, b in context.HUB_SPREADS:
        out[f"spread_{a.lower()}_{b.lower()}"] = returns[a] - returns[b]
    for symbol in context.HUB_INDICES:
        out[f"eod_{symbol.lower()}"] = closes[symbol]
        out[f"diff_{symbol.lower()}"] = closes[symbol].diff()
    return out.reset_index(drop=True)


def _layers(receipt: dict) -> dict[str, pd.DataFrame]:
    config = json.loads((data.ROOT / "configs/datasets.json").read_text())
    minutes, reports = [], []
    for key, symbols in (("vix_1m", ("VIX",)), ("index_eod_all", context.HUB_INDICES),
                         ("stock_eod", context.HUB_STOCKS)):
        template = config["datasets"][key]["path"]
        for year in range(2019, int(data.TRAIN_CUTOFF[0][:4]) + 1):
            rel = Path(template.format(year=year)).relative_to(config["hub_root"])
            path = data.MARKET_DATA_HUB / rel
            frame = _read_year(path, year, symbols)
            receipt["sources"][str(rel)] = _digest(path)
            (minutes if key == "vix_1m" else reports).append(frame)
    vix = pd.concat(minutes, ignore_index=True).sort_values("timestamp")
    vix.insert(0, "date", vix["timestamp"].dt.strftime("%Y-%m-%d"))
    return {"vix_1m": vix, context.HUB_DAILY: _daily(pd.concat(reports, ignore_index=True))}


def _coverage(frame: pd.DataFrame, name: str) -> dict:
    coverage = {}
    for field in context.MINUTE_CONTEXT_SPECS[name][-1]:
        dates = frame.loc[np.isfinite(frame[field]), "date"]
        coverage[field] = {"finite": len(dates), "first": dates.iloc[0] if len(dates) else None,
                           "last": dates.iloc[-1] if len(dates) else None}
    return coverage


def _install(files: list[tuple[Path, Path]], tmp: Path) -> None:
    # Readers verify manifests. Preserve the previous verified set on a failed replacement, too.
    with ExitStack() as undo:
        for i, (source, dest) in enumerate(files):
            for directory in reversed(dest.parents):
                if not directory.exists():
                    directory.mkdir()
                    undo.callback(directory.rmdir)
            if dest.exists():
                old = tmp / f"old-{i}"
                os.link(dest, old)
                undo.callback(os.replace, old, dest)
            else:
                undo.callback(dest.unlink, missing_ok=True)
            os.replace(source, dest)
        undo.pop_all()


def build() -> dict:
    data.research_horizon(dev_train=False)
    if data.STATE_ROOT.resolve().is_relative_to(data.ROOT.parent):
        raise ValueError("Set HARNESS_STATE outside the checkout")
    _check_space()
    receipt = {
        "builder_sha256": _digest(Path(__file__)),
        "datasets_sha256": _digest(data.ROOT / "configs/datasets.json"),
        "calendar_sha256": _digest(data.ROOT / "configs/calendars/us_equities_nyse.json"),
        "config": {"timezone": "America/New_York", "vix_shift_minutes": 0, "first_daily_m": 931,
                   "stocks": list(context.HUB_STOCKS), "indices": list(context.HUB_INDICES),
                   "spreads": [list(pair) for pair in context.HUB_SPREADS]},
        "sources": {}, "outputs": {},
    }
    layers = _layers(receipt)
    root = data.STATE_ROOT / "data"
    files, manifests = [], []
    with TemporaryDirectory(dir=data.STATE_ROOT) as stage:
        for train, first in ((True, True), (True, False), (False, False)):
            folder = datasets.context_dir(dev_train=train, pass1_only=first)
            if folder.is_symlink() or folder.parent.is_symlink() or root.is_symlink():
                raise ValueError(f"Invalid symlinked context directory: {folder}")
            existing = datasets.verified_context_hashes(dev_train=train, pass1_only=first) if folder.exists() else {}
            allowed = data.research_horizon(dev_train=train, pass1_only=first)
            tmp = Path(stage) / folder.relative_to(root)
            for name, frame in layers.items():
                horizon = datasets.context_horizon(name, allowed)
                output = tmp / f"{name}.parquet"
                subset = frame[frame["date"] <= horizon[0]]
                context.check_hub_clock(subset, name)
                digest = data._write_parquet_atomic(subset, output)
                context.check_context_bounds(output, horizon)
                existing[output.name] = digest
                files.append((output, folder / output.name))
                receipt["outputs"][str((folder / output.name).relative_to(root))] = {
                    "sha256": digest, "cutoff": horizon[0], "rows": len(subset),
                    "coverage": _coverage(subset, name),
                }
            manifest = tmp / "MANIFEST.sha256"
            data._publish_manifest(manifest, [f"{v}  {k}" for k, v in existing.items()])
            manifests.append((manifest, folder / manifest.name))
        report = Path(stage) / "hub_context_extras.json"
        report.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n")
        _check_space()
        _install(files + manifests + [(report, root / report.name)], Path(stage))
    return receipt


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    build()
    print(data.STATE_ROOT / "data/hub_context_extras.json")
