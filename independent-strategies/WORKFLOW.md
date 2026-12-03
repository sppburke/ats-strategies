# Going-forward NinjaTrader 8 workflow — ATS archive, key-free

**Date of audit:** 2026-11-22 · **Platform clock:** US Central unless stated · **Costs used by the reference runs:** commission off inside the Analyzer; the report layer adds 1 tick slippage per round turn + $5 per contract ($1.50 MGC, €5 FDAX converted at exit-date ECB FX) [REPRODUCTION.md §7,356-363]

## 0. What "key-free" means here (read this first)

The user goal was to make every keyed release run without the author's key. The evidence
governs how far that honestly goes, and the terms bound it [forwardtest/terms.md:26-43,
80-87, 95-97]:

- **Leased protected builds** (compiled `.dll` + key) are licensed to run only with the key, and
  their licensing must not be removed or worked around. They are not decompiled, modified or
  instrumented in this archive. The strategies are run in the Strategy Analyzer, with the reader's key
  (the 2026-11-17 audit also ran them with an invalid key as a control), and their trade lists are recorded to measure the independents against
  them ([replay/RESULTS.md](replay/RESULTS.md)). On 2026-11-26 and 11-27 two of them, Enhanced 1 and 132, also ran on NinjaTrader's Playback
  connection (Market Replay and Historical modes), where an add-on of ours logged the orders and executions on the Playback accounts. No key is asked for, printed or stored.
- **Source-purchased strategies** run from source with no key at all. Every strategy class
  in §1 below is such a source build: it compiles, runs and trades without any ATS
  license. The classes in §2 are independent implementations written here; they need no key
  either.
- Where a release has **neither** a key-free source implementation **nor** a complete
  public specification, the deliverable is the evidence plus a precise statement of the
  missing rule (§5, list C). That is the only compliant sense in which a keyed engine
  becomes "key-free": you run what is known, and you know exactly what you are not running.

Evidence classes used throughout: **(S)** source inspection of ZIP-verified members;
**(V)** byte-for-byte ZIP-vs-extraction hash verification (this audit; §1 and §4); **(T)**
simulated-API tests on a harness; **(N)** native NT8 compilation; **(R)** historical
replay in the Strategy Analyzer. What has been done: S, V, and T (SessionPfeMomentum,
62 checks, existing); N and R for every class in §2 on a7-max (2026-11-22/23;
`Strategy120aIndep` and the fan-out classes 2026-11-24; the 121 classes 2026-11-25; 131, 120b, 120c, the indicator classes and the
112, Enhanced 1 and 132 replicas 2026-11-26, on NinjaTrader 8.1.9.1; Enhanced 1 with its gates, 132 and 112 with their rules 2026-11-30).

## 1. Part one — the seven deployments preserved from source (all already key-free)

