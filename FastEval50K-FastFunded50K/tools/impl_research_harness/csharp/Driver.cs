// Gate A replay: runs one unmodified strategy in BacktestChain mode over bars.bin. The strategy writes its own trade CSV.
// Compile with -define:V3, V5, V48 or V9 against Services.dll (vendor/Stub.cs) and that strategy's library.
// Fills and the 59-minute series follow impl_ff5/offline-ff4/Driver.cs.
// bars.bin, per session: int32 day (since 1970-01-01), int32 end, int32 count, then count x 6 doubles (m, O, H, L, C, V).
// Minutes count from 17:00 CT, and each bar carries its closing time.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using NinjaTrader.Cbi;
using NinjaTrader.NinjaScript;
#if V3
using Bot = NinjaTrader.NinjaScript.Strategies.FastPass.FastPass50K;
#elif V45 || V48
using Bot = NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K;
#elif V5 || V9
using Bot = NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K;
#else
#error Define V3, V5, V45, V48 or V9.
#endif
using A = NinjaTrader.Cbi.OrderAction;
using M = NinjaTrader.Cbi.MarketPosition;
using S = NinjaTrader.Cbi.OrderState;

sealed class Driver : Bot
{
    // Each target takes only the options it has a use for, so no run silently drops a setting.
#if V3
    const string Label = "V3", Flags = "--end --profit-target --abandon --cost --max-micros --instrument";
#elif V45
    const string Label = "V45", Flags = "--end --profit-target --abandon --cost --max-micros --instrument";
#elif V48
    const string Label = "V48", Flags = "--end --profit-target --abandon --enable-night --cost --max-micros --instrument";
#elif V5
    const string Label = "V5", Flags = "--end --exceptions --cost --max-micros --instrument --expect-fail";
#else
    const string Label = "V9", Flags = "--end --exceptions --cost --max-micros --instrument --expect-fail";
#endif
    static readonly bool FundedBuild = Label == "V5" || Label == "V9";
    static readonly DateTime Epoch = new DateTime(1970, 1, 1);
    readonly Dictionary<string, string> opt = new Dictionary<string, string>();
    string completion;
    DateTime last;
    Order Stop, Target;

    T Field<T>(string name) => (T)typeof(Bot).GetField(name, BindingFlags.Instance | BindingFlags.NonPublic).GetValue(this);
    bool Has(string flag) => opt.ContainsKey(flag);
    double Number(string flag) => double.TryParse(opt[flag], out double v) && v >= 0 && !double.IsInfinity(v)
        ? v : throw new FormatException(flag + " needs a finite number, 0 or more");
    DateTime Now { get => Account.Connection.Now; set => Account.Connection.Now = value; }
    A Against => E.OrderAction == A.Buy ? A.Sell : A.BuyToCover;

