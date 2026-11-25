# Fixed readings

Each gate is scored through the same strategy schedule, PFE slope, entry cap, and standard fills. Risk and collision readings can be compared independently against observed trade histories before running a free replay.

- **R0** reproduces Round 1: accumulate binary64 trade P&L on each calendar date, block inclusively at the panel limit, and latch G6 when the reversal fill bar penetrates the old target and stops the new side.
- **R1** retains G6 and compares the daily result in currency units rounded to cents. The limit is stated in dollars, and US currency is denominated in cents.
- **R2** retains G6 and differences the running binary64 currency cumulative profit from the prior day's total. The open Strategy 0 uses `SystemPerformance.AllTrades.TradesPerformance.Currency.CumProfit` for its currency risk gate.
- **R3** retains G6 and totals completed executions in tick units, then converts that total to currency. Instrument tick size comes from the contract grid and point value from the contract denomination.
- **C0** retains the selected loss rule and preserves G6.
- **C1** retains the selected loss rule and removes G6. The published/open signal uses managed reversals. This tests how much G6 adds to that rule.
- **C2** limits the G6 latch to the new side's direction. The same-bar stop belongs to that order and can leave that direction blocked.
- **C3** limits G6 to cases where the old target is reached only after the new stop along their shared favorable excursion.
- **C4** limits G6 to cases where the old target is reached at or before the new stop along that excursion.
- **C5** limits G6 to cases where both old brackets are reachable. This tests whether the collision requires two competing old exit orders.
- **C6** limits G6 to cases where the virtual first extreme is adverse to the old side, then the bar crosses its target on the subsequent leg.
- **C7** limits G6 to cases where the virtual first extreme is favorable to the old side.
- **C8** latches when G6's two closes are present and the old target can be reached, and either (a) the old target would fill after the new stop, including equal order levels because the stop fills on touch and the target requires penetration, or (b) the old stop is also reachable. In the remaining case the old target is the only reachable old bracket and is crossed before the new stop, so there is no latch.
- **C9** tests the same ordering but treats an old stop as competing only when the virtual bar visits that extreme first. This distinguishes an old stop anywhere in the bar from the first reachable old bracket.
- **R4** compares in cents and latches the loss halt until the date resets. The open Strategy 251 latches its inclusive daily loss halt.
- **R5** uses the raw same-day sum and latches the loss halt.
- **R6** differences lifetime gross wins plus gross losses from the previous date's value, modeling the platform's cumulative currency metric as gross profit less gross loss.
- **R7** differences the platform's cumulative trade points and converts the difference to currency. Both performance units are available in the open NinjaTrader strategy examples.
- **C10** adds a replay-only latch when an immediate new target follows a reversal whose old stop and target were both reachable. This is visible in the baseline native export with Round 1's stop-only user-code latch. It models additional native order handling for measurement.
- **C11** also suppresses after an immediate new target when either old bracket is reachable. This tests the need for both old exit orders in the replay-only model.
- **F1** for the Python fill model suppresses each protective order if its order price is nonpositive. Full native trade lists show zero nonpositive protective fills in CL. This check probes a platform effect and does not enter the strategy.
- **F2** for the Python fill model suppresses both protective orders when the entry fill is nonpositive. It is scored separately from the two price checks in F1.
- **F3** for the Python fill model requires the limit to be more than one tick through at the open to grant price improvement. A one-tick penetration still allows a fill at the order price. This is the distinct one-tick executable-price reading of the unchanged limit fill settings.
- **R8** latches R6's inclusive loss halt through the date reset. It combines the lifetime closed-trade gross calculation with the open Strategy 251 halt at bar close. This reading makes a prediction where a losing reversal takes realized P&L through the limit and its successor later wins back part of the loss.
- **D1** tests a missing exchange session as a data diagnosis for NG on January 23, 2026. The oracle has no entry all day, then the first disputed signal on January 26 is inside PFE's rolling history. Remove that exchange session from a diagnostic replay and compare all signals and trades. This data hypothesis does not add a strategy rule.
- **D2** performs the same diagnosis using the Central calendar date instead of the exchange session, retaining the previous evening.
- **D3** keeps the NG overnight bars through the signal at 04:44 and tests a missing remainder of that Central trading day beginning with the first unmatched fill bar. The suspected breakpoint is an observed event boundary from the native comparison. The narrower diagnostic does not change strategy code.

The score table pairs alternate risk rules with the native replay model and alternate collision rules with the surviving gross risk arithmetic. The exploratory logs retain earlier paired scores. Their fill and trading-hours estimates were refined before the final replay.
