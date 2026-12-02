using System;
using System.Collections.Generic;
using System.Linq;
using NinjaTrader.NinjaScript.AddOns.AtsWork;

internal static partial class EngineTests
{
    private sealed class BrokerOrder
    {
        public string Id;
        public int Signed, Cumulative;
        public double Value;
        public bool CancelPending, Terminal, Acknowledged;
    }

    private sealed class Coverage
    {
        public int Orders, Cancels, Partial, Rejected, Duplicate, Reconnect, Crosses;
    }

    // This broker retains its own inventory and cumulative fills. It can fill
    // a cancel-pending order and deliver an old working report after a terminal.
    private sealed class Broker
    {
        public readonly List<BrokerOrder> Orders = new List<BrokerOrder>();
        public int Position;
        public long Digest = 17;
        public Coverage Counts;
        private readonly Random random;

        public Broker(Random random, Coverage counts)
        {
            this.random = random;
            Counts = counts;
        }

        private void Mix(long value)
        {
            unchecked { Digest = Digest * 31 + value; }
        }

        public void Receive(Book b, List<Command> commands)
        {
            foreach (var c in commands)
            {
                Mix((int)c.Action);
                Mix((int)c.Type);
                Mix(c.SignedQuantity);
                foreach (char ch in c.OrderId) Mix(ch);
                Mix(BitConverter.DoubleToInt64Bits(c.Price));
                var o = Orders.FirstOrDefault(x => x.Id == c.OrderId);
                if (c.Action == ActionKind.Cancel)
                {
                    Check.True(o != null && !o.Terminal, "cancel references unknown or terminal broker order");
                    o.CancelPending = true;
                    Counts.Cancels++;
                }
                else
                {
                    Check.True(o == null, "duplicate submit id");
                    Check.True(c.SignedQuantity != 0 && Math.Abs(c.SignedQuantity) <= b.Config.MaxOrder, "invalid child size");
                    Orders.Add(new BrokerOrder { Id = c.OrderId, Signed = c.SignedQuantity });
                    Counts.Orders++;
                }
            }
            Counts.Crosses += b.Events.Count(e => e.Event == "cross");
            b.Events.Clear();
            CheckLedger(b);
        }

        public void Respond(Book b, DateTime now)
        {
            foreach (var o in Orders.ToArray())
            {
                if (o.Terminal)
                {
                    if (random.Next(15) == 0)
                    {
                        // Delayed zero-fill acknowledgement is stale after a terminal.
                        b.OrderUpdate(o.Id, Answer.Working, 0, 0, now);
                        Counts.Duplicate++;
                    }
                    continue;
                }
                int choice = random.Next(100);
                if (choice < 15) continue;
                Answer answer;
                int delta = 0;
                if (choice < 22 && o.Cumulative == 0)
                {
                    answer = Answer.Rejected;
                    Counts.Rejected++;
                }
                else if (o.CancelPending && choice < 70)
                    answer = Answer.Cancelled;
                else if (!o.Acknowledged && choice < 60)
                    answer = Answer.Working;
                else
                {
                    int remaining = Math.Abs(o.Signed) - o.Cumulative;
                    delta = random.Next(1, remaining + 1);
                    answer = delta == remaining ? Answer.Filled : Answer.Working;
                    if (answer == Answer.Working) Counts.Partial++;
                }
                o.Acknowledged = true;
                var positions = b.Routes.ToDictionary(r => r.Config.Id, r => r.Virtual);
                o.Value += delta * (100 + random.Next(4) * .25);
                Position += delta * Math.Sign(o.Signed);
                o.Cumulative += delta;
                o.Terminal = answer != Answer.Working;
                double average = o.Cumulative == 0 ? 0 : o.Value / o.Cumulative;
                b.OrderUpdate(o.Id, answer, o.Cumulative, average, now);
                var ticket = b.Tickets.Single(t => t.Id == o.Id);
                foreach (var route in b.Routes)
                {
                    int before = positions[route.Config.Id], change = route.Virtual - before;
                    if (change == 0) continue;
                    Check.Equal(Math.Sign(o.Signed), Math.Sign(change), "route filled on wrong side");
                    var parts = ticket.Parts.Where(p => p.Route == route.Config.Id).ToArray();
                    Check.True(parts.Length > 0, "fill on unallocated route");
                    if (parts.All(p => p.Priority < 2))
                        Check.True(Math.Sign(before) == -Math.Sign(change) && Math.Abs(change) <= Math.Abs(before),
                            "exit fill crossed through flat on " + route.Config.Id);
                }
                if (random.Next(3) == 0)
                {
                    b.OrderUpdate(o.Id, answer, o.Cumulative, average, now);
                    Counts.Duplicate++;
                }
                CheckLedger(b);
            }
        }

