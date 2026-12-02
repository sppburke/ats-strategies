using System;
using System.IO;
using System.Text;
using System.Xml.Serialization;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    public static void PersistenceReview()
    {
        var b = NewBook();
        Route(b, "checkpoint", 5);
        b.Signal("checkpoint", 1, 100, ExitKind.Signal, 0, Start);
        OnlySubmit(b, Quote(Start));
        foreach (Action<Book> damage in new Action<Book>[] {
            x => x.Routes[0].Wanted = x.Routes[0].Config.MaxContracts + 1,
            x => x.Routes[0].EntryParent = "unknown",
            x => x.Routes[0].BudgetSlice = int.MaxValue,
            x => x.KnownSessionEnd = x.KnownSession,
            x => x.Used = -1,
            x => x.Routes[0].MirrorCredit = -1,
            x => x.Routes[0].Released = -1,
            x => x.Routes[0].InstantUsed = -1,
            x => x.Tickets[0].Side *= -1,
            x => { var t = x.Tickets[0]; t.Type = Style.Limit; t.Purpose = "Near"; t.Price = double.NaN; },
            x => { var t = x.Tickets[0]; t.Type = (Style)999; t.Purpose = "Protection"; t.Price = 100;
                   t.Parts[0].Parent = null; },
            x => { var t = x.Tickets[0]; t.Type = Style.StopMarket; t.Purpose = "Protection"; t.Price = 100;
                   t.Parts[0].Parent = null; t.Parts[0].Priority = 2; },
            x => x.Tickets[0].Purpose = "Mirror",
            x => x.Tickets[0].Parts[0].Priority = 3 })
        {
            var changed = RoundTrip(b);
            damage(changed);
            bool refused = false;
            try { changed.Validate(); } catch (ArgumentException) { refused = true; }
            Check.True(refused, "corrupt recovered intent or reservations accepted");
        }
        var codec = new XmlSerializer(typeof(Book));
        using (var file = new MemoryStream())
        {
            WorkerCheckpoint.Write(file, codec, b);
            file.Position = 0;
            var recovered = (Book)WorkerCheckpoint.Read(file, codec);
            recovered.Validate();
            Check.Equal(0, Submits(recovered.Step(Quote(Start))).Count, "write-ahead intent reissued");
            byte[] bytes = file.ToArray();
            int offset = 32 + Encoding.UTF8.GetString(bytes,32,bytes.Length-32).IndexOf("<Wanted>5", StringComparison.Ordinal);
            Check.True(offset > 32, "saved intent missing");
            bytes[offset + "<Wanted>".Length] = (byte)'4';
            bool refused = false;
            try { WorkerCheckpoint.Read(new MemoryStream(bytes), codec); } catch (InvalidDataException) { refused = true; }
            Check.True(refused, "valid XML with a changed exposure passed its checksum");
        }
    }
}
