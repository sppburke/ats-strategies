using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Windows.Threading;
using System.Xml.Serialization;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NtGlobals = NinjaTrader.Core.Globals;

namespace NinjaTrader.NinjaScript.AddOns.AtsWork
{
    // The clock of every decision. Core.Globals.Now keeps the computer's time while Market Replay plays (seen on 8.1.9.1 on 2026-12-01: rows stamped
    // with the day of the test while the replay showed a week earlier); NinjaTrader's own @BarTimer.cs reads Connection.PlaybackConnection.Now, and so does the worker.
    // Playback's own clock moves in whole seconds while its quotes carry milliseconds (seen 2026-12-01), so in Playback the clock is the later of the two:
    // a quote is never younger than the clock that judges its freshness. A Playback clock a minute or more behind the latest quote means the replay was
    // moved back: the clock follows it back, and the books stop on the backward step.
    static class WorkerClock
    {
        static long latestData;
        internal static void Saw(DateTime time)
        {
            if (Connection.PlaybackConnection == null) return;
            long t = time.Ticks, seen;
            while (t > (seen = Interlocked.Read(ref latestData)) && Interlocked.CompareExchange(ref latestData, t, seen) != seen) { }
        }
        internal static DateTime Now
        {
            get
            {
                var playback = Connection.PlaybackConnection;
                if (playback == null) { Interlocked.Exchange(ref latestData, 0); return NtGlobals.Now; }
                DateTime now = playback.Now;
                long seen = Interlocked.Read(ref latestData);
                if (seen > now.Ticks + TimeSpan.TicksPerMinute) { Interlocked.Exchange(ref latestData, now.Ticks); return now; }
                return seen > now.Ticks ? new DateTime(seen, now.Kind) : now;
            }
        }
    }

    public class WorkerDisk
    {
        public int Version;
        public DateTime NextFreshStart;
        public List<WorkerRouteRow> Routes = new List<WorkerRouteRow>();
        public BookSettings Options = new BookSettings { MaxOrder = 10, MaxRetries = 3, DailyLoss = 500 };
        public List<Book> Books = new List<Book>();
        public List<WorkerDay> Days = new List<WorkerDay>();
        public List<WorkerSignalReceipt> Receipts = new List<WorkerSignalReceipt>();
    }

    public class WorkerSignalReceipt
    {
        public string Route, Execution;
        public DateTime Time;
    }

    public sealed class WorkerRuntime : IDisposable
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        const int ExecutionSlackSeconds = 60;   // an execution stamped up to a minute ahead of the clock (Playback's clock moves in steps) is taken at the clock's time
        static readonly XmlSerializer Codec = new XmlSerializer(typeof(WorkerDisk));
        readonly Dispatcher owner = Dispatcher.CurrentDispatcher;
        readonly string directory = Path.Combine(NtGlobals.UserDataDir, "AtsOrderWorker");
        readonly Action<string> notify;
        readonly List<string> alarms = new List<string>();
        readonly List<LiveBook> live = new List<LiveBook>();
        readonly List<Action> unsubscribe = new List<Action>();
        readonly Dictionary<string, TargetFeed> feeds = new Dictionary<string, TargetFeed>();
        readonly HashSet<Account> liveAuthorization = new HashSet<Account>();
        readonly DispatcherTimer timer;
        readonly EventWaitHandle instanceLease;
        WorkerDisk disk = new WorkerDisk();
        bool damaged, running, disposed;
        long lifetime;
        DateTime lastCheck, startedAt;
        readonly System.Diagnostics.Stopwatch elapsed = new System.Diagnostics.Stopwatch();
        sealed class SignalQueue { internal int Count; }
        SignalQueue signalQueue;

        class RouteLink
        {
            internal WorkerRouteRow Row;
            internal RouteState State;
            internal StrategyBase Strategy;
            internal Account SignalAccount;
            internal Connection Connection;
            internal readonly HashSet<string> SeenExecutions = new HashSet<string>(StringComparer.Ordinal);
            internal int LastSignal;
            internal DateTime DisagreesSince, LastExecution;
            internal LiveBook Book;
        }
        class LiveBook
        {
            internal Account Target;
            internal Connection TargetConnection;
            internal Instrument Instrument;
            internal TargetFeed Feed;
            internal Book Core;
            internal readonly List<RouteLink> Routes = new List<RouteLink>();
            internal Dictionary<string, Order> Orders = new Dictionary<string, Order>(StringComparer.Ordinal);
        }

        public WorkerRuntime(Action<string> alarm)
        {
            bool created;
            instanceLease = new EventWaitHandle(false, EventResetMode.ManualReset, @"Global\NinjaTrader.AtsOrderWorker.Owner", out created);
            if (!created) { instanceLease.Dispose(); throw new InvalidOperationException("Another worker owns this computer."); }
            notify = alarm;
            timer = new DispatcherTimer(DispatcherPriority.Normal, owner) { Interval = TimeSpan.FromMilliseconds(250) };
            timer.Tick += OnTimer;
            try
            {
                Directory.CreateDirectory(directory);
                if (File.Exists(StatePath + ".tmp")) throw new InvalidDataException();
                if (File.Exists(StatePath))
                {
                    using (var file = File.OpenRead(StatePath))
                        disk = (WorkerDisk)WorkerCheckpoint.Read(file,Codec);
                    if (disk?.Version != 3 || disk.Options == null || disk.Routes == null ||
                        disk.Books == null || disk.Days == null || disk.Receipts == null) throw new InvalidDataException();
                }
                else if (File.Exists(StatePath + ".bak"))
                    throw new InvalidDataException();
            }
            catch { disk = new WorkerDisk(); damaged = true; Alarm("Unreadable checkpoint. Reconcile native orders and positions."); }
        }

        string StatePath { get { return Path.Combine(directory, "state.xml"); } }
        public bool HasSavedRun { get { return disk.Books.Count > 0; } }
        public List<WorkerRouteRow> SavedRoutes { get { return Clone(disk.Routes); } }
        public BookSettings SavedOptions { get { return Clone(disk.Options); } }

        static T Clone<T>(T value)
        {
            var serializer = new XmlSerializer(typeof(T));
            using (var stream = new MemoryStream())
            {
                serializer.Serialize(stream, value); stream.Position = 0;
                return (T)serializer.Deserialize(stream);
            }
        }
        internal void Alarm(string message, bool publish = true)
        {
            if (alarms.Count > 0 && alarms[alarms.Count - 1] == message) return;
            alarms.Add(message);
            if (alarms.Count > 200) alarms.RemoveAt(0);
            try { if (publish) notify?.Invoke(message); } catch { System.Diagnostics.Trace.TraceError(message); }
        }