        public void CheckLedger(Book b)
        {
            Check.Equal(Position, b.Routes.Sum(r => r.Virtual), "broker inventory differs from sum of virtual positions");
            foreach (var r in b.Routes)
            {
                Check.True(Math.Abs(r.Virtual) <= r.Config.MaxContracts, "route hard limit");
                int exits = b.Tickets.Where(t => !t.Terminal)
                    .SelectMany(t => t.Parts)
                    .Where(a => a.Route == r.Config.Id && a.Priority < 2)
                    .Sum(a => Math.Abs(a.Quantity) - Math.Abs(a.Filled));
                Check.True(exits <= Math.Abs(r.Virtual), "more resting/pending exits than route inventory");
            }
            Check.True(Math.Abs(Position) <= b.Config.MaxPosition, "book hard limit");
        }
    }

    private static long Scenario(int seed, Coverage counts)
    {
        var rng = new Random(seed);
        var b = NewBook(5);
        b.Config.MaxPosition = 15;
        b.Config.MaxOrder = 8;
        b.Config.AckSeconds = 90;
        b.Config.MaxRetries = 3;
        var first = Route(b, "alpha", 4);
        var second = Route(b, "beta", 3);
        first.Config.MirrorTargets = true;
        second.Config.PassiveSeconds = 3;
        first.Config.MaxContracts = second.Config.MaxContracts = 12;
        var broker = new Broker(rng, counts);
        bool connected = true;
        for (int i = 0; i < 120; ++i)
        {
            DateTime now = Start.AddSeconds(5 * i);
            if (i % 7 == 0 || rng.Next(8) == 0)
            {
                var r = rng.Next(2) == 0 ? first : second;
                int signal = rng.Next(-3, 4);
                var reason = (ExitKind)rng.Next(0, 3);
                double target = signal == 0 || rng.Next(4) == 0 ? 0 : signal > 0 ? 104 : 96;
                b.Signal(r.Config.Id, signal, 100 + rng.Next(3) * .25, reason, target, now);
            }
            if (rng.Next(15) == 0)
            {
                connected = !connected;
                if (connected) counts.Reconnect++;
            }
            Frame f = Quote(now, rng.Next(8, 60));
            f.Connected = connected;
            f.Realized = 4 * (1 + i % 12);
            if (connected && rng.Next(2) == 0) broker.Respond(b, now);
            broker.Receive(b, b.Step(f));
            b.Reconcile(broker.Position, now);
            if (connected) broker.Respond(b, now);
            if (i == 113) b.Flatten(seed % 2 == 0, now);
        }
        return broker.Digest;
    }

    public static void RandomSequences()
    {
        var total = new Coverage();
        const int seeds = 2048;
        for (int seed = 0; seed < seeds; seed++)
        {
            try
            {
                long hash = Scenario(seed, total);
                if (seed < 16)
                    Check.Equal(hash, Scenario(seed, new Coverage()), "determinism");
            }
            catch (Exception e)
            {
                throw new InvalidOperationException("Reproduce with seed " + seed, e);
            }
        }
        Check.True(total.Orders > 1000 && total.Partial > 100 && total.Rejected > 100 &&
            total.Duplicate > 100 && total.Cancels > 100 && total.Crosses > 100 && total.Reconnect > 100,
            "insufficient randomized event coverage");
        Console.WriteLine("      " + seeds + " seeds, " + total.Orders + " submits, " + total.Cancels +
            " cancels, " + total.Partial + " partials, " + total.Rejected + " rejects, " + total.Duplicate +
            " duplicate/stale reports, " + total.Reconnect + " reconnects, " + total.Crosses + " route cross records");
    }
}