    static int Main(string[] args)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;   // every parse and print below relies on it
        var driver = new Driver();
        try { driver.Configure(args); return driver.Replay(args[0]); }
        catch (Exception e) { Console.Error.WriteLine($"Driver_{Label} failed: {e}"); return 1; }
    }

    void Configure(string[] args)
    {
        if (args.Length < 2) throw new ArgumentException($"usage: Driver_{Label} <bars.bin> <out_trades.csv>, then any of {Flags}");
        for (int i = 2; i < args.Length; i++)
        {
            string flag = args[i];
            if (!Flags.Split(' ').Contains(flag)) throw new ArgumentException($"{Label} has no option {flag}; it takes {Flags}");
            if (flag != "--expect-fail" && ++i == args.Length) throw new ArgumentException(flag + " needs a value");
            opt[flag] = args[i];
        }
        DateTime end = Has("--end") ? DateTime.ParseExact(opt["--end"], "yyyy-MM-dd", null) : DateTime.MaxValue;
        last = LastSession(args[0], end);
        if (!Has("--end")) end = last;
        Go(State.SetDefaults);
        BacktestChain = true;
        TradeLogPath = args[1];
        Instrument.FullName = Has("--instrument") ? opt["--instrument"] : "MNQ 12-26";
        if (Has("--profit-target")) ProfitTarget = Number("--profit-target");
        if (Has("--abandon")) AbandonBelowRoom = Number("--abandon");
        if (Has("--cost")) CostPerMicro = Number("--cost");
        if (Has("--max-micros")) MaxMicros = int.Parse(opt["--max-micros"]);
        if (MaxMicros < 1 || MaxMicros > 40) throw new ArgumentException("--max-micros must be 1 to 40");   // the property's [Range]
#if V45
        Funded = false;
#elif V48
        Funded = false;
        string night = Has("--enable-night") ? opt["--enable-night"] : "0";
        if (night != "0" && night != "1") throw new FormatException("--enable-night must be 0 or 1");
        EnableNight = night == "1";
#elif V5 || V9
        FundedEndDate = end.ToString("yyyy-MM-dd");
        if (Has("--exceptions")) FundedDataExceptions = opt["--exceptions"];
#endif
        completion = $"FastFunded50K: funded range COMPLETE, requested {end:yyyy-MM-dd}, primary {end:yyyy-MM-dd}, secondary {end:yyyy-MM-dd}, ";
        Go(State.Configure); Go(State.DataLoaded); Go(State.Historical);
        if (!Field<bool>("ready") || Calculate != Calculate.OnBarClose || Slippage != 0 || IsFillLimitOnTouch ||
            OrderFillResolution != OrderFillResolution.Standard)
            throw new InvalidOperationException("the strategy's settings are not the ones these fills model");
    }

    // The last session at or before the requested end. Its final bar is the series' final bar, even when the file ends early.
    static DateTime LastSession(string path, DateTime end)
    {
        DateTime found = DateTime.MinValue;
        using (var reader = new BinaryReader(File.OpenRead(path)))
            while (reader.BaseStream.Position < reader.BaseStream.Length)
            {
                DateTime date = Epoch.AddDays(reader.ReadInt32());
                int minute = reader.ReadInt32(), count = reader.ReadInt32();
                if (date > end) break;
                if (date <= found || minute < 1 || minute > 1380 || count < 1)
                    throw new InvalidDataException($"{date:yyyy-MM-dd}: bad session header, end {minute}, {count} bars");
                found = date;
                reader.BaseStream.Seek(count * 48L, SeekOrigin.Current);
            }
        if (found == DateTime.MinValue) throw new InvalidDataException("no session at or before the requested end");
        return found;
    }

    int Replay(string bars)
    {
        int index = 0, days = 0, cancelled = 0, p = 0, entries = 0, exits = 0;
        string failure = null;
        try
        {
            using (var reader = new BinaryReader(File.OpenRead(bars)))
                while (reader.BaseStream.Position < reader.BaseStream.Length)
                {
                    DateTime date = Epoch.AddDays(reader.ReadInt32()), start = date.AddHours(-7);
                    if (date > last) break;
                    int end = reader.ReadInt32(), count = reader.ReadInt32(), previous = 0, sec = 0;
                    double hi = 0, lo = 0, cl = 0;
                    days++;
                    Bars.End = start.AddMinutes(end);
                    Bars.Count = index + count + (date == last ? 0 : 1);   // bars follow every session but the last
                    for (int b = 0; b < count; b++)
                    {
                        int m = (int)reader.ReadDouble();
                        double o = reader.ReadDouble(), h = reader.ReadDouble(), l = reader.ReadDouble(), c = reader.ReadDouble();
                        if (m <= previous || m > end) throw new InvalidDataException($"{date:yyyy-MM-dd}: minute {m} follows {previous}, session end {end}");
                        previous = m;
                        CurrentBar = index++;
                        Bars.IsFirstBarOfSession = b == 0;
                        Time[0] = Now = start.AddMinutes(m);
                        Open[0] = o; High[0] = h; Low[0] = l; Close[0] = c; Volume[0] = reader.ReadDouble();
                        // Orders sent at the last close fill at this open.
                        if (exits != Exits) { exits = Exits; Report(X); Flatten(X, o); p = 0; }
                        if (entries != Enters)
                        {
                            entries = Enters; Report(E); Fill(E, o);
                            p = E.OrderAction == A.Buy ? 1 : -1;
                            Pos(p * E.Quantity); Bracket(E.Quantity, o);
                        }
                        if (p != 0 && Closing(p, m == end, o, h, l, c, out double price) is Order hit) { Flatten(hit, price); p = 0; }
                        Bar(0);
                        // The 59-minute bar closes on its own minute, or at the session end if that comes first.
                        if (sec != 0 && sec < m) { Secondary(start, sec, hi, lo, cl); sec = 0; }
                        if (sec == 0) { sec = Math.Min(end, 59 * ((m + 58) / 59)); hi = h; lo = l; }
                        else { hi = Math.Max(hi, h); lo = Math.Min(lo, l); }
                        cl = c;
                        if (m == sec) { Secondary(start, sec, hi, lo, cl); sec = 0; }
                    }
                    if (sec != 0) Secondary(start, sec, hi, lo, cl);
                    // No order outlives its session. Only a truncated session can leave an exit pending; the position then
                    // keeps its bracket into the next session instead of being filled at that session's open.
                    if (entries != Enters) { entries = Enters; cancelled++; Report(E, S.Cancelled); }
                    if (exits != Exits) { exits = Exits; cancelled++; Report(X, S.Cancelled); }
                }
        }
        catch (InvalidOperationException e) when (FundedBuild && Field<bool>("fundedRunFailed")) { failure = e.Message; }
        finally { Go(State.Terminated); }

        // Print only the range line: the strategies' first message carries their module's MVID.
        string range = Log.LastOrDefault(s => s.StartsWith("FastFunded50K: funded range ", StringComparison.Ordinal));
        bool complete = failure == null && range != null && range.StartsWith(completion, StringComparison.Ordinal) &&
            !Field<bool>("fundedRunFailed") && Field<bool>("completedAnalyzerRange");
        if (failure != null) Console.Error.WriteLine($"Driver_{Label} stopped at {Now:yyyy-MM-dd HH:mm}: {failure}");
        if (range != null) Console.WriteLine(range);
        string funded = !FundedBuild ? "n/a" : complete ? "true" : "false";
        Console.WriteLine($"target={Label} bars={index} days={days} accounts={Field<int>("accounts")} passes={Field<int>("passes")} " +
            $"cancellations={cancelled} funded_complete={funded}");
        return (FundedBuild && !complete) == Has("--expect-fail") ? 0 : 1;
    }

    // The order that closes the position inside this bar, or null. A limit fills only when price trades a tick through it.
    Order Closing(int p, bool sessionEnd, double o, double h, double l, double c, out double price)
    {
        double st = Stop.StopPrice, tg = Target == null ? 0 : Target.LimitPrice;
        bool stopHit = p > 0 ? l <= st : h >= st, targetHit = tg > 0 && (p > 0 ? h >= tg + .25 : l <= tg - .25);
        bool highFirst = h - o < o - l;   // the extreme nearer the open trades first
        price = c;
        if (p * (o - st) <= 0) { price = o; return Stop; }
        if (tg > 0 && p * (o - tg) >= .25) { price = p > 0 ? Math.Max(tg, l) : Math.Min(tg, h); return Target; }
        if (targetHit && (!stopHit || highFirst == (p > 0))) { price = tg; return Target; }
        if (stopHit) { price = st; return Stop; }
        return sessionEnd ? Make("Exit on session close", E.Quantity, Against) : null;
    }

    void Go(State state) { State = state; OnStateChange(); }
    void Bar(int series) { BarsInProgress = series; OnBarUpdate(); BarsInProgress = 0; }

    void Secondary(DateTime start, int minute, double high, double low, double close)
    {
        Times[1][0] = start.AddMinutes(minute);
        Highs[1][0] = high; Lows[1][0] = low; Closes[1][0] = close;
        Bar(1);
    }

    void Pos(int p)
    {
        Position.Instrument = Instrument;
        Position.Quantity = Math.Abs(p);
        Position.MarketPosition = p > 0 ? M.Long : p < 0 ? M.Short : M.Flat;
        OnPositionUpdate(Position, 0, Position.Quantity, Position.MarketPosition);
    }

    void Report(Order order, S state = S.Working, int filled = 0)
    {
        order.OrderState = state; order.Filled = filled;
        OnOrderUpdate(order, order.LimitPrice, order.StopPrice, order.Quantity, filled, order.AverageFillPrice, state, Now, ErrorCode.NoError, "");
    }

    void Fill(Order order, double price)
    {
        order.AverageFillPrice = price;
        Report(order, S.Filled, order.Quantity);
        var fill = new Execution { Order = order, Quantity = order.Quantity, Price = price, ExecutionId = "exec" + (++Serial) };
        OnExecutionUpdate(fill, fill.ExecutionId, price, order.Quantity, Position.MarketPosition, order.OrderId, Now);
    }

    void Flatten(Order exit, double price)
    {
        Fill(exit, price);
        if (exit != Stop) Report(Stop, S.Cancelled);
        if (Target != null && exit != Target) Report(Target, S.Cancelled);
        Pos(0);
    }

    void Bracket(int quantity, double fill)
    {
        int side = Against == A.Sell ? 1 : -1;
        Stop = Make("Stop loss", quantity, Against, E.Name);
        Stop.OrderType = OrderType.StopMarket; Stop.StopPrice = fill - side * St * .25; Stop.Oco = "pair";
        Report(Stop);
        Target = null;
        if (Tg == 0) return;
        Target = Make("Profit target", quantity, Against, E.Name);
        Target.OrderType = OrderType.Limit; Target.LimitPrice = fill + side * Tg * .25; Target.Oco = "pair";
        Report(Target);
    }
}
