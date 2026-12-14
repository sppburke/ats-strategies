// SPDX-License-Identifier: 0BSD
// Independent portfolio momentum rule, Dec 6 article line 101; default 8 hours.
// Sample SD over the last 168 completed hours is an independent default: the
// publication does not specify its noise-estimation window or convention.
using System;
using System.ComponentModel.DataAnnotations;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy184PortfolioMomentum8 : PublishedPortfolioCsvStrategyBase
    {
        protected override string ReferenceInstrument { get { return "NQ"; } }
        protected override void SetRuleDefaults() { LookbackHours = 8; NoiseWindowHours = 168; NoiseMultiplier = 1; }
        protected override bool RuleSettingsValid()
        {
            return LookbackHours >= 1 && LookbackHours <= 8760
                && NoiseWindowHours >= 2 && NoiseWindowHours <= 8760
                && Finite(NoiseMultiplier) && NoiseMultiplier >= 0 && NoiseMultiplier <= 100;
        }
        protected override bool TryGetRuleSignal(int row, DateTime utcHourEnd, bool allowNewPosition, out int signal)
        {
            signal = 0;
            double total;
            double noise;
            if (!TrySum(row, LookbackHours, false, out total) || !TrySampleDeviation(row, NoiseWindowHours, false, out noise))
                return false;
            signal = MomentumDirection(total, noise, LookbackHours, NoiseMultiplier);
            return true;
        }
        [NinjaScriptProperty]
        [Range(1, 8760)]
        [Display(Name = "LookbackHours", GroupName = "Rule", Order = 0)]
        public int LookbackHours { get; set; }
        [NinjaScriptProperty]
        [Range(2, 8760)]
        [Display(Name = "NoiseWindowHours", GroupName = "Rule", Order = 1)]
        public int NoiseWindowHours { get; set; }
        [NinjaScriptProperty]
        [Range(0.0, 100.0)]
        [Display(Name = "NoiseMultiplier", GroupName = "Rule", Order = 2)]
        public double NoiseMultiplier { get; set; }
    }
}
