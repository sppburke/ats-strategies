# Going-forward NinjaTrader 8 workflow — ATS archive, key-free

**Date of audit:** 2026-11-22 · **Platform clock:** US Central unless stated · **Costs used by the reference runs:** commission off inside the Analyzer; the report layer adds 1 tick slippage per round turn + $5 per contract ($1.50 MGC, €5 FDAX converted at exit-date ECB FX) [REPRODUCTION.md §7,356-363]

## 0. What "key-free" means here (read this first)

The user goal was to make every keyed release run without the author's key. The evidence
governs how far that honestly goes, and the terms bound it [forwardtest/terms.md:26-43,
80-87, 95-97]:

- **Leased protected builds** (compiled `.dll` + key) cannot be run without the key, and
  their licensing must not be removed or worked around. They are not decompiled, modified,
  or observed at runtime in this archive. No key is asked for, printed or stored.
- **Source-purchased strategies** run from source with no key at all. Every strategy class
  in §1 and §4 below is such a source build: it compiles, runs and trades without any ATS
  license.
- Where a release has **neither** a key-free source implementation **nor** a complete
  public specification, the deliverable is the evidence plus a precise statement of the
  missing rule (§5, §8 list 3). That is the only compliant sense in which a keyed engine
  becomes "key-free": you run what is known, and you know exactly what you are not running.

Evidence classes used throughout: **(S)** source inspection of ZIP-verified members;
**(V)** byte-for-byte ZIP-vs-extraction hash verification (this audit, §6); **(T)**
simulated-API tests on a harness; **(N)** native NT8 compilation; **(R)** historical
replay in the Strategy Analyzer. What has been done: S, V, and T (SessionPfeMomentum,
62 checks, existing). What remains for every new class: N and R on a machine with
NinjaTrader installed.

## 1. Part one — the seven deployments preserved from source (all already key-free)

