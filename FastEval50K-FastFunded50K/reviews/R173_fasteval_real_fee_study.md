# LucidPro real-fee study: FastEval50K v47 and FastFunded50K v8

22 December 2026. MNQ one-minute bars, 25 November 2019 to 8 December 2026.
IS is 2019–2023 (1,060 sessions). OOS is 2024–2026 (760 sessions). A cell with two values shows IS / OOS.

## 1. Verdict

**Keep v47 and v8 exactly as they are.** No tested setting beats the current one by more than its sampling error in both periods.

| Setting | Now | Alternative | Change, IS | Change, OOS | Verdict |
|---|---|---|---|---|---|
| v47 `CostPerMicro` | $2.00 | $1.00 | +0.38 [0.00, +0.77] points of pass rate | +0.26 [0.00, +0.40] | **Keep.** Worth about $1–6 per pass |
| v8 `CostPerMicro` | $2.00 | $1.00 | +$61 [−129, +311] a year | −$17 [−259, +259] | **Keep** |
| v47 `AbandonBelowRoom` | $300 | $400 | −0.03 [−0.20, 0.00] points | −0.39 [−0.71, 0.00] | **Keep** |
| v47 `AbandonBelowRoom` | $300 | $500 | −0.15 [−0.40, 0.00] points | −0.70 [−1.29, −0.14] | **Keep** |
| v8 `fReserve` | $2,000 | $1,500 | −$170 [−643, +329] a year | −$185 [−735, +366] | **Keep** |
| v8 `fDayCap` | $300 | $350 | +$98 [−511, +541] a year | +$161 [−473, +830] | **Keep** |
| v8 `fDayCap` | $300 | $400 | +$185 [−429, +746] a year | +$104 [−912, +1,068] | **Keep** |

Measured at $1.00 friction. Both settings run on the same resampled histories; brackets are 90% intervals.

**What the $1.00 fee is worth.** Going from $2.00 to $1.00 all-in adds 0.8 / 0.5 points of pass rate and about $600 / $500 of net cash per funded slot per year. It improves results, not the choice of settings.

**$1.00–$1.50 is not yet a realistic all-in figure.** The fee is confirmed, but slippage is not. Real MNQ quotes put the all-in cost between about $1.30 and $3.30 per round trip in 2024–2026, depending on how fast the order fills (section 5). Over that range a funded slot nets about $4,200–4,700 a year on 2019–2023 data and $4,200–6,000 on 2024–2026. Keep $2.00 for planning, and stress-test at $3.30 instead of $2.90.

## 2. How it was tested

- **Engine check.** The evaluation simulator matched the NinjaTrader-verified twin on all 1,683 compared trades. The twin itself matched NinjaTrader's 3,853-trade Analyzer list in every field. The funded simulator reproduced the stored preset 11 reference (3,173 trades, 45 payouts, $110,612) and the published $7,525 / $5,718 a year.
- **Second implementation.** A separate rewrite of the live rules gave identical results on 360 evaluations and 90 funded account-years.
- **Live accounting.** The bot's own books use `CostPerMicro`; the account pays the real fee and slippage. Books reset to confirmed cash each session, as in the live code.
- **Rules included.** v8's one-micro limit at 20% of room, its retirement of accounts under $400 of room, VBreak2's shortened-day guard, 40% consistency, 90% split and LucidPro's maximum of five payouts per account.
- **Intervals.** Each period's sessions were redrawn in 21-session blocks, 80 to 400 times. The intervals therefore include uncertainty about the edge itself.
- **Read-only.** All runs used a sandbox in which the project folders could not be written.

Terms: *all-in friction* is fee plus slippage per micro and round trip. *Kept* is the trader's 90% of payouts. *Lost* means the evaluation or account ended without passing or finishing its payouts.

## 3. Results by friction level, settings as deployed

### 3.1 v47 evaluation

