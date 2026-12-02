using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Xml;
using System.Xml.Serialization;

namespace NinjaTrader.NinjaScript.AddOns.AtsWork
{
    // One digest and XML payload in the same atomic replacement.
    internal static class WorkerCheckpoint
    {
        public static void Write(Stream file, XmlSerializer codec, object data)
        {
            file.Position = 32;
            using (var hash = SHA256.Create())
            using (var xml = new CryptoStream(file, hash, CryptoStreamMode.Write, true))
            {
                codec.Serialize(xml, data);
                xml.FlushFinalBlock();
                file.Position = 0;
                file.Write(hash.Hash, 0, 32);
            }
        }
        public static object Read(Stream file, XmlSerializer codec)
        {
            var digest = new byte[32];
            using (var hash = SHA256.Create())
                if (file.Read(digest, 0, 32) != 32 || !digest.SequenceEqual(hash.ComputeHash(file)))
                    throw new InvalidDataException("Invalid checkpoint digest");
            file.Position = 32;
            using (var xml = XmlReader.Create(file, new XmlReaderSettings { XmlResolver = null, DtdProcessing = DtdProcessing.Prohibit }))
                return codec.Deserialize(xml);
        }
    }

    public enum ExitKind { Signal, Stop, Target, Session, Missing, Flatten, Now, Protection }
    public enum Style { Market, Limit, StopMarket }
    public enum Answer { Working, Filled, Cancelled, Rejected, Unknown }
    public enum ActionKind { Submit, Cancel }

    public class BookSettings
    {
        public string Account = "target 1", Instrument = "", Root = "ES";
        public double TickSize = .25, PointValue = 50, WorkedShare = .05, InstantShare = .01;
        public int MaxPosition { get; set; } = 100;
        public int MaxOrder { get; set; } = 20;
        public int MaxOrdersPerMinute { get; set; } = 12;
        public int NoEntryLastMinutes { get; set; } = 5;
        public int SliceSeconds { get; set; } = 10;
        public int FreshSeconds { get; set; } = 10;
        public int AckSeconds { get; set; } = 10;
        public int RetrySeconds { get; set; } = 5;
        public int MaxRetries { get; set; } = 2;
        public int FallbackContracts { get; set; } = 1;
        public int ProtectionTicks { get; set; }
        public double DailyLoss { get; set; } = 1000;
        public double MaxSpreadTicks = 4;
        [XmlIgnore] public int WholeSpreadTicks { get => checked((int)MaxSpreadTicks); set => MaxSpreadTicks = value; }
        public static bool Supports(string root) { return root=="ES" || root=="NQ" || root=="MES" || root=="MNQ"; }
        public static BookSettings ForRoot(string root)
        {
            var s = new BookSettings { Root = root };
            switch (root)
            {
                case "ES": break;
                case "MES": s.WorkedShare = .03; s.InstantShare = .0075; s.PointValue = 5; break;
                case "NQ": s.WorkedShare = .03; s.InstantShare = .0075; s.PointValue = 20; break;
                case "MNQ": s.WorkedShare = .02; s.InstantShare = .005; s.PointValue = 2; break;
                default: throw new ArgumentException("Unsupported instrument root");
            }
            return s;
        }
    }

    public class RouteSettings
    {
        public string Id = "", SignalAccount = "signal 1";
        public int Multiplier { get; set; } = 1;
        public int EntryMinutes { get; set; } = 3;
        public int ExitMinutes { get; set; } = 3;
        public int LeadMinutes { get; set; }
        public int MaxContracts { get; set; } = 20;
        public int PassiveSeconds { get; set; }
        public double WorkedShare { get; set; } = .05;
        public double InstantShare { get; set; } = .01;
        public bool Enabled { get; set; } = true;
        public bool MirrorTargets { get; set; }
        public bool KeepOnMissing;
        [XmlIgnore] public bool WorkOutIfMissing { get => !KeepOnMissing; set => KeepOnMissing = !value; }
        internal RouteSettings Copy() => (RouteSettings)MemberwiseClone();
    }

    public class Frame
    {
        // Now and all other timestamps use the same NT clock. SessionEnd is exclusive.
        // Forecast < 0 means unavailable. Realized is cumulative external volume this minute.
        public DateTime Now, SessionStart, SessionEnd, LastTick;
        public double Bid, Ask, Forecast = -1, Realized, SigmaTicks = -1;
        public bool Connected, CancellationConnected, Fast;
    }
    public class RouteState
    {
        public RouteSettings Config = new RouteSettings();
        [XmlIgnore] public bool SignalStale;
        public int Virtual, Wanted, SignalPosition, Generation, Retries, Used, InstantUsed;
        public double Average, RealizedPnl, SignalPrice, TargetPrice;
        public bool BudgetInstant;
        public bool Seen, Waiting, Missing, EntryPaused, Expired, SessionLocked;
        public int CrossRemaining, MirrorCredit;
        public DateTime Start, EntryEnd, ExitEnd, RetryAfter, BudgetMinute;
        public int Quota, Released, BudgetGeneration = -1, BudgetPriority = -1, BudgetSlice = -1;
        public string EntryParent, ExitParent;
        public ExitKind Reason;
    }
    public class ParentState
    {
        public string Id, Route, Kind;
        public int Quantity, Done;
        public DateTime Deadline;
        public double SignalPrice, Bid, Ask;
        public bool Closed;
    }
    public class Allocation
    {
        public string Route;
        public int Quantity, Filled, Priority, Generation;
        public bool Instant;
        public string Parent;
    }
    public class Ticket
    {
        public string Id, Purpose;
        public Style Type;
        public int Side, Quantity, Filled;
        public double Price, FilledValue, Bid, Ask;
        public DateTime Sent, CancelAt, CancelSent, LastAnswer;
        public bool Terminal, Acknowledged, PassiveTimedOut;
        internal bool Resting { get { return Purpose=="Mirror" || Purpose=="Protection"; } }
        public List<Allocation> Parts = new List<Allocation>();
    }
    public class Command
    {
        public ActionKind Action;
        public string OrderId;
        public Style Type;
        public int SignedQuantity;
        public double Price;
    }
    public class Audit
    {
        public DateTime Time, Deadline, SessionEnd;
        public string Kind, Style;
        public string Event, Route, Parent, Order, Reason, Instrument, Account, SignalAccount;
        public int Quantity;
        public double Price, SignalPrice, Bid, Ask, DecisionBid, DecisionAsk, Forecast, Realized, SigmaTicks;
        public bool Fast;
    }

    // The caller serializes access and persists the book before sending commands.
    // Terminal tickets fence delayed/duplicate cumulative updates by durable order identity.
    public class Book
    {
        public BookSettings Config = new BookSettings();
        public List<RouteState> Routes = new List<RouteState>();
        public List<ParentState> Parents = new List<ParentState>();
        public List<Ticket> Tickets = new List<Ticket>();
        public string Prefix = "AW";
        public long Sequence;
        public int Foreign, Used, InstantUsed, ExternalQuantity;
        public double ExternalAverage;
        public bool RetryPassiveSlice;
        public bool Blocked, EntriesStopped, Stopping, Urgent, Suspended;
        public string Alarm = "";
        string capacityWarning;
        public DateTime Minute, LastSlice, LastClock, KnownSession, KnownSessionEnd;
        public List<DateTime> SubmitTimes = new List<DateTime>();
        [XmlIgnore] public List<Audit> Events = new List<Audit>();
        [XmlIgnore] public Frame Market = new Frame();