        void Save()
        {
            RejectIf(damaged, "Review recovery storage.");
            disk.Version = 3;
            string tmp = StatePath + ".tmp";
            using (var stream = new FileStream(tmp, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                WorkerCheckpoint.Write(stream,Codec,disk); stream.Flush(true);
            }
            if (File.Exists(StatePath)) File.Replace(tmp, StatePath, StatePath + ".bak");
            else File.Move(tmp, StatePath);
        }
        public void SaveSettings(IList<WorkerRouteRow> rows, BookSettings options)
        {
            owner.VerifyAccess();
            RejectIf(running || HasSavedRun, "Recover the saved run first.");
            disk.Routes = Clone(rows.ToList()); disk.Options = Clone(options); Save();
        }

        internal static object Property(object obj, string name)
        {
            return obj?.GetType().GetProperty(name, BindingFlags.Public | BindingFlags.Instance)?.GetValue(obj,null);
        }
        static bool Simulated(Account account)
        {
            var connection = account.Connection;
            return (connection != null && ReferenceEquals(connection, Connection.PlaybackConnection) &&
                    account.Name.StartsWith("Playback", StringComparison.Ordinal)) ||
                (account.GetType().Assembly == typeof(Account).Assembly &&
                 account.GetType().FullName == "NinjaTrader.Cbi.SimulationAccount");
        }

        static void RejectIf(bool invalid, string message)
        {
            if (invalid) throw new InvalidOperationException(message);
        }
        static Account[] AccountList()
        {
            lock (Account.All) return Account.All.ToArray();
        }
        public IList<WorkerAccountChoice> Accounts(bool includeOther)
        {
            bool allow = includeOther && WorkerAccess.AllowOtherAccounts();
            return AccountList().Where(Connected).Select(a => new WorkerAccountChoice { Name = a.Name, Account = a,
                    Connection = a.Connection, IsSimulation = Simulated(a) })
                .Where(a => a.IsSimulation || (allow && !PlaybackActive())).OrderBy(a => a.Name, StringComparer.Ordinal).ToList();
        }
        static bool PlaybackActive()
        {
            var playback = Connection.PlaybackConnection;
            return playback != null && playback.Status != ConnectionStatus.Disconnected;
        }
        static Account Resolve(string name)
        {
            var matches = AccountList().Where(a => a.Name == name).ToArray();
            RejectIf(matches.Length != 1, "Account absent or ambiguous.");
            return matches[0];
        }

        static StrategyBase[] Strategies(Account account)
        {
            lock (account.Strategies) return account.Strategies.OfType<StrategyBase>().ToArray();
        }
        static string Identity(StrategyBase s) { return Convert.ToString(Property(s,"Id"),Inv); }
        static bool Matches(StrategyBase s, WorkerRouteRow row)
        {
            var primary = s.BarsArray?.FirstOrDefault();
            return s.GetType().FullName == row.StrategyClass && Identity(s) == row.InstanceId &&
                primary?.Instrument?.FullName == row.SignalInstrument && primary?.BarsPeriod?.ToString() == row.BarsPeriod;
        }
        public IList<WorkerRouteRow> Discover(string signal)
        {
            Account account = Resolve(signal);
            RejectIf(!Simulated(account), "A simulated signal account is required.");
            var rows = new List<WorkerRouteRow>();
            foreach (StrategyBase s in Strategies(account))
            {
                if (s.State != State.Realtime || s.Account != account) continue;
                var primary = s.BarsArray?.FirstOrDefault();
                string root = primary?.Instrument?.MasterInstrument.Name, id = Identity(s);
                if (!BookSettings.Supports(root) || string.IsNullOrWhiteSpace(id)) continue;
                rows.Add(new WorkerRouteRow {
                    Id = "r-" + Guid.NewGuid().ToString("N").Substring(0, 16), InstanceId = id,
                    SignalAccount = account.Name, StrategyClass = s.GetType().FullName, SignalInstrument = primary.Instrument.FullName,
                    BarsPeriod = primary.BarsPeriod.ToString(), TargetInstrument = primary.Instrument.FullName
                });
            }
            return rows;
        }

        static string ConnectionKey(Account account)
        {
            if (ReferenceEquals(account.Connection,Connection.PlaybackConnection)) return "Playback";
            var options = Property(account.Connection,"Options");
            var name = Property(options,"Name") as string;
            var provider = Property(options,"Provider");
            RejectIf(!(provider is Enum) || string.IsNullOrWhiteSpace(name),"Missing provider identity.");
            return provider + "/" + name;
        }
        static void CheckInstrument(Instrument signal, Instrument target)
        {
            RejectIf(signal == null || target == null || signal.MasterInstrument.InstrumentType != InstrumentType.Future ||
                target.MasterInstrument.InstrumentType != InstrumentType.Future || !BookSettings.Supports(signal.MasterInstrument.Name) ||
                signal.MasterInstrument.Name.TrimStart('M') != target.MasterInstrument.Name.TrimStart('M') ||
                signal.Expiry.Year != target.Expiry.Year || signal.Expiry.Month != target.Expiry.Month ||
                signal.Expiry.Year*12 + signal.Expiry.Month < WorkerClock.Now.Year*12 + WorkerClock.Now.Month || signal.FullName.Contains("##") || target.FullName.Contains("##"),
                "Select explicit contracts in the same family and month.");
        }

        internal void Start(IList<WorkerRouteRow> rows, BookSettings options, ISet<WorkerAccountChoice> authorizedLive, bool resume)
        {
            owner.VerifyAccess();
            RejectIf(damaged || running || disposed || AtsOrderWorkerWindow.Unloading, "Worker unavailable for Start.");
            RejectIf(HasSavedRun != resume, "Check the saved run.");
            RejectIf(!resume && WorkerClock.Now < disk.NextFreshStart, "Previous run still uses capacity.");
            var next = resume ? disk : new WorkerDisk { Routes = Clone(rows.ToList()), Options = Clone(options), Days = Clone(disk.Days) };
            if (!(next.Options.DailyLoss > 0) || double.IsInfinity(next.Options.DailyLoss))
                throw new ArgumentException("Daily loss must be positive and finite.");
            var selected = next.Routes.Where(r => r.Schedule.Enabled).ToList();
            RejectIf(selected.Count == 0, "Enable at least one route.");
            foreach (var r in selected)
            {
                // "MNQ 12-26" and "MNQ DEC26" name one contract: one name per contract, so that one book serves it (2026-12-01, Playback test)
                var ti = string.IsNullOrWhiteSpace(r.TargetInstrument) ? null : Instrument.GetInstrument(r.TargetInstrument.Trim());
                RejectIf(ti == null, "Target contract unavailable: " + r.TargetInstrument + ".");
                r.TargetInstrument = ti.FullName;
            }
            RejectIf(selected.Select(r => r.Id).Distinct().Count() != selected.Count ||
                selected.Any(r => !System.Text.RegularExpressions.Regex.IsMatch(r.Id ?? "", @"\Ar-[a-f0-9]{16}\z")),
                "Rediscover the invalid route ID.");
            var signals = selected.Select(r => r.SignalAccount).Distinct().OrderBy(s => s, StringComparer.Ordinal).ToList();
            var targets = selected.Select(r => r.TargetAccount).Distinct().OrderBy(s => s, StringComparer.Ordinal).ToList();
            RejectIf(signals.Intersect(targets).Any(), "Signal and target accounts must be disjoint.");
            var claimed = new HashSet<StrategyBase>();
            lastCheck = default; startedAt = WorkerClock.Now;
            var queue = signalQueue = new SignalQueue();
            long token = Interlocked.Increment(ref lifetime);
            int activity = 0;
            try
            {
                var accounts = signals.Concat(targets).ToDictionary(n => n, Resolve);
                foreach (var name in signals)
                {
                    var a = accounts[name];
                    EventHandler<ExecutionEventArgs> h = (o,e) => { Interlocked.Increment(ref activity); OnExecution(e,token,queue); };
                    a.ExecutionUpdate += h; unsubscribe.Add(() => a.ExecutionUpdate -= h);
                }
                foreach (var name in targets)
                {
                    var a = accounts[name];
                    EventHandler<OrderEventArgs> h = (o,e) => { Interlocked.Increment(ref activity); OnOrder(e,token); };
                    a.OrderUpdate += h; unsubscribe.Add(() => a.OrderUpdate -= h);
                }
                foreach (var group in selected.GroupBy(r => new { r.TargetAccount, r.TargetInstrument }))
                    BindBook(group.ToList(),accounts,signals,targets,claimed,next,resume,authorizedLive);
                RejectIf(live.Count != next.Books.Count, "Recovery book set differs.");
                foreach (LiveBook b in live)
                {
                    if (!feeds.TryGetValue(b.Instrument.FullName,out b.Feed))
                        feeds.Add(b.Instrument.FullName,b.Feed = new TargetFeed(b.Instrument,owner,FeedFailure,m => Alarm("Volume history " + m, false)));
                }
                RejectIf(Volatile.Read(ref activity) != 0, "Account activity crossed start snapshot.");
                disk = next;
                running = true;
                foreach (var b in live) b.Core.Market = b.Feed.Snapshot(WorkerClock.Now, Connected(b.Target));
                foreach (var link in live.SelectMany(b => b.Routes)) Observe(link, WorkerClock.Now);
                Save();
                timer.Start();
            }
            catch (Exception e)
            {
                running = false; Detach();
                Alarm("Start stopped. " + ((e is InvalidOperationException && e.TargetSite != null &&
                    e.TargetSite.DeclaringType == typeof(WorkerRuntime)) || (e is ArgumentException && e.Message.StartsWith("Invalid book limits:")) ? e.Message : "Check settings, storage and broker state. (" + e.GetType().Name + ": " + e.Message +
                    (e.TargetSite != null ? " in " + e.TargetSite.DeclaringType?.Name + "." + e.TargetSite.Name : "") + ")"));
                throw new InvalidOperationException(alarms[alarms.Count - 1]);
            }
        }

        void BindBook(List<WorkerRouteRow> group, Dictionary<string,Account> accounts, List<string> signals, List<string> targets,
            HashSet<StrategyBase> claimed, WorkerDisk next, bool resume, ISet<WorkerAccountChoice> authorizedLive)
        {
            var account = accounts[group[0].TargetAccount];
            if (!Simulated(account))
            {
                RejectIf(PlaybackActive() || !WorkerAccess.AllowOtherAccounts() || authorizedLive == null ||
                    !authorizedLive.Any(c => ReferenceEquals(c.Account,account) && ReferenceEquals(c.Connection,account.Connection)),
                    "Live target needs both confirmations.");
                liveAuthorization.Add(account);
            }
            RejectIf(!Connected(account), "Connect the target.");
            var inst = Instrument.GetInstrument(group[0].TargetInstrument);
            RejectIf(inst == null || inst.FullName != group[0].TargetInstrument, "Target contract unavailable.");
            var preset = BookSettings.ForRoot(inst.MasterInstrument.Name);
            var cfg = Clone(next.Options);
            cfg.Root = preset.Root;
            cfg.Account = "target " + (targets.IndexOf(account.Name) + 1).ToString(Inv);
            cfg.Instrument = inst.FullName;
            cfg.TickSize = inst.MasterInstrument.TickSize; cfg.PointValue = inst.MasterInstrument.PointValue;
            var caps = group.Select(r => new { Worked = r.BookWorkedShare == 0 ? preset.WorkedShare : r.BookWorkedShare,
                Instant = r.BookImmediateShare == 0 ? preset.InstantShare : r.BookImmediateShare }).Distinct().ToList();
            RejectIf(caps.Count != 1, "Book participation limits must agree.");
            cfg.WorkedShare = caps[0].Worked; cfg.InstantShare = caps[0].Instant;
            int foreign = group.First().ForeignPosition;
            RejectIf(group.Any(r => r.ForeignPosition != foreign), "Foreign quantities disagree.");
            var book = resume ? next.Books.Single(b => b.Config.Account == cfg.Account && b.Config.Instrument == cfg.Instrument)
                : new Book(cfg, foreign, "AW" + Guid.NewGuid().ToString("N").Substring(0, 18));
            RejectIf(book.LastClock > WorkerClock.Now, "Checkpoint clock is ahead of platform.");
            RejectIf(book.Config.TickSize != cfg.TickSize || book.Config.PointValue != cfg.PointValue ||
                book.Config.Root != cfg.Root, "Contract specifications changed.");
            if (!resume) next.Books.Add(book);
            RejectIf(book.Blocked || book.Foreign != foreign,
                "Book blocked or foreign inventory changed.");
            var lb = new LiveBook { Target = account, TargetConnection = account.Connection, Instrument = inst, Core = book };
            live.Add(lb);
            var targetKey = ConnectionKey(account);
            foreach (var row in group)
            {
                var signal = accounts[row.SignalAccount];
                RejectIf(!Simulated(signal) || !Connected(signal), "Connect a simulated signal account.");
                var signalKey = ConnectionKey(signal);
                RejectIf(resume && (row.TargetConnectionKey != targetKey || row.SignalConnectionKey != signalKey),"Checkpoint connection changed.");
                row.TargetConnectionKey = targetKey; row.SignalConnectionKey = signalKey;
                var matches = Strategies(signal).Where(s => s.State == State.Realtime && s.Account == signal && Matches(s,row)).ToList();
                RejectIf(matches.Count != 1 || !claimed.Add(matches[0]),
                    "Strategy missing, ambiguous or already routed.");
                CheckInstrument(matches[0].BarsArray[0].Instrument, inst);
                if (!resume)
                {
                    var config = row.Schedule.Copy();
                    config.Id = row.Id;
                    config.SignalAccount = "signal " + (signals.IndexOf(signal.Name) + 1).ToString(Inv);
                    book.Add(config);
                }
                var state = book.Routes.Single(r => r.Config.Id == row.Id);
                lb.Routes.Add(new RouteLink { Row = row, State = state, Strategy = matches[0], SignalAccount = signal, Connection = signal.Connection, Book = lb,
                    LastSignal = resume ? state.SignalPosition : StrategyPosition(matches[0]) });
            }
            foreach (var link in lb.Routes)
            {
                RejectIf(resume && link.LastSignal != StrategyPosition(link.Strategy),
                    "Signal strategy position differs from checkpoint.");
                foreach (var receipt in next.Receipts.Where(x => x.Route == link.Row.Id))
                {
                    RejectIf(receipt.Time < link.LastExecution || !link.SeenExecutions.Add(receipt.Execution),
                        "Unordered or duplicate recovery execution identity.");
                    link.LastExecution = receipt.Time;
                }
            }
            book.Validate();
            RejectIf(book.Routes.Count != lb.Routes.Count, "Recovery route set differs.");
            CheckOrders(lb, true, WorkerClock.Now);
            var physical = Physical(lb);
            RejectIf(resume && book.Foreign == 0 && book.ExternalQuantity != 0 &&
                (physical == null || !(Math.Abs(physical.AveragePrice-book.ExternalAverage) <= cfg.TickSize * 0.500001)),
                "Broker cost basis differs.");
            RejectIf((long)SignedPosition(physical) != (long)book.Foreign + book.ExternalQuantity,
                "Reconcile fills and foreign inventory.");
        }

        static bool Connected(Account account) { return account.Connection?.Status == ConnectionStatus.Connected; }
        static int SignedPosition(Position position)
        {
            if (position == null) return 0;
            var side = position.MarketPosition;
            int qty = position.Quantity;
            RejectIf(side != position.MarketPosition || qty != position.Quantity || (side == MarketPosition.Flat) != (qty == 0) || qty < 0,"Unstable position.");
            return side == MarketPosition.Short ? -qty : qty;
        }
        static int StrategyPosition(StrategyBase s) { return SignedPosition(s.Positions[0]); }
        static Position Physical(LiveBook b)
        {
            lock (b.Target.Positions) return b.Target.Positions.SingleOrDefault(p => p.Instrument.FullName == b.Instrument.FullName);
        }
        static int Actual(LiveBook b) { return SignedPosition(Physical(b)); }
        static bool Active(OrderState state) { return state != OrderState.Filled && state != OrderState.Cancelled && state != OrderState.Rejected; }
        static bool Buy(OrderAction a) { return a == OrderAction.Buy || a == OrderAction.BuyToCover; }

        static double TargetPrice(RouteLink link, int position)
        {
            if (!link.Row.Schedule.MirrorTargets || position == 0) return 0;
            Order[] orders;
            lock (link.Strategy.Orders) orders = link.Strategy.Orders.ToArray();
            var exits = orders.Where(o => o.Instrument.FullName == link.Row.SignalInstrument && o.OrderType == OrderType.Limit &&
                (o.OrderState == OrderState.Working || o.OrderState == OrderState.Accepted || o.OrderState == OrderState.PartFilled) &&
                (position > 0 ? o.OrderAction == OrderAction.Sell : o.OrderAction == OrderAction.BuyToCover)).ToArray();
            return exits.Length == 1 && exits[0].Quantity - exits[0].Filled == Math.Abs((long)position) ? exits[0].LimitPrice : 0;
        }
        static ExitKind Classification(Order o)
        {
            if (o.OrderType == OrderType.StopMarket || o.OrderType == OrderType.StopLimit) return ExitKind.Stop;
            if ((o.Name ?? "").IndexOf("session close", StringComparison.OrdinalIgnoreCase) >= 0) return ExitKind.Session;
            if (o.OrderType == OrderType.Limit) return ExitKind.Target;
            return ExitKind.Signal;
        }

        void OnExecution(ExecutionEventArgs args, long token, SignalQueue queue)
        {
            var execution = args.Execution;
            if (execution?.Order == null) return;
            Order order = execution.Order;
            Account account = order.Account;
            string id = execution.ExecutionId, instrument = order.Instrument.FullName;
            double price = execution.Price;
            DateTime signalTime = execution.Time;
            int quantity = Buy(order.OrderAction) ? execution.Quantity : -execution.Quantity;
            ExitKind kind = Classification(order);
            Post(token, () => {
                bool changed = false;
                var owners = live.SelectMany(b => b.Routes).Where(l => l.SignalAccount == account && l.Row.SignalInstrument == instrument &&
                    l.Strategy.Account == account && l.Strategy.State == State.Realtime && Owns(l.Strategy,order)).ToList();
                foreach (var l in owners)
                {
                    DateTime now = WorkerClock.Now;
                    if (!string.IsNullOrEmpty(id) && l.SeenExecutions.Contains(id)) continue;
                    if (owners.Count != 1 || !SignalReady(l) || quantity == 0 || !(price > 0) || double.IsInfinity(price) ||
                        string.IsNullOrEmpty(id) || signalTime < startedAt || signalTime > now.AddSeconds(ExecutionSlackSeconds))
                    { l.Book.Core.Halt("Ambiguous signal execution or time", now); changed = true; continue; }
                    changed = true;
                    if (signalTime > now) signalTime = now;   // Playback's clock moves in steps: an execution stamped ahead of it is taken at the clock's time
                    if (signalTime < l.LastExecution)
                    { l.Book.Core.Halt("Signal execution time regressed",now); continue; }
                    if (signalTime > l.LastExecution) { l.SeenExecutions.Clear(); disk.Receipts.RemoveAll(x => x.Route == l.Row.Id); }
                    l.SeenExecutions.Add(id); l.LastExecution = signalTime;
                    disk.Receipts.Add(new WorkerSignalReceipt { Route = l.Row.Id, Execution = id, Time = signalTime });
                    l.LastSignal = checked(l.LastSignal + quantity);
                    l.Book.Core.Market = l.Book.Feed.AsOf(signalTime,l.Book.Core.Config.FreshSeconds);
                    l.Book.Core.Signal(l.Row.Id, l.LastSignal, price, kind, TargetPrice(l, l.LastSignal), signalTime);
                    l.DisagreesSince = default;
                }
                if (changed) Commit();
            },queue);
        }
        static bool Owns(StrategyBase strategy, Order order)
        {
            lock (strategy.Orders) return strategy.Orders.Any(o => ReferenceEquals(o,order));
        }

        struct OrderSnapshot
        {
            internal Account Account;
            internal Order Order;
            internal string Instrument, Name;
            internal OrderState State;
            internal int Filled;
            internal double Average;
            internal DateTime ReportTime;
            internal static OrderSnapshot Read(Order o)
            {
                return new OrderSnapshot { Account = o.Account, Instrument = o.Instrument.FullName, Order = o,
                    Name = o.Name, State = o.OrderState, Filled = o.Filled, Average = o.AverageFillPrice };
            }
        }
        void OnOrder(OrderEventArgs args, long token)
        {
            if (args.Order?.Instrument == null) return;
            var update = OrderSnapshot.Read(args.Order);
            update.ReportTime = Property(args,"Time") as DateTime? ?? default;
            if (Property(args,"OrderState") is OrderState state && Property(args,"Filled") is int filled && Property(args,"AverageFillPrice") is double average)
            { update.State = state; update.Filled = filled; update.Average = average; }
            bool failed = Property(args,"Error") is ErrorCode error && error != ErrorCode.NoError && update.State != OrderState.Rejected;
            Post(token, () => {
                var b = live.FirstOrDefault(x => x.Target == update.Account && x.Instrument.FullName == update.Instrument);
                if (b == null) return;
                DateTime now = WorkerClock.Now;
                b.Core.Market = b.Feed.AsOf(update.ReportTime,b.Core.Config.FreshSeconds);
                if (failed) b.Core.Halt("Order operation failed. Verify broker state.",now);
                if (ApplyOrder(b, update, now) || failed) Commit();
            });
        }

        void Post(long token, Action action, SignalQueue queue = null)
        {
            if (owner.HasShutdownStarted) return;
            if (queue != null) Interlocked.Increment(ref queue.Count);
            owner.BeginInvoke(DispatcherPriority.Normal, new Action(() => {
                try { if (running && !disposed && lifetime == token) action(); }
                catch { Fault("Broker event or storage failed. Inspect orders."); }
                finally { if (queue != null) Interlocked.Decrement(ref queue.Count); }
            }));
        }
        static bool SameFill(Ticket t, int filled, double average, double tick)
        {
            return t.Filled == filled && (filled == 0 || Math.Abs(average - t.FilledValue/filled) <= tick/1000);
        }
        static bool ApplyOrder(LiveBook b, OrderSnapshot e, DateTime now, Ticket t = null)
        {
            if (t == null) t = b.Core.FindTicket(e.Name);
            if (t == null)
            {
                if (e.Filled == 0 && !Active(e.State) && !(e.Name ?? "").StartsWith(b.Core.Prefix,StringComparison.Ordinal)) return false;
                b.Core.Halt("Unowned target order or fill", now); return true;
            }
            Order known;
            if (!b.Orders.TryGetValue(t.Id,out known) || !ReferenceEquals(known,e.Order) || !SameOrder(t,e.Order,b.Core.Config.TickSize))
            { b.Core.Halt("Native order identity or terms changed",now); return true; }
            Answer answer;
            switch (e.State)
            {
                case OrderState.Accepted: case OrderState.Working: case OrderState.PartFilled:
                case OrderState.TriggerPending: answer = Answer.Working; break;
                case OrderState.Filled: answer = Answer.Filled; break;
                case OrderState.Cancelled: answer = Answer.Cancelled; break;
                case OrderState.Rejected: answer = Answer.Rejected; break;
                case OrderState.Initialized: case OrderState.Submitted: case OrderState.ChangePending:
                case OrderState.ChangeSubmitted: case OrderState.CancelPending: case OrderState.CancelSubmitted:
                    if (e.Filled >= 0 && e.Filled < t.Filled) return false;
                    if (e.Filled == 0 && t.Filled == 0) return false;
                    answer = Answer.Working; break;
                default: answer = Answer.Unknown; break;
            }
            if (answer == Answer.Working && t.Acknowledged && SameFill(t,e.Filled,e.Average,b.Core.Config.TickSize)) return false;
            int first = b.Core.Events.Count;
            b.Core.OrderUpdate(t.Id, answer, e.Filled, e.Average, now);
            foreach (var row in b.Core.Events.Skip(first).Where(x => x.Event == "fill"))
            {
                if (e.ReportTime >= t.Sent && e.ReportTime <= now)
                { row.Time = e.ReportTime; row.Reason = "Cumulative order report, execution time unverified"; }
                else
                {
                    row.Reason = "Inventory poll, exact event time unavailable"; row.SessionEnd = default;
                    row.Bid = row.Ask = 0; row.SigmaTicks = double.NaN; row.Forecast = -1;
                }
            }
            return true;
        }

        static OrderType Native(Style type)
        {
            return type == Style.Limit ? OrderType.Limit : type == Style.StopMarket ? OrderType.StopMarket : OrderType.Market;
        }
        static bool SameOrder(Ticket t, Order o, double tick)
        {
            double price = o.OrderType == OrderType.StopMarket ? o.StopPrice : o.LimitPrice;
            return t.Side == (Buy(o.OrderAction) ? 1 : -1) && t.Quantity == o.Quantity && Native(t.Type) == o.OrderType &&
                (t.Type == Style.Market || Math.Abs(price-t.Price) <= tick/1000);
        }
        static void CheckOrders(LiveBook b, bool starting, DateTime now)
        {
            Order[] orders;
            lock (b.Target.Orders) orders = b.Target.Orders.Where(o => o.Instrument != null && o.Instrument.FullName == b.Instrument.FullName).ToArray();
            var found = new HashSet<string>(StringComparer.Ordinal);
            foreach (var o in orders)
            {
                var ticket = b.Core.FindTicket(o.Name);
                bool active = Active(o.OrderState);
                if (!active && ticket == null && !(o.Name ?? "").StartsWith(b.Core.Prefix,StringComparison.Ordinal)) continue;
                Order known;
                if (!active && !starting && ticket?.Terminal == true && b.Orders.TryGetValue(ticket.Id,out known) && ReferenceEquals(known,o) &&
                    (o.OrderState != OrderState.Filled || o.Filled == ticket.Quantity) && SameFill(ticket,o.Filled,o.AverageFillPrice,b.Core.Config.TickSize)) continue;
                RejectIf(ticket == null && starting, "Unowned working order at start.");
                if (ticket != null)
                {
                    RejectIf(!found.Add(ticket.Id) || !SameOrder(ticket,o,b.Core.Config.TickSize),
                        "Native identity or terms changed.");
                    if (active && ticket.Terminal) b.Core.Halt("Terminal order active at broker",now);
                    if (starting)
                    {
                        b.Orders[ticket.Id] = o;
                        RejectIf(!SameFill(ticket,o.Filled,o.AverageFillPrice,b.Core.Config.TickSize) || active == ticket.Terminal ||
                            (o.OrderState == OrderState.Filled && o.Filled != ticket.Quantity) ||
                            (active && o.OrderState != OrderState.Working && o.OrderState != OrderState.PartFilled &&
                             o.OrderState != OrderState.Accepted && o.OrderState != OrderState.TriggerPending) ||
                            (active && (!ticket.Acknowledged || ticket.CancelSent != default)),
                            "Broker order differs from checkpoint.");
                        continue;
                    }
                }
                ApplyOrder(b, OrderSnapshot.Read(o), now, ticket);
            }
            RejectIf(b.Core.ActiveTickets.Any(t => (starting || t.Acknowledged) && !found.Contains(t.Id)),
                "Owned open order missing at the broker.");
        }
        void Observe(RouteLink l, DateTime now)
        {
            var route = l.State;
            route.SignalStale = true;
            if (!Connected(l.SignalAccount)) return;
            if (!SignalReady(l)) { l.Book.Core.Halt("Signal binding changed",now); return; }
            if (l.Strategy.State != State.Realtime || l.Strategy.Account != l.SignalAccount || !Strategies(l.SignalAccount).Contains(l.Strategy))
            {
                l.Book.Core.Absent(l.Row.Id, now); return;
            }
            int pos = StrategyPosition(l.Strategy);
            var core = l.Book.Core;
            if (!route.Seen) core.Signal(l.Row.Id, l.LastSignal, 0, ExitKind.Signal, TargetPrice(l,l.LastSignal), now);
            if (pos != l.LastSignal)
            {
                core.Market.Connected = false;
                if (l.DisagreesSince == default) l.DisagreesSince = now;
                else if ((now - l.DisagreesSince).TotalSeconds >= disk.Options.AckSeconds)
                    core.Halt("Strategy position changed without an owned fill", now);
                return;
            }
            route.SignalStale = false;
            l.DisagreesSince = default;
            core.Signal(l.Row.Id, pos, route.SignalPrice, ExitKind.Signal, TargetPrice(l, pos), now);
        }

        static bool Bound(Account a, Connection connection)
        {
            try { return ReferenceEquals(a.Connection,connection) && Connected(a) && Resolve(a.Name) == a; }
            catch { return false; }
        }
        static bool Bound(LiveBook b) { return Bound(b.Target,b.TargetConnection); }
        static bool SignalReady(RouteLink link) { return Bound(link.SignalAccount,link.Connection) && Simulated(link.SignalAccount); }
        bool Authorized(LiveBook b)
        {
            return Bound(b) && (liveAuthorization.Contains(b.Target) ? !PlaybackActive() && WorkerAccess.AllowOtherAccounts() : Simulated(b.Target));
        }
        bool Pending(Book book) { return !book.Stopping && Volatile.Read(ref signalQueue.Count) != 0; }
        void Dispatch(LiveBook b, Command c)
        {
            DateTime now = WorkerClock.Now;
            if (c.Action == ActionKind.Cancel)
            {
                if (!Bound(b) || !b.Orders.TryGetValue(c.OrderId, out var prior)) throw new InvalidOperationException();
                b.Target.Cancel(new[] { prior }); return;
            }
            RejectIf(b.Core.Blocked || !Authorized(b) || AtsOrderWorkerWindow.Unloading,
                "Submission authorization changed.");
            var ticket = b.Core.FindTicket(c.OrderId);
            if (ticket == null || ticket.Terminal || ticket.CancelSent != default || b.Orders.ContainsKey(c.OrderId) ||
                Math.Abs(c.SignedQuantity) > b.Core.Config.MaxOrder) throw new InvalidOperationException();
            int pos = Actual(b);
            RejectIf((long)pos != (long)b.Core.Foreign + b.Core.Routes.Sum(r => (long)r.Virtual),
                "Target position changed before dispatch.");
            RejectIf(pos*(long)c.SignedQuantity < 0 && Math.Abs((long)c.SignedQuantity) > Math.Abs((long)pos),
                "Child crosses physical flat.");
            bool Current()
            {
                var f = b.Feed.Snapshot(WorkerClock.Now,true);
                if (f.Now < ticket.Sent || f.Now < f.SessionStart || f.Now >= f.SessionEnd ||
                    f.Now.Ticks/TimeSpan.TicksPerMinute != ticket.Sent.Ticks/TimeSpan.TicksPerMinute ||
                    (ticket.Purpose != "Protection" && Pending(b.Core))) return false;
                if (ticket.Type==Style.Limit && (!b.Core.Fresh(f) || (ticket.Side>0 ? ticket.Price>=f.Ask : ticket.Price<=f.Bid))) return false;
                foreach (var p in ticket.Parts)
                {
                    var link = b.Routes.Single(l => l.Row.Id == p.Route);
                    if (p.Generation != link.State.Generation) return false;
                    if (p.Priority != 2 && ticket.Purpose != "Mirror") continue;
                    if (!SignalReady(link) || link.Strategy.State != State.Realtime || StrategyPosition(link.Strategy) != link.LastSignal ||
                        (p.Priority==2 ? !b.Core.EntryAllowed(link.State,f) : TargetPrice(link,link.LastSignal)!=ticket.Price)) return false;
                }
                return true;
            }
            if (!Current())
            {
                ticket.CancelSent = now;
                b.Core.OrderUpdate(ticket.Id,Answer.Cancelled,0,0,now);
                Commit(); return;
            }
            var action = c.SignedQuantity > 0 ? (pos < 0 ? OrderAction.BuyToCover : OrderAction.Buy)
                : (pos > 0 ? OrderAction.Sell : OrderAction.SellShort);
            var order = b.Target.CreateOrder(b.Instrument, action, Native(c.Type), OrderEntry.Automated, TimeInForce.Gtc,
                Math.Abs(c.SignedQuantity), c.Type == Style.Limit ? c.Price : 0, c.Type == Style.StopMarket ? c.Price : 0,
                string.Empty, c.OrderId, NtGlobals.MaxDate, null);
            b.Orders.Add(c.OrderId, order ?? throw new InvalidOperationException());
            RejectIf(disposed || !running || AtsOrderWorkerWindow.Unloading || b.Core.Blocked || b.Core.Suspended || !Authorized(b) ||
                ticket.CancelSent != default || ticket.Terminal || Actual(b) != pos || !Current(),
                "Order changed before Submit.");
            b.Core.MarkSubmitted(ticket,WorkerClock.Now);
            b.Target.Submit(new[] { order });
        }

        void Risk(DateTime now)
        {
            foreach (var group in live.GroupBy(b => b.Target))
            {
                var account = group.Key;
                if (!Connected(account)) continue;
                var days = group.Select(b => b.Core.Market.SessionEnd.Date).Where(day => day != default).Distinct().ToList();
                if (days.Count == 0) continue;
                RejectIf(days.Count != 1,"Conflicting target session dates.");
                double realized = account.Get(AccountItem.RealizedProfitLoss, Currency.UsDollar);
                double unrealized = account.Get(AccountItem.UnrealizedProfitLoss, Currency.UsDollar);
                var d = disk.Days.SingleOrDefault(x => x.Alias == account.Name);
                if (d == null) { d = new WorkerDay { Alias = account.Name }; disk.Days.Add(d); }
                if (!d.Update(days[0],realized,unrealized,disk.Options.DailyLoss)) continue;
                foreach (var b in group.Where(x => !x.Core.Stopping))
                {
                    b.Core.Events.Add(new Audit { Time = now, Event = "alarm", Account = b.Core.Config.Account,
                        Instrument = b.Instrument.FullName, Reason = "Target account daily loss stop" });
                    b.Core.Flatten(false, now, true);
                }
            }
        }
        void FeedFailure(string name) => Alarm("Missing minute bars for " + name + ". Sizes come from the fallback quantity and the minute's own volume; a book without session times does not trade.");
        void OnTimer(object sender, EventArgs e)
        {
            if (!running || AtsOrderWorkerWindow.Unloading) return;
            DateTime now = WorkerClock.Now;
            if (now >= lastCheck && now - lastCheck < TimeSpan.FromSeconds(1))
            {
                if (elapsed.IsRunning && elapsed.Elapsed.TotalSeconds >= disk.Options.AckSeconds)
                { elapsed.Stop(); Alarm("Platform clock stalled. Verify native orders."); }
                return;
            }
            lastCheck = now; elapsed.Restart();
            try { Cycle(now); }
            catch { Fault("Polling failed. Inspect broker positions and orders."); }
        }

        void Cycle(DateTime now)
        {
            foreach (var b in live)
            {
                var f = b.Core.Market = b.Feed.Snapshot(now,Connected(b.Target));
                f.CancellationConnected = f.Connected;
                if (f.Connected)
                {
                    if (!Authorized(b)) b.Core.Halt("Target authorization changed",now);
                    CheckOrders(b,false,now); b.Core.Reconcile(Actual(b),now);
                }
                foreach (var l in b.Routes) Observe(l,now);
                if (b.Core.Stopping) f.Connected = f.CancellationConnected;
                else if (Pending(b.Core) && (b.Core.Config.ProtectionTicks == 0 || b.Core.Routes.Any(r => r.Wanted != r.Virtual)))
                    f.Connected = false;
            }
            Risk(now);
            var batch = live.Select(b => new { Book = b, Commands = b.Core.Step(b.Core.Market) }).ToList();
            Commit(); // durable order identity and reservations before touching the API
            foreach (var work in batch)
                foreach (var c in work.Commands)
                    try { Dispatch(work.Book, c); }
                    catch
                    {
                        work.Book.Core.Halt("Dispatch uncertain. Check native orders and positions.", WorkerClock.Now);
                        Commit();
                    }
        }
        void Control(Action<LiveBook, DateTime> change, bool cancel = false)
        {
            owner.VerifyAccess();
            RejectIf(!running, "Worker is stopped.");
            try
            {
                var now = WorkerClock.Now;
                foreach (var b in live) change(b,now);
                if (cancel) { CancelKnown(now,true); return; }
                Save();
                Cycle(now);
            }
            catch { Fault("Control failed. Inspect orders."); }
        }
        public void Adopt(string id)
        {
            Control((b,n) => { if (b.Routes.Any(l => l.Row.Id == id)) b.Core.Adopt(id,n); });
        }
        public void StopEntries() { Control((b,n) => b.Core.StopEntries(n),true); }
        public void CancelAll() { Control((b,n) => b.Core.CancelAll(n),true); }
        public void Flatten(bool now) { Control((b,n) => b.Core.Flatten(now,n)); }

        static string Field(object data)
        {
            if (data == null) return "";
            if (data is DateTime time) return time == default ? "" : time.ToString("yyyy-MM-ddTHH:mm:ss.fff",Inv);
            if (data is double value) return double.IsNaN(value) || double.IsInfinity(value) ? "" : value.ToString("R",Inv);
            string s = Convert.ToString(data,Inv);
            return s.IndexOfAny(new[] { '"', ',', '\n', '\r' }) >= 0 ? "\"" + s.Replace("\"", "\"\"") + "\"" : s;
        }
        static double Mid(double bid, double ask) { return bid > 0 && ask >= bid ? bid + (ask - bid)/2 : double.NaN; }
        const string Header = "time,event,route,signal_account,target_account,instrument,parent,order,quantity,price,signal_price,decision_bid,decision_ask,decision_mid,fill_bid,fill_ask,fill_mid,forecast,realized,deadline,kind,reason,tick_size,point_value,style,sigma,fast,session_end";
        void Commit()
        {
            Save();
            string logs = Path.Combine(directory, "logs");
            foreach (var b in live)
            {
                foreach (var day in b.Core.Events.GroupBy(x => x.Time.Date))
                {
                    Directory.CreateDirectory(logs);
                    string path = Path.Combine(logs, day.Key.ToString("yyyy-MM-dd", Inv) + ".csv");
                    using (var fs = new FileStream(path, FileMode.Append, FileAccess.Write, FileShare.Read))
                    using (var w = new StreamWriter(fs, new UTF8Encoding(false)))
                    {
                        if (fs.Length == 0) w.WriteLine(Header);
                        foreach (var a in day)
                        {
                            if (a.Event == "alarm") Alarm(a.Account + " " + a.Instrument + " " + a.Reason);
                            object[] fields = { a.Time, a.Event, a.Route, a.SignalAccount, a.Account, a.Instrument, a.Parent, a.Order,
                                a.Quantity, a.Price, a.SignalPrice, a.DecisionBid, a.DecisionAsk, Mid(a.DecisionBid,a.DecisionAsk),
                                a.Bid, a.Ask, Mid(a.Bid,a.Ask), a.Forecast, a.Realized, a.Deadline, a.Kind, a.Reason,
                                b.Core.Config.TickSize, b.Core.Config.PointValue, a.Style, a.SigmaTicks, a.Fast, a.SessionEnd };
                            w.WriteLine(string.Join(",", fields.Select(Field)));
                        }
                        w.Flush(); fs.Flush(true);
                    }
                }
                b.Core.Events.Clear();
            }
        }
        void CancelKnown(DateTime now, bool explicitControl = false)
        {
            var pending = new List<(LiveBook Book, Order Order)>();
            foreach (var b in live)
            {
                var candidates = explicitControl && b.Core.Suspended ? b.Core.Tickets : b.Core.ActiveTickets;
                foreach (var t in candidates.Where(t => b.Core.Suspended || t.Parts.Any(p => p.Priority == 2 && p.Filled < p.Quantity)))
                {
                    b.Orders.TryGetValue(t.Id,out var order);
                    if (order == null && t.Terminal) continue;
                    if (!Bound(b) || order == null) { Alarm("Cancel unconfirmed " + t.Id); continue; }
                    if (!Active(order.OrderState) || order.OrderState == OrderState.CancelPending || order.OrderState == OrderState.CancelSubmitted) continue;
                    t.CancelSent = now;
                    b.Core.Events.Add(new Audit { Time = now, Event = "cancel_request", Account = b.Core.Config.Account,
                        Instrument = b.Instrument.FullName, Order = t.Id, Reason = "Cancel owned order" });
                    pending.Add((b,order));
                }
            }
            try { Commit(); } catch { damaged = true; Alarm("Cannot save cancels. Check broker orders."); }
            foreach (var action in pending)
            {
                try { RejectIf(!Bound(action.Book),"Target connection changed."); action.Book.Target.Cancel(new[] { action.Order }); }
                catch { Alarm("Cancel uncertain. Check broker orders."); }
            }
            foreach (var action in pending) ApplyOrder(action.Book,OrderSnapshot.Read(action.Order),now);
            if (pending.Count > 0 && !damaged) Commit();
        }
        void Fault(string reason)
        {
            DateTime now = WorkerClock.Now;
            foreach (var b in live) b.Core.Halt(reason, now);
            try { CancelKnown(now); } catch { damaged = true; }
            Alarm(reason);
        }
        static bool Outside(Frame f) { return f == null || f.SessionStart == default || f.Now < f.SessionStart || f.Now >= f.SessionEnd; }
        public WorkerView View()
        {
            owner.VerifyAccess();
            var v = new WorkerView { Running = running, CanDetach = running && Flat(), TargetOffline = live.Any(b => !Connected(b.Target)), Alarms = new List<string>(alarms) };
            foreach (var b in live)
                foreach (var r in b.Core.Routes)
                    v.Routes.Add(new WorkerRouteStatus { Id = r.Config.Id, Wanted = r.Wanted, Virtual = r.Virtual,
                        Working = b.Core.ActiveTickets.Sum(t => t.Side * t.Parts.Where(p=>p.Route==r.Config.Id).Sum(p=>p.Quantity-p.Filled)),
                        State = b.Core.Blocked ? "Blocked" : b.Core.Suspended ? "Suspended" : b.Core.Stopping ? "Flattening" :
                        r.Missing ? "Signal absent" : r.SignalStale ? "Signal unavailable" : r.Waiting ? "Waiting for flat" : r.EntryPaused ? "Entries paused" :
                        b.Core.EntriesStopped ? "Entries stopped" : Outside(b.Core.Market) ? "Outside session" : !b.Core.Fresh(b.Core.Market) ? "No fresh quote" :
                        b.Feed != null && !b.Feed.HistoryLoaded ? "Running, no volume history" : "Running",
                        Result = r.RealizedPnl });
            return v;
        }
        bool Flat()
        {
            return !damaged && live.All(b => !b.Core.Blocked && b.Core.Routes.All(r=>r.Virtual==0) && b.Core.ActiveTickets.Count == 0);
        }
        public void Finish()
        {
            owner.VerifyAccess();
            RejectIf(!running || !Flat(), "Finish requires flat and no working orders.");
            foreach (var b in live)
            {
                RejectIf(!Connected(b.Target), "Connect target to finish.");
                CheckOrders(b, true, WorkerClock.Now);
                RejectIf(Actual(b) != b.Core.Foreign, "Position changed before finishing.");
            }
            var books = disk.Books; var receipts = disk.Receipts;
            disk.NextFreshStart = books.Max(b => b.LimitsExpire());
            disk.Books = new List<Book>(); disk.Receipts = new List<WorkerSignalReceipt>();
            try { Save(); } catch { disk.Books = books; disk.Receipts = receipts; throw; }
            running = false; Detach();
        }
        void Detach()
        {
            Interlocked.Increment(ref lifetime); timer.Stop();
            foreach (var stop in unsubscribe) stop();
            unsubscribe.Clear();
            foreach (var f in feeds.Values) f.Dispose();
            feeds.Clear(); live.Clear(); liveAuthorization.Clear();
        }
        public void Dispose()
        {
            owner.VerifyAccess();
            if (disposed) return;
            disposed = true;
            if (running)
            {
                Alarm("Monitoring ended. Check broker positions, exits and stops.");
                try { CancelKnown(WorkerClock.Now); } catch { Alarm("Unload cancel or checkpoint failed."); }
            }
            running = false;
            try { Detach(); } finally { timer.Tick -= OnTimer; instanceLease.Dispose(); }
        }
    }