| All-in friction | Pass rate IS / OOS | 90% interval IS / OOS | Cost per pass, Lucid $127 | Cost per pass, Boxcar $145 | Sessions to pass, median (mean) | Sessions per pass incl. failed tries | Abandoned below $300 | Lost |
|---|---|---|---|---|---|---|---|---|
| $1.00 | 46.1% / 45.8% | 43–49% / 41–51% | $275 / $277 | $314 / $317 | 1 (1.42) / 1 (1.52) | 3.4 / 3.6 | 23% / 31% | 31% / 23% |
| $1.50 | 45.9% / 45.5% | 43–49% / 41–51% | $277 / $279 | $316 / $319 | 1 (1.41) / 1 (1.53) | 3.4 / 3.7 | 19% / 31% | 35% / 24% |
| $2.00 | 45.4% / 45.2% | 42–48% / 40–51% | $280 / $281 | $320 / $320 | 1 (1.40) / 1 (1.50) | 3.4 / 3.7 | 16% / 29% | 38% / 26% |
| $2.50 | 45.2% / 45.1% | 42–48% / 40–51% | $281 / $282 | $321 / $322 | 1 (1.40) / 1 (1.50) | 3.4 / 3.7 | 14% / 27% | 40% / 28% |
| $2.90 | 45.2% / 45.1% | 42–48% / 40–51% | $281 / $281 | $321 / $321 | 1 (1.40) / 1 (1.51) | 3.4 / 3.7 | 14% / 25% | 41% / 30% |

The pass rate barely reacts because account geometry sets most of it. With no edge at all, risking $2,000 to make $3,025 passes 39.8% of the time. An attempt trades about 40 / 34 micro round trips, so $1 of friction costs $34–40 against a $5,025 span, or about 0.7–0.8 points. That matches the table.

### 3.2 v8 funded account

| All-in friction | Kept per account, 12 months (history) | 90% interval | Lost (blow-up) within 12 months, history | Lost within 12 months, resampled | Kept over the account's life | Lost before payout 5 | Median life, sessions | Payout velocity: kept per month while open |
|---|---|---|---|---|---|---|---|---|
| $1.00 | $5,072 / $5,517 | $2,890–7,995 / $1,790–7,904 | 0% / 17% | 9% / 23% | $8,264 / $6,278 | 10% / 29% | 246 / 200 | $648 / $596 |
| $1.50 | $4,814 / $5,303 | $2,436–7,648 / $1,513–7,733 | 1% / 29% | 12% / 26% | $7,999 / $6,054 | 13% / 32% | 253 / 202 | $609 / $568 |
| $2.00 | $4,479 / $4,848 | $2,057–7,228 / $1,308–7,539 | 2% / 30% | 14% / 28% | $7,695 / $5,777 | 17% / 36% | 261 / 202 | $568 / $539 |
| $2.50 | $4,174 / $3,961 | $1,658–6,857 / $1,154–7,252 | 1% / 24% | 18% / 30% | $7,331 / $5,472 | 21% / 39% | 266 / 200 | $528 / $512 |
| $2.90 | $3,783 / $3,710 | $1,364–6,629 / $1,037–7,026 | 2% / 40% | 20% / 32% | $7,003 / $5,314 | 25% / 41% | 272 / 201 | $495 / $497 |

- The first four data columns cover one account for 12 months. The last four come from 4,000 resampled account lives, each ending at the fifth payout or on loss.
- Most accounts end by completing payout five, which is why the median life hardly moves with friction.
- No account reached Lucid's loss limit. Accounts are lost because v8 retires them below $400 of room.
- The historical loss rate jumps around because 2024–2026 holds only about three independent years. Use the resampled column for the trend.

### 3.3 Net cash over 12 months, starting funded

| All-in friction | 1 slot | 90% interval, 1 slot | 5 slots (Lucid) | 10 slots (5 Lucid + 5 Boxcar) | One slot, bad / middle / good year in dollars (P10 / P50 / P90) | Chance of a losing year |
|---|---|---|---|---|---|---|
| $1.00 | $5,071 / $6,264 | $3,157–8,002 / $2,436–8,192 | $25,356 / $31,320 | $50,713 / $62,598 | IS 495 / 6,629 / 9,548<br>OOS 0 / 6,853 / 9,227 | 3% / 9% |
| $1.50 | $4,811 / $6,207 | $2,813–7,721 / $2,102–8,184 | $24,056 / $31,033 | $48,109 / $62,000 | IS 0 / 5,395 / 9,520<br>OOS −127 / 6,467 / 9,185 | 4% / 11% |
| $2.00 | $4,475 / $5,763 | $2,178–7,415 / $1,589–7,914 | $22,374 / $28,816 | $44,746 / $57,551 | IS 0 / 5,010 / 9,476<br>OOS −127 / 5,750 / 9,050 | 6% / 12% |
| $2.50 | $4,174 / $4,944 | $1,701–7,009 / $1,559–7,812 | $20,870 / $24,722 | $41,738 / $49,381 | IS 0 / 4,271 / 9,333<br>OOS −254 / 5,120 / 8,947 | 8% / 14% |
| $2.90 | $3,797 / $4,475 | $1,524–6,669 / $1,173–7,556 | $18,983 / $22,375 | $37,962 / $44,626 | IS −127 / 3,218 / 9,139<br>OOS −254 / 4,884 / 8,978 | 10% / 15% |