        // Terminal ticket IDs fence late fills. Closed parents are retained in the audit.
        Dictionary<string,Ticket> ticketIndex;
        List<Ticket> openTickets;
        internal IReadOnlyList<Ticket> ActiveTickets { get { IndexHistory(); return openTickets; } }
        internal void MarkSubmitted(Ticket t, DateTime now)
        {
            int i = SubmitTimes.LastIndexOf(t.Sent);
            if (i < 0 || now < t.Sent || Slot(now) != Slot(t.Sent))
                throw new InvalidOperationException("Submission is outside its reserved minute");
            SubmitTimes[i] = now;
        }
        internal DateTime LimitsExpire()
        {
            DateTime rate = SubmitTimes.Count == 0 ? default : SubmitTimes.Max().AddMinutes(1);
            return Used > 0 && Minute.AddMinutes(1) > rate ? Minute.AddMinutes(1) : rate;
        }
        void IndexHistory()
        {
            if (ticketIndex != null) return;
            ticketIndex = Tickets.ToDictionary(t=>t.Id,StringComparer.Ordinal);
            openTickets = Tickets.Where(t=>!t.Terminal).ToList();
        }
        public Ticket FindTicket(string id)
        {
            IndexHistory();
            Ticket t;
            return id != null && ticketIndex.TryGetValue(id,out t) ? t : null;
        }

        public Book() {}
        public Book(BookSettings settings, int foreign, string prefix = "AW")
        {
            Config = settings; Foreign = foreign; Prefix = prefix; Validate();
        }
        public RouteState Add(RouteSettings settings)
        {
            if (Routes.Any(other => other.Config.Id == settings.Id)) throw new ArgumentException("Duplicate route");
            ValidateRoute(settings);
            var r = new RouteState { Config = settings }; Routes.Add(r); return r;
        }

        internal static bool Finite(double value) { return !double.IsNaN(value) && !double.IsInfinity(value); }
        static bool Positive(double value) { return Finite(value) && value > 0; }
        static bool Share(double value) { return Positive(value) && value <= 1; }
        static DateTime Slot(DateTime t) { return t.AddTicks(-(t.Ticks % TimeSpan.TicksPerMinute)); }
        static bool Within(int n, int maximum) { return n >= 1 && n <= maximum; }
        static int Ceil(int n, int d) { return n == 0 ? 0 : 1 + (n - 1) / d; }

        // The first limit that is wrong, in the window's words (null: all right).
        static string LimitProblem(BookSettings s, int foreign)
        {
            if (!Positive(s.TickSize) || !Positive(s.PointValue)) return "tick size and point value must be positive";
            if (!Share(s.WorkedShare) || !Share(s.InstantShare) || s.InstantShare > s.WorkedShare)
                return "the shares must lie above 0 and at most 1, the immediate share not above the worked share";
            if (!Within(s.MaxPosition,1000000)) return "Book max must lie between 1 and 1,000,000";
            if (!Within(s.MaxOrder,1000000)) return "Order max must lie between 1 and 1,000,000";
            if (s.MaxOrdersPerMinute < 1) return "Orders/min must be at least 1";
            if (!Within(s.SliceSeconds,60) || 60 % s.SliceSeconds != 0) return "Slice sec must divide 60";
            if (s.FreshSeconds < 1 || s.AckSeconds < 1 || s.RetrySeconds < 1) return "Stale sec, Ack sec and Retry sec must be at least 1";
            if (s.MaxRetries < 0 || s.NoEntryLastMinutes < 0) return "Exit retries and Entry cutoff min must not be negative";
            if (s.FallbackContracts < 1) return "Fallback qty must be at least 1";
            if (!Positive(s.MaxSpreadTicks)) return "Spread ticks must be positive";
            if (!Positive(s.DailyLoss)) return "Daily loss $ must be positive";
            if (s.ProtectionTicks < 0) return "Protect ticks must not be negative";
            if (s.ProtectionTicks > 0 && s.MaxPosition > s.MaxOrder)
                return "with a protective stop (Protect ticks above 0) Book max must not exceed Order max: the stop covers the whole position in one order";
            if (s.ProtectionTicks > 0 && s.MaxOrdersPerMinute < 2) return "with a protective stop Orders/min must be at least 2 (one is kept for moving the stop)";
            if (s.ProtectionTicks > 0 && foreign != 0) return "a protective stop needs a book without a foreign position";
            return null;
        }

