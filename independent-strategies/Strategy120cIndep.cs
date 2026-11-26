// Independent June 2026 Strategy 120c candidate. Install with Strategy120bIndep.cs.
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy120cIndep : Strategy120DailyBase
    {
        protected override string StrategyName { get { return "Strategy120cIndep"; } }
        protected override string StrategyDescription
        {
            get { return "Strategy 120c candidate: reverse an opening trade when daily DoubleStochastics does not confirm its direction."; }
        }
        protected override BadDayAction FilterAction
        {
            get { return EnableDStochFlip ? BadDayAction.Flip : BadDayAction.Off; }
        }

        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
                EnableDStochFlip = true;
        }

        [NinjaScriptProperty]
        [Display(Name = "EnableDStochFlip", Order = 11, GroupName = "Parameters")]
        public bool EnableDStochFlip { get; set; }
    }
}