- A lost account is replaced through new evaluations at $127 (Lucid) or $145 (Boxcar). A slot closes after payout five, with no value given to LucidLive.
- Slots are exact copies, so 5 or 10 slots multiply the money, the interval and the risk equally. The chance of a losing year does not fall.
- The last two columns come from resampled years.
- **Starting with an evaluation instead:** one slot nets $4,732 / $5,912 at $1.00 and $4,216 / $5,412 at $2.00.
- **If a new evaluation can follow payout five:** $6,089 / $6,156 at $1.00 and $4,881 / $5,593 at $2.00.
- **Lucid's live rule matters with several accounts.** When one account goes live, every account with a payout moves too and the remaining simulated ones close. Starting one slot a week instead of copying in sync cuts the resampled 10-slot OOS average from $54,483 to $42,644. It adds little diversification: about 1.3 independent bets out of 10.

## 4. Setting tests

### 4.1 `CostPerMicro`: keep $2.00

This setting does less than its name suggests. In v47 it is not part of the contract-size formula (`impl_v47/FastEval50K.cs:2893`). It moves the target by 2 ticks per $1, moves the stop by 2 ticks only when remaining room is the limit (lines 2898–2899), and slightly lowers the booked balance for later trades the same day. In v8 it affects the room check (`impl_ff8/FastFunded50K.cs:2887`) and the day's booked profit behind the $300 gate.

**v47 pass rate, change in points against $2.00**

| Real friction | Period | Pass rate at $2.00 (now) | Change at $1.50 | Change at $1.00 |
|---|---|---|---|---|
| $1.00 flat | IS | 46.1% | +0.19 [−0.10, +0.48] | +0.38 [+0.00, +0.77] |
| $1.00 flat | OOS | 45.8% | +0.26 [+0.00, +0.40] | +0.26 [+0.00, +0.40] |
| $1.50 flat | IS | 45.9% | +0.28 [+0.00, +0.48] | +0.47 [+0.09, +0.77] |
| $1.50 flat | OOS | 45.5% | +0.00 [−0.40, +0.54] | +0.53 [−0.13, +0.94] |
| $2.00 flat | IS | 45.4% | +0.28 [+0.00, +0.48] | −1.51 [−2.58, −0.38] |
| $2.00 flat | OOS | 45.2% | +0.00 [+0.00, +0.00] | −0.66 [−1.34, +0.14] |
| $2.50 flat | IS | 45.2% | +0.28 [+0.00, +0.67] | −14.15 [−15.12, −9.00] |
| $2.50 flat | OOS | 45.1% | −0.07 [−0.27, +0.00] | −5.09 [−6.44, −2.28] |
| $2.90 flat | IS | 45.2% | −0.75 [−1.44, +0.10] | −29.43 [−32.16, −23.24] |
| $2.90 flat | OOS | 45.1% | −0.66 [−1.34, +0.00] | −15.44 [−18.26, −9.39] |
| $1 fee + 1 tick per market/stop order | IS | 45.0% | +0.28 [+0.00, +0.57] | +0.94 [+0.29, +1.44] |
| $1 fee + 2 ticks per market/stop order | IS | 44.4% | +0.19 [−0.00, +0.57] | +0.85 [+0.38, +1.44] |
| $1 fee + 4 ticks per market/stop order | IS | 43.4% | +0.57 [+0.10, +1.24] | +0.66 [+0.10, +1.34] |
| $1 fee + 1 tick per market/stop order | OOS | 45.4% | +0.13 [−0.27, +0.54] | +0.40 [−0.13, +0.94] |
| $1 fee + 2 ticks per market/stop order | OOS | 44.5% | −0.13 [−0.27, +0.00] | +0.40 [−0.13, +1.07] |
| $1 fee + 4 ticks per market/stop order | OOS | 43.8% | +0.26 [+0.00, +0.67] | +0.13 [−0.13, +0.67] |

- With realistic slippage, which hits market and stop orders but not limit targets, $1.00 gains 0.1–0.9 points. That is about $1–6 per pass, and the OOS intervals include zero.
- The large losses in the flat rows appear when a cost above `CostPerMicro` also applies to target fills. A target then nets less than $3,000 and does not pass: at 20 micros, $1.50 of unbooked cost is $30, more than the $25 cushion. Slippage does not do this; a higher fee would.
- **On Account #1 today it changes nothing.** With $1,799 of room and a yardstick of 529.75, $2.00, $1.50 and $1.00 produce identical orders: 5 micros on VORB and 8 on VBreak2, each with the strategy's own stop and target.