        public void Validate()
        {
            var s = Config;
            string problem = LimitProblem(s, Foreign);
            if (problem != null)
                throw new ArgumentException("Invalid book limits: " + problem + ".");
            foreach (var r in Routes) ValidateRoute(r.Config);
            if (string.IsNullOrWhiteSpace(Prefix) || Sequence < 0 || Sequence==long.MaxValue ||
                Used!=Routes.Sum(r=>(long)r.Used) || InstantUsed!=Routes.Sum(r=>(long)r.InstantUsed) ||
                (KnownSessionEnd!=default && KnownSessionEnd<=KnownSession) ||
                Math.Abs((long)Foreign)>s.MaxPosition || Math.Abs((long)Foreign+ExternalQuantity)>s.MaxPosition ||
                Routes.Any(r=>Math.Abs((long)r.Virtual)>r.Config.MaxContracts || Math.Abs((long)r.Wanted)>r.Config.MaxContracts ||
                    r.InstantUsed<0 || r.InstantUsed>r.Used || r.Released<0 || r.Released>r.Quota ||
                    r.MirrorCredit<0 || r.MirrorCredit>r.Config.MaxContracts || r.CrossRemaining<0 || r.Retries<0 || r.Generation<0 ||
                    r.BudgetSlice < -1 || r.BudgetSlice >= 60/s.SliceSeconds || !Finite(r.RealizedPnl) || !Finite(r.SignalPrice) || !Finite(r.TargetPrice)
                    || (r.Virtual!=0 && !Positive(r.Average))) ||
                Routes.Select(r=>r.Config.Id).Distinct(StringComparer.Ordinal).Count()!=Routes.Count ||
                Routes.Sum(r=>(long)r.Virtual)!=ExternalQuantity ||
                (ExternalQuantity!=0 && !Positive(ExternalAverage)))
                throw new ArgumentException("Invalid saved route inventory or order namespace");
            IndexHistory();
            var routeIds = new HashSet<string>(Routes.Select(r=>r.Config.Id),StringComparer.Ordinal);
            var ids = new HashSet<string>(StringComparer.Ordinal);
            foreach (var p in Parents)
            {
                if (!ValidId(p.Id,ids) || p.Quantity==0 || p.Done<0 || p.Done>Math.Abs((long)p.Quantity)
                    || !routeIds.Contains(p.Route)) throw new ArgumentException("Invalid saved parent");
            }
            foreach (var t in Tickets)
            {
                bool validType = t.Type==Style.Market ? t.Purpose=="Market" && t.Price==0 :
                    Positive(t.Price) && (t.Type==Style.Limit ? t.Purpose=="Near" || t.Purpose=="Mirror" :
                        t.Type==Style.StopMarket && t.Purpose=="Protection");
                if (!validType || !ValidId(t.Id,ids) || Math.Abs((long)t.Side)!=1 || t.Quantity<1 || t.Quantity>s.MaxOrder ||
                    t.Filled<0 || t.Filled>t.Quantity || (t.Filled!=0 && !Positive(t.FilledValue)) ||
                    t.Parts.Any(a=>a.Quantity<1 || a.Filled<0 || a.Filled>a.Quantity ||
                        !routeIds.Contains(a.Route) || a.Priority<0 || a.Priority>2 ||
                        (t.Resting ? a.Parent!=null || a.Priority!=(t.Purpose=="Mirror" ? 1 : 0) :
                            a.Parent==null || (!t.Terminal && !ParentMatches(a.Parent,a.Route,a.Priority==2,t.Side)))) ||
                    t.Parts.Sum(a=>(long)a.Quantity)!=t.Quantity || t.Parts.Sum(a=>(long)a.Filled)!=t.Filled)
                    throw new ArgumentException("Invalid saved order or allocation");
            }
            foreach (int side in new[]{-1,1})
                if (side*((long)Foreign+ExternalQuantity)+openTickets.Where(t=>t.Side==side).Sum(t=>(long)t.Quantity-t.Filled)>s.MaxPosition)
                    throw new ArgumentException("Pending orders exceed book limit");
            var reservations = (from t in openTickets from a in t.Parts where a.Quantity>a.Filled
                select new { a.Route, a.Priority, Qty=t.Side*(a.Quantity-a.Filled) }).ToLookup(x=>x.Route);
            foreach (var r in Routes)
            {
                if (r.EntryParent!=null && !ParentMatches(r.EntryParent,r.Config.Id,true,Math.Sign(EntryNeed(r))) ||
                    r.ExitParent!=null && !ParentMatches(r.ExitParent,r.Config.Id,false,Math.Sign(ExitNeed(r))))
                    throw new ArgumentException("Saved route parent missing");
                var lots = reservations[r.Config.Id];
                foreach (int side in new[]{-1,1})
                {
                    var remaining = lots.Where(x=>Math.Sign(x.Qty)==side);
                    if (side*(long)r.Virtual+remaining.Sum(x=>(long)side*x.Qty)>r.Config.MaxContracts ||
                        remaining.Where(x=>x.Priority<2).Sum(x=>(long)side*x.Qty)>Math.Max(0L,-side*(long)r.Virtual))
                        throw new ArgumentException("Saved reservations exceed route inventory or limit");
                }
            }
            Parents.RemoveAll(p=>p.Closed);
        }
        bool ValidId(string id, HashSet<string> seen)
        {
            if (id==null || !id.StartsWith(Prefix,StringComparison.Ordinal) || !seen.Add(id)) return false;
            long generation;
            return long.TryParse(id.Substring(Prefix.Length),NumberStyles.AllowHexSpecifier,CultureInfo.InvariantCulture,
                out generation) && generation>0 && generation<=Sequence;
        }
        bool ParentMatches(string id, string route, bool entry, int side)
        {
            var p = Parent(id);
            return p!=null && p.Route==route && (p.Kind=="Entry")==entry && (side==0 || Math.Sign(p.Quantity)==side);
        }

        void ValidateRoute(RouteSettings s)
        {
            if (string.IsNullOrWhiteSpace(s.Id) || !Within(s.Multiplier,1000000)
                || !Within(s.EntryMinutes,1440) || !Within(s.ExitMinutes,1440)
                || s.LeadMinutes < 0 || s.LeadMinutes > 1440 || !Within(s.MaxContracts,1000000)
                || !Share(s.WorkedShare) || !Share(s.InstantShare) || s.InstantShare > s.WorkedShare
                || s.PassiveSeconds < 0 || (s.MirrorTargets && Config.ProtectionTicks > 0))
                throw new ArgumentException("Invalid route settings or incompatible resting orders");
        }

        RouteState Route(string id) { return Routes.First(r => r.Config.Id == id); }
        static double Mid(Frame f) { return f.Bid + (f.Ask - f.Bid) / 2; }
        internal bool Fresh(Frame f)
        {
            return Positive(f.Bid) && Positive(f.Ask) && f.Ask > f.Bid && f.LastTick <= f.Now
                && f.Now - f.LastTick <= TimeSpan.FromSeconds(Config.FreshSeconds);
        }
        static int Priority(RouteState r)
        {
            if (ExitNeed(r) == 0) return 2;
            return r.Reason == ExitKind.Stop || r.Reason == ExitKind.Protection || r.Reason == ExitKind.Now ? 0 : 1;
        }
        static int ExitNeed(RouteState r)
        {
            if (r.Virtual == 0) return 0;
            if (Math.Sign(r.Virtual) != Math.Sign(r.Wanted)) return -r.Virtual;
            return Math.Abs(r.Virtual) > Math.Abs(r.Wanted) ? r.Wanted - r.Virtual : 0;
        }
        static int EntryNeed(RouteState r)
        {
            return r.Wanted - r.Virtual - ExitNeed(r);
        }

        void Log(DateTime now, string ev, RouteState r = null, int qty = 0, double px = 0,
                 string note = "", Ticket t = null, ParentState p = null)
        {
            bool fresh = Fresh(Market);
            Events.Add(new Audit {
                Time = now, Event = ev, Instrument = Config.Instrument, Account = Config.Account,
                Route = r?.Config.Id ?? "", SignalAccount = r?.Config.SignalAccount ?? "",
                Quantity = qty, Price = px, Order = t?.Id ?? "", Parent = p?.Id ?? "",
                SignalPrice = p?.SignalPrice ?? r?.SignalPrice ?? 0,
                Kind = p?.Kind ?? r?.Reason.ToString() ?? "", Reason = note,
                Deadline = p?.Deadline ?? DateTime.MinValue, SessionEnd = Market.SessionEnd,
                DecisionBid = p?.Bid ?? t?.Bid ?? (fresh ? Market.Bid : 0),
                DecisionAsk = p?.Ask ?? t?.Ask ?? (fresh ? Market.Ask : 0),
                Bid = fresh ? Market.Bid : 0, Ask = fresh ? Market.Ask : 0, Forecast = Market.Forecast, Realized = Market.Realized,
                Style = t == null ? ev == "cross" ? "Cross" : "" : t.Purpose, Fast = Market.Fast, SigmaTicks = Market.SigmaTicks
            });
        }
        public void Halt(string message, DateTime now)
        {
            if (!Blocked || Alarm != message) Log(now,"alarm",note:message);
            Blocked = true; Alarm = message;
        }
        public void Reconcile(int actual, DateTime now)
        {
            if (Routes.Sum(r => (long)r.Virtual) != ExternalQuantity || (long)ExternalQuantity + Foreign != actual)
            {
                Suspended = true;
                Halt("Account position differs from ledger",now);
            }
            else if (Math.Abs((long)actual)>Config.MaxPosition) Halt("Account position exceeds limit",now);
        }

