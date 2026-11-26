// Select Order Flow Volumetric, base Tick 1000, for this deployment.
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.Strategies
{
    public class Strategy121AIndep : Strategy121IndepBase
    {
        protected override void OnStateChange()
        {
            base.OnStateChange();
            if (State == State.SetDefaults)
            {
                Name = "Strategy121AIndep";
                StartTime = 14500;
                EndTime = 53000;
            }
        }
    }
}
