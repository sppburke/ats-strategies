# Replay verification of the independent reimplementations vs the keyed builds

**Date:** 2026-11-23 · **Platform:** a7-max (NinjaTrader 8.1.7.2) · **Method class:** R (historical replay in the Strategy Analyzer), closing out the "N/R outstanding" status in [WORKFLOW.md §4](../WORKFLOW.md).

This directory records a like-for-like replay comparison between each open independent class in this folder and the **keyed `_LIC` build it reimplements**, run with the reader's own license key in the Strategy Analyzer. It answers one question: *do the independents reproduce the protected builds' trades?* Per-run backtest artifacts (`trades.csv`/`summary.json`/`meta.json`) are **regenerable** from the settings below and are deliberately not committed — replicable data stays out of git. The tables in this document are the authoritative record; the runner reproduces any row on demand.

## Headline

| Independent | Keyed build(s) | Result |
|---|---|---|
| **`Strategy101v2Indep`** | `Strategy101v2_LIC` | **Byte-for-byte identical** — a faithful clone. |
| **`SessionPfeMomentum`** | `Strategy3_Enhanced_LIC` (Feb) | **Partial** — reproduces 86–96 % of its own entries but ~⅓ the keyed trade count; P&L diverges. |
| | `Strategy3Enh_Enhanced_LIC` (July) | **No correspondence** — 0 shared entry-times; a different engine. |
| **`Strategy45Indep`** Mode4 | `Strategy4_Enhanced_LIC` | **Partial** — 79 % entry overlap; counts and P&L differ. |
| **`Strategy45Indep`** Mode5 | `Strategy5_Enhanced_LIC` | **Partial** — ~100 % of its entries are a subset of the keyed build's, which trades ~1.9× more. |
| (`Strategy45Indep` ModeAnd/ModeAny) | `Strategy4455_LIC` | Not run; `4455` keyed = 740 trades, low overlap with Mode4/Mode5. |

**Only `Strategy101v2Indep` is a trade-for-trade clone.** The others are *signal-core approximations* — they capture a large share of the entry signal but omit undocumented layers (volatility/regime filters for 3Enh; the June stop/target/trailing/daily controls for 4/5/4455), so trade counts and P&L diverge. This empirically confirms the (c) classification in [KEY-FREE-DEPLOYMENT.md](../../KEY-FREE-DEPLOYMENT.md) and [WORKFLOW.md §3](../WORKFLOW.md): *identical strategy numbers or "Enhanced" do not establish trade parity.*

## Method and settings

- **Instrument/window:** NQ 12-26, Minute bars, 01/01/2023 → 11/13/2026, trading hours `<Use instrument settings>`, 1 contract, commission off in the Analyzer (**before costs**), On-bar-close, 20 bars required, Standard historical fills. The keyed and independent sides of each pair used **identical** settings — the only variable is the strategy class.
- **Keyed builds** were run with the reader's key typed into the `LicenseKey` parameter; all validated (`license_value_matches=true`, fingerprint `[key-hash prefix removed]`). NinjaTrader's vendor licensing gates *live* execution, not Analyzer backtests — `_key` and `_invalid` runs are identical — so the Analyzer executes the author's real compiled logic either way. No key value is stored here; metas carry only the truncated fingerprint.
- **Fidelity measure:** SHA-256 of `trades.csv`, row counts, and the count of entry-timestamps (column 7) shared between the two sides.

### Caveats (why these are a controlled gap measurement, not the author's figures)

1. Keyed builds ran at their **default parameters** (`params={}`) and `<Use instrument settings>` hours — a controlled baseline, **not** the author's published-backtest configuration. The keyed P&L here is therefore not the author's forward-test number.
2. The June 4/5/4455 builds ship stop/target/trailing/daily controls whose shipped defaults differ from the independents (which default them OFF to match the published backtests). That difference is a likely contributor to the divergence and is itself undocumented.
3. This is a measurement that ends at this table. The keyed trade outputs were **not** fed back to tune the independents.

## Results — NQ 12-26, 2023-01-01 → 2026-11-13, instrument settings, 1 contract, before costs