    // Only the small tape accumulator is shared with the market-data callback. Bars and
    // the engine belong to the runtime dispatcher. No NT API call is made under tapeLock.
    internal sealed class TargetFeed : IDisposable
    {
        readonly object tapeLock = new object();
        readonly Instrument instrument;
        readonly Dispatcher owner;
        readonly Action<string> failure;
        readonly VolumeProfile profile = new VolumeProfile();
        BarsRequest bars, cashBars;
        Calendar sessions, completedSessions, cashSessions;
        DateTime closedBefore, stamp, subscribedAt;
        string requestProblem;
        DateTime profileMinute;
        VolumeEstimate estimate;
        readonly Queue<TapeBar> completed = new Queue<TapeBar>();
        TapeBar minute;
        bool disposed;
        class TapeBar
        {
            internal DateTime Time;
            internal long Volume;
            internal double O,H,L,C;
        }
        static DateTime Floor(DateTime t) { return t.AddTicks(-(t.Ticks % TimeSpan.TicksPerMinute)); }
        internal volatile bool HistoryLoaded;
        bool historyNoted;
        readonly Action<string> report;
        public TargetFeed(Instrument inst, Dispatcher owner, Action<string> failure, Action<string> report = null)
        {
            this.instrument = inst; this.owner = owner; this.failure = failure; this.report = report;
            subscribedAt = WorkerClock.Now;
            try
            {
                Request(ref bars,64,TradingHours.UseInstrumentSettingsInstance,LoadHistory);
                var th = TradingHours.Get("US Equities RTH");
                if (th != null)
                    Request(ref cashBars,4,th,r => cashSessions = r == null ? null : new Calendar(r));
                // Session times from the instrument's trading hours at once; the minute bars (volume history) replace them when they come.
                // Market Replay never answered the request in the acceptance test (2026-12-01): without the history the sizes fall back
                // to the fallback quantity and the minute's own volume, as the engine does for any minute without a forecast.
                var hours = instrument.MasterInstrument.TradingHours;
                if (hours != null) { sessions = new Calendar(hours); completedSessions = new Calendar(hours); }
                instrument.MarketData.Update += OnMarketData;
            }
            catch { Dispose(); throw; }
        }
        void Request(ref BarsRequest request, int days, TradingHours hours, Action<BarsRequest> load)
        {
            request = new BarsRequest(instrument, subscribedAt.AddDays(-days), subscribedAt) {
                BarsPeriod = new BarsPeriod { BarsPeriodType = BarsPeriodType.Minute, Value = 1 },
                TradingHours = hours
            };
            request.Request((r,error,text) => {
                if (owner.HasShutdownStarted) return;
                owner.BeginInvoke(new Action(() => {
                    if (disposed) return;
                    requestProblem = error != ErrorCode.NoError ? error + (string.IsNullOrEmpty(text) ? "" : ": " + text) : r?.Bars == null ? "no bars" : null;
                    try { load(requestProblem == null ? r : null); profileMinute = default; }
                    catch (Exception e) { sessions = null; failure(instrument.FullName + " (" + e.GetType().Name + ": " + e.Message + ")"); }
                }));
            });
        }
        sealed class Calendar
        {
            readonly SessionIterator iterator;
            internal DateTime Start, End;
            internal Calendar(BarsRequest request) { iterator = new SessionIterator(request.Bars); }
            internal Calendar(TradingHours hours) { iterator = new SessionIterator(hours); }
            internal bool Contains(DateTime t)
            {
                if (t >= End)
                {
                    iterator.GetNextSession(t,false);
                    Start = iterator.ActualSessionBegin; End = iterator.ActualSessionEnd;
                }
                return Start <= t && t < End;
            }
        }
        void LoadHistory(BarsRequest request)
        {
            if (request == null) { failure(instrument.FullName + " (bars request: " + requestProblem + ")"); return; }
            var data = request.Bars;
            var history = new Calendar(request);
            for (int j = 0; j < data.Count; j++)
            {
                var time = data.GetTime(j);
                if (time > Floor(subscribedAt)) break;
                var m = time.AddMinutes(-1);
                if (history.Contains(m))
                    profile.CompleteMinute(history.Start,history.End,m,data.GetVolume(j),data.GetOpen(j),data.GetHigh(j),data.GetLow(j),data.GetClose(j),instrument.MasterInstrument.TickSize);
            }
            sessions = new Calendar(request); completedSessions = new Calendar(request);
            HistoryLoaded = true;
            var probe = new Calendar(request); bool inside = probe.Contains(WorkerClock.Now);
            report?.Invoke(instrument.FullName + ": " + data.Count.ToString(CultureInfo.InvariantCulture) + " minute bars" +
                (data.Count > 0 ? " to " + data.GetTime(data.Count - 1).ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture) : "") +
                "; session now " + (inside ? probe.Start.ToString("MM-dd HH:mm", CultureInfo.InvariantCulture) + " to " + probe.End.ToString("MM-dd HH:mm", CultureInfo.InvariantCulture) : "none"));
        }
        void FinishMinute()
        {
            if (minute != null && minute.Time >= subscribedAt)
            {
                if (completed.Count == 1440) completed.Dequeue();
                completed.Enqueue(minute);
            }
            minute = null;
        }
        void OnMarketData(object sender, MarketDataEventArgs e)
        {
            var type = e.MarketDataType;
            var price = e.Price;
            var volume = e.Volume;
            var time = e.Time;
            WorkerClock.Saw(time);
            lock (tapeLock)
            {
                switch (type)
                {
                    case MarketDataType.Bid when time >= tape.BidAt:
                        tape.Bid = volume > 0 ? price : 0; tape.BidAt = time; break;
                    case MarketDataType.Ask when time >= tape.AskAt:
                        tape.Ask = volume > 0 ? price : 0; tape.AskAt = time; break;
                    case MarketDataType.Last when price > 0 && !double.IsInfinity(price) && volume > 0 && time >= tape.TradeAt && time >= closedBefore:
                        var slot = Floor(time);
                        if (minute == null || slot > minute.Time)
                        {
                            FinishMinute();
                            minute = new TapeBar { Time = slot, O = price, H = price, L = price };
                        }
                        minute.Volume += volume; minute.C = price; minute.H = Math.Max(price,minute.H); minute.L = Math.Min(price,minute.L);
                        tape.Volume = minute.Volume; tape.TradeAt = time; break;
                    default: return;
                }
                if (time > tape.At) tape.At = time;
                history[cursor] = tape;
                cursor = (cursor+1) % history.Length;
                if (count < history.Length) count++;
            }
        }
        struct Quote
        {
            internal DateTime At, BidAt, AskAt, TradeAt;
            internal double Bid, Ask;
            internal long Volume;
            internal void Fill(Frame f, int? freshness = null)
            {
                if (TradeAt <= f.Now && Floor(TradeAt) == Floor(f.Now)) f.Realized = Volume;
                if (At > f.Now) return;
                var quoted = BidAt < AskAt ? BidAt : AskAt;
                if (freshness.HasValue && (f.Now - quoted).TotalSeconds > freshness.Value) return;
                f.LastTick = freshness.HasValue || quoted < TradeAt ? quoted : TradeAt;
                f.Bid = Bid; f.Ask = Ask;
            }
        }
        Quote tape;
        readonly Quote[] history = new Quote[8192];
        int cursor, count;
        readonly Queue<Frame> minuteInputs = new Queue<Frame>();
        internal Frame AsOf(DateTime time, int freshSeconds)
        {
            var slot = Floor(time);
            var input = minuteInputs.LastOrDefault(x => Floor(x.Now)==slot && x.Now <= time);
            var f = new Frame { Now = time, Forecast = input?.Forecast ?? -1, Fast = input?.Fast ?? true,
                SigmaTicks = input?.SigmaTicks ?? double.NaN, SessionStart = input?.SessionStart ?? DateTime.MinValue,
                SessionEnd = input?.SessionEnd ?? DateTime.MinValue };
            if (input == null && time >= subscribedAt && time <= WorkerClock.Now && sessions?.Contains(time) == true)
            { f.SessionStart = sessions.Start; f.SessionEnd = sessions.End; }
            lock (tapeLock)
            {
                for (int j = 1; j <= count; j++)
                {
                    var q = history[(cursor-j+history.Length) % history.Length];
                    if (q.At > time) continue;
                    q.Fill(f,freshSeconds);
                    break;
                }
            }
            return f;
        }
        internal Frame Snapshot(DateTime now, bool connected)
        {
            var slot = Floor(now);
            var ready = new List<TapeBar>();
            var f = new Frame { Now = now, Connected = connected };
            lock (tapeLock)
            {
                if (minute != null && minute.Time < slot) FinishMinute();
                if (slot > closedBefore) closedBefore = slot;
                while (sessions != null && completed.Count > 0 && completed.Peek().Time < slot)
                    ready.Add(completed.Dequeue());
                tape.Fill(f);
            }
            if (!HistoryLoaded && !historyNoted && now - subscribedAt > TimeSpan.FromMinutes(1))
            {
                historyNoted = true;
                report?.Invoke(instrument.FullName + ": no minute bars after a minute (" + (requestProblem ?? "no answer") + "); sizes from the fallback quantity and the minute's own volume");
            }
            if (sessions == null || now < stamp) return f;
            stamp = now;
            foreach (var bar in ready)
            {
                if (completedSessions.Contains(bar.Time))
                    profile.CompleteMinute(completedSessions.Start,completedSessions.End,bar.Time,bar.Volume,bar.O,bar.H,bar.L,bar.C,instrument.MasterInstrument.TickSize);
            }
            if (!sessions.Contains(now)) return f;
            f.SessionStart = sessions.Start; f.SessionEnd = sessions.End;
            bool updated = profileMinute != slot || ready.Count > 0;
            if (updated)
            {
                bool cashFast = cashSessions == null || (cashSessions.Contains(now) &&
                    (slot < cashSessions.Start.AddMinutes(5) || slot >= cashSessions.End.AddMinutes(-5)));
                estimate = profile.Estimate(sessions.Start,sessions.End,slot,cashFast); profileMinute = slot;
            }
            f.Forecast = estimate.Forecast; f.Fast = estimate.Fast; f.SigmaTicks = estimate.SigmaTicks;
            if (updated)
            { minuteInputs.Enqueue(f); if (minuteInputs.Count > 5) minuteInputs.Dequeue(); }
            return f;
        }
        public void Dispose()
        {
            disposed = true; instrument.MarketData.Update -= OnMarketData;
            bars?.Dispose(); cashBars?.Dispose();
        }
    }
}