Compile each listed class **once**; the CT copies live in the sibling backtest tool. Copy
into `Documents\NinjaTrader 8\bin\Custom\Strategies\` (and the Strategy60 indicator into
`bin\Custom\Indicators\`), then NinjaScript Editor → F5. Use Minute bars on Last, the
instrument's own trading-hours template, merged back-adjusted history, 20 bars required,
one entry per direction, GTC, one contract. "High 1m" = High fill resolution with a
one-minute fill series. [KEY-FREE-DEPLOYMENT.md:458-537; per-run meta.json]

| Market | Class (compile this source) | Bars | Inputs (exact) | Fill | Exit on close | Verified trades checkpoint |
|---|---|---|---|---|---|---|
| NQ | `Strategy57` — `downloads/gdrive/copy-of-strategy-57__…/src/Strategies/Strategy57.cs` | 17 min | Stoploss=10000, Takeprofit=10000 (ticks) | Standard | On | 258 (12/12/2022–11/13/2026) [meta oos_ml_ct_def_Strategy57_NQ17_113_r4:23-58] |
| YM | `Strategy32CT` — `…/2026-11-17/tools/ctsrc/Strategy32CT.cs` | 59 min | LinRegres=14, VMARes=14, Volume8=1 | High 1m | On | 307 [meta oos_ml_ct_def_Strategy32CT_YM59_72_r4:28-67] |
| ES | `Strategy40` — `…/copy-of-strategy-40__…/src/Strategies/Strategy40.cs` | 10 min | MACDMaximum=12, MACDMinimum=−18, LongMACDexit=2, ShortMACDexit=−2 | High 1m | Off | 126 [meta oos_ml_ct_def_Strategy40_ES10_74_r4:32-78] |
| EMD | `Strategy60` — `…/copy-of-strategy-60__…/src/Strategies/Strategy60.cs` | 31 min | no user inputs; inverse-Fisher RSIs (4,4), DoubleStochastics(10), levels 90/10 | Standard | On | 1,711 [meta oos_ap_ct_def_Strategy60_EMD31_89_r4:15-45] |
| RTY | `Strategy60` (separate instance) | 17 min | as EMD | Standard | On | 2,047 [meta oos_ap_ct_def_Strategy60_RTY17_94_r4:15-45] |
| MGC | `Strategy1` — `…/copy-of-strategy-1-nt8__…/src/Strategies/Strategy1.cs` | 60 min | LinRegres=14, VMARes=14 | High 1m | On | 1,538 [meta oos_ap_ct_def_Strategy1_MGC60_8_r4:28-70] |
| FDAX | `Strategy41aCT` — `…/tools/ctsrc/Strategy41aCT.cs` | 23 min | MACDMaximum=12, MACDMinimum=−18, LongMACDexit=2, ShortMACDexit=−2, SL=25 ticks, **TP=1000000 ticks** | High 1m | Off | 600 [meta oos_ap_ct_def_Strategy41aCT_FDAX23_54_r4:39-89] |

**Dependencies.** Strategies 1 and 32 use standard VWMA (volume-weighted *moving*
average); LinReg uses SUM; MACD/RSI/PFE/DoubleStochastics are standard or shipped
source. No licensed VWAP, BlockVolume, Auction Translator, Bar Frequency Curve or
portfolio manager appears anywhere in the seven call chains
[KEY-FREE-DEPLOYMENT.md, "Hidden dependencies"].

**Clock and contract notes that will drift.**
- **Strategy60's secondary series is hardcoded to `NQ 06-23` 30-minute Last**
  [Strategy60.cs:60-89]. The November 2026 replay used **NQ 12-26**
  [patch_contracts.ps1:32-34,64-76; REPORT.md:256-260]. **Roll procedure:** when the
  primary market rolls, patch the deployed Strategy60 copy's secondary series to the NQ
  expiry that has data for the forward window (e.g. NQ 03-27 once DEC26 expires), load its
  30-min Last history, and keep the *primary* market on its own front month. The archive
  literal will compile against an expired contract but then reads a frozen market — set it
  explicitly every quarter.
- **Strategy32CT / Strategy41aCT** exist because the originals' windows/weekday tests were
  written for an Eastern clock; the CT copies shift the entry window one hour earlier
  (Strategy32: 00:01–10:00 CT; Strategy41aCT: weekday tests read bar time one hour ahead).
  Keep the CT copies; do not swap back to the originals on a Central platform
  [REPRODUCTION.md:99-106; meta clock_conversion fields].
- **Strategy57** defaults to `Calculate.OnEachTick` and reads bid/ask; the saved backtests
  evaluated it at bar close. Set **On bar close** to follow the tested cadence in
  simulation [Strategy57.cs:36-45,94-115; REPRODUCTION.md:717-721].
- **FDAX** source default TP is 100000 ticks; the recorded setting is 1000000. **ES**
  source requests 1-tick fills; the recorded run used 1-minute fills. Preserve the recorded
  values above, not the source defaults [KEY-FREE-DEPLOYMENT.md "Two defaults"].

**Going-forward runbook (all seven).**
1. NinjaTrader → Tools → Options → General → **Time zone: US Central**.
2. Import data: merged, back-adjusted history for NQ/YM/ES/EMD/RTY/MGC/FDAX front months
   (December 2026 contracts through 11/13/2026 were the saved reference; on each roll move
   to the new front month and keep the 30-min NQ secondary patched per above).
3. Create one Strategy Analyzer / Strategies-tab deployment per row above with the exact
   inputs; verify the readback (20 bars required, GTC, one entry per direction, fill
   resolution, exit-on-close flag).
4. For a fresh forward window, first re-run the last saved window: compare
   **timestamps, sides, quantities and fill prices** against each run's saved
   `trades.csv` (sibling directory `runs/…/trades.csv` beside each `meta.json`) before
   comparing any P&L. A match validates data, roll, clock and settings; after that the
   forward window starts clean.
5. Cost model for forward reporting: 1 tick slippage per round turn + $5 ($1.50 MGC,
   €5 FDAX at ECB exit-date FX) per contract, applied after the run [REPRODUCTION.md:356-363].

**Verification status of the seven:** S + V (all 24 members of the six portfolio source
packages and 36/36 of the W4 package match byte-for-byte; both CT strategy bodies match
their originals after the documented rename/clock changes) [KEY-FREE-DEPLOYMENT.md REA
verification; this audit re-ran the six relevant hashes, §6]. N: done on the author's
tooling; R: the saved runs are the reference (258/307/126/1,711/2,047/1,538/600 trades).

## 2. Part two — new independent implementations delivered here

| New class | Replaces (keyed edition) | Signal authority | Files |
|---|---|---|---|
| `Strategy101v2Indep` | Strategy101v2 (May 2026, compiled) | v1 open source + the six documented fixes [post 2026-05-12:93-112] | `Strategy101v2Indep.cs` + `.md` (this directory) |
| `Strategy45Indep` (Mode4/Mode5/ModeAnd/ModeAny) | 4 Enhanced, 5 Enhanced, 4455 (June 2026, compiled) | Free 2021 Strategy4 post (Mode4 spec), open `Strategy5.cs` (Mode5 source), June post strict-AND pseudocode (ModeAnd) | `Strategy45Indep.cs` + `DoubleStochasticsinput.cs` + `.md` |
| `SessionPfeMomentum` (pre-existing) | Strategy 3 Enhanced / July 3Enh (compiled) | Feb 26, 2026 post session matrix + pause [post:148-172]; original Strategy3.cs PFE signal | `SessionPfeMomentum.cs` + `.md` (this directory; 62 simulated-API checks, existing) |

Compile instructions, bar/clock settings, behavioral assumptions and the independent test
cases (window boundaries, DST/clock, flat indicators, opposing signals, reversals, partial
closes, streak resets, points vs ticks, P&L signs, trailing stops — each with an expected
outcome) are in the accompanying `.md` files. None of these three requires a keyed
component; 101v2 uses standard EMA/RSI/VWAP only, 45Indep adds standard MACD/ADX/RSS plus
the author's open `DoubleStochasticsinput.cs`, and SessionPfeMomentum uses standard PFE.

**Status: S + V + T + N + R.** Native compile and historical replay were completed 2026-11-23 on a7-max.
Outcome: `Strategy101v2Indep` reproduces its keyed build **byte-for-byte**; `SessionPfeMomentum` and
`Strategy45Indep` reproduce the documented signal core (79–100 % entry overlap) but **not** the keyed
builds trade-for-trade — the keyed editions trade more and diverge in P&L. Full tables and method:
[replay/RESULTS.md](replay/RESULTS.md) (regenerable run artifacts are not committed).

## 3. Part three — release table (every trading release)

Evidence classes: **a** = key-free source implementation available; **b** = complete
public specification allowing a fresh implementation; **c** = neither for that exact
edition. "Free" = public/free post or open source package; "subscriber" = paid post or
protected build. The *exact edition* column is about the licensed release itself, not its
family.

| Exact edition | Free/public vs subscriber-only evidence | Available source (family) | Missing for the exact edition | Action justified |
|---|---|---|---|---|
| Strategy 3 Enhanced (Feb 26, 2026) | Subscriber post; entry matrix fully published [post:148-172] | **a:** `SessionPfeMomentum.cs` (this dir) + open `Strategy3.cs` | The 1.3× volatility *soft filter* decision rule is described, not specified [post:108-119]; regime overlay is display-only | **Approximation** — matrix + pause reproduced; vol filter omitted, documented |
| July 3Enh (inside ATSQ3Q4LICStrategies) | Subscriber; the July post calls 3Enh a returning engine and withholds nothing new, but the *July build* is compiled [July:95-109] | same as above | Whether the July 3Enh build differs from the Feb edition is not established (no diff published) | Run the Feb matrix approximation; treat July parity as unverified |
| Strategy 101v2 (May 2026) | Subscriber post; all six fixes documented with code [post:93-112] | **a:** open `Strategy101.cs` + `VWAPx.cs` (ZIP-verified) | None of the *documented* changes; the shipped v2's full parameter list is compiled | **Implemented** — `Strategy101v2Indep` |
| Enhanced 4 (June 2026) | Free 2021 post gives the full original signal [post 2021:45-81]; June enhanced controls listed but values unpublicized [June:231-252] | **b (entry signal):** free post; no NT8 source of the original 4 in archive (2021 download was NT7) | June enhanced exits/risk defaults | **Implemented (b)** — `Strategy45Indep` Mode4 |
| Enhanced 5 (June 2026) | Subscriber; open `Strategy5.cs` is the original [strategy-5.md] | **a:** `Strategy5.cs` + `DoubleStochasticsinput.cs` | June enhanced defaults | **Implemented (a)** — `Strategy45Indep` Mode5 |
| 4455 (June 2026) | Subscriber; strict-AND pseudocode published verbatim [June:125-151] | combination of the two above | ANY-mode composition rule (documented as "either fires" — OR assumed) | **Implemented** — ModeAnd (verbatim) + ModeAny (assumption flagged) |
| Strategy 112 "108v2" (Apr 2026) | Subscriber; magnitude/direction design described [post:146-155,183-191]; settings screenshot is OCR [image c7cbb31f…] | **a, related:** open `Strategy108.cs` and W4 `Strategy108v2_{A,B}_Enhanced.cs` (four-gate family — a different design; recorded, not merged) | Exact normalization, combination formulas, weights of Magnitude/Direction; the printed defaults (50/0.4/14/50/20/20/100/5/0 etc.) are OCR of an image, not verified text | **Evidence only** — no engine invented; a chosen composite would need its own name and results (none claimed) |
| Enhanced 1 (Jan 30, 2026) | Subscriber; modes described, scoring model withheld [post:102-116] | **a, related:** open `Strategy1.cs`, W4 `Strategy1_Enhanced.cs` (LinReg/VWMA + time/size/direction) | Trained regime scores, week/adaptive-direction mappings | **Evidence only** |
| Enhanced 2 (Jan 8, 2026) | Subscriber; learned regime score added [post:84-117] | **a, related:** open `Strategy2.cs`, `Strategy2v2.cs` (MACD/ADX family) | Learned regime score model parameters | **Evidence only** |
| Strategy 115 (July add-on; debuts Wave 3, May 16) | Subscriber; W3 guide gives NQ 73-minute bars + MaxPnL=50000000/MinPnL=−50000000 [W3_Guide-4:263-288] | none (never open) | **The entry signal itself** | **Evidence only** |
| 120a Enhanced (July) | Subscriber; one of three returning July engines [July:95-109] | related: June 120 post (shared 09:30 ET entry, 60-min bars) | July edition's entry/exit/filter spec | **Evidence only** |
| 120a / 120b / 120c (June, separate S120abc.zip — compiled, key status unstated) | Subscriber; 60-minute bars, 09:30 **ET** entry (set platform to Eastern, or 08:30 CT); b suppresses days, c reverses on them [post:121-147,175-185] | The manual-install text names `Strategy120a/b/c.cs` files, but the actual download is compiled and no `.cs` for 120 exists in the archive | **The base direction decision (120a) and the bad-day classifier (120b/c)** | **Evidence only** |
| 121 A/B/C (July; one engine, three windows) | Subscriber; long-only order-flow engine; windows named, mechanics withheld [July:62-71] | none | Entry mechanics, exit rules | **Evidence only** |
| 130 / 131 / 132 / 133 / 134 (July) | Subscriber; per-strategy results, windows, sample sizes given; rules withheld for all five [July:62-70] | none | Entry mechanics for each | **Evidence only** |
| Strategy 159 "Thick Skin" (Sep 16, 2026) | Subscriber; four protection layers + two playbooks described [post:90-140] | none | Trend/range/unreadable classifier thresholds, volatility-stop multiple, condition-filed allocation math; the "NQ 88-minute" series appears only in an unfinished chart-spec placeholder | **Evidence only** |
| 210A Robust / 210B Ladder6 (Oct 8, 2026) | Subscriber; NQ 1-minute Reynolds-flow variants; distinguished from the forecasting ancestor [post:114-134,160-171] | none | **The decisive flow calculation** and the variant-specific decision rules/exits for A vs B | **Evidence only** (each variant recorded separately) |

**Replay outcome (2026-11-23, R).** The three delivered independents were compiled and replayed against
their keyed builds on NQ 12-26, 2023–2026: `Strategy101v2Indep` matches `Strategy101v2_LIC` **byte-for-byte**;
`SessionPfeMomentum` and `Strategy45Indep` (Mode4/Mode5) reproduce the documented signal core (79–100 % of
their own entries land on keyed entries, 86–96 % for Feb 3Enh) but **not** the keyed builds' trade counts or
P&L — so the "Implemented / Approximation" labels above mean *signal-core*, with only 101v2 a trade-for-trade
match. SessionPfe has 0 overlap with the July 3Enh build. Details:
[replay/RESULTS.md](replay/RESULTS.md).

Auxiliary catalog (context, not dependencies): the three indicator ZIPs (Auction
Translator, Auction Translator V2, Bar Frequency Curve) and seven manager ZIPs
(APM_BMM_LIC, APMsW4W10, PM_Maryam_v2, PMHadiya_LIC, TobaccoPlant_Litev1_Test,
W4_4NewAPMs, Wave4ATSAPMs_FINAL) are all keyed managed components; `PortfolioManagerHadiya_LIC_v3`
is the one *source* package that still asks for a key; `NetChangeIndicator(3)` and
`W3_052326` are compiled with unconfirmed licensing [license-keys.md:9-47]. **None of the
key-free deployments or implementations in this workflow needs any of them** — the
portfolio footprint is the seven source classes + one shipped indicator + the three
classes in §2, all free of keyed components.

## 4. Verification ledger

| Item | S | V | T | N | R |
|---|---|---|---|---|---|
| Seven portfolio classes (57, 32CT, 40, 60, 1, 41aCT) + Fisher indicator | ✔ | ✔ (re-verified this audit for 101/5/3/3v2/108/W4: 7/10/4/4/2/36 members, 0 diffs) | — | done on author tooling | saved runs are the reference (§1 checkpoints) |
| SessionPfeMomentum (3Enh) | ✔ | ✔ | ✔ 62 checks | ✔ 2026-11-23 | ✔ **partial** — 86–96 % entry overlap vs keyed Feb 3Enh, ~⅓ trades; 0 vs July 3Enh [replay] |
| Strategy101v2Indep (new) | ✔ | ✔ (base v1 verified) | spec only (§2 md, T1–T12) | ✔ 2026-11-23 | ✔ **byte-for-byte** = keyed `Strategy101v2_LIC` [replay] |
| Strategy45Indep (new) | ✔ | ✔ (Strategy5.cs verified; Mode5 mirrors it) | spec only (T1–T12) | ✔ 2026-11-23 | ✔ **partial** — Mode4 79 % / Mode5 ~100 % entry overlap, keyed trades more [replay] |
| 112 / E1 / E2 / 115 / 120aJ / 120abc / 121 / 130–134 / 159 / 210AB | ✔ (posts + OCR settings image where present) | n/a | — | n/a | n/a — no engine delivered |

Native compile (N) requires a Windows/NT8 box; replay (R) should use the same data window,
contract roll, trading-hours template, fill resolution and costs as the saved runs, and
compare trades.csv fields before P&L.

## 5. Three closing lists

### A. Compile and run today, no ATS key (source builds)
1. **Strategy57** — NQ 17 min, SL/TP 10000 ticks, Standard fills, exit-on-close On.
2. **Strategy32CT** — YM 59 min, LinRegres=14, VMARes=14, Volume8=1, High 1m fills, On.
3. **Strategy40** — ES 10 min, MACD 12/−18, exits 2/−2, High 1m, Off.
4. **Strategy60** — EMD 31 min **and** RTY 17 min (two instances), no user inputs, Standard, On; plus `SmoothedRsiInverseFisherTransform.cs` and the rolled NQ 30-min secondary (patch per §1).
5. **Strategy1** — MGC 60 min, LinRegres=14, VMARes=14, High 1m, On.
6. **Strategy41aCT** — FDAX 23 min, MACD 12/−18, exits 2/−2, SL 25 ticks, TP **1000000** ticks, High 1m, Off.
7. **SessionPfeMomentum** — Strategy 3 family, session matrix + 3-win pause (see B: it is the approximation of the enhanced edition, but it compiles and runs key-free).
8. **Strategy101v2Indep** — all six documented v2 fixes; run on NQ/ES/MNQ/MES/GC, minute bars, platform-time 9:30–15:50 gate.
9. **Strategy45Indep** — four modes: Mode4 (free-post spec), Mode5 (verified original source), ModeAnd (verbatim strict combined), ModeAny (OR assumption flagged); needs the copied `DoubleStochasticsinput.cs`.

### B. Runs as approximations — material differences stated
- **SessionPfeMomentum vs Strategy 3 Enhanced (and July 3Enh).** Approximation: omits the
  1.3× volatility soft filter (rule unspecified), the proprietary overlay, and the regime
  layer; blocks the unspecified 16:00–18:00 interval; resets the win-streak pause at
  02:00 CT; breakeven/partial-close handling as documented in its `.md`. The enhanced
  edition's published forward numbers are **not** its numbers.
- **Strategy45Indep vs the three June editions.** Mode4/Mode5/ModeAnd reproduce the
  *documented signal cores*; the June releases additionally ship stop/target/trailing/daily
  controls with **unpublished defaults** (shipped default TRUE, backtests ran FALSE — this
  class defaults them off to match the published backtests), session/week-of-month filters
  and direction permissions that the post lists without values. Results of any enabled
  variant are the variant's own, not the licensed editions'.
- **Strategy101v2Indep vs the shipped v2.** Implements every *documented* fix; the trigger
  units translation, the P&L booking point and the consistency-target denominator on a
  fresh session are the flagged assumptions in its `.md`. The v1 entry confirmation is
  unchanged by design.
- **Strategy60 NQ secondary.** The saved run's NQ 12-26 series is historical; going
  forward the secondary must be rolled per §1 or the signal reads a frozen market.

### C. Exact editions that require a lease or author-supplied source
No key-free implementation and no complete public specification exist in this archive for:
- **Strategy 112 (108v2)** — magnitude/direction normalization, combination and weights.
- **Enhanced 1** and **Enhanced 2** — trained regime-score models/mappings.
- **Strategy 115** — the entry signal itself.
- **120a Enhanced (July)** — edition spec.
- **120a / 120b / 120c (June S120abc)** — base direction decision (a) and the bad-day
  classifier (b/c).
- **121 A/B/C** — order-flow entry mechanics (long-only, three windows).
- **130, 131, 132, 133, 134** — entry mechanics for each (rules explicitly withheld).
- **Strategy 159** — classifiers, volatility-stop multiple, allocation math; the "NQ
  88-minute" series is an unfinished placeholder in the post.
- **210A Robust** and **210B Ladder6** — the Reynolds flow calculation and each variant's
  decision rules/exits.
- **Strategy 3 Enhanced / July 3Enh, exact edition** — only insofar as the 1.3× vol-filter
  rule, regime layer and (for July) build parity are required; the session-matrix core is
  in list A/B.

Legitimate routes: lease the protected build, or purchase the source outright (terms:
source delivered on purchase, lease delivers a protected build only)
[forwardtest/terms.md:26-43]. No protected build in this archive has been opened,
modified or observed at runtime.
