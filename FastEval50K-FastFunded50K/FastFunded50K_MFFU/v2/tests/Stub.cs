using System;
using System.Collections.Generic;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.Core
{
    public static class Globals
    {
        public static string UserDataDir = "data";
        public static class GeneralOptions
        {
            public static TimeZoneInfo TimeZoneInfo = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");
        }
    }
}

namespace NinjaTrader.Gui.Tools
{
    public enum TextPosition
    {
        TopLeft
    }
}

namespace NinjaTrader.NinjaScript.DrawingTools
{
    public static class Draw
    {
        public static int Texts;
        public static Action OnText;
        public static void TextFixed(object x, string id, string txt, object y)
        {
            OnText?.Invoke();
            ++Texts;
        }
    }
}

namespace NinjaTrader.Data
{
    public enum BarsPeriodType
    {
        Minute
    }

    public enum MarketDataType
    {
        Last
    }

    public class BarsPeriod
    {
        public int Value = 1;
        public BarsPeriodType BarsPeriodType;
        public MarketDataType MarketDataType;
    }

    public class TradingHours
    {
        public string Name = "CME US Index Futures ETH";
    }

    public class Bars
    {
        public bool IsFirstBarOfSession;
        public int Count;
        public BarsPeriod BarsPeriod = new BarsPeriod();
        public TradingHours TradingHours = new TradingHours();
        public DateTime End;
    }

    public class SessionIterator
    {
        Bars b;
        public SessionIterator(Bars bars)
        {
            b = bars;
        }

        public DateTime ActualSessionEnd => b.End;

        public void GetNextSession(DateTime d, bool x)
        {
        }
    }
}

namespace NinjaTrader.Cbi
{
    public enum MarketPosition
    {
        Flat,
        Long,
        Short
    }

    public enum OrderAction
    {
        Buy,
        Sell,
        SellShort,
        BuyToCover
    }

    public enum OrderType
    {
        Market,
        Limit,
        StopMarket
    }

    public enum OrderState
    {
        Working,
        PartFilled,
        Filled,
        Accepted,
        Cancelled,
        CancelPending,
        CancelSubmitted,
        Rejected,
        Unknown,
        Initialized,
        Submitted
    }

    public enum ErrorCode
    {
        NoError
    }

    public enum TimeInForce
    {
        Gtc
    }

    public enum ConnectionStatus
    {
        Connected,
        Disconnected,
        Connecting,
        ConnectionLost,
        Disconnecting
    }

    public enum Currency
    {
        UsDollar
    }

    public enum AccountItem
    {
        CashValue
    }

    public enum InstrumentType
    {
        Future,
        Other
    }

    public class Rollover
    {
        public DateTime Date, ContractMonth;
    }

    public class MasterInstrument
    {
        public string Name = "MNQ";
        public double PointValue = 2;
        public double RoundToTickSize(double x) => Math.Round(x * 4) / 4;
        public InstrumentType InstrumentType = InstrumentType.Other;
        public List<Rollover> RolloverCollection = new List<Rollover>();
    }

    public class Instrument
    {
        public MasterInstrument MasterInstrument = new MasterInstrument();
        public string FullName = "MNQ 03-27";
        public DateTime Expiry = new DateTime(2027, 3, 1);
    }

    public class ConnectionStatusEventArgs
    {
        public Connection Connection;
        public ConnectionStatus Status, PriceStatus, PreviousStatus, PreviousPriceStatus;
    }

    public class Options
    {
        private string name = "Simulation";
        public Action OnName;
        public string Name { get { OnName?.Invoke(); return name; } set { name = value; } }
    }

    public class Connection
    {
        public static Connection PlaybackConnection;
        private DateTime now;
        public Action OnNow;
        public DateTime Now { get { OnNow?.Invoke(); return now; } set { now = value; } }
        ConnectionStatus orders, prices;
        public Action ReadStatus, ReadPrices;
        public ConnectionStatus Status { get { ReadStatus?.Invoke(); return orders; } set { orders = value; } }
        public ConnectionStatus PriceStatus { get { ReadPrices?.Invoke(); return prices; } set { prices = value; } }
        public Options Options = new Options();
    }

    public class AccountItemEventArgs : EventArgs
    {
        public Currency Currency;
        public AccountItem AccountItem;
        public double Value;
    }