**v8 kept payouts, change in dollars per account-year against $2.00**

| Real friction | $1.50 instead of $2.00, IS / OOS | $1.00 instead of $2.00, IS / OOS |
|---|---|---|
| $1.00 | +19 [−89, +139] / −5 [−125, +81] | +61 [−129, +311] / −17 [−259, +259] |
| $1.50 | −9 [−117, +105] / −17 [−195, +178] | +7 [−160, +171] / −23 [−244, +186] |
| $2.00 | −4 [−150, +135] / +16 [−119, +174] | −6 [−200, +181] / +2 [−209, +219] |
| $2.50 | +32 [−137, +254] / −55 [−310, +184] | +24 [−216, +281] / −40 [−355, +226] |
| $2.90 | −15 [−138, +94] / −42 [−261, +130] | +34 [−172, +282] / −78 [−423, +172] |

### 4.2 `AbandonBelowRoom`: keep $300

| Real friction | Abandon below | Pass rate IS / OOS | Change in points, 90% interval, IS / OOS | Cost per pass (Lucid) | Abandoned | Sessions per pass |
|---|---|---|---|---|---|---|
| $1.00 | $200 | 46.4% / 46.2% | +0.28 [+0.00, +0.61] / +0.26 [+0.00, +0.71] | $274 / $275 | 21% / 29% | 3.5 / 3.9 |
| $1.00 | $300 (now) | 46.1% / 45.8% | – | $275 / $277 | 23% / 31% | 3.4 / 3.6 |
| $1.00 | $400 | 46.1% / 45.3% | −0.03 [−0.20, +0.00] / −0.39 [−0.71, +0.00] | $275 / $280 | 24% / 32% | 3.2 / 3.5 |
| $1.00 | $500 | 46.0% / 45.1% | −0.15 [−0.40, +0.00] / −0.70 [−1.29, −0.14] | $276 / $282 | 25% / 33% | 3.1 / 3.4 |
| $1.00 | $1000 | 44.7% / 43.5% | −1.46 [−2.10, −0.90] / −2.34 [−3.57, −1.29] | $284 / $292 | 29% / 37% | 3.0 / 3.2 |
| $1.50 | $200 | 46.1% / 45.8% | +0.28 [+0.00, +0.61] / +0.05 [+0.00, +0.29] | $275 / $278 | 17% / 29% | 3.5 / 3.9 |
| $1.50 | $300 (now) | 45.9% / 45.5% | – | $277 / $279 | 19% / 31% | 3.4 / 3.7 |
| $1.50 | $400 | 45.9% / 45.1% | −0.03 [−0.10, +0.00] / −0.39 [−0.71, +0.00] | $277 / $282 | 20% / 32% | 3.2 / 3.5 |
| $1.50 | $500 | 45.8% / 44.8% | −0.15 [−0.40, +0.00] / −0.70 [−1.29, −0.14] | $278 / $284 | 22% / 33% | 3.1 / 3.4 |
| $1.50 | $1000 | 44.5% / 43.2% | −1.37 [−2.01, −0.80] / −2.33 [−3.71, −1.28] | $285 / $294 | 25% / 36% | 3.0 / 3.2 |

Raising the threshold to $400 or $500 saves a fraction of a session per pass and costs up to $5 more in fees. Counting a waiting session at $20, the total cost per pass stays within $4 of today's from $200 to $500, in both periods.

### 4.3 `fReserve` and `fDayCap`: keep $2,000 and $300

