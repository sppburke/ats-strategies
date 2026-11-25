"""Verify the source defaults against the approved Analyzer panel fields."""
import json
import re

from market import HERE, PRIMARY, SECONDARY

SOURCE = HERE.parent / "Strategy112Indep.cs"
PANEL_PREFIX = "Strategy112_LICPropertyGridEditorPDEX_"
ANALYZER_PREFIXES = (
    "BarsPeriodPropertyGridEditorPDEX_PDEX_",
    "NinjaScriptBasePropertyGridEditorPDEX_",
    "StrategyBasePropertyGridEditorPDEX_",
)
ANALYZER_FIELDS = {
    "textBox", "PART_editor", "MarketDataType", "Value", "From", "To",
    "TradingHoursInstance", "IsStableSession", "IncludeCommission", "BacktestCommissionTemplate",
    "MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution", "IsFillLimitOnTouch",
    "Slippage", "EntriesPerDirection", "EntryHandling", "IsExitOnSessionCloseStrategy",
    "SetOrderQuantity", "TimeInForce",
}
PROPERTY_PATTERN = re.compile(r"^\s*\"([A-Za-z0-9_]+)\"\s*:\s*")
SOURCE_PROPERTY = re.compile(r'\[NinjaScriptProperty\]\s*(?:\[Range\([^\n]*\)\]\s*)?'
                             r'\[Display\(Name = "([A-Za-z0-9]+)"[^\n]*\)\]\s*'
                             r'public (int|double|bool) ([A-Za-z0-9]+) \{ get; set; \}')


def ui_settings(run):
    """Retain and interpret only whitelisted non-sensitive field types."""
    panel, settings = {}, {}
    with (run / "meta.json").open() as fobj:
        for line in fobj:
            match = PROPERTY_PATTERN.match(line)
            if match is None:
                continue
            field = match[1]
            if any(part in field.lower() for part in ("licen","key","fp")):
                continue
            if field.startswith(PANEL_PREFIX):
                panel[field.removeprefix(PANEL_PREFIX)] = json.loads(line[match.end():].strip().rstrip(","))
                continue
            short_name = field
            for prefix in ANALYZER_PREFIXES:
                if field.startswith(prefix):
                    short_name = field.removeprefix(prefix)
                    break
            if short_name in ANALYZER_FIELDS:
                settings[short_name] = json.loads(line[match.end():].strip().rstrip(","))
    return panel, settings


def panel_check():
    source = SOURCE.read_text()
    panel, doc = ui_settings(PRIMARY)
    other_panel, key = ui_settings(SECONDARY)
    assert panel == other_panel and len(panel) == 39
    exposed = {prop: (label,kind) for label,kind,prop in SOURCE_PROPERTY.findall(source)}
    assert set(panel) == set(exposed)
    values = {}
    for prop, expected in panel.items():
        label, kind = exposed[prop]
        assert prop == label
        literal = re.search(rf"^\s*{prop}\s*=\s*([\d.]+|true|false);\s*$", source, re.M)[1]
        values[prop] = int(literal) if kind == "int" else float(literal) if kind == "double" else literal == "true"
        assert values[prop] == (float(expected) if isinstance(expected,str) else expected), prop
    for name in ("MaximumBarsLookBack","BarsRequiredToTrade","OrderFillResolution","IsFillLimitOnTouch",
                 "Slippage","EntriesPerDirection","EntryHandling","IsExitOnSessionCloseStrategy","TimeInForce"):
        match = re.search(rf"^\s*{name}\s*=\s*(\w+(?:\.\w+)?);",source,re.M)
        expected = doc[name] if isinstance(doc[name],str) else str(doc[name]).lower()
        assert match and match[1].split(".")[-1] == expected, name
    assert 'Calculate = Calculate.OnBarClose;' in source
    assert 'namespace NinjaTrader.NinjaScript.Strategies' in source
    assert 'public class Strategy112Indep : Strategy' in source and 'Name = "Strategy112Indep";' in source
    assert 'Exit on session close' in source and all(n in source for n in ('PolarLong','PolarShort'))
    print(f"{len(exposed)}/39 NinjaScriptProperty names and defaults match both panels")
    print("Primary/secondary non-panel differences",
          {k:(doc[k],key[k]) for k in sorted(ANALYZER_FIELDS) if doc[k]!=key[k]})
    print("Nine captured SetDefaults plus Calculate.OnBarClose checked in source")
    return values, doc, key


