// Run against both standalone DLLs. The Python verifier reads the actual Note output.
using System;
using System.Globalization;
using System.IO;
using System.Linq;
using NinjaTrader.Cbi;
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;

sealed partial class StrategyTests
{
    const string Marker = "TELEMETRY_V1 ";

    void SaveEvents(string name)
    {
        string[] lines = File.ReadAllLines(Get<string>("liveLogPath"));
        Check(!lines.Take(5).Any(l => l.Contains(Marker)), "preamble clean");
        File.WriteAllLines(name + ".log", lines.Where(l => l.Contains(Marker)));
    }

    // These isolated excursion samples start mid-session. Supply the preceding
    // VBreak2 minutes just as the fixture already supplies the prior cash ranges.
    void ExcursionBar()
    {
        int index = (int)Time[0].TimeOfDay.TotalMinutes + 419;
        Set("vbDate", Time[0].Date);
        Set("vbValid", true);
        Set("vbBucket", index / 30);
        Set("vbBucketCount", index % 30);
        OnBarUpdate();
    }

    static void TelemetryTests()
    {
        Test("telemetry delayed cash startup", () => {
            var d = Start(5, 1, .50, configure:s => s.Account.Cash = 0);
            d.Close[0] = 20000;
            d.Signal();
            Check(d.Enters == 0 && d.Get<bool>("awaitingCash"), "still waiting for initial cash");
            d.Account.Cash = StartCash;
            d.Tick();
            Check(!d.Held && !d.Get<bool>("awaitingCash") && d.Count(Marker) == 1, "reconciled");
            File.WriteAllLines("delayed.log", File.ReadAllLines(d.Get<string>("liveLogPath")));
        });
        Test("telemetry fragmented entry, FPX and trading date rollover", () => {
            var d = Start(2, 1, .50, configure:s => s.Account.Name = "LTE123456");
            d.Close[0] = d.Market - .25;
            d.Signal();
            Check(d.Enters == 1 && d.E.Quantity == 2, "capped order still submitted");
            d.Account.Orders.Add(d.E);
            d.Report(d.E);
            d.Fill(1);
            d.Debit(0, 1);
            d.Now = d.Now.AddMilliseconds(45);
            d.Fill(1);
            d.Debit(1, 1);
            var duplicate = d.Account.Executions.Last();
            d.OnExecutionUpdate(duplicate, duplicate.ExecutionId, duplicate.Price, duplicate.Quantity,
                                M.Long, d.E.OrderId, d.Now);
            d.Now = d.Now.AddMinutes(1);
            d.High[0] = d.Market + 8;
            d.Low[0] = d.Market - 4.5;
            d.ExcursionBar();
            d.Market += 5.25;
            d.ExpectExit(2);
            d.Market -= 5.25;
            d.Confirm();
            d.Tick();
            Check(d.Count("\"event\":\"trade_complete\"") == 1, "one booking");
            d.Now = Day.AddDays(1).AddHours(9);
            d.Get<System.Collections.Generic.List<double>>("cashRanges").Clear();
            d.ExcursionBar();
            d.Tick();
            Check(!d.Held && d.Count("\"event\":\"session_eod\"") == 1, "one prior session");
            d.SaveEvents("multi");
        });
        Test("telemetry short fill, stop slippage and favorable entry", () => {
            var d = Start(1, 1, .50);
            d.Close[0] = d.Market - .50;
            d.Call("TryEnter", 2, -1, 40.0, 80.0, 975, Day);
            d.Account.Orders.Add(d.E);
            d.E.AverageFillPrice = d.Market;
            d.Report(d.E, S.Filled, 1);
            d.Position.Instrument = d.PositionAccount.Instrument = d.Instrument;
            d.Position.Quantity = d.PositionAccount.Quantity = 1;
            d.Position.MarketPosition = d.PositionAccount.MarketPosition = M.Short;
            d.Account.Positions.Add(d.PositionAccount);
            d.OnPositionUpdate(d.Position, d.Market, 1, M.Short);
            d.Exec(d.E, 1, d.Market, 0);
            d.Debit(0, 1);
            var stop = d.Make("Stop loss", 1, A.BuyToCover, d.E.Name);
            var target = d.Make("Profit target", 1, A.BuyToCover, d.E.Name);
            stop.OrderType = OrderType.StopMarket;
            target.OrderType = OrderType.Limit;
            stop.StopPrice = d.Market + d.St * d.TickSize;
            target.LimitPrice = d.Market - d.Tg * d.TickSize;
            stop.Oco = target.Oco = "pair1";
            foreach (var leg in new[] {stop, target}) { d.Account.Orders.Add(leg); d.Report(leg); }
            d.Now = d.Now.AddSeconds(30);
            d.High[0] = d.Market + 2;
            d.Low[0] = d.Market - 4;
            d.ExcursionBar();
            stop.AverageFillPrice = stop.StopPrice + .25;
            d.Report(stop, S.Filled, 1);
            d.Report(target, S.Cancelled);
            d.PositionAt(0);
            d.Exec(stop, 1, stop.AverageFillPrice, 0);
            d.Account.Send(StartCash - 21.50);
            d.Tick();
            Check(!d.Held && d.Count("cash confirmed ") == 1, "short settled");
            d.SaveEvents("short");
        });
        Test("telemetry mixed target and FPX weighted benchmark", () => {
            var d = Reserve(2, -1);
            d.Fill(1);
            d.Debit(0, 1);
            d.Fill(1);
            d.Debit(1, 1);
            double gross = d.CloseFirstBracket();
            d.Account.Send(StartCash + gross - 1.5);
            d.ExpectExit(1);
            d.Confirm(gross);
            d.SaveEvents("mixed");
        });
        Test("telemetry zero-fill cancellation", () => {
            var d = Reserve(2, .50);
            d.Report(d.E, S.Cancelled);
            d.Tick();
            Check(!d.Held && d.Count("recovery marker cleared") == 1 &&
                  d.Count("\"event\":\"trade_complete\"") == 0, "no trade for empty reservation");
        });
        Test("telemetry reported fee fallback and absent FPX benchmark", () => {
            var d = Reserve(1, -1, turn:-1);
            d.Fill(1, .94);
            d.Account.Send(StartCash - .94);
            d.ExpectExit(1);
            d.Set("telFpxQuote", double.NaN); // Remove only the telemetry copy.
            d.ExitFill();
            Check(d.Held && d.Count("HOLD: commission unverified") == 1, "calibration stays latched");
            d.SaveEvents("fallback");
        });
        Test("telemetry resets across consecutive trades", () => {
            var d = Reserve(2, .50);
            d.Fill(1);
            d.Debit(0, 1);
            d.Report(d.E, S.Cancelled, 1);
            d.High[0] = d.Market + 50;
            d.Low[0] = d.Market - 8;
            d.ExcursionBar();
            d.ExpectExit(1);
            d.Confirm();
            d.brackets.Clear();
            d.Close[0] = d.Market;
            d.Signal(3);
            Check(d.Enters == 2 && d.E.Quantity == 2, "second reservation");
            d.Account.Orders.Add(d.E);
            d.Report(d.E);
            d.Fill(2);
            d.Account.Send(StartCash + 9 - 1);
            double gross = d.CloseFirstBracket();
            d.Account.Send(StartCash + 9 + gross - 2);
            d.Tick();
            Check(!d.Held && d.Count("cash confirmed ") == 2, "both settled");
            d.SaveEvents("consecutive");
        });
        Test("telemetry VORB and VBreak2 guards and dedup", () => {
            var d = Start(2, 1);
            d.Set("vDate", Day);
            d.Set("openingHigh", 19999.0);
            d.Set("openingLow", 19991.0);
            d.Set("quarterHigh", 20001.0);
            d.Set("quarterLow", 19995.0);
            d.Close[0] = 20000.25;
            d.Instrument.MasterInstrument.InstrumentType = InstrumentType.Future;
            for (int i = 0; i < 2; ++i) d.Call("EvaluateBreakout", 555, 0.0, 975);
            d.Now = Day.AddHours(10.5);
            d.Call("VorbEntry", 1, 1050);
            d.Now = Day.AddHours(12);
            d.Set("shortened", true);
            d.Set("vbDate", Day);
            d.Set("vbValid", true);
            d.Set("vbAtr", 100.0);
            d.Set("vbOpen", 20100.0);
            d.Set("vbBucket", 37);
            d.High[0] = 20005;
            d.Low[0] = 20000;
            d.Volume[0] = 1;
            for (int i = 0; i < 2; ++i)
            {
                d.Set("vbBucketCount", 29);
                d.Call("VBreak2Bar", 1140, 720, Day);
            }
            Check(d.Enters == 0 && !d.Held && d.Count(Marker) == 3, "real signals only");
            d.SaveEvents("signals");
        });
        Test("telemetry safety codes, untrusted reasons and manual switch", () => {
            var d = Start(2, 1);
            d.Call("Hold", "untrusted DEMO2 LTE987654 C:\\Users\\somebody\\key \"secret\"\n");
            d.Signal();
            d.Signal();
            d.Call("LoseOwnership", "execution LTE123 DEMO1");
            string manual = d.Get<string>("manualPath");
            File.WriteAllText(manual, "");
            d.Call("CheckManualSwitch", false);
            File.Delete(manual);
            d.Call("CheckManualSwitch", false);
            var c = d.Account.Connection;
            foreach (var status in new[] {ConnectionStatus.Disconnected, ConnectionStatus.Connected})
            {
                c.Status = c.PriceStatus = status;
                d.OnConnectionStatusUpdate(new ConnectionStatusEventArgs {
                    Connection = c, Status = status, PriceStatus = status });
                d.Call("FlushHold");
            }
            Check(d.Held && d.Enters == 0 && d.Count("\"reason\":\"HoldActive\"") == 1, "hold preserved");
            d.SaveEvents("safety");
        });
        Test("telemetry fail-open Print and absent signal price", () => {
            var d = Start(2, 1, .50);
            d.Closes[0] = null;
            d.Printing = line => { if (line.Contains(Marker)) throw new IOException("DEMO1"); };
            d.Signal();
            d.Account.Orders.Add(d.E);
            d.Report(d.E);
            d.Fill(2);
            d.Debit(0, 2);
            d.ExpectExit(2);
            d.Confirm();
            Check(!d.Held && d.Count(Marker) == 2 && d.Count("\"signalPrice\":null") == 2, "print exception contained");
        });
        Test("telemetry fail-open write, ordinary logging remains fail-closed", () => {
            var d = Start(1, 1);
            string path = d.Get<string>("liveLogPath");
            d.Set("liveLogPath", Path.GetDirectoryName(path));
            d.Call("TelBlocked", 2, 1, Day, 40.0, "DrillOnly", 0, -1);
            Check(!d.Held && d.Count("live log unavailable") == 0, "no telemetry HOLD");
            d.Call("Note", "ordinary write");
            d.Set("liveLogPath", path);
            Check(d.Held && d.Count("live log unavailable") == 1, "ordinary log still protected");
        });
        Test("telemetry invariant decimal and nonfinite prices", () => {
            var d = Start(2, 1);
            d.Set("yardstick", double.NaN);
            d.Close[0] = 20000.25;
            var saved = CultureInfo.CurrentCulture;
            try
            {
                CultureInfo.CurrentCulture = CultureInfo.GetCultureInfo("fr-FR");
                d.Signal();
            }
            finally { CultureInfo.CurrentCulture = saved; }
            Check(d.Count("\"signalPrice\":20000.25") == 1 && d.Count("\"yardstick\":null") == 1, "invariant null");
        });
        Test("telemetry suppressed in Analyzer", () => {
            var d = Start(2, 1, analyzer:true);
            d.Signal();
            d.Call("TelBlocked", 2, 1, Day, 40.0, "EntryCutoff", 0, -1);
            Check(d.Count(Marker) == 0, "no historical events");
        });
        SlotTelemetryTests();
    }
}
