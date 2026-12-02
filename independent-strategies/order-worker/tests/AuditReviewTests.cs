using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void AuditBenchmarks()
    {
        var b = NewBook();
        var r = Route(b,"r");
        var f = Quote(Start);
        f.LastTick = Start.AddMinutes(-2);
        b.Market = f;
        b.Signal("r",1,100,ExitKind.Signal,0,Start);
        var parent = b.Parents.Single();
        Check.True(parent.Bid == 0 && parent.Ask == 0, "stale decision quote entered cost report");
        Fill(b,OnlySubmit(b,Quote(Start)),Start);
        r.Config.MirrorTargets = true;
        var at = Start.AddMinutes(1);
        b.Signal("r",1,100,ExitKind.Signal,105,at);
        var mirror = OnlySubmit(b,Quote(at));
        var filled = at.AddMinutes(5);
        b.Market = Quote(filled);
        Fill(b,mirror,filled,105);
        var target = b.Events.Single(e=>e.Event=="parent" && e.Kind=="Target");
        Check.Equal(at,target.Time,"resting decision was assigned the fill minute");
        Check.Equal(filled,b.Events.Last(e=>e.Event=="fill").Time,"allocation retains report time");
    }
}
