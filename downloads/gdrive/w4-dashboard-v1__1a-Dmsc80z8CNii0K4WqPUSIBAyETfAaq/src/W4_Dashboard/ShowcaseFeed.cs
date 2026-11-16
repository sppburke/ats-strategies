#region Using declarations
using System;
using System.IO;
using System.Linq;
using System.Text;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// =============================================================================
// ShowcaseFeed (2026-07-23) - feeds live unrealized P&L to the showcase website.
//
// Enable once on any chart (1-minute NQ is fine). Every minute it writes
//   Documents\NinjaTrader 8\showcase_feed.csv
// with one line per Sim account: unrealized P&L and open position. The website
// builder (showcase_build.py) merges this with the closed-trade history so the
// page shows realized AND floating profit. Trades nothing. SIM-safe.
// Same chassis as W4Dashboard: strategy (suspend-proof), Account.All reader.
// =============================================================================
namespace NinjaTrader.NinjaScript.Strategies
{
    public class ShowcaseFeed : Strategy
    {
        private DateTime lastWrite = DateTime.MinValue;
        private string outPath;

        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Name = "ShowcaseFeed";
                Description = "Writes showcase_feed.csv (unrealized P&L per account) for the showcase website. Trades nothing.";
                Calculate = Calculate.OnBarClose;
                IsExitOnSessionCloseStrategy = false;
            }
            else if (State == State.DataLoaded)
            {
                outPath = Path.Combine(Core.Globals.UserDataDir, "showcase_feed.csv");
                Print(Name + ": will write " + outPath + " every minute.");
            }
        }

        protected override void OnBarUpdate()
        {
            if (State != State.Realtime) return;
            if ((DateTime.Now - lastWrite).TotalSeconds < 55) return;
            lastWrite = DateTime.Now;
            try { WriteFeed(); }
            catch (Exception ex) { Print(Name + " error: " + ex.Message); }
        }

        private void WriteFeed()
        {
            var sb = new StringBuilder();
            sb.AppendLine("# showcase_feed v1," + DateTime.UtcNow.ToString("yyyy-MM-dd HH:mm:ss") + " UTC");
            sb.AppendLine("account,unrealized,position");

            foreach (Account a in Account.All)
            {
                if (!a.Name.StartsWith("SimAccount") && !a.Name.StartsWith("SimPM"))
                    continue;

                double unreal = 0;
                string pos = "flat";
                try { unreal = a.Get(AccountItem.UnrealizedProfitLoss, Currency.UsDollar); } catch { }
                try
                {
                    var open = a.Positions == null ? null : a.Positions.FirstOrDefault(p => p.Quantity != 0);
                    if (open != null)
                        pos = (open.MarketPosition == MarketPosition.Long ? "+" : "-")
                              + open.Quantity + " " + open.Instrument.MasterInstrument.Name;
                }
                catch { }
                sb.AppendLine(a.Name + "," + unreal.ToString("F2", System.Globalization.CultureInfo.InvariantCulture) + "," + pos);
            }

            string tmp = outPath + ".tmp";
            File.WriteAllText(tmp, sb.ToString(), Encoding.UTF8);
            if (File.Exists(outPath)) File.Delete(outPath);
            File.Move(tmp, outPath);
        }
    }
}
