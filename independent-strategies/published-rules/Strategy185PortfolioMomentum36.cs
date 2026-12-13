// SPDX-License-Identifier: 0BSD
// Independent portfolio momentum rule, Dec 6 article line 101; default 36 hours.
// Noise estimation and execution defaults are independent assumptions.

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy185PortfolioMomentum36 : Strategy184PortfolioMomentum8
    {
        protected override void SetRuleDefaults()
        {
            base.SetRuleDefaults();
            LookbackHours = 36;
        }
    }
}