### Strategy 101v2 (clone — exact)
| Run | class | trades | net | PF | Sharpe | maxDD | %win | `trades.csv` SHA-256 |
|---|---|--:|--:|--:|--:|--:|--:|---|
| `cmp_S101v2LIC_NQ30_key` | keyed `Strategy101v2_LIC` | 612 | −$9,485 | 0.89 | −0.24 | −$12,550 | 33.3 % | **=** indep |
| `indep_101v2_NQ30` | `Strategy101v2Indep` | 612 | −$9,485 | 0.89 | −0.24 | −$12,550 | 33.3 % | **=** keyed |
| `cmp_S101v2LIC_NQ90_key` | keyed `Strategy101v2_LIC` | 391 | +$9,150 | 1.20 | 0.16 | −$5,680 | 39.9 % | **=** indep |
| `cmp_S101v2Indep_NQ90` | `Strategy101v2Indep` | 391 | +$9,150 | 1.20 | 0.16 | −$5,680 | 39.9 % | **=** keyed |

`trades.csv` is **SHA-256-identical** keyed-vs-independent at both bar sizes. (Open base `Strategy101` = 612 / +$5,680 @30m and 391 / +$3,155 @90m — same entries as v2, different exits.)

### Strategy 3 Enhanced family @ NQ 30-min and 60-min
| Run | class | trades | net | PF | Sharpe | maxDD | %win |
|---|---|--:|--:|--:|--:|--:|--:|
| `cmp_S3Enh_LIC_NQ30_key2` | **keyed Strategy 3 Enhanced (Feb)** | 13,134 | +$13,075 | 1.01 | 0.02 | −$36,015 | 33.8 % |
| `cmp_S3EnhJul_LIC_NQ30_key2` | **keyed 3Enh (July)** | 997 | +$109,385 | 1.06 | 0.11 | −$97,950 | 50.9 % |
| `indep_SessionPfe_NQ30` | `SessionPfeMomentum` | 4,596 | −$11,775 | 1.00 | −0.02 | −$128,895 | 36.3 % |
| `ref_Strategy3_NQ30` | open base `Strategy3` | 9,359 | +$129,665 | 1.03 | 0.10 | −$106,365 | 38.2 % |
| `cmp_S3Enh_LIC_NQ60_key2` | **keyed Strategy 3 Enhanced (Feb)** | 7,699 | +$76,485 | 1.08 | 0.29 | −$30,270 | 35.2 % |
| `cmp_S3EnhJul_LIC_NQ60_key2` | **keyed 3Enh (July)** | 997 | −$157,875 | 0.91 | −0.15 | −$331,940 | 49.2 % |
| `indep_SessionPfe_NQ60` | `SessionPfeMomentum` | 2,824 | +$166,525 | 1.08 | 0.15 | −$105,160 | 38.5 % |
| `ref_Strategy3_NQ60` | open base `Strategy3` | 5,114 | +$107,595 | 1.03 | 0.09 | −$87,935 | 39.2 % |

### Strategy 4 / 5 / 4455 family @ NQ 15-min
| Run | class | trades | net | PF | Sharpe | maxDD | %win |
|---|---|--:|--:|--:|--:|--:|--:|
| `cmp_S4Enh_LIC_NQ15_key2` | **keyed Strategy 4 Enhanced** | 1,238 | −$30,675 | 0.83 | −0.47 | −$32,570 | 30.4 % |
| `indep_S45m4_NQ15` | `Strategy45Indep` Mode4 | 1,006 | +$141,075 | 1.13 | 0.15 | −$79,535 | 44.8 % |
| `cmp_S5Enh_LIC_NQ15_key2` | **keyed Strategy 5 Enhanced** | 3,818 | −$97,135 | 0.82 | −0.80 | −$98,985 | 30.3 % |
| `indep_S45m5_NQ15_r2` | `Strategy45Indep` Mode5 | 2,043 | −$212,985 | 0.90 | −0.34 | −$244,480 | 48.5 % |
| `cmp_S4455_LIC_NQ15_key2` | **keyed 4455** | 740 | −$16,535 | 0.84 | −0.33 | −$17,715 | 30.5 % |

