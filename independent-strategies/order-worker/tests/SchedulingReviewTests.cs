using System;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void MissedSession()
    {
        var b = NewBook();
        var r = Route(b, "overnight", 3);
        b.Signal("overnight", 1, 100, ExitKind.Signal, 0, Start);
        var f = Quote(Start);
        Fill(b, OnlySubmit(b,f), Start);
        var end = f.SessionEnd;
        var next = Start.AddDays(1);
        f = Quote(next);
        f.SessionStart = f.SessionStart.AddDays(1); f.SessionEnd = f.SessionEnd.AddDays(1);
        var c = OnlySubmit(b,f);
        Check.Equal(-3,c.SignedQuantity,"skipping the close still requires a managed exit");
        Check.Equal(end,b.Parents.Single(p=>p.Id==r.ExitParent).Deadline,"preserve missed session deadline");
        Fill(b,c,next);
        Check.True(r.Waiting && r.Wanted==0,"overnight nonflat signal waits for flat");
    }

    public static void MissingExitResumes()
    {
        var b = NewBook();
        var r = Route(b,"resume",6);
        r.Config.ExitMinutes = 3;
        b.Signal("resume",1,100,ExitKind.Signal,0,Start);
        Fill(b,OnlySubmit(b,Quote(Start)),Start);
        var now = Start.AddMinutes(1);
        b.Absent("resume",now);
        Fill(b,OnlySubmit(b,Quote(now)),now);
        Check.Equal(4,r.Virtual,"two lots exited before strategy reappears");
        now = now.AddMinutes(1);
        b.Signal("resume",1,100,ExitKind.Signal,0,now);
        Check.True(r.Waiting && r.Wanted==0,"reappearing nonflat signal preserves required exit");
        Check.Equal(-2,OnlySubmit(b,Quote(now)).SignedQuantity,"liquidation continues");
    }

    public static void FirstOpeningExecution()
    {
        var b = NewBook();
        var r = Route(b,"open");
        b.Step(Quote(Start));
        b.Step(Quote(Quote(Start).SessionEnd.AddSeconds(-1)));
        Check.True(r.SessionLocked,"previous session reached its close while flat");
        var now = Start.AddDays(1);
        var f = Quote(now);
        f.SessionStart = now; f.SessionEnd = now.AddHours(6);
        b.Market = f;
        b.Signal("open",1,100,ExitKind.Signal,0,now);
        Check.Equal(1,OnlySubmit(b,f).SignedQuantity,"genuine flat-to-long opening execution before first timer");
    }

    public static void LockedReentryCannotCancelStop()
    {
        var b = NewBook(10);
        var r = Route(b,"close",12);
        b.Signal("close",1,100,ExitKind.Signal,0,Start);
        Fill(b,OnlySubmit(b,Quote(Start)),Start);
        var now = Quote(Start).SessionEnd.AddMinutes(-1);
        var session = OnlySubmit(b,Quote(now));
        Fill(b,session,now);
        Check.True(r.SessionLocked && r.Virtual > 0,"session work-out in progress");
        b.Signal("close",0,99,ExitKind.Stop,0,now.AddSeconds(1));
        var parent = r.ExitParent;
        b.Signal("close",1,101,ExitKind.Signal,0,now.AddSeconds(2));
        Check.Equal(ExitKind.Stop,r.Reason,"re-entry replaced an outstanding session stop");
        Check.Equal(parent,r.ExitParent,"unrelated opening order rewrote exit benchmark");
    }

    public static void LateSlice()
    {
        var b = NewBook(10);
        Route(b,"late",12);
        b.Signal("late",1,100,ExitKind.Signal,0,Start);
        Fill(b,OnlySubmit(b,Quote(Start)),Start);
        var now = Start.AddSeconds(50);
        var child = OnlySubmit(b,Quote(now));
        Check.Equal(2,child.SignedQuantity,"delayed timer released missed slices as a burst");
        Fill(b,child,now);
        Check.Equal(0,Submits(b.Step(Quote(now))).Count,"frozen clock repeated the slice");
        Check.Equal(0,Submits(b.Step(Quote(Start.AddMinutes(1)))).Count,"missed entry slices expired");
    }

    public static void ExpiredPassiveExit()
    {
        var b = NewBook();
        var r = Route(b,"deadline",2);
        b.Signal("deadline",1,100,ExitKind.Signal,0,Start);
        Fill(b,OnlySubmit(b,Quote(Start)),Start);
        var time = Start.AddMinutes(1);
        r.Config.PassiveSeconds = 600;
        b.Signal("deadline",0,100,ExitKind.Signal,0,time);
        var near = OnlySubmit(b,Quote(time));
        Check.Equal(Style.Limit,near.Type,"pre-deadline passive exit");
        b.OrderUpdate(near.OrderId,Answer.Working,0,0,time);
        time = time.AddMinutes(1);
        Check.True(b.Step(Quote(time)).Any(c=>c.OrderId==near.OrderId && c.Action==ActionKind.Cancel),
            "mandatory exit limit outlived its deadline");
        b.OrderUpdate(near.OrderId,Answer.Cancelled,0,0,time);
        Check.Equal(Style.Market,OnlySubmit(b,Quote(time)).Type,"past-deadline remainder crosses");
    }

    public static void RewindAfterReport()
    {
        var b = NewBook(10);
        Route(b,"rewind",1);
        b.Signal("rewind",1,100,ExitKind.Signal,0,Start);
        var c = OnlySubmit(b,Quote(Start));
        Fill(b,c,Start.AddSeconds(20));
        b.Step(Quote(Start.AddSeconds(10)));
        Check.True(b.Blocked && b.Alarm.Contains("backwards"),"timer rewound behind a broker receipt");
    }

    public static void CappedPyramid()
    {
        var b = NewBook();
        var r = Route(b,"pyramid",4);
        r.Config.MaxContracts = 4;
        b.Signal("pyramid",1,100,ExitKind.Signal,0,Start);
        Fill(b,OnlySubmit(b,Quote(Start,1)),Start);
        var later = Start.AddMinutes(1);
        b.Step(Quote(later));
        b.Signal("pyramid",2,101,ExitKind.Signal,0,later);
        Check.Equal(0,Submits(b.Step(Quote(later))).Count,"capped add reopened expired entry");
        b.Signal("pyramid",1,102,ExitKind.Target,0,later);
        Check.Equal(0,Submits(b.Step(Quote(later))).Count,"capped trim reopened expired entry");
        b.Signal("pyramid",0,102,ExitKind.Target,0,later);
        Check.Equal(-1,OnlySubmit(b,Quote(later)).SignedQuantity,"final exit closes owned quantity");
    }

    public static void IntraSliceFlipAndSharedLot()
    {
        var b = NewBook(10);
        for (int i=0;i<8;i++)
        {
            var id = "route" + i;
            Route(b,id);
            b.Signal(id,4,100,ExitKind.Signal,0,Start);
        }
        for (int i=0;i<6;i++)
        {
            var now = Start.AddSeconds(i*10);
            foreach (var c in Submits(b.Step(Quote(now,0)))) Fill(b,c,now);
        }
        Check.Equal(1,b.ExternalQuantity,"eight routes share one external lot at zero volume");
        var at = Start.AddMinutes(1);
        var held = b.Routes.Single(r=>r.Virtual==1);
        foreach (var r in b.Routes) b.Signal(r.Config.Id,r.Virtual,101,ExitKind.Signal,0,at);
        b.Signal(held.Config.Id,-2,100,ExitKind.Signal,0,at);
        b.Signal(held.Config.Id,1,101,ExitKind.Signal,0,at.AddSeconds(1));
        Check.Equal(0,Submits(b.Step(Quote(at.AddSeconds(2)))).Count,"reverted flip generated an order");
        Check.Equal(1,held.Virtual,"signal-only flip cannot invent fills");
    }
}
