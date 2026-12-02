using System;
using System.IO;
using System.Linq;
using System.Xml.Serialization;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void MirrorRace()
    {
        var b = NewBook(1);
        var r = Route(b, "limit", 5);
        b.Config.SliceSeconds = 60;
        r.Config.MirrorTargets = true;
        b.Signal("limit", 1, 100, ExitKind.Signal, 105, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var now = Start.AddMinutes(1);
        var mirror = OnlySubmit(b, Quote(now));
        Check.Equal(Style.Limit, mirror.Type, "resting order type");
        Check.Equal(-5, mirror.SignedQuantity, "resting target for held quantity");
        Check.Near(105, mirror.Price, "signal limit price");
        b.OrderUpdate(mirror.OrderId, Answer.Working, 0, 0, now);
        now = now.AddSeconds(1);
        b.Signal("limit", -1, 99, ExitKind.Stop, 0, now);
        var afterFlip = b.Step(Quote(now));
        Check.True(afterFlip.Any(c => c.Action == ActionKind.Cancel && c.OrderId == mirror.OrderId), "cancel target at reversal");
        Check.Equal(0, Submits(afterFlip).Count, "reversal raced target cancel");
        b.OrderUpdate(mirror.OrderId, Answer.Working, 2, 105, now);
        Check.Equal(3, r.Virtual, "late passive partial while cancelling");
        Check.Equal(0, Submits(b.Step(Quote(now.AddSeconds(1)))).Count, "partial did not release unconfirmed balance");
        now = now.AddSeconds(2);
        b.OrderUpdate(mirror.OrderId, Answer.Cancelled, 2, 105, now);
        b.OrderUpdate(mirror.OrderId, Answer.Working, 0, 0, now);
        now = Start.AddMinutes(2);
        var residual = OnlySubmit(b, Quote(now));
        Check.Equal(-3, residual.SignedQuantity, "confirmed residual exit");
        Fill(b, residual, now, 99);
        Check.Equal(0, r.Virtual, "exactly flat before reversed entry");
        Check.Near(350, r.RealizedPnl, "P&L for target and residual exit");
    }

    public static void MirroredReductions()
    {
        foreach (bool duringCancel in new[] { false, true })
        {
            var b = NewBook();
            var r = Route(b, "scale", 10);
            r.Config.MirrorTargets = true;
            b.Signal("scale", 2, 100, ExitKind.Signal, 105, Start);
            Fill(b, OnlySubmit(b, Quote(Start)), Start);
            var time = Start.AddMinutes(1);
            var limit = OnlySubmit(b, Quote(time));
            b.OrderUpdate(limit.OrderId, Answer.Working, 0, 0, time);
            if (duringCancel)
            {
                time = time.AddSeconds(1);
                b.Signal("scale", 1, 105, ExitKind.Target, 0, time);
                Check.True(b.Step(Quote(time)).Any(c => c.Action == ActionKind.Cancel), "trim cancels old target");
                b.OrderUpdate(limit.OrderId, Answer.Cancelled, 15, 105, time);
                Check.Equal(5, r.Virtual, "fifteen venue target fills leave five held");
                Check.Equal(5, r.MirrorCredit, "only excess over ten desired exits carries forward");
                var fills = b.Events.Where(e => e.Order == limit.OrderId && e.Event == "fill").ToList();
                Check.Equal(-10, fills.Single(e=>e.Deadline!=default(DateTime)).Quantity, "ten measured signal target lots");
                Check.Equal(-5, fills.Single(e=>e.Deadline==default(DateTime)).Quantity, "five independent target lots");
            }
            else
            {
                Fill(b,limit,time,105);
                Check.Equal(20, r.MirrorCredit, "twenty early exits");
                time = time.AddSeconds(1);
                b.Signal("scale", 1, 105, ExitKind.Target, 0, time);
                Check.Equal(10, r.MirrorCredit, "signal trim consumes ten previously mirrored lots");
            }
            b = RoundTrip(b);
            r = b.Routes.Single();
            b.Validate();
            Check.Equal(r.Virtual, r.Wanted, "no mirror buyback after restore");
            time = time.AddMinutes(1);
            Check.Equal(0, Submits(b.Step(Quote(time))).Count, "partial signal trim must not create an entry");
            b.Signal("scale", 2, 102, ExitKind.Signal, 0, time);
            var entry = OnlySubmit(b, Quote(time));
            Check.Equal(10, entry.SignedQuantity, "actual source addition buys only its incremental exposure");
            Fill(b,entry,time);
            time = time.AddMinutes(1);
            b.Signal("scale", -1, 99, ExitKind.Stop, 0, time);
            Check.Equal(0, r.MirrorCredit, "direction reversal clears old-side target credit");
            Check.Equal(-10, r.Wanted, "opposite target uses the full multiplier");
            var exit = OnlySubmit(b, Quote(time));
            Check.Equal(-r.Virtual, exit.SignedQuantity, "reversal exits only the actual long position");
            Fill(b,exit,time);
            Check.Equal(0, r.Virtual, "complete long close");
        }
    }

    private static Book RoundTrip(Book book)
    {
        var serializer = new XmlSerializer(typeof(Book));
        using (var data = new MemoryStream())
        {
            serializer.Serialize(data, book);
            data.Position = 0;
            return (Book)serializer.Deserialize(data);
        }
    }

    public static void Recovery()
    {
        var b = NewBook();
        b.Foreign = 4;
        var r = Route(b, "recover", 6);
        b.Signal("recover", 1, 100, ExitKind.Signal, 0, Start);
        var child = OnlySubmit(b, Quote(Start));
        b.OrderUpdate(child.OrderId, Answer.Working, 2, 100, Start);
        b = RoundTrip(b);
        r = b.Routes.Single();
        b.Reconcile(6, Start);
        Check.True(!b.Blocked, "restart lost foreign or partial position");
        Check.Equal(0, Submits(b.Step(Quote(Start))).Count, "restarted pending child issued twice");
        b.OrderUpdate(child.OrderId, Answer.Working, 2, 100, Start);
        Check.Equal(2, r.Virtual, "duplicate cumulative fill double-booked");
        b.OrderUpdate(child.OrderId, Answer.Filled, 6, 101, Start);
        b.OrderUpdate(child.OrderId, Answer.Filled, 6, 101, Start);
        Check.Equal(6, r.Virtual, "partial/duplicate terminal sequence");
        Check.Near(101, r.Average, "average from cumulative fill prices");
        b.Reconcile(9, Start);
        Check.True(b.Blocked && b.Alarm.Length > 0, "external account mismatch ignored");

        b = NewBook();
        r = Route(b, "ack");
        b.Signal("ack", 1, 100, ExitKind.Signal, 0, Start);
        OnlySubmit(b, Quote(Start));
        b.Step(Quote(Start.AddSeconds(b.Config.AckSeconds + 1)));
        Check.True(b.Blocked && b.Alarm.Length > 0, "silent broker not detected");

        b = NewBook();
        r = Route(b, "reject");
        b.Signal("reject", 1, 100, ExitKind.Signal, 0, Start);
        child = OnlySubmit(b, Quote(Start));
        b.OrderUpdate(child.OrderId, Answer.Rejected, 0, 0, Start);
        Check.True(r.EntryPaused || b.Blocked, "entry rejection did not pause entries");

        b = NewBook();
        r = Route(b, "retry");
        b.Config.MaxRetries = 1;
        b.Signal("retry", 1, 100, ExitKind.Signal, 0, Start);
        Fill(b, OnlySubmit(b, Quote(Start)), Start);
        var later = Start.AddMinutes(1);
        b.Signal("retry", 0, 100, ExitKind.Stop, 0, later);
        b.OrderUpdate(OnlySubmit(b, Quote(later)).OrderId, Answer.Rejected, 0, 0, later);
        Check.True(!b.Blocked, "first exit reject should retry");
        Check.Equal(0, Submits(b.Step(Quote(later.AddSeconds(1)))).Count, "retry before pause expired");
        later = later.AddMinutes(1);
        b.OrderUpdate(OnlySubmit(b, Quote(later)).OrderId, Answer.Rejected, 0, 0, later);
        Check.True(b.Blocked && b.Alarm.Length > 0, "exhausted exit retries did not block");
    }

    public static void DailyLoss()
    {
        var day = new WorkerDay();
        var date = Start.Date;
        Check.True(day.Update(date, -25, -475, 500), "first snapshot includes existing open loss");
        var xml = new XmlSerializer(typeof(WorkerDay));
        using (var saved = new MemoryStream())
        {
            xml.Serialize(saved, day);
            saved.Position = 0;
            day = (WorkerDay)xml.Deserialize(saved);
        }
        Check.True(day.Update(date, 0, 100, 500), "restart did not clear loss latch");
        date = date.AddDays(1);
        Check.True(!day.Update(date, 0, 800, 500), "new session day did not reset");
        Check.True(day.Update(date, 0, 290, 500), "loss relative to opening equity");
        date = date.AddDays(1);
        Check.True(day.Update(date, -501, 900, 500), "realized loss offset by open gain");
        bool rejected = false;
        try { day.Update(date.AddDays(-1), 0, 0, 500); }
        catch (Exception) { rejected = true; }
        Check.True(rejected, "playback rewind reset daily guard");
        rejected = false;
        try { day.Update(date, 0, double.NaN, 500); }
        catch (Exception) { rejected = true; }
        Check.True(rejected, "invalid target-account P&L accepted");
    }
}
