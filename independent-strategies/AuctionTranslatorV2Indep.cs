using System.ComponentModel.DataAnnotations;
using NinjaTrader.Gui.Chart;
using NinjaTrader.NinjaScript.DrawingTools;

namespace NinjaTrader.NinjaScript.Indicators
{
    public class AuctionTranslatorV2Indep : AuctionTranslatorIndepBase
    {
        protected override bool IsV2 { get { return true; } }

        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
                ShowCluesKey = true;
        }

        protected override void OnBarUpdate()
        {
            base.OnBarUpdate();
            if (CurrentBar == 0 && BarsInProgress == 0 && ChartControl != null && ShowCluesKey)
                Draw.TextFixed(this, "AT-clues", "B/b  Drive up   S/s  Drive down   ^  Balance", TextPosition.BottomLeft);
        }

        [Display(Name = "ShowCluesKey", GroupName = "Parameters", Order = 21)]
        public bool ShowCluesKey { get; set; }
    }
}