### Trade-level fidelity (keyed vs independent)
| Pair | keyed tr | indep tr | SHA-256 equal | shared entry-times |
|---|--:|--:|:--:|---|
| Strategy 3 Enhanced **Feb** @30 vs SessionPfe | 13,134 | 4,596 | no | 3,948 — 86 % of indep's |
| 3Enh **July** @30 vs SessionPfe | 997 | 4,596 | no | **0** |
| Strategy 3 Enhanced **Feb** @60 vs SessionPfe | 7,699 | 2,824 | no | 2,721 — 96 % of indep's |
| 3Enh **July** @60 vs SessionPfe | 997 | 2,824 | no | **0** |
| Strategy 4 Enhanced @15 vs Mode4 | 1,238 | 1,006 | no | 796 — 79 % of indep's |
| Strategy 5 Enhanced @15 vs Mode5 | 3,818 | 2,043 | no | 2,042 — ~100 % of indep's |
| 4455 @15 vs Mode4 | 740 | 1,006 | no | 321 |
| 4455 @15 vs Mode5 | 740 | 2,043 | no | 436 |

## Interpretation

- **101v2 clones because it can:** its entries are an exact copy of the open `Strategy101.cs` and its exits are the six fully-documented v2 fixes. Nothing is left to assumption that materially binds on this data. The box `.cs` was confirmed byte-identical to this repo's copy, so the match is not a fitted build.
- **SessionPfe is a partial reproduction of the *Feb* Strategy 3 Enhanced only.** It reproduces the PFE/session-matrix entry core (86–96 % of its own entries land on keyed entries) but is far more selective — the keyed build takes ~3× the trades — and the omitted 1.3× volatility filter + regime overlay move the P&L. It has **zero** relationship to the *July* `Strategy3Enh` build. Pair it only with the Feb edition, as an approximation.
- **Strategy45Indep Mode5 nailed the Strategy 5 entry signal** (essentially all 2,043 of its entries are a subset of the keyed 3,818) but misses roughly half the keyed entries and the full June risk/exit layer. Mode4 overlaps 79 %. `4455` (740 trades) is more selective than either; its intended counterpart is the independent's ModeAnd/ModeAny, not Mode4/Mode5.

**Bottom line:** benchmark these independents against their keyed editions, not open bases — but only `Strategy101v2Indep` reproduces its keyed build trade-for-trade. `SessionPfeMomentum` and `Strategy45Indep` are honest signal-core approximations whose published-Enhanced performance is **not** their performance, exactly as their own `.md` files state.

## Reconciliation (record of two earlier wrong calls)

1. First pass benchmarked the independents against the **open bases** and called them "degraded" — wrong reference.
2. After seeing 101v2 match byte-for-byte, the claim overcorrected to "all independents ≡ keyed" — also wrong.
3. This replay settles it: **101v2 exact; the rest partial.** The repo's own audit had it right from the start.

## Operational notes (for the next replay)

- NinjaTrader shows **Announcement** popups during idle periods; they are modal and silently block the Strategy Analyzer, so every `select_strategy` fails with "strategy not in picker" — *including* known-present strategies. Dismiss the `Announcement` window (click **OK**) before a run. To tell this apart from a genuinely-absent build, re-run a known-present strategy: if it also fails, the picker is blocked.
- The batch runner (`runner.py`) skips any spec whose result folder exists **or** whose `run_id` is in its in-memory `done_this_session` set. After an errored run, deleting the folder is not enough — use a **fresh run_id** (or restart the runner).
- The keyed Strategy 3/4/5/4455 classes are separate picker entries (`Strategy3_Enhanced_LIC`, `Strategy3Enh_Enhanced_LIC`, `Strategy4_Enhanced_LIC`, `Strategy5_Enhanced_LIC`, `Strategy4455_LIC`), each with license param `LicenseKey` and no required params; authoritative names come from the 2026-11-17 audit metas.