    public class Position
    {
        public Instrument Instrument;
        public MarketPosition MarketPosition;
        public int Quantity;
    }

    public class Order
    {
        public Instrument Instrument;
        public string Name, FromEntrySignal = "", OrderId, Oco = "";
        public OrderAction OrderAction;
        public OrderState OrderState;
        public OrderType OrderType;
        public int Quantity, Filled;
        public double LimitPrice, StopPrice, AverageFillPrice;
        public Order Copy() => (Order)MemberwiseClone();
    }

    public class Execution
    {
        public Order Order;
        public int Quantity;
        public double Price;
        public string ExecutionId;
        public double Fee;
        public Action ReadFee;
        public double Commission
        {
            get
            {
                ReadFee?.Invoke();
                return Fee;
            }
        }
    }

    public class Account
    {
        public string Name = "DEMO1";
        public Connection Connection = new Connection();
        public List<Order> Orders = new List<Order>();
        public List<Position> Positions = new List<Position>();
        public List<Execution> Executions = new List<Execution>();
        public event EventHandler<AccountItemEventArgs> AccountItemUpdate;
        public double Cash = 50000;
        public Action OnRead;
        public double Get(AccountItem i, Currency c)
        {
            OnRead?.Invoke();
            return Cash;
        }

        public void Send(double value, bool set = true)
        {
            if (set)
                Cash = value;
            AccountItemUpdate?.Invoke(this, new AccountItemEventArgs { Value = value });
        }
    }
}

namespace NinjaTrader.NinjaScript
{
    public class NinjaScriptPropertyAttribute : Attribute
    {
    }

    public enum State
    {
        SetDefaults,
        Configure,
        DataLoaded,
        Historical,
        Realtime,
        Terminated
    }

    public enum Calculate
    {
        OnBarClose
    }

    public enum EntryHandling
    {
        UniqueEntries
    }

    public enum MaximumBarsLookBack
    {
        TwoHundredFiftySix
    }

    public enum OrderFillResolution
    {
        Standard
    }

    public enum SetOrderQuantity
    {
        Strategy
    }

    public enum StartBehavior
    {
        WaitUntilFlat
    }

    public enum StopTargetHandling
    {
        PerEntryExecution
    }

    public enum RealtimeErrorHandling
    {
        StopCancelClose
    }

    public enum CalculationMode
    {
        Ticks
    }

    public class Strategy
    {
        public string Name, Description;
        public int BarsRequiredToTrade, EntriesPerDirection, Slippage, ExitOnSessionCloseSeconds, CurrentBar, BarsInProgress;
        public bool IsExitOnSessionCloseStrategy, IncludeCommission, IsFillLimitOnTouch, TraceOrders, IsInstantiatedOnEachOptimizationIteration;
        public Calculate Calculate;
        public EntryHandling EntryHandling;
        public MaximumBarsLookBack MaximumBarsLookBack;
        public OrderFillResolution OrderFillResolution;
        public SetOrderQuantity SetOrderQuantity;
        public StartBehavior StartBehavior;
        public TimeInForce TimeInForce;
        public StopTargetHandling StopTargetHandling;
        public RealtimeErrorHandling RealtimeErrorHandling;
        public State State;
        public object ChartControl;
        public Instrument[] Instruments = new Instrument[2];
        public Strategy() { Instrument = new Instrument(); }
        public Instrument Instrument
        {
            get => Instruments[BarsInProgress];
            set { Instruments[0] = Instruments[1] = value; }
        }

        public Account Account = new Account();
        public Position[] Positions = { new Position(), new Position() };
        public Position[] PositionsAccount = { new Position(), new Position() };
        public Position Position { get => Positions[BarsInProgress]; set => Positions[0] = value; }
        public Position PositionAccount { get => PositionsAccount[BarsInProgress]; set => PositionsAccount[0] = value; }
        public Bars[] BarsArray =
        {
            new Bars(),
            new Bars()
        };
        public Bars Bars => BarsArray[BarsInProgress];
        public BarsPeriod BarsPeriod => Bars.BarsPeriod;

        public double TickSize = .25;
        public DateTime[][] Times =
        {
            new DateTime[1],
            new DateTime[1]
        };
        public DateTime[] Time => Times[BarsInProgress];