        string NewId() { return Prefix + (++Sequence).ToString("x", CultureInfo.InvariantCulture); }
        ParentState Parent(string id)
        {
            return id == null ? null : Parents.FirstOrDefault(p=>!p.Closed && p.Id==id);
        }
        ParentState NewParent(RouteState r, int qty, string kind, DateTime deadline, DateTime now, Ticket resting = null)
        {
            var p = new ParentState { Id = NewId(), Route = r.Config.Id, Quantity = qty, Kind = kind,
                SignalPrice = resting == null ? r.SignalPrice : 0, Deadline = deadline,
                Bid = resting?.Bid ?? (Fresh(Market) ? Market.Bid : 0), Ask = resting?.Ask ?? (Fresh(Market) ? Market.Ask : 0) };
            Parents.Add(p);
            Log(resting?.Sent ?? now,"parent",r,qty,p:p); return p;
        }

        void Change(RouteState r, int wanted, ExitKind reason, DateTime now, DateTime latestExit = default)
        {
            r.Wanted = wanted; r.Reason = reason; r.Start = Slot(now); r.Generation++;
            r.ExitEnd = r.Start.AddMinutes(r.Config.ExitMinutes);
            if (reason == ExitKind.Stop || reason == ExitKind.Now || reason == ExitKind.Flatten || reason == ExitKind.Protection)
                r.ExitEnd = r.Start.AddMinutes(1);
            if (Market.SessionEnd > now && (reason == ExitKind.Session || r.ExitEnd > Market.SessionEnd)) r.ExitEnd = Market.SessionEnd;
            if (latestExit!=default && r.ExitEnd > latestExit) r.ExitEnd = latestExit;
            r.EntryEnd = r.Start.AddMinutes(r.Config.EntryMinutes);
            if (Market.SessionEnd > now && r.EntryEnd > Market.SessionEnd) r.EntryEnd = Market.SessionEnd;
            r.Expired = false; r.CrossRemaining = 0;
            r.EntryParent = r.ExitParent = null;
            EnsureParents(r, now);
        }
        void EnsureParents(RouteState r, DateTime now)
        {
            int q = ExitNeed(r);
            if (q != 0 && r.ExitParent == null)
                r.ExitParent = NewParent(r,q,r.Reason.ToString(),r.ExitEnd,now).Id;
            q = EntryNeed(r);
            if (q != 0 && !r.Expired && r.EntryParent == null)
                r.EntryParent = NewParent(r,q,"Entry",r.EntryEnd,now).Id;
        }
        static int RawWanted(RouteState r, int position)
        {
            long target = (long)position * r.Config.Multiplier;
            return (int)Math.Min(r.Config.MaxContracts,Math.Max(-r.Config.MaxContracts,target));
        }
        public void Signal(string id, int position, double price, ExitKind reason, double targetPrice, DateTime now, bool adopt = false)
        {
            var r = Route(id);
            if (Market.Now == now && Market.SessionStart > KnownSession && InSession(Market)) ClockRules(Market);
            bool changed = !r.Seen || r.SignalPosition != position || r.Missing;
            r.TargetPrice = Positive(targetPrice) ? targetPrice : 0;
            if (!changed && !adopt) return;
            int oldTarget = RawWanted(r,r.SignalPosition);
            int newTarget = RawWanted(r,position);
            if (adopt || Math.Sign(oldTarget)!=Math.Sign(newTarget) || newTarget==0) r.MirrorCredit=0;
            else r.MirrorCredit = Math.Max(0,r.MirrorCredit-Math.Max(0,Math.Abs(oldTarget)-Math.Abs(newTarget)));
            if (!r.Seen || r.Missing) r.Waiting = position != 0 && !adopt;
            r.Missing = false; r.Seen = true; r.SignalPosition = position;
            if (position == 0 || adopt) r.Waiting = false;
            r.SignalPrice = Positive(price) ? price : 0;
            Log(now,"signal",r,position,price,reason.ToString());
            if (Stopping) return;
            if (r.SessionLocked)
            {
                if (ExitNeed(r) != 0 && Positive(price) && r.Reason != ExitKind.Stop &&
                    Math.Sign(oldTarget) == Math.Sign(r.Virtual) &&
                    (Math.Sign(newTarget) != Math.Sign(oldTarget) || Math.Abs(newTarget) < Math.Abs(oldTarget)))
                    Change(r,0,reason,now,r.ExitEnd);
                return;
            }
            int wanted = Math.Sign(newTarget)*Math.Max(0,Math.Abs(newTarget)-r.MirrorCredit);
            if (r.Waiting) wanted = r.Wanted;
            if (!r.Config.Enabled) wanted = 0;
            if (wanted != r.Wanted || (ExitNeed(r) != 0 && reason == ExitKind.Stop && reason != r.Reason))
                Change(r,wanted,reason,now);
        }
        public void Adopt(string id, DateTime now)
        {
            var r = Route(id);
            if (r.Seen && !r.Missing && r.Waiting)
                Signal(id,r.SignalPosition,r.SignalPrice,ExitKind.Signal,r.TargetPrice,now,true);
        }
        public void Absent(string id, DateTime now)
        {
            var r = Route(id);
            if (r.Missing) return;
            r.Missing = true; r.TargetPrice = 0; r.SignalPrice = 0;
            if (Stopping || r.SessionLocked) return;
            Change(r,r.Config.KeepOnMissing ? r.Virtual : 0,ExitKind.Missing,now);
        }

        public void StopEntries(DateTime now)
        {
            EntriesStopped = true;
            foreach (var r in Routes) r.Expired = true;
            Log(now,"control",note:"Stop entries");
        }
        public void Flatten(bool nowMarket, DateTime now, bool automatic = false)
        {
            bool wasSuspended = Suspended;
            if (!automatic && !Blocked) Suspended = false;
            if (Stopping && !wasSuspended && (!nowMarket || Urgent)) return;
            Stopping = EntriesStopped = true; Urgent = nowMarket || (Urgent && !wasSuspended);
            foreach (var r in Routes)
            {
                r.TargetPrice = 0; r.SignalPrice = 0; Change(r,0,Urgent ? ExitKind.Now : ExitKind.Flatten,now);
            }
            Log(now,"control",note:Urgent ? "Flatten now" : "Flatten worked");
        }
        public void CancelAll(DateTime now)
        {
            Suspended = true; EntriesStopped = true;
            Log(now,"control",note:"Cancel all and suspend");
        }