| Real friction | Reserve | Day cap | Kept, 12 months, history | Change, history | Change, resampled, 90% interval | Lost, resampled |
|---|---|---|---|---|---|---|
| $1.00 | $2,000 | $300 (now) | $5,072 / $5,517 | – | – | 9% / 23% |
| $1.00 | $2,000 | $350 | $5,074 / $5,523 | +3 / +6 | +98 [−511, +541] / +161 [−473, +830] | 11% / 23% |
| $1.00 | $2,000 | $400 | $5,290 / $4,720 | +218 / −797 | +185 [−429, +746] / +104 [−912, +1,068] | 10% / 24% |
| $1.00 | $1,500 | $300 | $4,999 / $5,305 | −73 / −211 | −170 [−643, +329] / −185 [−735, +366] | 10% / 24% |
| $1.00 | $1,500 | $350 | $4,821 / $5,278 | −250 / −239 | +13 [−630, +675] / −70 [−911, +619] | 11% / 23% |
| $1.00 | $1,500 | $400 | $5,324 / $4,642 | +252 / −875 | +157 [−439, +971] / −94 [−1,344, +910] | 11% / 25% |
| $1.50 | $2,000 | $300 (now) | $4,814 / $5,303 | – | – | 12% / 26% |
| $1.50 | $2,000 | $350 | $4,629 / $4,767 | −185 / −536 | +91 [−505, +657] / +158 [−704, +834] | 14% / 24% |
| $1.50 | $2,000 | $400 | $4,829 / $3,697 | +15 / −1,606 | +153 [−541, +753] / +52 [−1,061, +911] | 14% / 26% |
| $1.50 | $1,500 | $300 | $4,480 / $4,884 | −334 / −419 | −114 [−571, +352] / −180 [−714, +396] | 12% / 26% |
| $1.50 | $1,500 | $350 | $4,679 / $4,947 | −135 / −356 | +25 [−612, +689] / −55 [−998, +849] | 14% / 25% |
| $1.50 | $1,500 | $400 | $4,867 / $3,808 | +54 / −1,495 | +173 [−519, +859] / −131 [−1,414, +845] | 14% / 27% |

- I also ran reserves of $1,000–2,500 and caps from $200 to none. In 92 comparisons (23 alternatives, two friction levels, both periods) none beats the current setting by more than its interval.
- In the historical figures a $400 cap looks better in 2019–2023 and much worse in 2024–2026, the usual sign of noise.
- **`fReserve` does not affect live orders.** In v8 it only feeds a log note (`impl_ff8/FastFunded50K.cs:5915`) and the Analyzer's payout simulation. When to request a payout is your decision, with no new build needed. `fDayCap` is fixed in the preset (line 2851) and would need a new build and review.

## 5. Slippage: what is realistic, and what breaks the edge

### 5.1 Measured on real quotes

One-second MNQ quotes for 100 sessions, 2 January to 21 May 2026, at the exact times of 90 VORB and 212 VBreak2 trades. Values are ticks worse than the back-test fill.

| Order | VORB: mean (std. error), median, 90th percentile | VBreak2: same |
|---|---|---|
| Entry at the quote just before the bar close | +0.8 (0.7), +1, +4 | +0.6 (0.1), 0, +3 |
| Entry at the quote at the end of the first second | **+10.3 (2.8), +9, +26** | +1.3 (0.8), +1, +12 |
| Stop, quote in the second it triggers | +1.3 (1.7), 0, +16 | −2.3 (1.5), −1, +5 |
| Timed exit at the quote just before | +0.6 (0.2), 0, +2 | +0.6 (0.3), +0.5, +2 |
| Timed exit at the end of the first second | +1.6 (0.7), +1, +8 | +5.2 (1.3), +6, +12 |
| Contracts at the best price, median | 3 | 3 |

- **VORB breakouts keep running in the first second.** Trade prices move 8.9 ticks in our direction, against 3.5 at similar 15-minute closes without a signal.
- **This is not a clock error.** 89% of the back-test's bar opens equal the first real trade of the same second. Shifting the clock by one second drops that to 10–16%.
- **Trade #1's zero stop slippage says little.** The median stop slippage in the quotes is also zero, while one VORB stop in ten is 16 ticks or worse. Its entry slippage is not in the telemetry database, which holds no trades yet.

Slippage scaled to each day's volatility, plus the $1.00 fee and the size cost from section 5.2 in the evaluation:

| Fill speed | All-in per round trip | VORB | VBreak2 | Pass rate | Kept per account, 12 months | Net per slot, 12 months |
|---|---|---|---|---|---|---|
| Fee only, no slippage | $1.00 / $1.00 | $1.00 / $1.00 | $1.00 / $1.00 | 46.1% / 45.8% | $5,072 / $5,517 | $5,071 / $6,264 |
| At the bar-close quote (best case) | $1.29 / $1.31 | $1.33 / $1.43 | $1.27 / $1.25 | 44.9% / 45.3% | $4,710 / $5,148 | $4,708 / $6,042 |
| At the first second's average price | $2.37 / $3.31 | $3.32 / $6.91 | $1.86 / $1.64 | 44.2% / 44.1% | $4,187 / $3,399 | $4,183 / $4,206 |

