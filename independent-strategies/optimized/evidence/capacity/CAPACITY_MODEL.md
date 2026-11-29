# Execution cost and strategy capacity in ES, MES, NQ and MNQ

A contract count is deployable only if the strategy can enter, manage risk and exit at that size. The proposed decision rule is to keep at least 80% of gross expected dollars and 90% of gross daily Sharpe on held-out sessions, within execution limits. Also report the full cost curve and the profit-maximizing size. At a 0.5% daily volatility target, deploying **$50 million** requires a feasible strategy or portfolio with **$250,000 of daily P&L standard deviation**. The trade lists and price histories were described but were absent from this directory. The numbers below are starting assumptions and reproducible examples. A strategy-specific capacity requires running the replay.

## Evidence and parameter sets

CME contract terms determine tick values. Historical evidence supports a size-dependent execution shortfall, thinner liquidity at some times of day and deterioration in fast markets. Tóth et al. found exponents of 0.5–0.6 for institutional futures parent orders. Almgren's ES fit implies a coefficient near 1.16 using daily volatility and fractional daily volume. In a 2025 ES study CME chose 1.0 and compared its result with price dispersion across all trades in a second. In the week of April 7 its model estimated 3.8 basis points against 4.8 observed. The three studies use different benchmarks. The minute-scale coefficients below are assumptions about **average execution price**. Adding both a full empirical shortfall and a separate spread charge would duplicate part of the cost. [Sources S5–S7](SOURCES.md)

ES quotes averaged close to one tick through much of the historical sample in *The Overnight Drift*. A 2016 CME presentation reported daytime ES/NQ widths of 1.7/2.1 ticks and evening widths of 1/6 ticks. TAIFEX's account of August 5, 2024 reported an average NQ spread of 12.79 ticks in Singapore hours. A session average hides the periods that matter to a stop. Use the wider assumptions for the deployment decision and replay observed extremes separately. There is no comparable four-book, current, one-sided depth curve here. The model uses volume, volatility and capped participation instead of assigning a fixed number of contracts to each price level. [Sources S3, S7, S10, S13](SOURCES.md)

Each row gives **cash / extended full spread** in ticks, the **local impact coefficient** Y, the **immediate / worked caps** as percentages of external minute volume, and an **illustrative one-way all-in fee** in USD per contract. Fractional quoted widths are scenario averages. Replace fees with actual commissions, exchange, clearing and regulatory charges before making a capital decision. A micro's smaller tick value magnifies a fixed dollar fee.

| Contract | Tick points | USD/tick | Set | Spread cash / extended | Y | Cap immediate / worked | Fee USD/side |
|---|---:|---:|---|---:|---:|---:|---:|
| ES | 0.25 | 12.50 | Base | 1.25 / 2 | 1.2 | 1% / 5% | 2.50 |
| ES | 0.25 | 12.50 | Conservative | 2 / 3 | 2.0 | 0.5% / 2.5% | 3.50 |
| MES | 0.25 | 1.25 | Base | 1.5 / 2.5 | 1.4 | 0.75% / 3% | 0.75 |
| MES | 0.25 | 1.25 | Conservative | 2.5 / 4 | 2.4 | 0.35% / 1.5% | 1.25 |
| NQ | 0.25 | 5.00 | Base | 2 / 6 | 1.3 | 0.75% / 3% | 2.50 |
| NQ | 0.25 | 5.00 | Conservative | 3 / 8 | 2.2 | 0.35% / 1.5% | 3.50 |
| MNQ | 0.25 | 0.50 | Base | 2.5 / 6 | 1.5 | 0.5% / 2% | 0.75 |
| MNQ | 0.25 | 0.50 | Conservative | 4 / 9 | 2.6 | 0.25% / 1% | 1.25 |

Only tick sizes, tick values and the 10:1 multiplier ratio in this table are contractual. The ES/NQ spread priors draw on the historical width evidence above. The micro spreads include an allowance for missing micro quotes. Larger local Y and smaller caps for NQ and the micros reflect uncertainty about walking those books. The study on ES supports the scale of the parent term. No source estimates these per-book caps, minute coefficients, fees, stop buffers or target shares. [Contract terms and evidence, S1, S3, S7 and S10](SOURCES.md) · [Machine-readable assumptions](capacity_params.json)

| Shared setting | Base | Conservative |
|---|---:|---:|
| Volume profile quantile | 0.50 | 0.25 |
| Fast multiplier on fallback spread / local impact / both participation caps | 1.25 / 1.25 / 0.75 | 1.50 / 1.75 / 0.50 |
| Daily family impact coefficient Y_D | 1.15 | 1.75 |
| Fraction λ of micro turnover credited to shared family liquidity | 0.50 | 0 |
| Stop buffer κ in units of minute volatility, normal / fast | 0.15 / 0.50 | 0.35 / 1.00 |
| Capture η of eligible flow at a target | 0.25 | 0.10 |
| OHLCV eligible fraction b per price bin / multiplier h on a mere touch | 0.50 / 0.50 | 0.25 / 0 |
| Quantile for a calibrated fallback spread | 0.50 | 0.90 |
| Stop latency for calibration / quantile | 0.25 s / 0.50 | 1.0 s / 0.90 |

## Inputs, clock and benchmark