namespace NinjaTrader.NinjaScript.AddOns
{
    using System.Windows;
    using NinjaTrader.Gui;
    using NinjaTrader.Gui.Tools;
    using NinjaTrader.NinjaScript.AddOns.AtsWork;

    public class AtsOrderWorker : AddOnBase
    {
        private bool active;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "AtsOrderWorker";
                Description = "Work strategy positions on a separate target account";
            }
            else if (State == State.Active) { AtsOrderWorkerWindow.Unloading = false; active = true; }
            else if (State == State.Terminated && active)
            {
                active = false;
                AtsOrderWorkerWindow.Shutdown();
            }
        }

        static NTMenuItem Menu(Window window)
        {
            return (window as ControlCenter)?.FindFirst("ControlCenterMenuItemNew") as NTMenuItem;
        }
        protected override void OnWindowCreated(Window window)
        {
            var menu = Menu(window);
            if (menu == null || menu.Items.OfType<NTMenuItem>().Any(i => ReferenceEquals(i.Tag,this))) return;
            var item = new NTMenuItem { Header = "Ats Order Worker", Tag = this,
                Style = window.TryFindResource("MainMenuItem") as System.Windows.Style };
            item.Click += OpenWorker;
            menu.Items.Add(item);
        }
        private static void OpenWorker(object sender, RoutedEventArgs args) { AtsOrderWorkerWindow.OpenOrActivate(); }
        protected override void OnWindowDestroyed(Window window)
        {
            var menu = Menu(window);
            var item = menu?.Items.OfType<NTMenuItem>().FirstOrDefault(i => ReferenceEquals(i.Tag,this));
            if (item == null) return;
            item.Click -= OpenWorker;
            menu.Items.Remove(item);
        }
    }
}
