"""Emit the NinjaScript property declarations from the fixed UI panel schema."""
GROUPS = (
    ('MACD', 'MACDFast:int MACDSlow:int MACDSmooth:int CrossoverBars:int UseMACDExit:bool'),
    ('Daily limits', 'UseDailyProfitTarget:bool DailyProfitTarget:positive UseDailyStopLoss:bool DailyStopLoss:positive UseMaxDailyTrades:bool MaxDailyTrades:int UseDrawdownLimit:bool MaxDrawdownPercent:percent'),
    ('ADX', 'ADXPeriod:int ADXThreshold:oscillator'),
    ('Momentum', 'RSSPeriod:int RSSSmooth:int RSSSignal:int DSPeriod:int DSUpperThreshold:oscillator DSLowerThreshold:oscillator'),
    ('Entry filters', 'UseADXFilter:bool UseDoubleStochFilter:bool RequireAllFilters:bool AllowLongs:bool AllowShorts:bool'),
    ('Session', 'UseSessionFilter:bool SessionStartTime:DateTime SessionEndTime:DateTime'),
    ('Week of month', 'UseWeekFilter:bool TradeWeek1:bool TradeWeek2:bool TradeWeek3:bool TradeWeek4:bool TradeWeek5:bool'),
    ('Protection', 'UseStopLoss:bool StopLossTicks:int UseTakeProfit:bool TakeProfitTicks:int UseTrailingStop:bool TrailActivationTicks:int TrailStepTicks:int'),
)
RANGES = {'int': '1, int.MaxValue', 'positive': '0.01, double.MaxValue',
          'percent': '0.01, 100.0', 'oscillator': '0.0, 100.0'}


def main():
    for group, fields in GROUPS:
        for i, field in enumerate(fields.split(), 1):
            name, kind = field.split(':')
            print('        [NinjaScriptProperty]')
            if kind in RANGES:
                print(f'        [Range({RANGES[kind]})]')
            if kind == 'DateTime':
                print('        [PropertyEditor("NinjaTrader.Gui.Tools.TimeEditorKey")]')
            print(f'        [Display(Name = "{name}", Order = {i}, GroupName = "{group}")]')
            print(f'        public {kind if kind in ("bool", "int", "DateTime") else "double"} {name} {{ get; set; }}')
            print()


if __name__ == '__main__':
    main()
