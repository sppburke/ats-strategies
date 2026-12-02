using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void CancelDuringStopExecution()
    {
        var b = NewBook();
        b.Config.ProtectionTicks = 4;
        var r = Route(b, "protected", 4);
        b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddMinutes(1);
        var stop = OnlySubmit(b, Quote(now));
        b.OrderUpdate(stop.OrderId, Answer.Working, 0, 0, now);
        b.CancelAll(now);
        Check.True(b.Step(Quote(now)).Any(c => c.OrderId == stop.OrderId && c.Action == ActionKind.Cancel),
            "Cancel all requests the known exchange stop");
        b.OrderUpdate(stop.OrderId, Answer.Working, 1, 99, now);
        b.OrderUpdate(stop.OrderId, Answer.Cancelled, 1, 99, now);
        Check.Equal(3, r.Virtual, "partial stop fill must be owned");
        Check.True(b.Suspended, "protective execution during cancel must preserve operator suspension");
        Check.Equal(0, Submits(b.Step(Quote(now.AddSeconds(1)))).Count, "suspended book cannot liquidate on its own");
        b.Flatten(true, now.AddSeconds(2));
        Check.Equal(-3, OnlySubmit(b, Quote(now.AddSeconds(2))).SignedQuantity, "explicit liquidation covers the remainder");
    }

    public static void RepeatedFlatten()
    {
        var b = NewBook();
        var r = Route(b, "holding", 8);
        b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddMinutes(1);
        b.Flatten(true, now);
        var exit = OnlySubmit(b, Quote(now));
        b.OrderUpdate(exit.OrderId, Answer.Working, 0, 0, now);
        b.Flatten(true, now.AddSeconds(1));
        Check.Equal(0, b.Step(Quote(now.AddSeconds(1))).Count, "repeat flatten must leave the pending liquidation alone");
    }

    public static void ReArmWorkedFlatten()
    {
        var b = NewBook();
        var r = Route(b, "holding", 8);
        b.Signal(r.Config.Id, 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddMinutes(1);
        b.Flatten(true, now);
        b.CancelAll(now);
        b.Flatten(false, now);
        Check.Equal(-1, OnlySubmit(b, Quote(now, 1)).SignedQuantity, "worked flatten after suspension takes the selected immediate cap");
    }
}
