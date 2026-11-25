#!/usr/bin/env python3
"""Render standalone A and B NinjaScript sources with a shared measured rule."""
from pathlib import Path

from data210 import RUN_NAMES, panel

HERE = Path(__file__).resolve().parent.parent
HEADER = '''// Strategy210{variant}Indep - independent NinjaTrader 8 source for ATS 210{variant} ({edition}).
// Specification sources (published or Analyzer-visible; no build internals were opened):
//   content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md
//   lines 92, 110-134, 160-169: close-to-close velocity, Reynolds flow, follow the flow,
//   NQ one-minute bars; the published comparison figure lists the bracket multiples.
//   Audit panel defaults and Analyzer settings from the 2026-11-17 Strategy210{variant} runs.
//   Signal and fill conventions measured against the keyed trades with local NQ bars.
// See Strategy210Indep.md and FINDINGS.md for the evidence, scores and unresolved behavior.
// LaminarRe and TurbulentRe remain visible for panel parity. The default-window data
// did not identify their effect. Entries use the measured flow-activity band.
'''
USINGS = '''using System;
{extra}using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript.Indicators;'''
BODY = '''namespace NinjaTrader.NinjaScript.Strategies
{{
    public class Strategy210{variant}Indep : Strategy
    {{
        private const int AtrPeriod = 14;
        private const string LongSignal = "NS_FlowLong";
        private const string ShortSignal = "NS_FlowShort";
        private const string FlowBreak = "NS_FlowBreak";
        private ATR atr;
        private DateTime currentDate;
        private int entriesSubmittedToday;
        private double realizedAtStart;
        private double stopTicks;
        private double targetTicks;
        private int flowExitSignalBar;
        private bool flowExitWasLong;
        private double flowExitStop;
        private double flowExitTarget;
{calendar_field}
        protected override void OnStateChange()
        {{
            if (State == State.SetDefaults)
            {{
                Name = "Strategy210{variant}Indep";
                Description = "Independent ATS 210{variant} flow replay candidate for a US Central platform clock.";
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = {entries};
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 0;
                StartBehavior = StartBehavior.WaitUntilFlat;
                SetOrderQuantity = SetOrderQuantity.Strategy;
                DefaultQuantity = 1;
                TimeInForce = TimeInForce.Gtc;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 40;
                IsInstantiatedOnEachOptimizationIteration = true;

{defaults}
            }}
            else if (State == State.Configure)
            {{
                IncludeTradeHistoryInBacktest = true;
            }}
            else if (State == State.DataLoaded)
            {{
                atr = ATR(AtrPeriod);
                currentDate = DateTime.MinValue;
                entriesSubmittedToday = 0;
                realizedAtStart = 0;
                flowExitSignalBar = -2;
{calendar_init}            }}
        }}

        protected override void OnBarUpdate()
        {{
            if (BarsInProgress != 0 || CurrentBar < Math.Max(Window, BarsRequiredToTrade))
                return;

            DateTime time = Time[0];
            double cumulative = SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit;
            if (time.Date != currentDate)
            {{
                currentDate = time.Date;
                entriesSubmittedToday = 0;
                realizedAtStart = cumulative;
            }}

            double displacement = Close[0] - Close[Window];
{reverse}            MarketPosition position = Position.MarketPosition;
            if ((position == MarketPosition.Long && displacement < 0)
                || (position == MarketPosition.Short && displacement > 0))
            {{
                SubmitFlowBreak(position == MarketPosition.Long);
                return;
            }}

            if ({size_guard} || displacement == 0)
                return;
            if (State == State.Historical && Bars.IsLastBarOfSession)
                return;
            int hhmmss = ToTime(time);
            if (hhmmss < StartTime || hhmmss > EndTime || entriesSubmittedToday >= MaxTradesPerDay
                || cumulative - realizedAtStart <= -DailyLossLimit{calendar_guard})
                return;

            double signalAtr = atr[0];
            if (signalAtr <= 0)
                return;
            double path = 0;
            for (int barsAgo = 0; barsAgo < Window; barsAgo++)
                path += Math.Abs(Close[barsAgo] - Close[barsAgo + 1]);
            double flowAtr = path / (Window * signalAtr);
            if (flowAtr < MinFlowAtr || flowAtr > MaxFlowAtr)
                return;

            // The attempt uses a daily slot even if a competing target suppresses it.
            entriesSubmittedToday++;
            if (position == MarketPosition.Flat && TargetCompetesOnExitBar())
                return;

            string signal = displacement > 0 ? LongSignal : ShortSignal;
{bracket}            if (displacement > 0)
                EnterLong(1, signal);
            else
                EnterShort(1, signal);
        }}

        private void SubmitFlowBreak(bool goingLong)
        {{
            if (State == State.Historical && Position.Quantity == 1)
            {{
                flowExitSignalBar = CurrentBar;
                flowExitWasLong = goingLong;
                int side = goingLong ? 1 : -1;
                flowExitStop = Position.AveragePrice - side * stopTicks * TickSize;
                flowExitTarget = Position.AveragePrice + side * targetTicks * TickSize;
            }}
            if (goingLong)
                ExitLong(FlowBreak, LongSignal);
            else
                ExitShort(FlowBreak, ShortSignal);
        }}

        private bool TargetCompetesOnExitBar()
        {{
            if (State != State.Historical || CurrentBar != flowExitSignalBar + 1)
                return false;

            // Test the previous bracket against this bar's Standard fill path.
            // A market exit wins. This test only governs immediate re-entry.
            if (flowExitWasLong)
                return Open[0] > flowExitStop
                    && (Open[0] > flowExitTarget || (Low[0] > flowExitStop && High[0] > flowExitTarget));
            return Open[0] < flowExitStop
                && (Open[0] < flowExitTarget || (High[0] < flowExitStop && Low[0] < flowExitTarget));
        }}

{properties}
    }}
}}
'''
BRACKET_LINES = (
    'stopTicks = Math.Max(1, Math.Round(StopAtrMult * signalAtr / TickSize, MidpointRounding.AwayFromZero));',
    'targetTicks = Math.Max(1, Math.Round(TargetAtrMult * signalAtr / TickSize, MidpointRounding.AwayFromZero));',
    'SetStopLoss(signal, CalculationMode.Ticks, stopTicks, false);',
    'SetProfitTarget(signal, CalculationMode.Ticks, targetTicks);',
)
KEYS = ('Window', 'LaminarRe', 'TurbulentRe', 'MinFlowAtr', 'MaxFlowAtr', 'StopAtrMult', 'TargetAtrMult',
        'DailyLossLimit', 'MaxTradesPerDay', 'StartTime', 'EndTime', 'MaxPyramidContracts', 'ReverseSignals', 'CalendarCells')
