sealed partial class StrategyTests
{
    const string Version = "v10";
    const string Extra = "extra settings: DrillOnly=False, EnableNight=False, ProfitTarget=3000, AbandonBelowRoom=1000, CashOnlyEntryPerMicro=0.5, FundedVersion=11, FundedMargin=100";

    static void SizingTests()
    {
        foreach (double turn in new[] { -1, 0, 1.88, 2, 2.90 })
        {
            Test("Analyzer preset 11 sizing " + turn, () => {
                var d = Start(40, turn, analyzer:true);
                d.Set("yardstick", 330.0);
                d.Signal(2, 1000, 1200);
                Check(d.CostPerMicro == 2 && d.E.Quantity == 1 && d.St == 396 && d.Tg == 792, "preset and ticks");
                Check(Near(d.E.Quantity * (d.St * d.TickSize * 2 + d.CostPerMicro) + 100, 300), "modeled room");
            });
            Test("Analyzer funded margin " + turn, () => {
                var d = Start(40, turn, analyzer:true);
                d.Set("x", -1877.50);
                d.Signal();
                Check(d.Enters == 1 && d.St == 40 && d.E.Quantity == 1, "v7 uses modeled cost at 122.50 room");
            });
        }
        Test("live preset 11 sizing 2.90", () => {
            var d = Start(40, 2.90, analyzer:false);
            d.Set("yardstick", 330.0);
            d.Signal(2, 1000, 1200);
            Check(d.Enters == 1 && d.E.Quantity == 1 && d.St == 396 && d.Tg == 792, "live preset and ticks");
            Check(Near(d.E.Quantity * (d.St * d.TickSize * 2 + d.VerifiedRoundTurn) + 100, 300.90),
                  "stop plus verified cost and margin");
        });
        foreach (double turn in new[] { 2.0, 2.90 })
            Test("live funded margin " + turn, () => {
                var d = Start(40, turn, analyzer:false);
                d.Set("xi", -1877.50); // Live reconciliation sizes from the lower of model and confirmed profit.
                d.Signal();
                Check(!d.Held && Near(d.Get<double>("x") - d.Get<double>("floorRel"), 122.50), "live room");
                Check(turn > 2 ? d.Enters == 0 : d.Enters == 1 && d.St == 40 && d.E.Quantity == 1,
                      "reserve 100 after 20 stop and verified cost");
            });
    }
}

sealed partial class StrategyTests
{
    static void SlotTelemetryTests()
    {
        Test("telemetry funded daily limits and floor", () => {
            var d = Start(5, 1);
            d.Set("dayPnl", 300.0);
            d.Signal();
            d.Signal();
            d.Set("fDayLossCap", 50.0);
            d.Set("dayPnl", -50.0);
            d.Signal();
            d.Set("dayPnl", 0.0);
            d.Set("xi", -1900.0);
            d.Signal();
            Check(d.Count("\"reason\":\"DailyCap\"") == 1 && d.Count("\"reason\":\"DailyLossCap\"") == 1 &&
                  d.Count("\"reason\":\"FloorCap\"") == 1 && d.Enters == 0 && !d.Held, "funded limits");
            d.SaveEvents("funded_limits");
        });
    }
}