1. Work on the **actual outright contract and expiry**. Align exchange trade date and UTC instant, then group in America/Chicago with daylight saving. Define cash as [08:30,15:00) CT on ordinary US equity trading days, shortened to the actual close on half days. All other tradable minutes are extended. Use the historical trading calendar and closed/halted flags for both markets. A cash holiday with an open futures session is extended. A missing bar, a closed market and a valid zero-volume bar have different meanings.
2. Reconcile timestamps to the **start** of the one-minute interval, volumes to contracts counted once, and gross ticks to an unadjusted entry print. Match a continuous signal series to the traded expiry using a roll rule known before entry, e.g. switch after a completed session's next-contract volume overtakes the front contract. Price the life of each open position on its own expiry. Exclude combinations, duplicate prints and back-adjustment jumps. If only a stitched series exists with unknown roll or volume provenance, flag the affected trades and show bounds on their impact.
3. Write δ for tick size, v for USD/tick, d for trade direction (+1 long, −1 short), a for **order** direction (+1 buy, −1 sell), B for the backtest's booked leg price and f for fee in USD/side. Execution shortfall is positive for worse fills. For entry at open, B_e = O_entry. Given gross unadjusted ticks g and a single entry and exit, reconstruct B_x = B_e + d δ g. Check the tick grid, exit bar and documented price convention. Net ticks, average fills, rolls or price improvement can break this reconstruction. A booked exit price identifies a target or trigger only when the backtest actually booked that level.
4. Keep the original benchmark fixed when changing execution. At a decision open the last or first trade can be at either quote. With a valid pre-execution midpoint M use a(M−B)/δ. Without a quote, use the booked market print as a midpoint proxy (zero mean correction). Stress an adverse half-spread of benchmark error separately. A market exit with unknown within-minute timing uses B_x as the print proxy. If the export already crosses an executable bid/offer, the signed benchmark correction offsets the crossing already booked. Strip explicit backtest commission/slippage first, or account for each component as an incremental difference. Check totals by reconciling a cost-disabled, full-fill replay to the original gross list.

### Causal minute and day liquidity

All volume and volatility forecasts use only completed data before the fill. Rolling defaults are 60 prior comparable trading sessions and five recent consecutive completed minutes. Build by family member, active-expiry status and exchange-local clock minute m. Comparable means the same session type and regular/short-day schedule. For sparse roll or holiday buckets, pool adjacent five-minute clock buckets of the same session type across prior days, requiring at least 20 distinct sessions. Without coverage mark the fill unsupported. Count zero-trade minutes when the market was open. Exclude corrupt/outage bars and price-limit locks from the ordinary profile, and handle them as execution constraints in replay.

For each historical minute let u = max[(H−L)/(1.665109 δ), |C−O|/δ]. This is a range-based volatility **proxy in ticks**. Let v0_m be the historical median contracts, vq_m the scenario volume quantile and u0_m = sqrt(mean(u²)) at that clock minute. For recent minutes j with contiguous trading and well-defined denominators, compute

    rV = min(1, sum(V_j) / sum(v0_j))
    rσ = max(1, sqrt(sum(u_j²) / sum(u0_j²)))
    Vhat_m = vq_m × rV                       [external contracts per minute]
    σ_m = max(1, u0_m) × rσ                  [ticks per minute horizon]

Use rV = rσ = 1 after a break until five complete bars exist. If a denominator vanishes, use its neutral ratio and flag sparse history. If Vhat ≤ 0, capacity is zero for that slot. Forecasts can reduce volume after a slowdown but cannot grant more size just because news produced a volume burst. Mark a minute **fast** if rσ ≥ 2, within the first five minutes from the scheduled cash open or tradable Globex reopen, or in the last five before cash close. Apply fast adjustments once. A known scheduled announcement can be flagged with a pre-existing event calendar. Also run an ex-post shock replay that flags the full stop minute when its realized u is at least twice max(1,u0_m). Label that result a stress outcome. The completed fill minute cannot size an order at its open.

On the family mini estimate σ_D as the RMS of 60 completed trade-date close-to-close price changes in ticks. Use successive closes of the **same expiry** for each change, including across a switch of the active contract, and a continuous selection of daily observations. Use the same scenario quantile of prior complete trade-date volumes to get V_D,mini and V_D,micro. Build daily features from comparable active outright books. A new expiry can inherit historical active-expiry profiles. Its own forecast minute volume must reflect its current roll status. Flag profiles with fewer than 20 comparable sessions.

## Cost per fill

### Immediately marketable orders and stops

The local term is an average price concession beyond the first executable side of the book. It uses minute turnover as a liquidity proxy. Only a small, separately capped fraction of the predicted minute can support an immediate order. Use **the aggregate same-direction size q** competing in that book and minute when sequencing is unknown.

    I_local = k_I Y σ_m sqrt(q / Vhat_m)
    I = max(I_local, J)
    c_market(B) = a(M−B)/δ + S/2 + I + f/v                   [ticks per filled contract]

Here k_I is the fast impact multiplier, otherwise 1. S is the full spread in ticks. For a valid contemporaneous pre-trade ES/NQ quote, use its width for base and the larger of that width and the conservative fallback for conservative. Otherwise use the scenario session width times the fast spread multiplier when fast. Walk-forward calibrated widths can replace the defaults as described below. Use the observed midpoint whenever its timing is valid. For a marketable limit or protected order, check the worst price of each filled lot against the permitted band. With a book, walk levels only to the limit. For a single-book model approximation, define U(q) = q I(q) with U(0) = 0, holding prior parent volume fixed. Price the qth lot at M + a δ [S/2 + U(q) − U(q−1)], adding any modeled stop latency in the adverse direction. Round against the trader to the next tradable tick and accept only the consecutive legal prefix. Exclude fees from the price test. If routing order or tail prices are indeterminate, flag the remaining quantity as unresolved and replay its exposure. Leave fractional *average* ticks in the model, and use integer contract counts.