INTEGER = frozenset(('Window', 'LaminarRe', 'TurbulentRe', 'MaxTradesPerDay', 'StartTime', 'EndTime', 'MaxPyramidContracts'))
REYNOLDS_DESC = 'Retained from the audited panel. Its effect is undetermined from the default runs.'
OPTION_DESC = {
    'MaxPyramidContracts': 'Total position cap. Settings above the audited default of one use the independent add rule.',
    'ReverseSignals': 'Reverse the measured directional signal. The audited default is false.',
    'CalendarCells': 'Independent syntax: comma-separated weekday and Central hour, such as Monday:09,Tuesday:10.',
}


def properties(config):
    result = []
    for order, name in enumerate(k for k in KEYS if k in config):
        description = REYNOLDS_DESC if name in ('LaminarRe', 'TurbulentRe') else OPTION_DESC.get(name)
        display = f'Name = "{name}", GroupName = "Parameters", Order = {order}'
        if description:
            display += f', Description = "{description}"'
        parts = ['        [NinjaScriptProperty]']
        if name in INTEGER:
            if name in ('StartTime', 'EndTime'):
                parts.append('        [Range(0, 235959)]')
            elif name in ('LaminarRe', 'TurbulentRe'):
                parts.append('        [Range(0, int.MaxValue)]')
            else:
                parts.append('        [Range(1, int.MaxValue)]')
        elif name not in ('ReverseSignals', 'CalendarCells'):
            parts.append('        [Range(0.0, double.MaxValue)]')
        kind = 'int' if name in INTEGER else {'ReverseSignals': 'bool', 'CalendarCells': 'string'}.get(name, 'double')
        parts.extend((f'        [Display({display})]', f'        public {kind} {name} {{ get; set; }}'))
        result.append('\n'.join(parts))
    return '\n\n'.join(result)


def literal(value):
    if isinstance(value, bool):
        return str(value).lower()
    return 'string.Empty' if value == '' else value


def render(variant, edition, run):
    config = panel(run)
    has_adds = variant == 'B'
    extra = 'using System.Collections.Generic;\nusing System.Globalization;\n' if has_adds else ''
    references = USINGS.format(extra=extra)
    bracket_lines = ''.join((' ' * (16 if has_adds else 12)) + line + '\n' for line in BRACKET_LINES)
    if has_adds:
        bracket_lines = '            if (position == MarketPosition.Flat)\n            {\n' + bracket_lines + '            }\n'
    code = BODY.format(
        variant=variant,
        entries=config['EntriesPerDirection'],
        calendar_field='        private HashSet<string> activeCalendarCells;\n' if has_adds else '',
        defaults='\n'.join(f'                {name} = {literal(config[name])};' for name in KEYS if name in config),
        calendar_init=('                string[] cells = (CalendarCells ?? string.Empty).Split(\n'
                       "                    new[] { ',' }, StringSplitOptions.RemoveEmptyEntries);\n"
                       '                activeCalendarCells = new HashSet<string>(StringComparer.OrdinalIgnoreCase);\n'
                       '                foreach (string cell in cells)\n'
                       '                    activeCalendarCells.Add(cell.Trim());\n') if has_adds else '',
        reverse='            if (ReverseSignals)\n                displacement = -displacement;\n' if has_adds else '',
        size_guard='Position.Quantity >= MaxPyramidContracts' if has_adds else 'position != MarketPosition.Flat',
        calendar_guard=('\n                || (activeCalendarCells.Count != 0\n'
                        '                    && !activeCalendarCells.Contains(time.DayOfWeek + ":" + time.ToString("HH", CultureInfo.InvariantCulture)))')
                        if has_adds else '',
        bracket=bracket_lines,
        properties=properties(config),
    )
    return HEADER.format(variant=variant, edition=edition) + '\n' + references + '\n\n' + code


if __name__ == '__main__':
    for variant, edition, run in zip(('A', 'B'), ('Robust', 'Ladder6'), RUN_NAMES):
        output = HERE / f'Strategy210{variant}Indep.cs'
        output.write_text(render(variant, edition, run))
        print(output.name, 'written')