        static bool InSession(Frame f)
        {
            return f.SessionStart != default && f.SessionStart <= f.Now && f.Now < f.SessionEnd;
        }
        static bool Tradable(Frame f) { return f.Connected && InSession(f); }
        void SessionClose(RouteState r, DateTime now, DateTime end)
        {
            if (r.SessionLocked || Stopping) return;
            r.SessionLocked = true; r.TargetPrice = 0;
            if (r.Wanted == 0 && ExitNeed(r) != 0 && r.ExitEnd <= end) return;
            r.SignalPrice = 0; Change(r,0,ExitKind.Session,now,end);
        }
        void ClockRules(Frame f)
        {
            bool active = InSession(f), opening = active && KnownSession != f.SessionStart;
            foreach (var r in Routes)
            {
                if (KnownSession != default && (opening || (KnownSessionEnd != default && f.Now >= KnownSessionEnd)))
                    SessionClose(r,f.Now,KnownSessionEnd == default ? f.Now : KnownSessionEnd);
                if (opening && r.SessionLocked) { r.Waiting = r.SignalPosition != 0; r.SessionLocked = false; }
                int lead = r.Config.LeadMinutes > 0 ? r.Config.LeadMinutes : r.Config.ExitMinutes;
                if (f.SessionEnd != default && f.Now >= f.SessionStart && f.Now >= f.SessionEnd.AddMinutes(-lead))
                    SessionClose(r,f.Now,f.SessionEnd);
                if (f.Now >= r.EntryEnd || EntriesStopped || !r.Config.Enabled) r.Expired = true;
            }
            if (active) { KnownSession = f.SessionStart; KnownSessionEnd = f.SessionEnd; }
        }
        internal bool EntryAllowed(RouteState r, Frame f)
        {
            return !r.SignalStale && !EntriesStopped && !r.Expired && !r.EntryPaused && !r.Waiting && !r.Missing
                && r.Config.Enabled && !r.SessionLocked && Fresh(f) && f.Now < r.EntryEnd
                && f.Ask - f.Bid <= Config.MaxSpreadTicks * Config.TickSize
                && (f.SessionEnd - f.Now).TotalMinutes > Config.NoEntryLastMinutes;
        }
        int Cap(double share, Frame f, bool forecastOnly = false)
        {
            bool missing = !Finite(f.Forecast) || f.Forecast < 0;
            if (missing && forecastOnly) return Config.FallbackContracts;
            double volume = missing ? f.Realized : forecastOnly ? f.Forecast : Math.Min(f.Forecast, f.Realized);
            if (!Finite(volume) || volume <= 0) return 1;
            // The single-lot exception is per minute; rate and inventory limits still apply.
            int limit = Math.Max(1,(int)Math.Min(1000000,Math.Floor(volume * share * (f.Fast ? .75 : 1))));
            return missing ? Math.Min(limit,Config.FallbackContracts) : limit;
        }
        class Demand
        {
            public RouteState R;
            public int Side, Amount, Priority, Grant;
            public bool Instant;
            public ParentState Parent;
        }

        Demand Need(RouteState r, Frame f)
        {
            if (f.Now < r.RetryAfter) return null;
            int priority = Priority(r);
            int signed = priority == 2 ? EntryNeed(r) : ExitNeed(r);
            if (signed == 0 || (priority == 2 && !EntryAllowed(r,f))) return null;
            EnsureParents(r, f.Now);
            var parent = Parent(priority == 2 ? r.EntryParent : r.ExitParent);
            if (parent == null || Math.Sign(parent.Quantity) != Math.Sign(signed)) return null;
            var cfg = r.Config;
            if (r.BudgetMinute != Minute || r.BudgetGeneration != r.Generation || r.BudgetPriority != priority)
            {
                DateTime end = priority == 2 ? r.EntryEnd : r.ExitEnd;
                int periods = Math.Max(1,(int)Math.Ceiling((end - Minute).TotalMinutes));
                bool oneMinute = priority == 2 ? cfg.EntryMinutes == 1 : cfg.ExitMinutes == 1;
                int immediateForecast = Math.Min(Cap(cfg.InstantShare,f,true) - r.InstantUsed,
                                                 Cap(Config.InstantShare,f,true) - InstantUsed);
                r.BudgetInstant = r.Reason == ExitKind.Flatten || (r.Start==Minute && oneMinute &&
                    r.Reason!=ExitKind.Stop && Math.Abs(signed) <= immediateForecast);
                r.Quota = Ceil(Math.Abs(signed),periods);
                if (!Urgent) r.Quota = Math.Min(r.Quota,Cap(cfg.WorkedShare,f,true));
                r.Released = 0; r.BudgetMinute = Minute; r.BudgetGeneration = r.Generation;
                r.BudgetPriority = priority; r.BudgetSlice = -1;
            }
            bool instant = r.BudgetInstant;
            int left = Math.Min(Math.Min(Math.Abs(signed), Math.Abs(parent.Quantity) - parent.Done), r.Quota - r.Released);
            if (r.CrossRemaining>0) left = Math.Min(left,r.CrossRemaining);
            if (left <= 0) return null;
            bool fastExit = priority == 0 || r.Reason == ExitKind.Flatten || Urgent;
            int sliceCount = 60 / Config.SliceSeconds;
            int bucket = f.Now.Second / Config.SliceSeconds;
            int allowed = fastExit ? r.Quota : Ceil(r.Quota * (1 + bucket),sliceCount);
            if (!fastExit && bucket > r.BudgetSlice + 1)
                r.Released = Math.Max(r.Released,allowed - Ceil(r.Quota,sliceCount));
            r.BudgetSlice = bucket;
            left = Math.Min(allowed - r.Released, left);
            if (!Urgent)
            {
                left = Math.Min(left,Cap(cfg.WorkedShare,f) - r.Used);
                left = Math.Min(left,Cap(cfg.InstantShare,f) - (instant ? r.InstantUsed : 0));
            }
            return left < 1 ? null : new Demand { R=r, Side=Math.Sign(signed), Amount=left, Priority=priority,
                Instant=instant, Parent=parent };
        }

