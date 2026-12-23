"""Strict schema and numeric checks against both standalone callback drivers."""
from datetime import datetime
import json
import math
from pathlib import Path
import re
import sys

MARKER = "TELEMETRY_V1 "
COMMON = set("v event ts tradingDate bot build".split())
FIELDS = {
    "trade_complete": """slot side entrySignal qtyRequested qtyFilled fillCount entrySpanMs signalPrice
        avgEntryPrice entrySlipTicks exitReason expectedExitPrice avgExitPrice exitSlipTicks mfeTicks maeTicks
        grossUSD actualFeeUSD modeledFeeUSD netActualUSD netModeledUSD driftUSD holdSeconds yardstick
        roomBefore stopTicks targetTicks""",
    "signal_blocked": "slot side reason signalPrice yardstick room dayPnl intendedQty cappedQty barMinute",
    "session_eod": """yardstick roomStart roomEnd floorRel confirmedProfit modelProfit driftUSD dayPnl
        tradesCount blockedCount holdCount""",
    "safety_event": "kind detail",
}
CODES = {
    "slot": {"VORB", "VBreak2", "Night", "Drill"},
    "side": {"LONG", "SHORT"},
    "reason": set("""DrillOnly NightDisabled ShortenedSession ActiveContractFalse AbandonBelowRoom
        FloorCap DailyCap DailyLossCap MaxMicrosCap HoldActive EntryCutoff Reserved Unreconciled
        ProfitTarget SizingUnavailable BarGap""".split()),
    "exitReason": {"StopLoss", "ProfitTarget", "FPX", "SessionClose"},
    "kind": {"HOLD", "RECOVERY", "DISCONNECT", "RECONNECT", "MANUAL_SWITCH"},
    "detail": set("""CommissionUnverified ManualRecovery Connection Cash Execution Order SafetyFault EvidenceContention
        OwnershipLost ServiceDown ServiceRestored On Off""".split()),
}


def reject(token):
    raise ValueError("Invalid JSON constant or duplicate key")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        reject(None)
    return result


def decode(body, bot, build):
    assert body.startswith(MARKER) and body.count(MARKER) == 1
    assert not re.search(r'LTE|DEMO|account|secret|somebody|key|[/\\]|[a-f0-9]{32}', body, re.I)
    raw = body[len(MARKER):]
    assert raw.startswith('{') and raw.endswith('}') and raw.isascii() and raw.isprintable()
    obj = json.loads(raw, parse_constant=reject, object_pairs_hook=unique)
    assert obj["v"] == 1 and type(obj["v"]) is int and obj["bot"] == bot and obj["build"] == build
    datetime.strptime(obj["ts"], "%Y-%m-%dT%H:%M:%SZ")
    datetime.strptime(obj["tradingDate"], "%Y-%m-%d")
    fields = COMMON | set(FIELDS[obj["event"]].split())
    if "barMinute" in obj:
        assert obj["event"] == "signal_blocked" and obj["reason"] == "BarGap"
        assert type(obj["barMinute"]) is int and 0 <= obj["barMinute"] <= 1440
    else:
        fields.discard("barMinute")
    assert obj.keys() == fields
    if obj.get("reason") == "BarGap":
        assert obj["signalPrice"] is None and obj["intendedQty"] is None and obj["cappedQty"] == 0
    for key in obj.keys() - COMMON:
        value = obj[key]
        if key == "entrySignal":
            assert re.fullmatch(r"FP[LS][1-9][0-9]*", value)
        elif key in CODES:
            assert value in CODES[key]
        else:
            assert value is None or (type(value) in (int, float) and math.isfinite(value))
    return obj