        public double[][] Closes =
        {
            new double[1],
            new double[1]
        }, Highs =
        {
            new double[1],
            new double[1]
        }, Lows =
        {
            new double[1],
            new double[1]
        };
        public double[] High => Highs[BarsInProgress];
        public double[] Low => Lows[BarsInProgress];
        public double[] Close => Closes[BarsInProgress];

        public double[] Open = new double[1], Volume = new double[1];
        public List<string> Log = new List<string>();
        public Action<string> Printing;
        public void Print(string str)
        {
            Log.Add(str);
            Printing?.Invoke(str);
        }

        public void AddDataSeries(BarsPeriodType b, int i)
        {
        }

        public Action<Action<object>> Dispatch;
        public void TriggerCustomEvent(Action<object> f, object o)
        {
            if (Dispatch != null)
                Dispatch(f);
            else
                f(o);
        }

        public int LastCustomEventBarsIndex = -1;
        public int CustomEventWithSeriesCalls;
        public void TriggerCustomEvent(Action<object> f, int barsSeriesIndex, object o)
        {
            LastCustomEventBarsIndex = barsSeriesIndex;
            ++CustomEventWithSeriesCalls;
            TriggerCustomEvent(unused =>
            {
                int previous = BarsInProgress;
                BarsInProgress = barsSeriesIndex;
                try { f(o); }
                finally { BarsInProgress = previous; }
            }, o);
        }

        public double Market = 20000;
        public Action PriceRead;
        public double GetCurrentBid()
        {
            PriceRead?.Invoke();
            return Market;
        }

        public double GetCurrentAsk() => GetCurrentBid();
        public int Calls, Enters, Exits, Cancels;
        public double St, Tg;
        public Order E, X;
        public bool NullEntry, NullExit;
        public Action<Order> OnEntry, OnExit;
        public Action<Order> OnCancel;
        public Action OnStop, OnTarget;
        public Action<string> OnAction;
        public int Serial;
        public void SetStopLoss(string n, CalculationMode m, double t, bool s)
        {
            OnAction?.Invoke("stop");
            Calls += 1;
            St = t;
            Tg = 0;
            OnStop?.Invoke();
        }

        public void SetProfitTarget(string n, CalculationMode m, double t)
        {
            OnAction?.Invoke("target");
            Calls += 1;
            Tg = t;
            OnTarget?.Invoke();
        }

        public Order Make(string name, int qty, OrderAction action, string from = "")
        {
            return new Order
            {
                Instrument = Instrument,
                Quantity = qty,
                OrderId = (++Serial).ToString(),
                Name = name,
                OrderAction = action,
                FromEntrySignal = from
            };
        }

        public Order EnterLong(int i, int q, string n) => Entry(q, n, OrderAction.Buy);
        public Order EnterShort(int i, int q, string n) => Entry(q, n, OrderAction.SellShort);
        public Order Entry(int q, string n, OrderAction a)
        {
            OnAction?.Invoke("entry");
            Calls += 1;
            Enters++;
            E = Make(n, q, a);
            OnEntry?.Invoke(E);
            return NullEntry ? null : E;
        }

        public Order ExitLong(int i, int q, string n, string s) => Exit(q, n, s, OrderAction.Sell);
        public Order ExitShort(int i, int q, string n, string s) => Exit(q, n, s, OrderAction.BuyToCover);
        public Order Exit(int q, string n, string s, OrderAction a)
        {
            OnAction?.Invoke("FPX");
            Calls += 1;
            Exits++;
            X = Make(n, q, a, s);
            OnExit?.Invoke(X);
            return NullExit ? null : X;
        }

        public void CancelOrder(Order o)
        {
            OnAction?.Invoke("cancel");
            Calls += 1;
            Cancels++;
            OnCancel?.Invoke(o);
        }

        protected virtual void OnOrderUpdate(Order o, double a, double b, int q, int n, double z, OrderState s, DateTime d, ErrorCode e, string c)
        {
        }

        protected virtual void OnExecutionUpdate(Execution e, string i, double p, int q, MarketPosition m, string o, DateTime d)
        {
        }

        protected virtual void OnPositionUpdate(Position p, double price, int q, MarketPosition m)
        {
        }

        protected virtual void OnBarUpdate()
        {
        }

        protected virtual void OnStateChange()
        {
        }

        protected virtual void OnConnectionStatusUpdate(ConnectionStatusEventArgs update)
        {
        }
    }
}
