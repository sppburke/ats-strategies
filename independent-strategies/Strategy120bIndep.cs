// Independent June 2026 Strategy 120b candidate. See Strategy120bcIndep.md.
// Entry and protection are adapted from Strategy120aIndep (BSD Zero Clause).
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Indicators;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy120bIndep : Strategy120DailyBase
    {
        protected override string StrategyName { get { return "Strategy120bIndep"; } }
        protected override string StrategyDescription
        {
            get { return "Strategy 120b candidate: skip an opening trade when daily DoubleStochastics does not confirm its direction."; }
        }
        protected override BadDayAction FilterAction
        {
            get { return EnableDStochFilter ? BadDayAction.Skip : BadDayAction.Off; }
        }

        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
                EnableDStochFilter = true;
        }

        [NinjaScriptProperty]
        [Display(Name = "EnableDStochFilter", Order = 11, GroupName = "Parameters")]
        public bool EnableDStochFilter { get; set; }
    }

    public abstract class Strategy120DailyBase : Strategy
    {
        private const string LongSignal = "BuyOpen";
        private const string ShortSignal = "SellOpen";
        private ATR atr;
        private DoubleStochasticsinput dailyStoch;
        private SessionIterator primarySession;
        private DateTime tradingDay;
        private DateTime previousBarDate;
        private DateTime lastDecisionDate;
        private int completedSessions;

        protected enum BadDayAction { Off, Skip, Flip }
        protected abstract string StrategyName { get; }
        protected abstract string StrategyDescription { get; }
        protected abstract BadDayAction FilterAction { get; }

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = StrategyName;
                Description = StrategyDescription;
                Calculate = Calculate.OnBarClose;
                EntriesPerDirection = 1;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = true;
                ExitOnSessionCloseSeconds = 30;
                IsFillLimitOnTouch = false;
                MaximumBarsLookBack = MaximumBarsLookBack.TwoHundredFiftySix;
                OrderFillResolution = OrderFillResolution.Standard;
                Slippage = 2;
                StartBehavior = StartBehavior.WaitUntilFlat;
                TimeInForce = TimeInForce.Gtc;
                TraceOrders = false;
                RealtimeErrorHandling = RealtimeErrorHandling.StopCancelClose;
                StopTargetHandling = StopTargetHandling.PerEntryExecution;
                BarsRequiredToTrade = 0;
                IsInstantiatedOnEachOptimizationIteration = true;

                EntryHour = 8;
                EntryMinute = 30;
                AtrPeriod = 14;
                StopAtrMult = 4.0;
                TargetAtrMult = 1.5;
                FallbackStopTicks = 640;
                FallbackTargetTicks = 240;
                EnableLong = true;
                EnableShort = false;
                MaxBarsInTrade = 5;
                DStochPeriod = 10;
            }
            else if (State == State.Configure)
            {
                AddDataSeries(BarsPeriodType.Day, 1);
            }
            else if (State == State.DataLoaded)
            {
                atr = ATR(BarsArray[0], AtrPeriod);
                dailyStoch = DoubleStochasticsinput(Closes[1], DStochPeriod);
                primarySession = new SessionIterator(BarsArray[0]);
                tradingDay = DateTime.MinValue;
                previousBarDate = DateTime.MinValue;
                lastDecisionDate = DateTime.MinValue;
                completedSessions = 0;
            }
        }

        protected override void OnBarUpdate()
        {
            if (BarsInProgress != 0)
                return;

            DateTime now = Time[0];
            BadDayAction action = FilterAction;
            if (action != BadDayAction.Off)
                TrackPrimarySession(now);

            if (CurrentBar < BarsRequiredToTrade)
                return;

            MarketPosition position = Position.MarketPosition;
            if (position != MarketPosition.Flat)
            {
                ExitAfterMaxBars(position);
                return;
            }

            if ((!EnableLong && !EnableShort) || lastDecisionDate == now.Date
                || ToTime(now) < ToTime(EntryHour, EntryMinute, 0))
                return;

            bool goLong = EnableLong;
            if (action != BadDayAction.Off)
            {
                if (completedSessions < (long)DStochPeriod + 2 || CurrentBars[1] < 1)
                    return;

                // Daily bars can be labelled with the current trading day. Only earlier
                // trading days are eligible, even during a Sunday evening session.
                int prior = Times[1][0].Date < tradingDay ? 0 : 1;
                if (CurrentBars[1] <= prior || Times[1][prior].Date >= tradingDay)
                    return;
                // K is the indicator's only plot. The indexer updates the hosted indicator.
                double k = dailyStoch[prior];
                double previousK = dailyStoch[prior + 1];
                bool badDay = goLong ? k <= previousK : k >= previousK;

                lastDecisionDate = now.Date;
                if (badDay && action == BadDayAction.Skip)
                    return;
                if (badDay)
                    goLong = !goLong;
            }

            SubmitEntry(goLong);
            lastDecisionDate = now.Date;
        }

        private void TrackPrimarySession(DateTime now)
        {
            DateTime day = primarySession.GetTradingDay(now).Date;
            if (day != tradingDay)
            {
                if (tradingDay != DateTime.MinValue)
                {
                    ++completedSessions;
                    // Arm on the finishing date of the warmup. The next attempt is on
                    // an unused calendar date, which can be Sunday evening.
                    if (completedSessions == (long)DStochPeriod + 2)
                        lastDecisionDate = previousBarDate;
                }
                tradingDay = day;
            }
            previousBarDate = now.Date;
        }

        private void SubmitEntry(bool goLong)
        {
            string signal = goLong ? LongSignal : ShortSignal;
            if (CurrentBar < AtrPeriod)
            {
                SetStopLoss(signal, CalculationMode.Ticks, FallbackStopTicks, false);
                SetProfitTarget(signal, CalculationMode.Ticks, FallbackTargetTicks);
            }
            else
            {
                int direction = goLong ? 1 : -1;
                double a = atr[0];
                double stop = Instrument.MasterInstrument.RoundToTickSize(Close[0] - direction * StopAtrMult * a);
                double target = Instrument.MasterInstrument.RoundToTickSize(Close[0] + direction * TargetAtrMult * a);
                SetStopLoss(signal, CalculationMode.Price, stop, false);
                SetProfitTarget(signal, CalculationMode.Price, target);
            }
            if (goLong)
                EnterLong(0, DefaultQuantity, signal);
            else
                EnterShort(0, DefaultQuantity, signal);
        }

        private void ExitAfterMaxBars(MarketPosition position)
        {
            if (MaxBarsInTrade == 0)
                return;

            string signal = position == MarketPosition.Long ? LongSignal : ShortSignal;
            if (BarsSinceEntryExecution(0, signal, 0) < MaxBarsInTrade)
                return;
            if (position == MarketPosition.Long)
                ExitLong(0, Position.Quantity, "TimeExit", signal);
            else
                ExitShort(0, Position.Quantity, "TimeExit", signal);
        }

        [NinjaScriptProperty]
        [Range(0, 23)]
        [Display(Name = "EntryHour", Order = 1, GroupName = "Parameters")]
        public int EntryHour { get; set; }

        [NinjaScriptProperty]
        [Range(0, 59)]
        [Display(Name = "EntryMinute", Order = 2, GroupName = "Parameters")]
        public int EntryMinute { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "AtrPeriod", Order = 3, GroupName = "Parameters")]
        public int AtrPeriod { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "StopAtrMult", Order = 4, GroupName = "Parameters")]
        public double StopAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(0.01, double.MaxValue)]
        [Display(Name = "TargetAtrMult", Order = 5, GroupName = "Parameters")]
        public double TargetAtrMult { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackStopTicks", Order = 6, GroupName = "Parameters")]
        public int FallbackStopTicks { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "FallbackTargetTicks", Order = 7, GroupName = "Parameters")]
        public int FallbackTargetTicks { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableLong", Order = 8, GroupName = "Parameters")]
        public bool EnableLong { get; set; }

        [NinjaScriptProperty]
        [Display(Name = "EnableShort", Order = 9, GroupName = "Parameters")]
        public bool EnableShort { get; set; }

        [NinjaScriptProperty]
        [Range(0, int.MaxValue)]
        [Display(Name = "MaxBarsInTrade", Order = 10, GroupName = "Parameters")]
        public int MaxBarsInTrade { get; set; }

        [NinjaScriptProperty]
        [Range(1, int.MaxValue)]
        [Display(Name = "DStochPeriod", Order = 12, GroupName = "Parameters")]
        public int DStochPeriod { get; set; }
    }
}
