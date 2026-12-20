sealed partial class StrategyTests
{
    const string Version = "v47";
    const string Extra = "extra settings: DrillOnly=False, EnableNight=False, ProfitTarget=3000, AbandonBelowRoom=300, CashOnlyEntryPerMicro=0.5";

    static void SizingTests()
    {
        foreach (double turn in new[] { -1, 0, 1.88, 2, 2.90 })
            Test("Analyzer sizing " + turn, () => {
                var d = Start(40, turn, analyzer:true);
                d.Set("yardstick", 330.0);
                d.Signal(2, 1000, 1200);
                Check(d.ShareOpen == .30 && d.CostPerMicro == 2 && d.E.Quantity == 10, "room and quantity");
                Check(d.St == 396 && d.Tg == 604, "v46 stop and target ticks");
                Check(Near(d.E.Quantity * (d.St * d.TickSize * 2 + d.CostPerMicro), 2000), "modeled room");
            });
        Test("live sizing 2.90", () => {
            var d = Start(40, 2.90, analyzer:false);
            d.Set("yardstick", 330.0);
            d.Signal(2, 1000, 1200);
            Check(d.Enters == 1 && d.E.Quantity == 10 && d.St == 394 && d.Tg == 606, "live quantity and ticks");
            double risk = d.E.Quantity * (d.St * d.TickSize * 2 + d.VerifiedRoundTurn);
            Check(Near(risk, 1999) && risk <= 2000, "stop plus verified cost");
        });
        foreach (double turn in new[] { 2.0, 2.9 })
            Test("drill room " + turn, () => {
                var d = Start(1, turn, configure:s => {
                    s.DrillOnly = true;
                    s.DrillSide = 1;
                    s.DrillTimes = "09:15";
                    s.DrillAccount = s.Account.Name;
                    s.DrillStopTicks = 3995;
                });
                d.Signal(4);
                Check(turn > 2 ? d.Enters == 0 && d.Count("drill skipped, insufficient room") == 1
                               : d.Enters == 1 && d.St == 3995, "drill bound");
            });
    }
}

sealed partial class StrategyTests
{
    static void SlotTelemetryTests()
    {
        Test("telemetry evaluation drill-only and abandon status", () => {
            var d = Start(1, 1, configure:s => {
                s.DrillOnly = true;
                s.DrillTimes = "09:15";
                s.DrillSide = 1;
                s.DrillAccount = s.Account.Name;
            });
            d.Signal();
            d.Signal();
            Check(d.Count("\"reason\":\"DrillOnly\"") == 1 && d.Enters == 0, "drill-only");
            d.Set("status", "REPLACE");
            d.Signal();
            Check(d.Count("\"reason\":\"AbandonBelowRoom\"") == 1 && d.Enters == 0, "same bar distinct reason");
        });
    }
}