**Shared parent term J.** Mini and micro prices track the same index, with separate queues, trades and spreads and a common final settlement value. For each family and expiry let w = 1 for a mini and 0.1 for its micro. Within a marketable same-direction parent episode, group simultaneous fills, including routed legs, into a batch of e = Σ wq mini equivalents. Let Q be the episode's previously executed same-side equivalents. Keep all children of a single decision together and merge overlapping same-side parents or flows separated by at most five tradable minutes. Start a fresh episode each trade date for intraday strategies. Freeze daily features at the start. With D = V_D,mini + λ V_D,micro/10, use

    J = Y_D σ_D × [(Q+e)^(3/2) − Q^(3/2)] / [e sqrt(D)]       (e > 0)

Charge this common ticks-per-contract term as a **floor** on local impact. Then advance Q by e. Its quantity-weighted average alone telescopes to Y_D σ_D sqrt(Q_final/D). This preserves a cost of executing the parent even when it is split across minutes or books. Using the larger of the two terms avoids summing two estimates of the same displacement. No cross-index volume credit is assumed between S&P and Nasdaq. When other strategies trade in both directions, net only orders the actual router can cancel or net before submission. Otherwise track each side and share gross volume limits.

**Participation.** For action type k, immediate or worked, each book has allowance k_p p_k Vhat_m. Also require the family consumption in mini equivalents to fit k_p p_mini,k (Vhat_mini + λ Vhat_micro/10). k_p is the fast cap multiplier or 1. For mixed cash/fast inputs use the tighter fast flag in the family cap. Floor quantities after converting to the traded unit. Deduct earlier consumption that minute. An immediate child must satisfy both immediate and total worked-minute headroom. Reserve headroom across strategies and sides, prioritizing risk exits, then other exits, then entries when ties cannot be resolved. Apply local caps even to micro-only routes. The conservative shared cap gives zero credit to micro turnover while allowing a small residual to execute in the micro book. Evaluate integer mini/micro splits by total modeled USD cost and feasibility at equal exposure, reprice at each book's own quotes/prints and respect its expiry. A converted target price may require a separate path replay. [Market structure S1–S2 and turnover S4, S11](SOURCES.md)

For a **strict bar-open strategy**, exceeding an immediate cap flags that requested size as unsupported. Compute its costs as an extrapolation for diagnostics only. Preserve the order and its risk in the record. An optional change to worked execution requires a separate replay. For a strategy that explicitly allows partial entries, count foregone P&L and inventory changes. A stop above the cap is an obligation to exit. Simulate the failure to get flat and carry the remaining loss through its fallback, or mark that size infeasible.

**Stops.** Let B_s be the price at which the backtest booked its stop. Identify the first qualifying trigger trade and M_g at activation, including any adverse gap through the trigger. With only bars and a known trigger K, use the first opening print if the market gaps through K while the stop is live, and K for an intrabar crossing. If booking already includes a gap, measure from B_s. The resulting debit is

    c_stop = a(M_g−B_s)/δ + S/2 + I + κ σ_m + f/v

κ uses the normal/fast setting. It covers additional adverse trigger-to-match travel. It increases even for one contract. A pre-trigger, open-through gap is embedded in M_g−B_s. For example, a long stopped at 5000 with first tradable price 4997.50 has 10 ticks of gap if booked at 5000 and zero incremental gap if already booked at 4997.50. If tick replay measures post-trigger delay directly, use the measured signed midpoint change in place of κσ. If only the booked stop exit is known, anchor M_g at B_s, charge the buffer, and report a separate gap scenario using adverse same-session historical opening jumps. Never infer an unknown trigger from a gapped fill. Move trades with uncertain activation or price limits into the uncertainty report.

Check whether “stop-market” is client-synthetic or a native CME stop with protection. The latter activates into a protected limit. A market-with-protection order can also leave a balance. Use the historical band and next tradable paths if known. Without an executable opposite quote inside the band, carry the residual to the first executable opportunity under a specified cancel/replace policy. If the band, book or reopening path precludes a defensible fill, label execution unresolved and exclude that size from deployable capacity. The protection price bounds a fill price under that order and leaves risk on outstanding inventory. [CME order definitions S8](SOURCES.md)

### Orders worked over T minutes

Use this version only where the signal permits delay. Choose T and the last eligible fill time before looking forward. At minute j (1…T) with R remaining, request ceil(R/(T−j+1)) contracts. Reduce the request to integer headroom at the **worked** local and family caps. During execution throttle against realized market volume. In a minute replay replace each cap's forecast volume by min(forecast, realized external volume). Thus a busy minute cannot retroactively enlarge the order and a dead minute cannot supply a fill. Simulate the child over the minute. If the child actually trades at an instant, also apply the immediate cap. Stop releasing entries at invalidation, the original exit decision or session deadline, whichever comes first. If only the minute of an intrabar exit is known, withhold new entry children during that minute.

