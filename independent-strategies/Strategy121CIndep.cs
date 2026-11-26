// Select Order Flow Volumetric, base Minute 5, for this deployment.
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy121CIndep : Strategy121IndepBase
    {
        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
            {
                Name = "Strategy121CIndep";
                StartTime = 94500;
                EndTime = 121500;
            }
        }
    }
}
