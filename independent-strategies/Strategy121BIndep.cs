// Select Order Flow Volumetric, base Minute 5, for this deployment.
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy121BIndep : Strategy121IndepBase
    {
        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
            {
                Name = "Strategy121BIndep";
                StartTime = 220000;
                EndTime = 14500;
            }
        }
    }
}