Use the volume-weighted midpoint sampled at the trades used by the execution schedule when tick data allow a participation schedule. For a uniform-in-time schedule, sample valid midpoints on a time grid. Bars alone support an OHLC4 proxy M_j = (O+H+L+C)/4 for a child spread over a whole minute. Stress the adverse extreme H for a buy or L for a sell in each eligible bar. These are realized pricing scenarios, never scheduling inputs. Charge the local impact of the whole child plus the shared floor via the max rule. Let n_j be filled contracts and B_0 the originally booked decision price.

    c_j = a(M_j−B_0)/δ + S_j/2 + max(I_local,j, J_j) + f/v
    C_filled = Σ n_j c_j / Σ n_j                              [ticks per filled contract]

The signed delay can help or hurt and should retain its correlation with the signal. Report it separately. If all N execute, C_worked = Σ n_j c_j/N. At the deadline cancel the remainder of an entry and earn P&L only on executed inventory. For a mandatory exit, finish at the first tradable fallback market under the same headroom, gap and protection rules, carrying and marking the open balance until flat. If liquidation needs multiple minutes, apply the same procedure each minute. Report the time and loss to completion. An order that misses a required deadline fails the strict strategy's feasibility test even when it eventually closes.

### Passive targets, queue competition and missed exits

A **resting** sell target fills at its limit L or better and a buy target symmetrically. Against a gross backtest exit booked at L, debit zero spread and zero taker impact for the contracts actually filled there, plus f/v. Against an arrival midpoint its signed price cost is a(L−M)/δ and may be negative. Adding another half-spread credit to the booked target overstates the edge. Assume all qualifying passive executions at L. If the order is already marketable at submission, switch to the marketable-limit rule. CME's launch FAQ documents FIFO for these markets. Priority, cancellations ahead and the aggressor that reached the order are invisible in OHLCV. [Sources S2, S8, S9](SOURCES.md)

When order state is available, activate the target at its recorded placement after entry, compete for historical flow while it is live, decrement inventory on each fill, resize the contingent stop, and cancel the target before a fallback. With only the fields listed in the brief, the default overlay reviews **the recorded target-exit bar only**. It assumes a resting order by the start of that bar and claims no earlier queue credit. If entry and target fall in the same bar, only count trades known to occur after entry. Without ordering, assign zero passive quantity in that bar in the conservative replay. If B_x is a verified target fill at L use L = B_x. If L or resting status cannot be recovered, report zero-fill and as-booked scenarios and count that trade as unresolved for the deployment test. Trades that originally exited by stop or market retain those booked legs in this overlay. A full OCO replay requires the original alternate orders, including targets on stop trades and stops on target trades.

For each live target during each eligible bar use the following estimates of accessible opposite-side flow E in contracts.

- **Tick replay.** Classify a buy aggressor at the prevailing ask, a sell aggressor at the prevailing bid, using a sequenced pre-trade quote. Sum sizes of opposite-side aggressors at L and through L in the fill-favouring direction (buy aggressors at prices ≥ L for our sell, sells at prices ≤ L for our buy). Keep only eligible on-book prints after activation. Ignore ambiguous direction and sequences in which the stop/timeout fired first. Trades through L show that historical flow got past the original queue. A single trade at the next tick does not establish what a large additional order could have sold at L.
- **OHLCV replay.** For a sell, no fill if H < L. For a buy, no fill if Low > L. For a resting order spanning the whole bar with a valid touch let K_bins = 1 + (H−Low)/δ, an integer. Estimate E = b V_real/K_bins, multiplied by h on a mere touch (sell H = L or buy Low = L), otherwise by 1. Use zero on an unknown partial-bar activation in the conservative replay. Use only touched bars after placement. A bar opening beyond the target can be modeled at L under this same restricted throughput rule if the order was live beforehand. The factor b discounts uniform volume per bin for direction and poor representation of extremes. OHLCV permits zero traded volume at a particular interior price. This formula is an assumption whose uncertainty should appear in results.

Start each live order with fractional credit z = 0. In a bar with eligible volume E, set u = z + ηE and fill min(remaining lots, floor(u), available worked headroom). Set z = u − floor(u). Discard unused whole-lot capacity when the cap binds and clear z on cancellation. Share each eligible print or bar allowance once across competing orders, in price/time priority where known. η approximates the share accessible after earlier queued orders and competitors take their fills. For the default one-bar overlay the fill quantity is simply F = min(N, floor(η E), available worked headroom). On an OHLCV touch alone, the conservative scenario consequently fills zero.

At the end of the review bar cancel the unfilled target and flatten R = N−F at the next tradable open under the market/stop rules. Honor an earlier live stop or session cutoff. With only OHLCV, if stop and target are both reachable, use stop-first in the conservative replay and report target-first sensitivity. If brackets or the session close make a legal fallback unknowable, carry and mark the exposure and flag the strict replay. For a forced exit at a fallback midpoint M_f the effective target debit per originally intended contract is

    c_limit = (F/N)(f/v) + (R/N)[ a(M_f−L)/δ + S_f/2 + I_f(R) + f/v ]

Use realized quantity-weighted costs if several residual fills are needed, and the stop formula if a stop intervenes. The signed fallback drift measures what happened specifically to the contracts that failed to exit. This couples adverse reversals with non-fills. Report the debit on misses separately, stress zero capture with adverse in-bar ordering, and retain favorable drift in the pathwise main replay. Fully closed inventory has no post-exit P&L. A separate post-fill markout debit would count price movement twice. As a unit check, a long selling eight of twenty at target and the other twelve two ticks below it has 1.2 ticks of drift per intended contract before crossing, impact and fees.