        // Largest remainders, in priority bands; an exact tie goes to the demand whose parent has the smaller share done, then to the lower
        // ordinal route ID (2026-12-01, Playback: with one contract a minute to share, the lower ID took every contract of an equal rival).
        static double Progress(Demand d)
        {
            return d.Parent == null || d.Parent.Quantity == 0 ? 0 : (double)d.Parent.Done / Math.Abs((long)d.Parent.Quantity);
        }
        static List<Demand> Allocate(List<Demand> list, int side, int budget)
        {
            var result = new List<Demand>();
            foreach (var d in list) d.Grant = 0;
            foreach (var group in list.Where(d => d.Side == side && d.Amount > 0)
                                      .OrderBy(d => d.Priority).ThenBy(d => d.R.Config.Id,StringComparer.Ordinal)
                                      .GroupBy(d => d.Priority))
            {
                if (budget <= 0) break;
                long total = group.Sum(d => (long)d.Amount);
                int take = (int)Math.Min(budget,total);
                foreach (var d in group) d.Grant = (int)((long)d.Amount*take/total);
                int extras = take-group.Sum(d=>d.Grant);
                foreach (var d in group.OrderByDescending(d=>(long)d.Amount*take%total).ThenBy(Progress).Take(extras)) d.Grant++;
                result.AddRange(group.Where(d=>d.Grant>0));
                budget -= take;
            }
            return result;
        }
        static double InventoryFill(ref int position, ref double average, int signed, double price)
        {
            int before = position;
            position = checked(before + signed);
            if (before == 0 || Math.Sign(before)==Math.Sign(signed))
            {
                average = (Math.Abs(before)*average + Math.Abs(signed)*price)/Math.Abs(position);
                return 0;
            }
            double profit = Math.Min(Math.Abs(before),Math.Abs(signed))*Math.Sign(before)*(price-average);
            if (position==0) average = 0;
            else if (Math.Sign(before)!=Math.Sign(position)) average = price;
            return profit;
        }
        void Cross(List<Demand> ds, Frame f)
        {
            if (!Fresh(f)) return;
            int lots = (int)Math.Min(1000000,Math.Min(ds.Where(d=>d.Side>0).Sum(d=>(long)d.Amount),
                                                   ds.Where(d=>d.Side<0).Sum(d=>(long)d.Amount)));
            foreach (int side in new[]{1,-1})
            foreach (var d in Allocate(ds,side,lots))
            {
                int q = d.Grant;
                d.R.RealizedPnl += Config.PointValue*InventoryFill(ref d.R.Virtual,ref d.R.Average,side*q,Mid(f)); d.R.Released += q; d.Amount -= q;
                d.R.CrossRemaining = Math.Max(0,d.R.CrossRemaining-q);
                d.Parent.Done += q; Log(f.Now,"cross",d.R,side*q,Mid(f),p:d.Parent);
            }
        }
        bool MirrorWanted(RouteState r)
        {
            return !r.SignalStale && r.Config.MirrorTargets && r.Config.Enabled && !r.Missing && !r.Waiting && !r.SessionLocked
                && r.Virtual != 0 && ExitNeed(r) == 0 && Positive(r.TargetPrice)
                && Math.Sign(r.SignalPosition) == Math.Sign(r.Virtual) && !Stopping;
        }

        double StopPrice(int net)
        {
            double ticks = ExternalAverage/Config.TickSize - Math.Sign(net)*Config.ProtectionTicks;
            return (net > 0 ? Math.Floor(ticks) : Math.Ceiling(ticks))*Config.TickSize;
        }

        void Maintain(Frame f, List<Command> commands, List<Demand> ds)
        {
            var timeout = TimeSpan.FromSeconds(Config.AckSeconds);
            foreach (var t in openTickets)
            {
                bool protects = t.Purpose=="Protection" && ExternalQuantity!=0 && t.Side*(t.Quantity-t.Filled)==-ExternalQuantity;
                if (((t.Type == Style.Market || t.Filled==t.Quantity) && t.Acknowledged &&
                    f.Now - t.LastAnswer >= timeout) ||
                    (!t.Acknowledged && f.Now - t.Sent >= timeout) ||
                    (t.CancelSent != default && f.Now - t.CancelSent >= timeout))
                    Halt("No order answer: " + t.Id,f.Now);
                string reason = null;
                if (Suspended || (Blocked && !protects)) reason = "Suspended";
                else if (Blocked) continue;
                else if (t.Purpose == "Mirror")
                {
                    var r = Route(t.Parts[0].Route);
                    if (!MirrorWanted(r) || t.Side!=-Math.Sign(r.Virtual) || t.Price!=r.TargetPrice ||
                        t.Quantity-t.Filled>Math.Abs(r.Virtual) || t.Parts[0].Generation!=r.Generation || ds.Count>0)
                        reason = "Mirror changed or competing flow";
                }
                else if (t.Purpose == "Protection")
                {
                    if (!protects || t.Price!=StopPrice(ExternalQuantity) || ds.Count>0) reason = "Replace protection";
                }
                else if (t.Parts.Any(a => {
                    var r = Route(a.Route);
                    return a.Generation != r.Generation || (a.Priority == 2 && (!Tradable(f) || !EntryAllowed(r,f)));
                })) reason = "Schedule invalidated";
                else if (t.Purpose=="Near" && ds.Any(d=>d.Priority<t.Parts.Min(a=>a.Priority))) reason = "Higher priority exit";
                else if (t.CancelAt != default && f.Now >= t.CancelAt)
                {
                    t.PassiveTimedOut = true;
                    reason = "Passive timeout";
                }
                if (reason==null || t.CancelSent!=default || !(f.Connected || f.CancellationConnected)) continue;
                t.CancelSent = f.Now;
                commands.Add(new Command { Action=ActionKind.Cancel, OrderId=t.Id });
                Log(f.Now,"cancel_request",note:reason,t:t);
            }
        }
        Ticket MakeTicket(string purpose, Style style, int side, double price, Frame f)
        {
            return new Ticket { Id=NewId(), Purpose=purpose, Type=style, Side=side, Price=price, Sent=f.Now,
                Bid=Fresh(f) ? f.Bid : 0, Ask=Fresh(f) ? f.Ask : 0 };
        }
        void Send(Ticket t, Frame f, List<Command> commands)
        {
            t.Quantity = t.Parts.Sum(a=>a.Quantity);
            if (t.Quantity < 1 || t.Quantity > Config.MaxOrder) throw new InvalidOperationException("Invalid child size");
            Tickets.Add(t); ticketIndex.Add(t.Id,t); openTickets.Add(t); SubmitTimes.Add(f.Now);
            commands.Add(new Command { Action=ActionKind.Submit, OrderId=t.Id, Type=t.Type,
                SignedQuantity=t.Side*t.Quantity, Price=t.Price });
            Log(f.Now,"order",qty:t.Side*t.Quantity,px:t.Price,note:t.Purpose,t:t);
        }
        Allocation Part(RouteState r, int q, int priority, ParentState p, bool instant = false)
        {
            return new Allocation { Route=r.Config.Id, Quantity=q, Priority=priority, Generation=r.Generation,
                Parent=p?.Id, Instant=instant };
        }
        void Charge(RouteState r, int quantity, bool instant)
        {
            r.Used += quantity; Used += quantity;
            if (instant) { r.InstantUsed += quantity; InstantUsed += quantity; }
        }
        int PhysicalRoom(int side, long reserved = 0)
        {
            long actual = (long)Foreign+ExternalQuantity;
            long room = Config.MaxPosition - side*actual;
            if (side*actual<0) room = Math.Min(room,Math.Abs(actual));
            return (int)Math.Min(Config.MaxOrder,Math.Max(0,room-reserved));
        }
        int WorkRoom(int side, Frame f)
        {
            int room = PhysicalRoom(side);
            if (Urgent) return room;
            return Math.Min(room,Math.Min(Cap(Config.WorkedShare,f)-Used,Cap(Config.InstantShare,f)));
        }
        void Scheduled(List<Demand> ds, int side, int max, Frame f, List<Command> commands)
        {
            var selected = Allocate(ds,side,max);
            if (!Urgent && selected.Any(d=>d.Instant))
            {
                var instant = ds.Where(d=>d.Instant && d.Side==side).ToList();
                Allocate(instant,side,Cap(Config.InstantShare,f)-InstantUsed);
                foreach (var d in instant) d.Amount = d.Grant;
                selected = Allocate(ds,side,max);
            }
            if (selected.Count == 0) return;
            bool passive = selected.All(d=>d.R.Config.PassiveSeconds > 0 && d.R.CrossRemaining==0
                && d.Priority != 0 && d.Parent.Deadline > f.Now)
                           && !Stopping && Fresh(f);
            var t = MakeTicket(passive ? "Near" : "Market",passive ? Style.Limit : Style.Market,side,
                passive ? (side>0 ? f.Bid : f.Ask) : 0,f);
            if (passive)
                t.CancelAt = selected.Select(d=>d.Parent.Deadline)
                    .Concat(new[]{f.SessionEnd,f.Now.AddSeconds(selected.Min(d=>d.R.Config.PassiveSeconds))}).Min();
            foreach (var d in selected)
            {
                int q = d.Grant;
                t.Parts.Add(Part(d.R,q,d.Priority,d.Parent,d.Instant));
                d.R.Released += q; Charge(d.R,q,d.Instant);
                Log(f.Now,"child",d.R,q*side,t.Price,p:d.Parent,t:t);
            }
            Send(t,f,commands);
        }