Compile each listed class **once**; the CT copies live in the sibling backtest tool. Copy
into `Documents\NinjaTrader 8\bin\Custom\Strategies\` (and the Strategy60 indicator into
`bin\Custom\Indicators\`), then NinjaScript Editor → F5. Use Minute bars on Last, the
instrument's own trading-hours template, merged back-adjusted history, 20 bars required,
one entry per direction, GTC, one contract. "High 1m" = High fill resolution with a
one-minute fill series. [REPRODUCTION.md:458-537; per-run meta.json]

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

**Verification status of the seven:** S + V (all 24 C# members of the six portfolio source
packages and 36/36 of the W4 package match byte-for-byte; both CT strategy bodies match
their originals after the documented rename/clock changes) [KEY-FREE-DEPLOYMENT.md REA
verification; this audit re-ran the six relevant hashes]. N: done on the author's
tooling; R: the saved runs are the reference (258/307/126/1,711/2,047/1,538/600 trades).

## 2. Part two — new independent implementations delivered here

| New class | Keyed edition it targets | Signal authority | Files |
|---|---|---|---|
| `Strategy101v2Indep` | Strategy101v2 (May 2026, compiled) | v1 open source + the six documented fixes [post 2026-05-12:93-112] | `Strategy101v2Indep.cs` + `.md` (this directory) |
| `Strategy45Indep` (Mode4/Mode5/ModeAnd/ModeAny; superseded for parity) | 4 Enhanced, 5 Enhanced, 4455 (June 2026, compiled) | Free 2021 Strategy4 post (Mode4 spec), open `Strategy5.cs` (Mode5 source), June post strict-AND pseudocode (ModeAnd) | `Strategy45Indep.cs` + `DoubleStochasticsinput.cs` + `.md` |
| `SessionPfeMomentum` (pre-existing; superseded for parity) | Strategy 3 Enhanced (Feb; compiled); no overlap with July 3Enh | Feb 26, 2026 post session matrix + pause [post:148-172]; original Strategy3.cs PFE signal | `SessionPfeMomentum.cs` + `.md` (this directory; 62 simulated-API checks, existing) |
| `Strategy120aIndep` (2026-11-24) | 120a (June 2026, `S120abc.zip`, compiled; class `Strategy120a_LIC`) | June 120 post ("one trade per day"; 9:30 ET = 8:30 CT entry; 60-min bars) [post:3,177-185] + the keyed build's UI-visible parameter panel; two readings settled against the reader's own keyed backtest | `Strategy120aIndep.cs` + `.md` (this directory); derivation in `replica/` |
| `Strategy2EnhancedIndep` (2026-11-24) | Strategy 2 Enhanced (Jan 2026; `Strategy2_Enhanced_LIC`) | Open Strategy 2 family (MACD/ADX) + the keyed panel, which ships every enhancement off | `Strategy2EnhancedIndep.cs` + `.md`; research in `replica/Strategy2Enhanced/` |
| `Strategy3EnhancedIndep` (2026-11-24) | Strategy 3 Enhanced (Feb 2026; `Strategy3_Enhanced_LIC`) | Feb 26 post session matrix [post:148-172] + open `Strategy3.cs` PFE signal + the panel's stop, target and daily limits | `Strategy3EnhancedIndep.cs` + `.md`; research in `replica/Strategy3Enhanced/` |
| `Strategy3EnhJulyIndep` (2026-11-24) | July 3Enh (`Strategy3Enh_Enhanced_LIC`) | Published Strategy 3 PFE rule + the July panel's 01:00–01:30 time filter | `Strategy3EnhJulyIndep.cs` + `.md`; research in `replica/Strategy3EnhJuly/` |
| `Strategy4EnhancedIndep` (2026-11-24) | Enhanced 4 (June 2026; `Strategy4_Enhanced_LIC`) | Free 2021 Strategy 4 post + the June panel | `Strategy4EnhancedIndep.cs` + `.md`; research in `replica/Strategy4Enhanced/` |
| `Strategy5EnhancedIndep` (2026-11-24) | Enhanced 5 (June 2026; `Strategy5_Enhanced_LIC`) | Open `Strategy5.cs` + `DoubleStochasticsinput.cs` + the June panel | `Strategy5EnhancedIndep.cs` + `.md`; research in `replica/Strategy5Enhanced/` |
| `Strategy4455Indep` (2026-11-24) | 4455 (June 2026; `Strategy4455_LIC`) | June post pseudocode [June:123-151] + the 4 and 5 signals + the panel | `Strategy4455Indep.cs` + `.md`; research in `replica/Strategy4455/` |
| `Strategy115Indep` (2026-11-24) | 115 (July add-on; `Strategy115_Enhanced_LIC`) | Open Strategy 3 PFE rule (the signal, recovered from the trade lists) + the panel's 12:30–16:00 window; W3 guide for the setup [W3_Guide-4:263-288] | `Strategy115Indep.cs` + `.md`; research in `replica/Strategy115/` |
| `Strategy120aEnhIndep` (2026-11-24) | 120a Enhanced (July add-on; `Strategy120a_Enhanced_LIC`) | The June 120a rule and panel, with the entry fired by the clock crossing the entry time | `Strategy120aEnhIndep.cs` + `.md`; research in `replica/Strategy120aEnh/` |
| `Strategy130Indep`, `Strategy133Indep`, `Strategy134Indep` (2026-11-24) | 130, 133, 134 (July add-on; `Strategy130_Enhanced_LIC`, `Strategy133_Enhanced_LIC`, `Strategy134_Enhanced_LIC`) | Panels only (the post withholds the rules [July:62-70]); readings settled against the keyed trade lists, with NinjaTrader's own tick bars for 130 and 133 | `.cs` + `.md` each; research in `replica/Strategy130/`, `replica/Strategy133/`, `replica/Strategy134/` |
| `Strategy159Indep` (2026-11-24) | 159 "Thick Skin" (Sep 2026; `Strategy159_LIC`) | Sep 16 post [post:90-140] + the panel + open Strategy 90 as a related specification | `Strategy159Indep.cs` + `.md`; research in `replica/Strategy159/` |
| `Strategy210AIndep`, `Strategy210BIndep` (2026-11-24) | 210A Robust, 210B Ladder6 (Oct 2026; `Strategy210A_LIC`, `Strategy210B_LIC`) | Oct 8 post [post:114-134,160-171] + the two panels | `Strategy210AIndep.cs`, `Strategy210BIndep.cs` + `Strategy210Indep.md`; research in `replica/Strategy210/` |
| `Strategy121AIndep`, `Strategy121BIndep`, `Strategy121CIndep` (2026-11-25) | 121 A/B/C (July add-on; `Strategy121_A_Enhanced_LIC`, `_B_`, `_C_`) | July post (windows) + the three panels + the keyed trade lists recorded on Order Flow Volumetric bars once Order Flow+ was active | `Strategy121IndepBase.cs` + `Strategy121AIndep.cs`, `Strategy121BIndep.cs`, `Strategy121CIndep.cs` + `Strategy121Indep.md`; research in `replica/Strategy121/` |
| `Strategy131Indep` (2026-11-26; replaces the research class) | 131 (July add-on; `Strategy131_Enhanced_LIC`) | The panel + the keyed trade lists on minute and Order Flow Volumetric bars + 22 probes of the keyed build (3 repeating the recorded settings, 19 at other settings) | `Strategy131Indep.cs` + `.md`; research in `replica/Strategy131/` (rounds 1–4) |
| `Strategy120bIndep`, `Strategy120cIndep` (2026-11-26) | 120b, 120c (June `S120abc`; `Strategy120b_LIC`, `Strategy120c_LIC`) | June 120 post [post:83-87] + the two panels + the keyed exports up to their code error, on 188 probe windows | `Strategy120bIndep.cs` (with the shared base), `Strategy120cIndep.cs` + `Strategy120bcIndep.md`, with `DoubleStochasticsinput.cs`; research in `replica/Strategy120bc/` |
| `AuctionTranslatorIndep`, `AuctionTranslatorV2Indep` (2026-11-26; indicators) | Auction Translator v1 and v2 (`AuctionTranslator_LIC`, `AuctionTranslator_V2_LIC`) | The two posts + the panels + the keyed indicators' own CSV logs (17 captures on Order Flow Volumetric bars) | `AuctionTranslatorIndep.cs` (with NinjaTrader's generated block), `AuctionTranslatorV2Indep.cs` + `AuctionTranslatorIndep.md`; research in `replica/AuctionTranslator/` |
| `ATSBarFrequencyCurveIndep` (2026-11-26; indicator) | Bar Frequency Curve (`ATSBarFrequencyCurve`) | The March 18 post + the keyed indicator's displayed table on 24 NQ charts | `ATSBarFrequencyCurveIndep.cs` (with NinjaTrader's generated block) + `.md`; research in `replica/BarFrequencyCurve/` |
| `Strategy112Indep` (2026-11-30; replaces the research class) | 112 / 108v2 (April; `Strategy 112 LIC (108v2)`) | The April post, panel and keyed trade lists. Round 5 covered 74 probes and 2 recorded runs (76 total). Groups H (22) and I (29) plus 118 threshold sweeps brought round 9 to 245 runs. The 184 later captures tested settings and windows, including combined modes and three publication-window runs. | `Strategy112Indep.cs` + `.md`; earlier research in `replica/Strategy112/` (rounds 1–5) |

No fan-out class remains a research record: the 131 research class was replaced on 2026-11-26 by the exact
`Strategy131Indep.cs` and the 112 one on 2026-11-30 by the exact `Strategy112Indep.cs` above. Two specification replicas written on 2026-11-26, `replica/Strategy1Enhanced/Strategy1EnhancedIndep.cs`
and `replica/Strategy132/Strategy132Indep.cs`, were written against keyed builds that make no trades in the Strategy Analyzer. Both were completed on 2026-11-30 from Playback sessions of the keyed builds: the Enhanced 1 replica has a model of the keyed build's gates without a mismatch in the recorded rows (its executions with the gates off had matched one by one since 2026-11-27), and the 132 replica its rule, the comparison of the quote sizes at the bar close ([replay/RESULTS.md](replay/RESULTS.md#enhanced-1s-gates-and-132s-rule-2026-11-30)).

Compile instructions, bar/clock settings, behavioral assumptions and the independent test
cases (window boundaries, DST/clock, flat indicators, opposing signals, reversals, partial
closes, streak resets, points vs ticks, P&L signs, trailing stops — each with an expected
outcome) are in the accompanying `.md` files for the earlier classes. For 112, see the [class page](Strategy112Indep.md) for setup and assumptions and the [replay report](replay/RESULTS.md#strategy-112s-rule-2026-11-30) for verification. None of these classes requires a keyed
component. 101v2 uses standard EMA/RSI plus the author's open VWAP indicator (`VWAPx.cs`, class `VWAP`, from the Strategy 101
package; tested 2026-11-24 to give the same trades as the keyed package's VWAP); 45Indep, 5EnhancedIndep and 4455Indep add
the author's open `DoubleStochasticsinput.cs` (in this directory) to standard MACD/ADX/RSS;
120b and 120c read the same open indicator on daily bars;
every other fan-out class, 131 and 112 call only indicators that ship with
NinjaTrader 8 (PFE, ATR, MACD, ADX, ADXR, SMA, EMA, WMA, RSI, Bollinger, Swing, OBV, MAX, MIN). The 121 classes, 131 on its
documented Volumetric bars and the two Auction Translators also read NinjaTrader's Order Flow Volumetric bars, which need its Order Flow+ feature.

**Status: S + V + T + N + R.** Native compile and historical replay were completed 2026-11-22/23 on a7-max
(`Strategy120aIndep` and the fan-out classes: 2026-11-24; the 121 classes: 2026-11-25; 131, 120b, 120c and the indicator classes:
2026-11-26, on NinjaTrader 8.1.9.1).
Outcome: `Strategy101v2Indep`, `Strategy120aIndep`, 14 fan-out classes and the three 121 classes match their keyed builds on every
recorded run (for 121, the six keyed Order Flow Volumetric exports of 2026-11-25, all without Tick Replay): byte-identical exports, or neither build trading; where the keyed build did not reproduce its
own earlier export on 2026-11-24 (NG; 101v2's 2025–2026 runs), against its re-run of that day. `SessionPfeMomentum` and
`Strategy45Indep` reproduce the documented signal core (79–100 % entry overlap) but **not** the keyed
builds trade-for-trade, and are superseded for parity. **2026-11-26 (NinjaTrader 8.1.9.1):** `Strategy131Indep` matches on
every recorded run and 16 probes (5 with no trades on either side); `Strategy120bIndep` and `Strategy120cIndep` match the trades their keyed builds
complete before their code error, and the stop bar, in all 188 windows; the Auction Translator classes write CSV logs byte-identical to the keyed indicators'
on 17 captures; the Bar Frequency Curve class's last-bar log row matches the keyed screenshots on 24 of 24 charts (192 three-decimal scores and labels, 24 banner and footer texts); the re-verification on 8.1.9.1 matched 142 of 144 comparisons (140 byte-identical exports and 2 empty pairs). The earlier 112 class differed on two. The runner recorded a result for all 231 of the 2026-11-17 audit's documented setups, 215 of which agree with the audit's files (one of them an export saved from a timed-out audit run). **2026-11-30:** For `Strategy112Indep`, 171 native runs matched (168 byte-identical exports and 3 pairs without trades) across the two recorded runs and 169 probes (89,814 trades). Full tables and method:
[replay/RESULTS.md](replay/RESULTS.md) (run artifacts are not committed; the recipes can be re-run, and reproduce the recorded
bytes where NinjaTrader's history and setup are unchanged).

## 3. Part three — release table (every trading release)

Evidence classes: **a** = key-free source implementation available; **b** = complete
public specification allowing a fresh implementation; **c** = neither for that exact
edition. "Free" = public/free post or open source package; "subscriber" = paid post or
protected build. The *exact edition* column is about the licensed release itself, not its
family.

| Exact edition | Free/public vs subscriber-only evidence | Available source (family) | Missing for the exact edition | Action justified |
|---|---|---|---|---|
| Strategy 3 Enhanced (Feb 26, 2026) | Subscriber post; entry matrix fully published [post:148-172] | **a:** `Strategy3EnhancedIndep.cs` (this dir): the PFE signal inside the post's session matrix with the panel's stop, target and daily limits; byte-identical on 22 of 22 runs (on NG against the keyed build re-run on 2026-11-24). (`SessionPfeMomentum.cs` is the earlier approximation) | None at the recorded settings. The keyed build's own single-market runs differ from its basket runs on 7 markets (see replay/RESULTS.md); the class follows the basket runs | **Implemented — exact** (2026-11-24) |
| July 3Enh (inside ATSQ3Q4LICStrategies) | Subscriber; the July post calls 3Enh a returning engine [July:95-109]; the July build is compiled | **a:** `Strategy3EnhJulyIndep.cs` (this dir): the Strategy 3 PFE rule inside the panel's 01:00–01:30 time filter; matches on 6 of 6 runs (4 byte-identical exports; at 88 minutes neither build trades). A different engine from the Feb edition: the two keyed builds share no entry times | None at the recorded settings | **Implemented — exact** (2026-11-24) |
| Strategy 101v2 (May 2026) | Subscriber post; all six fixes documented with code [post:93-112] | **a:** open `Strategy101.cs` + `VWAPx.cs` (ZIP-verified) | None of the *documented* changes; the shipped v2's full parameter list is compiled | **Implemented** — `Strategy101v2Indep` (byte-identical) |
| Enhanced 4 (June 2026) | Free 2021 post gives the full original signal [post 2021:45-81]; June enhanced controls listed [June:231-252] | **a:** `Strategy4EnhancedIndep.cs` (this dir); byte-identical on 3 of 3 runs, including Range 36. (`Strategy45Indep` Mode4 is the earlier approximation) | None at the recorded settings (panel defaults: 40-tick stop, 80-tick target, other controls off) | **Implemented — exact** (2026-11-24) |
| Enhanced 5 (June 2026) | Subscriber; open `Strategy5.cs` is the original [strategy-5.md] | **a:** `Strategy5EnhancedIndep.cs` + `DoubleStochasticsinput.cs`; byte-identical on 3 of 3 runs, including Range 36. (`Strategy45Indep` Mode5 is the earlier approximation) | None at the recorded settings | **Implemented — exact** (2026-11-24) |
| 4455 (June 2026) | Subscriber; strict-AND pseudocode published verbatim [June:125-151] | **a:** `Strategy4455Indep.cs` + `DoubleStochasticsinput.cs`; byte-identical on 3 of 3 runs. (`Strategy45Indep` ModeAnd/ModeAny are the earlier approximation) | None at the recorded settings | **Implemented — exact** (2026-11-24) |
| Strategy 112 "108v2" (Apr 2026) | Subscriber; magnitude/direction design described [post:146-155,183-191]; settings screenshot is OCR [image c7cbb31f…] | **a:** `Strategy112Indep` (2026-11-30). 171 native runs matched (168 byte-identical exports and 3 pairs without trades). Related: open `Strategy108.cs` and W4 `Strategy108v2_{A,B}_Enhanced.cs` (four-gate family — a different design) | None for the recorded set-ups; the settings that had no effect in any run (hold and break-even minutes, cancel bars) are kept without effect | **Implemented** — `Strategy112Indep` |
| Enhanced 1 (Jan 30, 2026) | Free post (modes described, scoring model withheld) [post:102-116]; the download is subscriber-only | **a, related:** open `Strategy1.cs`, W4 `Strategy1_Enhanced.cs` (LinReg/VWMA + time/size/direction). Replica `Strategy1EnhancedIndep` in `replica/Strategy1Enhanced/` (gates identified 2026-11-30) | Week filter, stop, target, trail and daily limits (off at the defaults) follow the documented conventions and were not compared; other numbers of the volatility score fit the same decisions; the keyed build makes no trades in any Analyzer back-test tried [REPORT.md:50], the class does | **Implemented: execution parity with the gates off, a model without a mismatch with them on** (2026-12-01, rewritten class matched all 62 executions at its defaults on one-minute bars in [Playback](replay/RESULTS.md#last-playback-session-2026-12-01)) |
| Enhanced 2 (Jan 8, 2026) | Subscriber; learned regime score added [post:84-117] | **a:** `Strategy2EnhancedIndep.cs` (this dir): the keyed panel ships every enhancement off; byte-identical on 2 of 2 runs | The learned regime score and the other enhancements: the class refuses to start with the HMM, adaptive-direction, trailing-stop or drawdown options on | **Implemented — exact at the shipped configuration** (2026-11-24) |
| Strategy 115 (July add-on; debuts Wave 3, May 16) | Subscriber; W3 guide gives NQ 73-minute bars + MaxPnL=50000000/MinPnL=−50000000 [W3_Guide-4:263-288] | **a:** `Strategy115Indep.cs` (this dir): the open Strategy 3 PFE rule inside the panel's 12:30–16:00 window; byte-identical on 20 of 20 runs (on NG against the keyed build re-run on 2026-11-24, because the keyed build's own NG output changed between the dates) | None at the recorded settings; the signal is recovered from the trade lists, not published | **Implemented — exact** (2026-11-24) |
| 120a Enhanced (July) | Subscriber; one of three returning July engines [July:95-109] | **a:** `Strategy120aEnhIndep.cs` (this dir): the June 120a rule and panel with the entry fired by the clock crossing the entry time; byte-identical on 20 of 20 runs (on NG against the keyed re-run of 2026-11-24) | None at the recorded settings. The keyed build ships 9:30 (the author's Eastern time); the class defaults to 8:30 for a Central platform | **Implemented — exact** (2026-11-24) |
| 120a (June, separate S120abc.zip — compiled; class `Strategy120a_LIC`) | Subscriber; 60-minute bars, 09:30 **ET** entry (set platform to Eastern, or 08:30 CT), "one trade per day" [post:3,121-147,175-185] | **a:** `Strategy120aIndep.cs` (this dir), built from the post's rule + the build's UI-visible parameter panel. No `.cs` for 120 exists in the archive; the ZIP's `.cs` is NinjaTrader's empty generated wrapper | None: the class reproduces the keyed build's trades byte for byte (2026-11-24) | **Implemented — exact** |
| 120b / 120c (June, same ZIP) | Subscriber; b suppresses "bad days", c reverses on them [post:83-87] | **a\*:** `Strategy120bIndep.cs`, `Strategy120cIndep.cs` (this dir, with the open `DoubleStochasticsinput.cs`): the June 120a entry with a daily DoubleStochastics filter. The keyed builds stop on a code error at the first bar where a position stays open; the classes match every trade they complete before it, and place their next fill on that bar, in all 188 windows (47 with completed keyed trades, 141 where only the stop bar is compared) | The keyed builds export nothing after their stop bar, so the classes' later trades are their own reading; the July 2019 120c window matched on a repeat run, after a first run that recorded nothing | **Implemented — matches what the keyed builds record** (2026-11-26) |
| 121 A/B/C (July; one engine, three windows) | Subscriber; long-only order-flow engine; windows named, mechanics withheld [July:62-71] | **a:** `Strategy121AIndep.cs`, `Strategy121BIndep.cs`, `Strategy121CIndep.cs` (this dir, with `Strategy121IndepBase.cs`); byte-identical on 2 of 2 runs each, on Order Flow Volumetric bars without Tick Replay (needs Order Flow+) | None at the recorded settings | **Implemented — exact** (2026-11-25) |
| 130 / 133 / 134 (July) | Subscriber; per-strategy results, windows, sample sizes given; rules withheld [July:62-70] | **a:** `Strategy130Indep.cs`, `Strategy133Indep.cs`, `Strategy134Indep.cs` (this dir), recovered from the panels and the keyed trade lists; byte-identical on 2 of 2, 2 of 2 and 20 of 20 runs | None at the recorded settings | **Implemented — exact** (2026-11-24) |
| 131 (July) | Subscriber; rules withheld [July:62-70]; documented for Order Flow Volumetric 5-minute bars | **a:** `Strategy131Indep.cs` (this dir); byte-identical on all 4 recorded runs (2 on minute bars, 2 on Volumetric bars); matches 16 probes of the keyed build (11 byte-identical, 3 of them at the recorded settings; 5 with no trades on either side) | None at the recorded settings; with `RequireOppositeDelta` off the class takes extra trades | **Implemented — exact** (2026-11-26) |
| 132 (July) | Subscriber; rules withheld [July:62-70] | **a:** `Strategy132Indep` in `replica/Strategy132/` (rule found 2026-11-30): at the bar close, ask size against bid size | Needs quote sizes (real time or Market Replay): no trades in the Strategy Analyzer, like the keyed build (Historical-mode Playback: each made no trades in a separate run, the class on [2026-12-01](replay/RESULTS.md#last-playback-session-2026-12-01)); a size ratio of at least 1.2 fits as well; the profit-target and reversed deployments of the forward test are other builds | **Implemented: every recorded signal in Market Replay** (2026-11-30) |
| Strategy 159 "Thick Skin" (Sep 16, 2026) | Subscriber; four protection layers + two playbooks described [post:90-140] | **a:** `Strategy159Indep.cs` (this dir); byte-identical on 2 of 2 runs (2019–2026, 2025–2026) | Position sizing above one contract is implemented but unmeasured: every keyed trade was one contract | **Implemented — exact** (2026-11-24) |
| 210A Robust / 210B Ladder6 (Oct 8, 2026) | Subscriber; NQ 1-minute Reynolds-flow variants [post:114-134,160-171] | **a:** `Strategy210AIndep.cs`, `Strategy210BIndep.cs` (this dir); byte-identical on 2 of 2 runs each (11,697 and 11,555 trades over 2019–2026) | None at the recorded settings | **Implemented — exact** (2026-11-24) |

**Replay outcome (2026-11-23, R).** The three delivered independents were compiled and replayed against
their keyed builds on NQ 12-26, 2023–2026: `Strategy101v2Indep` matches `Strategy101v2_LIC` **byte-for-byte**;
`SessionPfeMomentum` and `Strategy45Indep` (Mode4/Mode5) reproduce the documented signal core (79–100 % of
their own entries land on keyed entries, 86–96 % for Feb 3Enh) but **not** the keyed builds' trade counts or
P&L — so at that date their "Implemented / Approximation" labels meant *signal-core*, with only 101v2 a
trade-for-trade match. The table above now carries the 2026-11-24 and 2026-11-25 results. SessionPfe has 0 overlap with the July 3Enh build. Details:
[replay/RESULTS.md](replay/RESULTS.md). **2026-11-24:** `Strategy120aIndep` matches the June
`Strategy120a_LIC` **byte-for-byte** over 2019–2026 (2,443 trades). The same day's fan-out to every other
keyed strategy build with a usable trade list gave 14 more classes that match their keyed builds on
every recorded run; on 2026-11-25, with Order Flow+ active, 121 A/B/C gained keyed trade lists and three exact classes.
112 was a partial research record until 2026-11-30 and has an exact class since. On 2026-11-26 131 gained an exact class, and 120b/120c classes that match everything their keyed
builds record before a code error stops them. Enhanced 1 and 132 make no trades in the Strategy Analyzer; from Playback sessions the gates of the one and the rule of the other were identified on
2026-11-30; 132's class makes the keyed build's executions in Market Replay, Enhanced 1's rewritten class makes its decisions in the Analyzer and matched all 62 keyed executions at the defaults on one-minute bars in Historical-mode Playback on 2026-12-01 ([replay](replay/RESULTS.md#last-playback-session-2026-12-01)). The labels above follow those results.

Auxiliary catalog (context, not dependencies): the three indicator ZIPs (Auction
Translator, Auction Translator V2, Bar Frequency Curve) and seven manager ZIPs
(APM_BMM_LIC, APMsW4W10, PM_Maryam_v2, PMHadiya_LIC, TobaccoPlant_Litev1_Test,
W4_4NewAPMs, Wave4ATSAPMs_FINAL) are all keyed managed components; since 2026-11-26 the three indicators have independent
classes (§2). `PortfolioManagerHadiya_LIC_v3` is the one *source* package that still asks for a key; `NetChangeIndicator(3)` and
`W3_052326` are compiled with unconfirmed licensing [license-keys.md:9-47]: NinjaTrader's generated wrapper gives NetChange's
`NetChangeOnBarClose` no configurable parameters (only the standard input-series overload), where the keyed indicators' wrappers list a `licenseKey`
argument, and the Wave 3 update names `W3_052326` as the
Wave 3 update's portfolio-manager download [Wave 3 post:80]. **None of the
key-free deployments or implementations in this workflow needs any of them** — the
portfolio footprint is the six source classes of the seven deployments + one shipped indicator + the classes
in §2 (with the author's open `DoubleStochasticsinput.cs`), all free of keyed components.

## 4. Verification ledger

| Item | S | V | T | N | R |
|---|---|---|---|---|---|
| Six portfolio classes, seven deployments (57, 32CT, 40, 60 ×2, 1, 41aCT) + Fisher indicator | ✔ | ✔ (24 of 24 C# files, re-checked 2026-11-24; see the note below the table) | — | done on author tooling | saved runs are the reference (§1 checkpoints) |
| SessionPfeMomentum (3Enh) | ✔ | ✔ | ✔ 62 checks | ✔ 2026-11-22 | ✔ **partial** — 86–96 % entry overlap vs keyed Feb 3Enh, ~⅓ trades; 0 vs July 3Enh [replay] |
| Strategy101v2Indep (new) | ✔ | ✔ (base v1 verified) | spec only (§2 md, T1–T12) | ✔ 2026-11-22 | ✔ **byte-for-byte** = keyed `Strategy101v2_LIC` (2023–2026; the 2025–2026 runs against the keyed re-run of 2026-11-24, whose clock matched) [replay] |
| Strategy45Indep (new) | ✔ | ✔ (Strategy5.cs verified; Mode5 mirrors it) | spec only (T1–T12) | ✔ 2026-11-22 | ✔ **partial** — Mode4 79 % / Mode5 ~100 % entry overlap, keyed trades more [replay] |
| Strategy120aIndep (new, 2026-11-24) | ✔ (post + UI parameter panel; no 120 source exists) | ✔ (S120abc.zip = generated wrapper, DLL and Info.xml) | spec (T1–T10) + local replay harness: entry rule 1,218/1,218 [replica/entry_statemachine.py] | ✔ 2026-11-24 | ✔ **byte-for-byte** = keyed `Strategy120a_LIC` on all 20 audit exports (two NQ runs, 2019–2026 and 2025–2026 at 9:30, and one 17-market basket, run here market by market; NG against the keyed re-run of 2026-11-24) [replay] |
| Fan-out exact clones (2026-11-24): 2Enh, 3Enh (Feb), 3Enh July, 4Enh, 5Enh, 4455, 115, 120a Enhanced, 130, 133, 134, 159, 210A, 210B | ✔ (posts + panels; no source exists for any of these editions) | n/a (protected builds: DLL + generated wrapper only, never opened) | local Python replays against the keyed trade lists, every reading scored (`replica/<base>/`) | ✔ 2026-11-24 (the class files in this folder are byte-identical to the compiled copies) | ✔ **match on every recorded run**, 109 runs: 107 byte-identical exports, 2 where neither build trades (NG for 115, 120a Enhanced and 3 Enhanced against the keyed re-run of 2026-11-24; 3 Enhanced's exports come 18 from a basket run and 4 from NQ runs; run one market at a time, the keyed build itself differs from its basket runs on 7 markets, while the class matches every export) [replay] |
| Strategy 121 A/B/C clones (2026-11-25) | ✔ (posts + panels; no source exists) | n/a (protected builds, never opened) | local Python replay against the keyed trade lists, 69 readings scored (`replica/Strategy121/`) | ✔ 2026-11-25 | ✔ **match on every recorded run**: 6 of 6 byte-identical exports on Order Flow Volumetric bars, Tick Replay off (a keyed Tick Replay probe of 121C was not compared) [replay] |
| Strategy131Indep, round 4 (2026-11-26) | ✔ (panel + keyed trade lists + 22 probes of the keyed build) | n/a (protected build, never opened) | local replays on NinjaTrader's minute and Volumetric bars, four rounds (`replica/Strategy131/`) | ✔ 2026-11-26 (8.1.9.1) | ✔ **match on every recorded run**: 4 of 4 byte-identical (2 minute, 2 Volumetric) and 16 probes (11 byte-identical, 5 with no trades on either side); with `RequireOppositeDelta` off the class takes 506 extra trades over six probes [replay] |
| Strategy120bIndep / Strategy120cIndep (2026-11-26) | ✔ (post + panels) | n/a (S120abc.zip = generated wrapper, DLL and Info.xml) | local replay: prefix and stop bar in 184 of the 187 windows with a logged stop (`replica/Strategy120bc/`) | ✔ 2026-11-26 (8.1.9.1) | ✔ **match every completed keyed trade and the stop bar**: rows before the keyed stop bar identical and the next fill on it, in all 188 windows (120c in July 2019 on a repeat run); 47 windows hold completed keyed trades, the other 141 only the stop bar [replay] |
| `Strategy112Indep` (2026-11-30) | n/a (post and panel) | n/a | offline replay: 278,253 of 278,253 trades in 425 keyed runs | ✔ 2026-11-30 (8.1.9.1) | ✔ 171 native runs matched (168 byte-identical exports and 3 pairs without trades). The 2 recorded runs and 169 probes covered 89,814 trades. The research classes of 2026-11-24 to 11-26 were partial. [Replay](replay/RESULTS.md#strategy-112s-rule-2026-11-30) |
| Enhanced 1 and 132 replicas (2026-11-26; completed 2026-11-30, `replica/`) | ✔ (posts) | n/a | — | ✔ 2026-11-26 and 2026-11-30 (8.1.9.1): Enhanced 1 with its gates off repeats the open `Strategy1`'s 880 trades (entry names aside) and trades at its defaults; 132 makes none in the Analyzer, like the keyed build | Enhanced 1: **Playback** ✔ 36 of 36 executions with the gates off after one start-up exit (2026-11-27); the model of its gates has no mismatch over 12 × 158 and 2 × 316 signals and gives the 19 round trips at the defaults (2026-11-30); three rows of an earlier build of the class equal the keyed ones (86/86, 42/42; 38/38 in time, action, quantity and price); on 2026-12-01 the rewritten class matched all 62 executions at its defaults on one-minute bars in Historical-mode Playback. 132: **Market Replay** ✔ all 1,041 entries of the two unrestricted rows predicted, none extra, and 2,505 of 2,505 executions of the class equal in seven set-ups [replay] |
| Indicators (2026-11-26): `AuctionTranslatorIndep`, `AuctionTranslatorV2Indep`, `ATSBarFrequencyCurveIndep` | ✔ (posts + panels) | n/a (protected builds, never opened) | local replays of the keyed outputs (`replica/AuctionTranslator/`, `replica/BarFrequencyCurve/`) | ✔ 2026-11-26 (8.1.9.1) | ✔ Auction Translators: 17 of 17 CSV logs byte-identical to the keyed indicators' own; Bar Frequency Curve: 24 of 24 charts: the class's last-bar log row matches the keyed screenshots on all 192 three-decimal scores and labels and the 24 banner and footer texts (the drawing itself was not compared) [replay] |

[replay]: replay/RESULTS.md

Package checks (V), re-run 2026-11-24 by comparing each ZIP's members with the extracted files: the six
portfolio packages (57, 32, 40, 60, 1, 41a) match on all 24 C# files and their 6 metadata files; the base
packages of the new classes, 101, 5, 3, 3v2 and 108, match on all 7, 10, 4, 4 and 2 files; the W4 forward-test
package matches on all 36 C# files (output: [zipcheck_2026-11-24.txt](../../ats-strategies-backtests/2026-11-24-replication/_provenance/zipcheck_2026-11-24.txt)). Native compile (N) dates are the first native export of each class.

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
10. **Strategy120aIndep** — June 120a, exact: NQ 60-minute, Central platform, EntryHour/Minute 8:30 (the class defaults; the keyed build ships 9:30, the author's Eastern time); its trades are identical to the keyed build's.
11. **The fan-out clones (2026-11-24)** — each reproduces its keyed build's trades on every recorded run, at the
    settings those runs used (listed on its page): `Strategy2EnhancedIndep` (NQ 36 min), `Strategy3EnhJulyIndep`
    (NQ 5, 30, 60 min; at 88 min neither build trades), `Strategy4EnhancedIndep` (NQ 5/15 min, Range 36),
    `Strategy5EnhancedIndep` (NQ 15/44 min, Range 36), `Strategy4455Indep` (NQ 5/15 min; 5 and 4455 need
    `DoubleStochasticsinput.cs`), `Strategy115Indep` (73 min) and `Strategy120aEnhIndep` (60 min) on any of
    17 markets, `Strategy130Indep` (NQ 1000-tick), `Strategy133Indep` (NQ 150-tick), `Strategy134Indep` (34 min,
    17 markets), `Strategy159Indep` (NQ 5 min), `Strategy210AIndep` and `Strategy210BIndep` (NQ 1 min). Use a
    Central platform clock; the 120a classes default to 8:30, where the keyed builds ship 9:30 (Eastern).
12. **Strategy3EnhancedIndep** — Feb 3 Enhanced: identical to the keyed build on all 22 recorded runs (NG against its re-run of 2026-11-24), 17 markets, 88-minute (NQ also 30/60); see B for the keyed build's single-market runs.
13. **The Strategy 121 clones (2026-11-25)** — `Strategy121AIndep` (NQ Order Flow Volumetric, Tick 1000 base, 01:45–05:30), `Strategy121BIndep` (Minute 5 base, 22:00–01:45) and `Strategy121CIndep` (Minute 5 base, 09:45–12:15), each compiled with `Strategy121IndepBase.cs`; BidAsk delta, 1 tick per level, Tick Replay off; they need NinjaTrader's Order Flow+.
14. **Strategy131Indep (2026-11-26)** — NQ 5-minute bars or Order Flow Volumetric (Minute 5 base, BidAsk delta, 1 tick per level; needs Order Flow+), Central clock, 21:30–01:30 window; identical to the keyed build on every recorded run; matches 16 probes (5 with no trades on either side). Keep `RequireOppositeDelta` on: off, the class takes extra trades.
15. **Strategy120bIndep / Strategy120cIndep (2026-11-26)** — NQ 60-minute bars, Central clock, with `DoubleStochasticsinput.cs`; they match the trades the keyed builds complete before those builds stop on a code error, and the stop bar (all 188 windows). Their later trades have no keyed counterpart.
16. **The indicators (2026-11-26)** — `AuctionTranslatorIndep` and `AuctionTranslatorV2Indep` (NQ Order Flow Volumetric; CSV logs identical to the keyed indicators'), and `ATSBarFrequencyCurveIndep` (eight NQ tick series on a chart; its logged scores, labels, banner and footer match the keyed screenshots on 24 of 24 charts compared).
17. **Strategy1EnhancedIndep (2026-11-26; exit renamed 2026-11-27)** — NQ 35-minute bars with `UseHMMFilter`, `UseAdaptiveDirection`, `UseSessionFilter` and `UseDrawdownLimit` off, longs only, `OnOppositeCross = ExitOnOppositeCross`: matches the keyed Enhanced 1 with the same gates off execution for execution in a 17-day Historical-mode Playback test, after one start-up exit; the keyed build makes no back-test trades to compare. At the class defaults of then it made no trades (C); since 2026-11-30 its defaults trade (91 trades on NQ 35-minute bars, 2025-01-01 to 2026-01-31).
18. **Strategy112Indep (2026-11-30)** — compile `Strategy112Indep.cs`. For the published-window comparison select NQ 12-26, 90-second bars, a Central clock and the strategy defaults in the Analyzer. [Replay](replay/RESULTS.md#strategy-112s-rule-2026-11-30)

### B. Approximations and caveats — material differences stated
- **Strategy3EnhancedIndep vs the Feb 3 Enhanced build.** Identical on all 22 recorded runs (NG against the keyed
  re-run of 2026-11-24): 18 basket exports
  covering 17 markets, and four NQ single-market runs. Run on one market at a time, the keyed build itself gives
  different trades from its basket runs on 7 of the 12 markets where both were run: its daily risk controls act on
  different days, mostly by stopping for the day after three consecutive winners
  ([replay/RESULTS.md](replay/RESULTS.md)). The class follows the basket runs and applies that pause only in
  real time.
- **SessionPfeMomentum and Strategy45Indep are superseded for parity** by the exact clones in A; both remain
  as the earlier signal-core approximations.
- **SessionPfeMomentum vs Strategy 3 Enhanced (Feb; it shares no entries with July 3Enh).** Approximation: omits the
  1.3× volatility soft filter (rule unspecified), the proprietary overlay, and the regime
  layer; blocks the unspecified 16:00–18:00 interval; resets the win-streak pause at
  02:00 CT; breakeven/partial-close handling as documented in its `.md`. The enhanced
  edition's published forward numbers are **not** its numbers.
- **Strategy45Indep vs the three June editions.** Mode4/Mode5/ModeAnd reproduce the
  *documented signal cores*. The June post says the releases ship stop loss and take profit
  on while its backtests ran them off [June:252]; this class defaults them off to match the
  published backtests. The post lists the trailing, daily, session/week-of-month and
  direction controls without values. Results of any enabled
  variant are the variant's own, not the licensed editions'.
- **Strategy101v2Indep vs the shipped v2.** Implements every *documented* fix; the trigger
  units translation, the P&L booking point and the consistency-target denominator on a
  fresh session are the flagged assumptions in its `.md`. The v1 entry confirmation is
  unchanged by design.
- **Strategy60 NQ secondary.** The saved run's NQ 12-26 series is historical; going
  forward the secondary must be rolled per §1 or the signal reads a frozen market.

### C. Exact editions that require a lease or author-supplied source
No key-free reproduction exists in this archive for:
- **120b / 120c (June S120abc)**, beyond what their keyed builds record: those builds stop on a code error at the first
  bar where a position stays open, so their trades after it, and the holding rules they would apply, are unobserved
  (the classes match everything before it: A, item 15).

Legitimate routes: lease the protected build, or purchase the source outright (terms:
source delivered on purchase, lease delivers a protected build only)
[forwardtest/terms.md:26-43]. No protected build in this archive has been opened,
decompiled or modified. The keyed strategy builds were run in the Strategy Analyzer
with the reader's key (the 2026-11-17 audit also ran them with an invalid key as a control), and only their exported trade lists and the Analyzer's readback of
their parameter panels were recorded (§0); for the keyed indicators, also their own CSV logs and chart screenshots taken without the label line. On 2026-11-26, 11-27, 11-28, 11-29 and 11-30 the keyed Enhanced 1 and 132 also ran on the Playback connection; from those runs the archive keeps the orders and executions on the Playback accounts, the setup notes, logs of the replay clock, and the market-data counts and bars logged by a separate strategy that places no orders.

## 6. The optimized versions (2026-11-29 to 2026-12-02)

Sections 1 to 5 are about key-free classes with the author's or the keyed builds' own settings. Versions of them with other default settings, chosen by back-tests and labeled as such, are in two folders; neither replaces a class named above:

- [`optimized/`](optimized/README.md): 21 replicas of the license-key builds studied in the Strategy Analyzer like the author's classes (`Strategy<n>Optimized`), and in [`optimized/tick-and-replay/`](optimized/tick-and-replay/) those of 121 A, B and C (a year of ticks) and 132 (Market Replay days), studied outside it; with the study behind them.
- [`optimized-originals/`](optimized-originals/README.md): 204 of the author's 205 open-source classes (`<Class>Optimized`; `<Class>OptimizedEachTick` for 21 that act inside the bar), with [BOOK.md](optimized-originals/BOOK.md) (capacity), [DECISIONS.md](optimized-originals/DECISIONS.md) and the [independent reviews](optimized-originals/reviews/README.md).

To run them at larger sizes:

- [`order-worker/`](order-worker/README.md): an add-on that carries the positions of running strategies, multiplied, to another account and works the orders over minutes (simulated accounts; tried in Playback only), with the plan of a run of several weeks on a simulated account ([SIMULATED_RUN.md](order-worker/SIMULATED_RUN.md)).

[CATALOGUE.md](CATALOGUE.md) lists every class with its figures. To compile one: the class file into `bin\Custom\Strategies`, the indicator files its entry names into `bin\Custom\Indicators`.