## Calibration and checks using the available data

Freeze a training period and calibrate forward, e.g. use rolling prior months for the tick estimates and prior sessions for the minute profiles, then hold the last contiguous quarter or longer out for evaluation. Always use the same contract and historical session conventions on both feeds. Preserve the number of independent days, wins and losses in each bucket. Pool sparse bins across adjacent minutes within a session and widen scenario bounds when days are sparse. Test cash open, close, quiet midday, overnight, fast, roll and holiday observations separately.

| Quantity | Computation and decision |
|---|---|
| Bar and timestamp alignment | Rebuild minute OHLCV from clean ES/NQ outright prints, reconcile timestamps, volume and raw entry/exit prices, and count unmatched records. Test both sides, spring/fall clock changes, rolls, zero-volume bars and gaps. Use the raw micro bar for each micro fill. |
| Width and open bias | For ordered best bid b and ask z calculate s = (z−b)/δ. Reject crossed/locked or missing quotes, non-outright prints and stale snapshots. For an operational default consider an as-of quote older than one second stale, stress stricter cutoffs, and verify the feed's before/after-trade convention. Deduplicate timestamps using exchange sequence when available. Build the spread at the first valid as-of quote per decision minute and comparable prior minutes, giving each sampled day/minute one vote. In sparse buckets use one observation per minute and equal minute weights. Estimate the median and 90th percentile by clock bucket and fast flag. At a preliminary fast/nonfast level without a live quote use max(1, fitted quantile) for base and max(stressed fallback, fitted quantile) for conservative. If the fitted statistic already conditions on fast, apply no second fast multiplier to that statistic. Match a(M−O)/δ by signal direction. Compare trade-sampled, time-grid and strategy-timestamp spreads. Quotes at trades alone omit quote-only updates. |
| Flow and predicted liquidity | Compare V_real/Vhat, realized u/σ, relative spread, cap breaches and realized participation by minute/side against forecasts. Measure the empirical probability and size of overruns on held-out days. Print volume quantiles by product, minute, fast state and expiry, and their equivalent mini turnover. Product-wide ADV is a scale check only. Recompute micro volatility with its own bars. Run a sensitivity using the larger matched mini/micro volatility if micro prices are stale. |
| Trade size and instantaneous impact | Calculate count- and size-weighted trade-size percentiles (50, 90, 95, 99). Use exact exchange match-event IDs where available. For a proxy, group **same-aggressor** prints within a single sequenced event or a short fixed bucket (e.g. 100 ms), without crossing a direction reversal. For each with reliable quotes compute x = σ sqrt(q/Vhat), y = a(VWAP−M_pre)/δ − S_pre/2. In training bins compare median and 90th-percentile y against x. A simple auditable estimate is the median or 90th percentile of y/x over q > 1, x > 0, also plotted by size bin against model Y. Weight each event once. Check sensitivity to 10/100/500 ms bucketing and a fee-free one-lot crossing. Do not group every print into a fictitious market order. Aggressor IDs, parent membership, book levels and unobserved quotes limit identification. Use proxies to widen a weak prior or flag an unsupported size. Do not extrapolate fitted Y past observed flow as calibrated fact. |
| Daily parent floor | Compare modeled VWAP shortfall in fractions of daily mini σ and equivalent volume share with S5–S7 at overlapping sizes. Arrival midpoint, noise, delay and fees must be aligned in the comparison. Only own parent orders with decision time, expiry, complete child fills and cancels identify a strategy-specific parent coefficient. |
| Fast stops | With established K and ES/NQ ticks find the first qualifying trigger after activation. Measure the overshoot from K separately. Record signed change of midpoint from trigger to the as-of quote 0.25 s and 1 s later. Within time/fast buckets calculate median/90th percentile of max(0, signed midpoint change in ticks)/σ and compare with κ. Use historical crossing events with matched side/time/threshold distances as a proxy if trigger records are unavailable. Stale quotes get no forward-filled fictitious execution. Preserve tail cases and also report 95th/99th percentile loss. For bar-only jump stress use the 95th percentile of max(0, a(O_m−C_prev)/δ) from prior matched tradable transitions, split ordinary/reopen and side. Add it only in the unknown-gap sensitivity, never to an observed booked gap twice. |
| Passive flow and adverse selection | In the tick year calculate eligible E_tick at actual targets. Compare to V_real/K_bins conditional on mere touch versus through, order side, fast state and clock time. Estimate the empirical distribution of E_tick/(V_real/K_bins) including zero-flow misses. Use the median and a lower decile as base/stress OHLCV b×h replacements, clipped to [0,1] for this restricted proxy. Record the quantity-weighted residual fallback price, conditional on a miss, and its association with next-bar sign and stop events. Report fill outcomes at η = 0, the two configured η values and η = 1. Historical prints can bound opposing flow. Only queue data or actual fill reports discriminate the capture share. Keep the conservative micro settings until micro-specific measurements are available. |
| Out-of-sample validation | Replay each fill at a grid of integer sizes, with all simultaneous strategies present. By order type, compare forecast and outcome distributions of ticks, USD, missed lots, delay, largest liquidation, fill ratio and cap violations. Show both the full sample and quote-covered overlap with identical bar/tick methods to expose transfer error. Roll through calm and stressed quarters including the worst realized sessions, and run a separate replay with zero capture on every touch, low liquidity and delayed stops. In a severe overnight Nasdaq shock set S to at least 13 ticks, or the observed width when wider, and turn on the fast flag. This rounds up the 12.79-tick NQ observation in S13. Applying the same minimum to MNQ is a transfer assumption. Own broker fill records would permit a direct comparison to signed implementation shortfall by size and latency. |