        void Rest(Frame f, List<Command> commands)
        {
            if (Stopping) return;
            var live = openTickets;
            int net = ExternalQuantity;
            if (Config.ProtectionTicks > 0 && net != 0 && live.Count == 0)
            {
                if (Foreign != 0 || Math.Abs(net)>Config.MaxOrder) { Halt("Protection would exceed declared scope",f.Now); return; }
                int side = -Math.Sign(net);
                var t = MakeTicket("Protection",Style.StopMarket,side,StopPrice(net),f);
                if (!Positive(t.Price)) { Halt("Invalid protective price",f.Now); return; }
                int left = Math.Abs(net);
                foreach (var r in Routes.Where(x=>Math.Sign(x.Virtual)==-side).OrderBy(x=>x.Config.Id,StringComparer.Ordinal))
                {
                    int q = Math.Min(left,Math.Abs(r.Virtual));
                    t.Parts.Add(Part(r,q,0,null)); left -= q;
                    if (left==0) break;
                }
                Send(t,f,commands); return;
            }
            foreach (var r in Routes.OrderBy(x=>x.Config.Id,StringComparer.Ordinal))
            {
                if (!MirrorWanted(r) || r.RetryAfter > f.Now || !Fresh(f)
                    || live.Any(other=>other.Parts.Any(a=>a.Route==r.Config.Id))) continue;
                int side = -Math.Sign(r.Virtual);
                if (live.Any(other=>other.Side != side)) continue;
                // A limit already through the market cannot safely be treated as resting.
                if (side > 0 ? r.TargetPrice >= f.Ask : r.TargetPrice <= f.Bid) continue;
                int room = PhysicalRoom(side,live.Sum(order => (long)order.Quantity-order.Filled));
                if (room == 0) continue;
                var t = MakeTicket("Mirror",Style.Limit,side,r.TargetPrice,f);
                t.Parts.Add(Part(r,Math.Min(Math.Abs(r.Virtual),room),1,null));
                Send(t,f,commands); return;
            }
        }

        void AdvanceMinute(DateTime now)
        {
            if (now > LastClock) LastClock = now;
            var minute = Slot(now);
            if (minute <= Minute) return;
            Minute = minute; Used = InstantUsed = 0;
            foreach (var r in Routes) r.Used = r.InstantUsed = 0;
        }
        void CloseParents(DateTime now)
        {
            foreach (var p in Parents)
            {
                var r = Route(p.Route);
                if (openTickets.Any(t=>t.Parts.Any(a=>a.Parent==p.Id))) continue;
                bool valid = p.Id==r.EntryParent ? !r.Expired && !r.EntryPaused && EntryNeed(r)!=0 :
                             p.Id==r.ExitParent && ExitNeed(r)!=0;
                int left = Math.Abs(p.Quantity)-p.Done;
                if (valid && left>0) continue;
                if (left > 0) Log(now,"unfilled",r,Math.Sign(p.Quantity)*left,note:"Parent closed",p:p);
                p.Closed = true;
                if (r.EntryParent == p.Id) r.EntryParent = null;
                if (r.ExitParent == p.Id) r.ExitParent = null;
            }
            Parents.RemoveAll(p=>p.Closed);
        }
        public List<Command> Step(Frame f)
        {
            IndexHistory();
            var commands = new List<Command>();
            if (f.Now < LastClock) Halt("Playback clock moved backwards",f.Now);
            Market = f;
            AdvanceMinute(f.Now); ClockRules(f);
            var slice = Slot(f.Now).AddSeconds((f.Now.Second / Config.SliceSeconds)*Config.SliceSeconds);
            bool canSchedule = Tradable(f) && !Suspended && !Blocked;
            SubmitTimes.RemoveAll(t=>f.Now-t >= TimeSpan.FromMinutes(1));
            int orderSlots = Config.MaxOrdersPerMinute - SubmitTimes.Count;
            bool reserveProtection = Config.ProtectionTicks > 0 && !Stopping;
            bool roomForWork = orderSlots > (reserveProtection ? 1 : 0);
            bool crossOnly = !roomForWork && openTickets.Count==0 && Fresh(f) && (!reserveProtection || ExternalQuantity==0);
            var ds = canSchedule && (roomForWork || crossOnly) && (slice > LastSlice || RetryPassiveSlice || Urgent) ?
                Routes.Select(r=>Need(r,f)).Where(d=>d!=null).ToList() : new List<Demand>();
            long difference = ds.Sum(d=>(long)d.Side*d.Amount);
            int side = Math.Sign(difference);
            if (ds.Count>0)
            {
                bool opposite = ds.Any(d=>d.Side>0) && ds.Any(d=>d.Side<0);
                string warning = opposite && !Fresh(f) ? "Opposing exits await fresh midpoint" :
                    side!=0 && PhysicalRoom(side)==0 && ds.Any(d=>d.Priority<2 && d.Side==side) ? "Net limit constrains exit" : null;
                if (warning!=null && warning!=capacityWarning) Log(f.Now,"alarm",note:warning);
                capacityWarning = warning;
                if ((!opposite || !Fresh(f)) && (crossOnly || side==0 || WorkRoom(side,f)<=0 ||
                    (!Urgent && InstantUsed>=Cap(Config.InstantShare,f) && ds.Where(d=>d.Side==side).All(d=>d.Instant)))) ds.Clear();
            }
            Maintain(f,commands,ds);
            CloseParents(f.Now);
            if (!canSchedule || Blocked || commands.Count > 0) return commands;
            if (openTickets.Any(t=>t.Purpose != "Mirror" || t.CancelSent != default)) return commands;
            if (ds.Count != 0)
            {
                if (openTickets.Count != 0) return commands;
                LastSlice = slice; RetryPassiveSlice = false;
                Cross(ds,f);
                if (roomForWork && side!=0) Scheduled(ds,side,(int)Math.Min(WorkRoom(side,f),Math.Abs(difference)),f,commands);
                CloseParents(f.Now);
            }
            else if (orderSlots>0) Rest(f,commands);
            return commands;
        }