def check(directory, bot, build):
    def read(name):
        rows = (directory / (name + ".log")).read_text().splitlines()
        result = []
        for row in rows:
            if name == "events":
                assert row.startswith(bot + " ")
                row = row[len(bot) + 1:]
            datetime.strptime(row[:23], "%Y-%m-%d %H:%M:%S.%f")
            body = row[24:]
            if name != "events":
                assert body.startswith(("waiting: " + MARKER, "signal skipped, " + MARKER))
                body = body[body.index(MARKER):]
            event = decode(body, bot, build)
            assert event["tradingDate"] == "2026-12-21"
            result.append({k: v for k, v in event.items() if k not in COMMON - {"event"}})
        return result

    events = read("events")
    assert {e["event"] for e in events} == FIELDS.keys()
    capped, trade, eod = read("multi")
    assert capped == dict(event="signal_blocked", slot="VORB", side="LONG", reason="MaxMicrosCap",
                          signalPrice=19999.75, yardstick=40, room=2000, dayPnl=0,
                          intendedQty=83 if build == "v49" else 7, cappedQty=2)
    assert trade == dict(event="trade_complete", slot="VORB", side="LONG", entrySignal="FPL1",
                         qtyRequested=2, qtyFilled=2, fillCount=2, entrySpanMs=45,
                         signalPrice=19999.75, avgEntryPrice=20000, entrySlipTicks=1,
                         exitReason="FPX", expectedExitPrice=20005.25, avgExitPrice=20005, exitSlipTicks=1,
                         mfeTicks=32, maeTicks=18, grossUSD=20, actualFeeUSD=2, modeledFeeUSD=4,
                         netActualUSD=18, netModeledUSD=16, driftUSD=2, holdSeconds=7200,
                         yardstick=40, roomBefore=2000, stopTicks=40, targetTicks=80)
    assert eod == dict(event="session_eod", yardstick=40, roomStart=2000, roomEnd=2016,
                       floorRel=-2000, confirmedProfit=18, modelProfit=16, driftUSD=2,
                       dayPnl=16, tradesCount=1, blockedCount=1, holdCount=0)
    _, short = read("short")
    assert short == dict(trade, side="SHORT", entrySignal="FPS1", qtyRequested=1, qtyFilled=1, fillCount=1,
                         entrySpanMs=0, signalPrice=19999.5, entrySlipTicks=-2, exitReason="StopLoss",
                         expectedExitPrice=20010, avgExitPrice=20010.25, mfeTicks=16, maeTicks=41,
                         grossUSD=-20.5, actualFeeUSD=1, modeledFeeUSD=2, netActualUSD=-21.5,
                         netModeledUSD=-22.5, driftUSD=1, holdSeconds=30)
    _, mixed = read("mixed")
    assert mixed["expectedExitPrice"] == 20010 and mixed["avgExitPrice"] == 20012.5
    assert mixed["exitSlipTicks"] == -10 and mixed["entrySlipTicks"] is None
    assert [(s["slot"], s["side"], s["reason"], s["signalPrice"], s["cappedQty"]) for s in read("signals")] == [
        ("VORB", "LONG", "ActiveContractFalse", 20000.25, 0),
        ("VORB", "LONG", "EntryCutoff", 20000.25, 0),
        ("VBreak2", "SHORT", "ShortenedSession", 20000.25, 0),
    ]
    assert [(s["kind"], s["detail"]) for s in read("safety") if s["event"] == "safety_event"] == [
        ("HOLD", "SafetyFault"), ("HOLD", "Execution"), ("RECOVERY", "OwnershipLost"),
        ("HOLD", "ManualRecovery"), ("MANUAL_SWITCH", "On"), ("MANUAL_SWITCH", "Off"),
        ("HOLD", "Connection"), ("DISCONNECT", "ServiceDown"), ("RECONNECT", "ServiceRestored"),
    ]
    first, second = [t for t in read("consecutive") if t["event"] == "trade_complete"]
    assert first["qtyRequested"] == 2 and first["qtyFilled"] == 1 and first["mfeTicks"] == 200
    assert second["slot"] == "VBreak2" and second["entrySignal"] == "FPL2" and second["fillCount"] == 1
    assert second["mfeTicks"] == (457 if build == "v49" else 64) and second["maeTicks"] == 0 and second["roomBefore"] == 2008
    assert second["exitReason"] == "ProfitTarget" and second["exitSlipTicks"] == 0
    fallback, = [t for t in read("fallback") if t["event"] == "trade_complete"]
    assert fallback["actualFeeUSD"] == .94 and fallback["driftUSD"] == 1.06
    assert fallback["exitSlipTicks"] is None and fallback["expectedExitPrice"] is None
    unknown = [e for e in events if e.get("actualFeeUSD") == -1]
    assert unknown and all(t["netActualUSD"] is None and t["driftUSD"] is None for t in unknown)
    if build == "v10":
        assert [(e["reason"], e["room"], e["dayPnl"], e["intendedQty"], e["cappedQty"])
                for e in read("funded_limits")] == [
            ("DailyCap", 2000, 300, 7, 0), ("DailyLossCap", 2000, -50, 7, 0), ("FloorCap", 100, 0, 1, 0),
        ]
    print(f"PASS {bot} strict JSON and privacy lines={len(events)} exact callback values for 4 event types")


if __name__ == "__main__":
    check(Path(sys.argv[1]), *sys.argv[2:])