## Capacity, risk-adjusted return and AUM

Fix a strategy variant, its original order deadlines and a sizing unit. For one instrument a unit can be one lot per signal. For a portfolio use a predeclared vector of lots/risk weights, scaled by an integer N, with a deterministic contract rounding/routing rule. Aggregate corresponding orders before charging convex cost. Calendar-align daily strategy P&Ls including trading dates with no trades. Separate strategy trading returns from idle cash yield.

For date t define G_t(N) as the original **full intended** gross dollar P&L. For a single strategy with constant N, G_t = Σ N v g_i. Compute P_t(N) as the replay's actual net dollar P&L including fees. From a fill ledger, compute the day's trading cash flow as −Σ a n P_fill (v/δ) − Σ n f, with price slippage embedded in P_fill and fees charged in cash. Add ending marked inventory value and subtract beginning marked inventory value using the matching contract multiplier. This daily difference also handles residuals carried across sessions. For matched all-filled trades one may equivalently subtract N v(c_entry+c_exit) from their gross dollars. Repricing individual fills and subtracting the same model costs again would double count. Keep G_t fixed to the intended exposure even for missed profitable or losing trades. Report signed opportunity cost separately. For a partially filled entry, a canceled lot has zero actual trading P&L and contributes its entire intended signed gross edge to the implementation difference.

    D(N) = Σ_t [G_t(N) − P_t(N)] / Σ_t G_t(N)
    SR(P) = sqrt(252) mean(P_t) / sd(P_t)
    retention(N) = SR(P(N)) / SR(G(N))
    N_profit = argmax over feasible integers N including 0 of mean(P_t(N))
    A_at_target(N) = sd(P_t(N)) / r_day

Use sample daily standard deviation, annualizing Sharpe with 252 sessions and a zero incremental funding benchmark. If financing is material, make the same funding adjustment to both series. A positive, reliably estimated gross mean, nonzero vol and positive gross Sharpe are prerequisites for the respective ratios. If any denominator is unstable, show gross/net dollars, standard errors and absolute Sharpe change. Do not claim capacity from a noisy ratio.

Report the first integer at which D reaches **10%, 20% and 33%** and the last size under each limit. If one lot breaches a threshold, report zero headroom below it. If no crossing occurs within supported sizes, report “above tested range” or the binding feasibility cap. Report N_profit, ties to smaller N, with “grid boundary” if the maximum occurs at the highest tested size. Increase the grid while execution is supported. Include the option to deploy zero if expected net profit is nonpositive. Cost can be nonmonotone when a partial fill changes a later loss or risk. Show the curve and the **contiguous feasible sizes from one** before a threshold failure instead of selecting an isolated favourable size.

For deployment take the largest contiguous size passing the conservative caps, required deadlines, positive expected net profit, D ≤ 0.20 and retention ≥ 0.90. Show base alongside it. Count an unresolved required exit or an unsupported immediate order as a failure at that size. Missing data matter even at one lot. State the affected trades/dates and show sensitivity rather than deleting them. In addition to point estimates, resample entire synchronized daily vectors for all sizes, gross and net together, using a moving-block bootstrap. Produce 2,000 replicates by drawing blocks of five consecutive sessions with replacement, joining enough blocks to match the evaluation length and trimming the last block. Recompute all statistics and thresholds per draw. Show 5th–95th percentile bands, months excluded from fitting, drawdown, worst daily loss, and a stricter deployment result requiring the 95th percentile of D ≤ 0.20 and 5th percentile of retention ≥ 0.90. Repeat with longer blocks if autocorrelation persists. Select parameters and candidate variants on training data before the final evaluation.

The AUM formula uses **net dollar** volatility at the accepted size, including correlated losses across strategies. A 0.5% daily budget corresponds to about 7.94% annualized volatility under square-root-of-time scaling. For $50m solve the integer risk allocation with sd(P(N)) close to **$250,000/day**, respecting execution, concentration, margin, stressed loss and available collateral. Under a strict upper risk budget choose the feasible allocation with the closest dollar volatility **at or below** that target. Report achieved AUM at target risk, dollar gap to $50m, gross and net Sharpe, drawdown and binding constraint. If a strategy is approximately linear in size, N_required ≈ 250,000/sd(P_t(1)). Then verify using the full nonlinear replay. For fixed-size sleeves with covariance matrix Σ in daily dollars, sd ≈ sqrt(nᵀΣn) before size-dependent execution. Recompute portfolio daily net P&L jointly after routing. Do not sum standalone AUM or treat higher slippage variance as productive additional capacity. Also show AUM based on gross market-risk P&L and the contribution from execution variance. Idle cash or a lower risk target can raise quoted AUM without increasing the exposure the strategy carries.

## How much size a strategy can absorb

Here is an arithmetic check with explicit **hypothetical** inputs. Use a normal cash minute, zero signed benchmark bias, no other orders, fresh parent episodes and symmetric market entry/market exit in distinct minutes. For each scenario suppose its computed Vhat is 2,500 ES, 1,800 MES, 900 NQ and 3,000 MNQ. Use minute volatility of 6 ticks for the S&P pair and 22 for Nasdaq. Use daily mini volatility of 160 and 600 ticks respectively and daily volumes of 1.6m ES, 1.2m MES, 0.6m NQ and 2m MNQ. Hold these inputs fixed between sets to isolate parameter effects. An actual lower-quartile volume forecast could cut conservative capacity further.