        void ExternalFill(Ticket t, Allocation a, int n, double px, DateTime now)
        {
            var r = Route(a.Route);
            var p = t.Terminal ? null : Parent(a.Parent);
            if (p == null && !t.Terminal)
            {
                var current = Parent(r.ExitParent);
                int remainingExit = current!=null && Math.Sign(current.Quantity)==t.Side
                    ? Math.Min(Math.Abs(current.Quantity)-current.Done,Math.Abs(ExitNeed(r))) : 0;
                if (remainingExit>=n) p = current;
                else
                {
                    if (remainingExit>0) ExternalFill(t,a,remainingExit,px,now);
                    n -= remainingExit;
                    p = NewParent(r,n*t.Side,t.Purpose=="Mirror" ? "Target" : "Protection",default,now,t);
                }
            }
            int signed = n*t.Side;
            InventoryFill(ref ExternalQuantity,ref ExternalAverage,signed,px);
            int before = r.Virtual;
            r.RealizedPnl += Config.PointValue*InventoryFill(ref r.Virtual,ref r.Average,signed,px);
            a.Filled += n;
            if (p!=null) p.Done += n;
            if (t.Type==Style.Market && a.Generation==r.Generation)
                r.CrossRemaining=Math.Max(0,r.CrossRemaining-n);
            if (t.Terminal || t.Resting || Slot(t.Sent)!=Minute) Charge(r,n,a.Instant);
            if (t.Purpose=="Mirror" && Math.Sign(r.Wanted)==Math.Sign(before))
            {
                // Signal reductions consume previously mirrored lots before requesting any more exits.
                int alreadyDue = Math.Max(0,Math.Abs(before)-Math.Abs(r.Wanted));
                int ahead = Math.Min(Math.Abs(r.Wanted),Math.Max(0,n-alreadyDue));
                r.MirrorCredit = checked(r.MirrorCredit+ahead);
                r.Wanted -= Math.Sign(before)*ahead;
            }
            Log(now,"fill",r,n*t.Side,px,p:p,t:t);
            if (t.Terminal)
            {
                var row = Events[Events.Count-1];
                row.Kind = "LateFill"; row.Reason = "Fill after final report"; row.SignalPrice = 0;
            }
        }

        public void OrderUpdate(string orderId, Answer answer, int cumulativeFilled, double averagePrice, DateTime now)
        {
            var t = FindTicket(orderId);
            if (t==null) { Halt("Unknown worker order",now); return; }
            AdvanceMinute(now);
            bool terminal = answer==Answer.Filled || answer==Answer.Cancelled || answer==Answer.Rejected;
            if ((!terminal && answer!=Answer.Working) || (answer==Answer.Filled && cumulativeFilled!=t.Quantity))
            {
                Halt("Uncertain broker state or incomplete final fill: "+t.Id,now);
                terminal = false;
            }
            if (cumulativeFilled > t.Quantity || cumulativeFilled < 0)
            { Halt("Invalid broker cumulative quantity: "+t.Id,now); return; }
            if (cumulativeFilled < t.Filled)
            {
                if (terminal) Halt("Terminal quantity regressed: "+t.Id,now);
                return;
            }
            int delta = cumulativeFilled-t.Filled;
            if (delta==0 && cumulativeFilled>0 &&
                (!Positive(averagePrice) || Math.Abs(t.FilledValue/cumulativeFilled-averagePrice)>Config.TickSize/1000))
            {
                Halt("Cumulative fill price corrected: "+t.Id,now); return;
            }
            if (t.Terminal && delta==0) return;
            if (t.Terminal) Halt("Fill changed after terminal answer: "+t.Id,now);
            if (delta > 0)
            {
                double value = averagePrice*cumulativeFilled;
                double px = (value-t.FilledValue)/delta;
                if (!Positive(averagePrice) || !Positive(px)) { Halt("Invalid cumulative fill price: "+t.Id,now); return; }
                int left = delta;
                foreach (var a in t.Parts)
                {
                    int q = Math.Min(left,a.Quantity-a.Filled);
                    if (q > 0) ExternalFill(t,a,q,px,now);
                    left -= q;
                    if (left==0) break;
                }
                t.FilledValue = value; t.Filled = cumulativeFilled;
                if (t.Purpose == "Protection")
                {
                    Log(now,"alarm",note:"Exchange protection executed"); Flatten(true,now,true);
                }
            }
            if (!t.Acknowledged || delta>0) t.LastAnswer = now;
            t.Acknowledged = true;
            if (!terminal || t.Terminal) return;
            t.Terminal = true; openTickets.Remove(t);
            foreach (var a in t.Parts)
            {
                var r = Route(a.Route);
                int remainder = a.Quantity-a.Filled;
                if (remainder==0)
                {
                    if (a.Priority!=2 && answer==Answer.Filled) r.Retries=0;
                    continue;
                }
                if (!t.Resting && Slot(t.Sent)==Minute)
                {
                    Charge(r,-remainder,a.Instant);
                    if (r.BudgetGeneration==a.Generation && r.BudgetMinute==Minute && r.BudgetPriority==a.Priority)
                        r.Released -= remainder;
                }
                if (answer==Answer.Cancelled && t.PassiveTimedOut && r.Generation==a.Generation)
                {
                    r.CrossRemaining = checked(r.CrossRemaining+remainder);
                    RetryPassiveSlice = true;
                }
                if (answer==Answer.Cancelled && t.CancelSent!=default) continue;
                if (a.Priority==2)
                {
                    r.EntryPaused=true;
                    Log(now,"alarm",r,note:"Entry paused after rejection or unsolicited cancellation",t:t);
                }
                else
                {
                    r.Retries++; r.RetryAfter=now.AddSeconds(Config.RetrySeconds);
                    if (r.Retries>Config.MaxRetries || t.Purpose=="Protection") Halt("Exit rejected or cancelled at venue: "+t.Id,now);
                }
            }
            if (answer==Answer.Cancelled || answer==Answer.Rejected)
                Log(now,answer==Answer.Cancelled ? "cancel" : "reject",qty:t.Side*(t.Quantity-t.Filled),t:t,note:t.Purpose);
            CloseParents(now);
        }
    }

    // Alias is a private account key in recovery storage and is never emitted to the audit CSV.
    public class WorkerDay
    {
        public string Alias;
        public DateTime Day;
        public double OpeningEquity;
        public bool Tripped;
        public bool Update(DateTime tradingDay, double realized, double unrealized, double threshold)
        {
            double equity = realized + unrealized;
            if (tradingDay == default || tradingDay.Date < Day || !Book.Finite(equity) ||
                !(threshold > 0) || !Book.Finite(threshold) || !Book.Finite(OpeningEquity))
                throw new ArgumentException("Invalid target account day, P&L or loss limit.");
            if (tradingDay.Date > Day)
            {
                Day = tradingDay.Date; OpeningEquity = equity; Tripped = false;
            }
            if (Math.Min(Math.Min(realized,equity),equity-OpeningEquity) <= -threshold) Tripped = true;
            return Tripped;
        }
    }
}