The last row uses the average trade price of the first second plus half the spread. The all-in columns exclude the size cost.

### 5.2 Up to 40 micros

- **40 micros is rare.** Evaluation trades average 17.6 / 12.3 micros. The limit is reached on 10% / 4% of them, and since 2021 only on VBreak2, almost always after a win earlier the same day. Funded trades average 2.1 / 1.5 micros.
- **Cost of size.** One-second price moves imply 2.7 (VORB hours) to 3.1 (VBreak2 hours) extra ticks per order for 40 micros, and about 0.6 for 8. If every price level is as thin as the best one, 40 micros cost 9.9 / 7.8 extra ticks for VORB / VBreak2, and 8 cost 1.6 / 1.2.
- **Effect.** VBreak2 at 40 micros would pay about 6 ticks per round trip on the first estimate and 13 on the pessimistic one, against a break-even of 15–17. Using the pessimistic book lowers the pass rate by 2.8 / 1.0 points. `MaxMicros=40` can stay.

### 5.3 Break-even slippage

Per trade, after the $1.00 fee, with 90% intervals:

| | IS, ticks per round trip | OOS, ticks per round trip |
|---|---|---|
| VORB | 34 [20–50] | 44 [23–71] |
| VBreak2 | 17 [12–22] | **15 [6–23]** |
| Both | 23 [16–30] | 24 [15–34] |

An account needs more than a positive average trade, so it breaks earlier:

| Ticks on every market and stop order | Per round trip | Pass rate | Kept per account, resampled | Net per slot, history |
|---|---|---|---|---|
| 0 | 0 | 46.1% / 45.8% | $5,435 / $4,889 | $5,071 / $6,264 |
| 2 | 3.3 / 3.2 | 44.4% / 44.5% | $3,965 / $4,100 | $3,959 / $5,450 |
| 4 | 6.6 / 6.4 | 43.4% / 43.8% | $2,765 / $3,032 | $3,308 / $2,307 |
| 6 | 10.0 / 9.5 | 42.3% / 43.3% | $1,956 / $2,363 | $3,012 / $2,758 |
| 8 | 13.3 / 12.7 | 41.0% / 42.6% | $1,202 / $1,513 | $1,856 / $617 |
| 10 | 16.6 / 15.9 | 39.6% / 42.4% | $687 / $1,153 | $1,869 / −$109 |
| 12 | 19.9 / 19.1 | 38.4% / 41.5% | $355 / $824 | $1,466 / −$284 |

**The plan stops paying at about 15 ticks per round trip on 2024–2026 data, or $8.50 all-in.** On 2019–2023 data it lasts beyond 26 ticks. Kept payouts are already cut by more than half at about 10 ticks.

## 6. What to do now

1. **Change nothing** in the running v47 row or in v8's preset.
2. **Measure slippage before lowering the planning number.** v47 already logs `entrySlipTicks` and `exitSlipTicks`. Review after 30 VORB fills, about 35 sessions. That fixes the average only to within about 8 ticks, so check the median too.
   - VORB entries average up to 2 ticks: all-in is about $1.35–1.60, so plan with $1.50.
   - 3 to 5 ticks: all-in is about $1.90–2.20, so $2.00 stays right.
   - 8 to 10 ticks: all-in is about $3.10–3.30, so plan with $3.30.
   - All trades together above 10 ticks per round trip: pause new evaluations and rerun this study. Above 15: stop.
3. **Look at order speed on VORB entries.** Filling at the bar-close quote instead of the first second's average is worth about $500 / $1,800 per slot per year, more than any setting tested here.
4. **Worth a proper test next: larger payout requests.** With only five payouts per account, waiting until $2,000 can be requested, instead of $500, added $396 [−175, +1,050] / $748 [−20, +1,632] per account-year at $1.00. I found this after seeing the data, so treat it as a lead, not a result.

## 7. Limits

- **OOS is not a clean holdout for v8.** Preset 11 was chosen on account-years starting as late as December 2025, so it has already seen 2024–2026 (`funded_mix/DECISION.md`).
- **The quote sample is 100 sessions at one-second resolution.** Lucid's fills are simulated, and how closely they follow real quotes is not verified.
- **Boxcar figures assume Lucid's rules and fills.** Boxcar's Rithmic fees and fills have not been measured.
- **Cash figures leave out** VPS and data costs, tax, denied payouts and LucidLive income.
- **Extra payout rule.** LucidPro's agreement also asks for five days of at least $100 profit per payout. Adding it does not lower the results ($5,413 / $5,687 kept at $1.00).
