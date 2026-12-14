// SPDX-License-Identifier: 0BSD
// Independent rule from the Dec 6 array article, line 102. Missing deployment
// details are explicit choices in PublishedPortfolioCsvStrategyBase.cs.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy182PortfolioAcceleration : PublishedPortfolioCsvStrategyBase
    {
        protected override string ReferenceInstrument { get { return "NQ"; } }
        protected override void SetRuleDefaults() { ComparisonHours = 6; }
        protected override bool RuleSettingsValid() { return ComparisonHours >= 1 && ComparisonHours <= 8760; }

        protected override bool TryGetRuleSignal(int row, DateTime utcHourEnd, bool allowNewPosition, out int signal)
        {
            signal = 0;
            double recent;
            double prior;
            // Requiring the full 2H window prevents either half from crossing a gap.
            double full;
            if (!TrySum(row, ComparisonHours * 2, false, out full)
                || !TrySum(row, ComparisonHours, false, out recent)
                || !TrySum(row - ComparisonHours, ComparisonHours, false, out prior))
                return false;
            if (recent > 0 && prior > 0 && recent > prior)
                signal = 1;
            else if (recent < 0 && prior < 0 && recent < prior)
                signal = -1;
            return true;
        }

        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "ComparisonHours", GroupName = "Rule", Order = 0)]
        public int ComparisonHours { get; set; }
    }
}