| Contract | Immediate lots, base / conservative | Worked lots per minute, base / conservative | Market/market cost per contract at each set's immediate cap, base / conservative | Gross edge needed for costs ≤20% at conservative cap |
|---|---:|---:|---:|---:|
| ES | 25 / 12 | 125 / 62 | 3.09 / 4.22 ticks | 21.1 ticks |
| MES | 13 / 6 | 54 / 27 | 4.13 / 6.16 ticks | 30.8 ticks |
| NQ | 6 / 3 | 27 / 13 | 7.67 / 9.99 ticks | 49.9 ticks |
| MNQ | 15 / 7 | 60 / 30 | 10.17 / 14.53 ticks | 72.6 ticks |

For example, the ES base local impact on 25 lots is 1.2 × 6 × sqrt(25/2500) = 0.72 ticks per side. The family floor is 1.15 × 160 × sqrt(25/1,660,000) ≈ 0.714. Each side therefore costs 0.625 + 0.72 + 2.50/12.50 = 1.545 ticks. For a 20-tick gross trade the modeled round trip consumes 15.45%. This example uses two taker fills. Mix targets and stops at their recorded times to evaluate an actual strategy. The worked columns show throughput headroom. Multiplying them by T says nothing about price drift, stops or the remaining edge.

**A worked capacity decision.** Suppose the ES strategy above makes exactly one market/market round trip each day, with 40 ticks of mean gross edge and 160 ticks of daily gross P&L standard deviation per lot. Keep the example liquidity constant, so each size pays the same cost every day. Per-lot round-trip costs simplify to 1.65 + 0.288 sqrt(N) ticks in base and 2.56 + 0.48 sqrt(N) in conservative. Constant daily cost leaves the dollar standard deviation at 12.50 × 160 × N. Daily Sharpe retention in this example is exactly 1 − c(N)/40.

| Result in this hypothetical ES strategy | Base | Conservative |
|---|---:|---:|
| First N consuming 10% of gross edge | Beyond supported 25 | 9 (exactly 10%) |
| First N consuming 20% or 33% | Beyond 25 for both | Beyond 12 for both |
| Highest feasible N and constrained profit optimum | 25 | 12 |
| Largest N retaining ≥90% of gross Sharpe and ≥80% of gross profit | 25 | 9 |
| AUM at 0.5% daily risk at that accepted N | $10.0m | $3.6m |

In this example $50m requires 125 ES, since each lot contributes $2,000 of daily volatility. At nine lots the conservative model is $46.4m short of the AUM objective. Raising size to twelve still increases expected net dollars, but Sharpe retention falls to 89.44%. These results use invented trade statistics to demonstrate the decision rule. The observed daily distribution and timing will determine the actual answer.

The underlying product volumes make the micro comparison tangible. FIA's January–September 2026 contract counts imply about **8% as much MES turnover as ES**, and **40% as much MNQ turnover as NQ**, measured in mini-equivalent exposure. For January–September 2025 the corresponding ratios were approximately 8% and 27%. These are aggregated product totals. A route offering seven MNQ in the example moves 0.7 NQ of exposure. Where objectives permit, allocate whole mini lots for exposure and compare the cost of routing residual tenths to the micro. Test the entire split at stressed common liquidity. [Sources S1, S4, S11, S12](SOURCES.md)

**Profit per trade.** A round trip costing 3 ticks consumes 30% of a 10-tick average gross edge and 10% of a 30-tick edge. For a homogeneous market/market example before caps, costs often take the form c(N) = c₀ + b sqrt(N). For edge g > 0, the ρ-cost crossing is approximately [(ρg−c₀)/b]² when the numerator is positive. The continuous expected-dollar-profit optimum is [2(g−c₀)/(3b)]² when g > c₀. Check adjacent integers, zero and the caps. A fixed spread/fee floor alone can put a scalper past a threshold at one lot. Use the exact daily replay for a mixed order book.

**Holding time and time of day.** A longer-lived signal may retain its edge during a two- or five-minute worked entry. Delay can remove most of the profit from a one-bar signal, particularly where the entry bar supplies much of its gross return. Compare the signed delay and lost lots on the same signal list. Within each clock bucket, the local cost per sqrt(contract) is proportional to σ/sqrt(Vhat). A fourfold volume increase halves that part of cost at constant volatility. If volatility also doubles, it cancels the volume advantage. Inspect the cash open and news windows separately, including the worst stop exits. Historical ES volume and depth show marked intraday variation. [Sources S3, S7](SOURCES.md)

**Order mix and trade count.** Targets economize on crossing only for the quantity that fills. A strategy with frequent touches followed by reversals can have higher realized exit cost than a market-exit variant. A tail of urgent stops can set the feasible size even when median entry cost is small. Doubling identical round trips per day doubles expected gross dollars and execution dollars at a fixed size and unchanged liquidity. Simultaneous signals compete for one pool. Dispersed independent opportunities can improve daily Sharpe and risk deployment. Measure the actual daily covariance and each minute's peak aggregate size.

