# SessionPfeMomentum

> **Superseded on 2026-11-24 for parity with the licensed editions.**
> [Strategy3EnhancedIndep](Strategy3EnhancedIndep.md) reproduces the February `Strategy3_Enhanced_LIC`
> on all 22 of its recorded runs across 17 markets (NG against the keyed build's re-run of 2026-11-24), and
> [Strategy3EnhJulyIndep](Strategy3EnhJulyIndep.md) reproduces the July `Strategy3Enh_Enhanced_LIC` on all 6.
> This class stays as the earlier approximation of the February session matrix; its replay against the
> keyed builds is in [replay/RESULTS.md](replay/RESULTS.md).

An independent NinjaTrader 8 strategy combining Polarized Fractal Efficiency (PFE) with the Strategy 3 directional schedule and a three-win entry pause. It uses the platform’s standard PFE indicator and has no ATS add-on dependency.

The new source uses the [BSD Zero Clause license](LICENSE). A local C# harness compiled this file against a simulated NinjaTrader API and passed 62 checks covering time boundaries, order decisions and streak accounting. Native NinjaTrader compile and historical replay are now done (2026-11-23, a7-max): on NQ 12-26, 2023–2026, this class reproduces 86–96 % of its own entry-times against the keyed **Strategy 3 Enhanced (Feb)** `Strategy3_Enhanced_LIC` build, but takes only ~⅓ of its trades and diverges in P&L — a partial, signal-core reproduction, **not** a trade-for-trade match. It has **no** correspondence to the July `Strategy3Enh_Enhanced_LIC` build (0 shared entry-times). See [replay/RESULTS.md](replay/RESULTS.md).

## Run it

1. Copy [SessionPfeMomentum.cs](SessionPfeMomentum.cs) to `Documents\NinjaTrader 8\bin\Custom\Strategies\`. Open NinjaScript Editor and press F5.
2. Set the NinjaTrader platform time zone to **US Central**. The strategy reads the platform clock. Select **SessionPfeMomentum** in Strategy Analyzer. The archived example identifies one NQ contract. Choose an intraday bar interval and trading-hours template explicitly and keep them fixed when comparing runs. [February post, lines 47–53](../content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md#L47-L53)
3. Use **On bar close**, 20 bars required and Standard historical fills. Session-close exit is enabled. Historical positions exit at the close of the last session bar. In real time, the strategy requests an exit 30 seconds before the session ends. For a baseline comparison, run the original open Strategy3 on the same instrument, bars, dates, hours and costs. Compare entry signals and completed trades before comparing net P&L. [Base settings and signal, lines 38–84](../downloads/gdrive/copy-of-strategy-3-nt8__1vUfvfZA53IoK9kMC0rOesBmFYrhEpxaX/src/Strategies/Strategy3.cs#L38-L84) · [NinjaTrader session-close behavior](https://static.ninjatrader.com/support/helpGuides/nt8/isexitonsessionclosestrategy.htm)

## Entry and exit rules

At each primary bar close the strategy evaluates `IsRising(PFE(Close, 14, 10))`. A rising reading requests a long. Every other reading, including a flat PFE, requests a short. This matches the original source’s false branch. The matrix applies to the **signal bar timestamp**. A submitted market order can fill later.

| Signal bar time in US Central | Permitted new direction |
|---|---|
| 02:00 to 04:00 | Long |
| 04:00 to 08:30 | Short |
| 08:30 to 12:00 | Both. The published 10:00 session change preserves both permissions. |
| 12:00 to 14:00 | Long |
| 14:00 to 16:00 | Short |
| 16:00 to 02:00 | Neither |

Intervals include the start and exclude the end. Central time is inferred from the 08:30 US open and matches the portfolio platform. The post leaves 16:00–18:00 unspecified, so this implementation blocks new entries during that interval. [Session matrix and pause, lines 148–166](../content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md#L148-L166)

**Win accounting.** A win is a completed strategy trade with positive NinjaTrader `ProfitCurrency`. A loss or breakeven breaks the streak. Three consecutive wins latch the pause through the next 02:00 Central reset. The reset follows the bar clock even when there is no bar stamped exactly 02:00. The trade’s exit timestamp assigns it to the daily window. Separate partial closes can generate separate NinjaTrader trade records. [NinjaTrader Trade reference](https://static.ninjatrader.com/support/helpGuides/nt8/trade.htm)

**Position handling.** A matching signal holds the existing position. A contrary signal can close it during a blocked window or pause. Changing windows alone does not flatten it. An eligible contrary signal normally reverses the position. When closing the current quantity could complete the three-win streak, the strategy issues only the exit and rechecks permission at the next bar close. This prevents a single reversal order from opening another position on the third win.

**Scope of the approximation.** The 02:00 reset, breakeven treatment and exit handling are implementation choices. The published 1.3× volatility setting lacks a complete trading rule, so this version uses only session permissions and the win pause. It also omits the proprietary chart overlay. The author’s results for Enhanced do not establish performance for this version. [Volatility description, lines 108–119](../content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md#L108-L119) · [Reported filtered results, lines 168–172](../content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md#L168-L172)