**Scale of the AUM hurdle.** For illustration only, assume one ES has 40 ticks of daily strategy P&L standard deviation ($500) or one NQ has 120 ticks ($600). The linear first pass at $50m and 0.5% daily risk then asks for 500 ES or about 417 NQ. With identical price paths that is about 5,000 MES or 4,167 MNQ before micro-specific costs. These counts materially exceed the single-minute example. Testing multiple non-overlapping execution windows, slower signals that retain net edge, or a risk-weighted portfolio can change the result. Use the held-out replay to measure the closest supported scale and explain any shortfall, without setting liquidity inputs to reach a target AUM.

## What would tighten the estimate

The main uncertainty for small-edge strategies is often the benchmark and fee floor. For large urgent orders it is the amount available before the price moves. For target-heavy strategies it is the volume and queue position available at a specific price before a reversal. Tick prints with quotes help estimate each quantity but miss canceled liquidity and trades that never occurred because the hypothetical order was absent. Backtest conditioning on successful trades can also omit signals or alternative exits entirely. A replay conditional on the supplied trade list cannot recover these paths.

Historical market-by-price depth would allow a direct walk of displayed offers/bids at arrival and comparisons across five or ten levels. Market-by-order updates with sequence numbers, plus original order/modify/cancel events, would improve queue-ahead estimates and FIFO depletion. Micro-specific quotes and trades would remove the largest cross-product transfer. Broker/exchange order IDs, submit/ack/fill times, route and protection settings, actual fee schedules, signal/target/stop levels and expiry/cancel policies would permit a direct out-of-sample test of costs, partial fills and latency. Even full historical depth omits endogenous replenishment and other traders' responses to a large new parent. Keep model-implied capacity distinct from capacity demonstrated by progressively larger actual fills.

## Implementation notes of 2026-11-29 (after a review of `opt/lib/capacity.py`)

A review found five places where the code did not do what this specification says. They were reproduced with
failing tests and fixed in two rounds (`opt/fix2_capacity/` and `opt/fix2b/`: the defects; `opt/fix3_capacity/`: thin
and missing data). **The code in `opt/lib` since 2026-11-29 01:07 CT is the result of both rounds, and every table
published after that time comes from it.** 56 unit tests and the 24 tests of the worked-order model pass. Details,
evidence and before/after comparisons: `CHANGES_2026-11-29_fix_round.md` and
`CHANGES_2026-11-29_robustness_round.md` beside this file.

The worked-order study (`WORKED_ORDERS_REPORT.md`) was run again with the installed code on 2026-11-29 between 01:12
and 01:15 CT, and the report beside this file is that second run. Against the first run three figures moved: the pooled
breach share at five contracts for the two Trend runs (21.3% to 21.2% and 20.4% to 20.3%) and the count of
approximately located fills in the Strategy 115 run (0 to 5). Every other figure of the report is unchanged.

What the code does, where it matters for reading the results:

- **Cash session and fast minutes come from the calendar** (normal and shortened days known in advance), never from
  the last bar that happens to be in the store.
- **Family limits** use the tighter of the mini's and the micro's fast flags, and both the instant and the worked
  allowance are throttled by realized volume in each book.
- **A target touched in the minute of its own entry gets no passive fill** in any scenario: one-minute bars cannot
  show how much traded after the entry. Such a target leaves at market at the next minute's open.
- **What a target leaves unfilled is liquidated at the following minutes' opens**: at each open that can be priced,
  as many contracts as the realized limit allows and never fewer than one, each slice paying that minute's drift,
  spread, impact and fee. A slice above the limit is counted as a breach of the participation limit
  (`over_limit_children`). Before the review the whole remainder left at one open.
- **Daily profit is cash flow plus the change in the marked position**: a position carried overnight is marked at each
  session's last close, and each side's cost lands on the session in which it traded. Before, a trade's whole result
  was booked on its exit day.
- **Missing inputs are replaced by a stated fallback and counted, never by silence**:
  - an exit whose minute has no forecast (a new contract's first weeks) is priced with the forecast inputs of its
    entry minute (`forecast_fallback_fills`);
  - an exit on the session close whose minute has no bar (thin last minutes of an expiring contract) is priced with
    the latest earlier minute that has one (`approx_fills`);
  - an open that cannot be priced is skipped by a liquidation (`skipped_opens`);
  - a trade that cannot be finished before the bars end is left out together with its gross result and counted
    (`unresolved trades`, `unresolved_gross_ticks`). On the 56 runs swept on 2026-11-29 there was none.

Size of the changes (same runs, code before the review against the installed code, main scenario, one contract;
`opt/fix3check/`): NQ trend bot with the vendor's settings USD 50.08 to 49.41 a day, Sharpe 0.716 to 0.707, the size
with the most net profit 5 in both, the size keeping two thirds of the Sharpe ratio 3 to 2. The largest one-contract
change is for the strategy that enters and takes profit inside the same minute most often (TS4 on one-minute bars,
vendor's settings, NQ: USD 11.39 to 9.19 a day, Sharpe 0.310 to 0.236). `opt/fix3_capacity/SWEEP.md` has every run.

**Known data limit.** Around contract rolls the platform's continuous history holds the expiring contract, whose last
days are thin (for example MNQ on 2020-03-12: 8 to 83 contracts a minute). The model sees that thin volume: limits on
those days are understated and a forced one-contract liquidation there can land far from the target in either
direction. Of 302,844 located fills in the sweep, 2,649 were in minutes under 20 contracts (minis) or 100 (micros),
499 of them in the five sessions up to a quarterly roll.
