# ATS strategies archive

A complete, searchable, offline copy of the [Automated Trading Strategies](https://automatedtradingstrategies.substack.com) Substack: every post, comment thread and podcast, every NinjaTrader strategy file the posts link to, the author's forward-test site [atsforwardtest.com](https://atsforwardtest.com) with its members' area, a catalog that ties strategy numbers to posts, files and forward-test results and says which files need a license key, and a retrieval index (RAG) over all of it.

> **Private archive.** Most of this is paid subscriber content and the publisher's copyright. It is here for the subscriber's own use. Keep the repository private and do not redistribute it.

## Agent Operating System, Local Skills & Continuous Integration

- **[`AGENTS.md`](AGENTS.md)** (`CLAUDE.md` is a relative symlink to `AGENTS.md`): canonical repository contract covering engineering discipline, deployment authority, live-vs-research firewalls, archive rules, and local-before-hosted continuous integration.
- **Repository-local skills (`.agents/skills/`, projected via relative symlinks in `.claude/skills/`):**
  - [`feature-spec`](.agents/skills/feature-spec/SKILL.md) — evidence-first, minimum-complete planning and GitHub issue filing.
  - [`plan-review`](.agents/skills/plan-review/SKILL.md) — read-only adversarial adjudication with balanced inventories and anti-churn convergence.
  - [`dev-cycle`](.agents/skills/dev-cycle/SKILL.md) — single-worktree, single-pull-request delivery with full documentation updates and green hosted `main` verification.
  - [`research-harness`](.agents/skills/research-harness/SKILL.md) — operational guide for [`research-harness/`](research-harness/README.md) (`sandbox.sh`, Gates A–D parity, trial ledgers).
  - [`market-data-hub`](.agents/skills/market-data-hub/SKILL.md) — canonical read-only consumer workflow for `/mnt/data/market-data/local/` (`research-harness/configs/datasets.json`, 3-way split firewall, and hub compaction/staging).
  - [`strategy-research`](.agents/skills/strategy-research/SKILL.md) — 100% strategy-alpha discovery on the physical Pass 1 slice, with frozen validation through 2023, locking verified winners (`REGISTRATION.md` + `REGISTRATION.sha256`) for the lead's private exam.
  - [`strategy-portfolio`](.agents/skills/strategy-portfolio/SKILL.md) — lead-only `2024–2026-07-31` private unseen exam (`harness.private_exam`), independent reproduction, downstream portfolio/staggering/sizing optimization, candidate-specific NinjaTrader 8 parity (Gates A–D), sealed holdout veto, and live monitoring/shelving.
  - [`continuous-research`](.agents/skills/continuous-research/SKILL.md) — continuous scheduling and Slot 11 Forensic operating loop under the owner-controlled mission and pivot lock.
- **Local and hosted continuous integration:** Run `bash scripts/ci_local.sh --scope auto` (or `--scope all`) locally before every push; hosted GitHub Actions ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) runs the same contract validator ([`scripts/check_agent_contracts.py`](scripts/check_agent_contracts.py)) and path-scoped parallel test suites.

## Generic Strategy Research & Optimization Harness (`research-harness/`)

**Active Phase-1 exclusive focus, alpha-first research architecture, & standing deployment authority (`2026-12-25`).** Active strategy research is locked exclusively to **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (beating `FastEval50K v48 + FastFunded50K v9`), prioritizing **trading-strategy alpha** (`strategy-research` on the physically separated `2019–2021` MNQ slice, with one frozen continuation through 2023, freezing winners via `REGISTRATION.sha256` for the lead's private `2024–2026-07-31` unseen exam in `strategy-portfolio`, keeping fleet staggering and payout-policy tuning strictly secondary downstream). Launch new Stage-1 research workers via `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM"` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, up to `2` simultaneous orthogonal research agents; `--runner claude` / `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; one serialized sweep slot `HARNESS_SWEEP_SLOTS=1`; Slot `11` reserved for off-hours Forensic). Pre-staged Phase 2 (`boxcar`, `combined`, `mffu`) and Phase 3 (standalone `MES`, `MGC`) infrastructure stays dormant in code ready for instant owner-directed switching; Phase 4 remains locked. Under `AGENTS.md` standing deployment authority (`2026-12-24`), verified engine/execution-speed/logging/reliability upgrades preserving bit-exact identical trading signals and financial risk auto-deploy after dev-cycle, review, and clean CI during verified-flat CME breaks, while objectively better verified trading strategies, sleeves, sizing rules, or fleet/payout policies auto-deploy during flat CME breaks strictly after clearing all statistical/forward, stress, exact-zero-ruin, candidate-specific Gates A–D parity, independent two-model-family review, clean CI, and staged rollout gates. Research sandboxes (`sandbox.sh`) retain zero deployment authority and the Phase-1 holdout veto stays sealed (`registry.unlock_holdout`).

The [Phase 1 workflow](research-harness/PLAYBOOK.md#appendix-active-phase-1-worker-launch-workflow) binds each new design to one host claim. Discovery ends in 2021 and uses a cutoff-specific paper index. After host screening, a frozen shortlist with positive chronological gain on both feeds can enter one validation through 2023. The lead pins the registration and development receipt, freezes batch membership and independently verifies development results and measured costs before opening the private exam. Measured pricing requires a checksum-verified archive staged outside the checkout. Individual and frozen-batch grades stay in the private registry.

New discovery launches use `--pipeline-version v3_recursive`. The [Pass 1 scout](research-harness/PLAYBOOK.md#pass-1-screening) checks preregistered arms using shared signal components and preserves rejected arms in the selection history. Near misses get a diagnostic report. The [host yield review](research-harness/README.md#host-yield-review) compares groups of 20 completed designs by development admissions per 100 worker-hours, including time spent on failed attempts. Only discovery evidence ranks families. Private exam results stay on the host and no research efficiency decision changes a trading approval.

Phase 1 packs can change native stops, targets, exits or risk without losing the original fill and sizing rules. The [execution guide](research-harness/PLAYBOOK.md#native-execution-and-account-roles) explains the four evaluation and funded account combinations, daily fill limits and checks for opposing positions across accounts. A single registered arm needs verified two-sided development evidence. Registration and scoring require the frozen harness revision and the bars and context used for the passing exam. The result remains retrospective.

[Additional market context](research-harness/README.md#staging-additional-context) includes minute volatility observations and daily breadth, credit, duration and volatility measures. Daily observations wait until the following cash session. Discovery stops in 2021 and both later copies of these additions stop in 2023.

[Deployment cost validation](research-harness/PLAYBOOK.md#deployment-cost-validation) uses separate broker-simulation and real-money receipts. Daily reporting queues a registered replay only for a fresh, qualified snapshot. Pricing combines simultaneous evaluation and funded orders before choosing a measured size tier. No live trading or automatic size increase occurs in the harness.

A standalone, instrument-agnostic research, optimization, and execution-parity harness for developing and testing trading strategies — **futures today, equities ready** — lives at top-level [`research-harness/`](research-harness/README.md).

- **[`research-harness/PLAYBOOK.md`](research-harness/PLAYBOOK.md):** Complete end-to-end instruction set (three-way firewall, Phases 0–5, execution gates A–D, instrument and exchange-calendar onboarding, futures vs. equities rules, statistical safeguards, and the active Phase-1 worker launch workflow) for creating, verifying, optimizing, and promoting any strategy.
- [Research harness quick start](research-harness/README.md) covers the approved prop firms, isolated development feeds, worker commands and [opening-range template](research-harness/packs/example_orb/strategy.py).
- **[`research-harness/packs/mnq_fast50k/`](research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md):** First verified production strategy pack (`FastEval50K v48` + `FastFunded50K v9` on `MNQ`, bit-exact C# and live NinjaTrader 8.1.9.1 parity, `36,431` hash-chained trials).

<!-- fast50k-bots:start -->
## Multi-Firm Prop Trading Suite (`FastEval50K` / `FastFunded50K` / MFFU / Fleet v2)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — exact prop firm → account phase → NinjaTrader 8 strategy class, C# namespace, state folder, SHA-256 hash, parameter overrides, and Fleet v2 alias mapping (enforcing strict anti-mixup isolation).

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet Aliases |
|---|---|---|---|---|
| **LucidPro $50K** (Tradovate, `chi1`) | [`FastEval50K v46`](FastEval50K-FastFunded50K/FastEval50K/v46/FastEval50K.cs) (FROZEN) → [`v48`](FastEval50K-FastFunded50K/FastEval50K/v48/FastEval50K.cs) (active live) → [`v49`](FastEval50K-FastFunded50K/FastEval50K/v49/FastEval50K.cs) (verified, post-holiday) | [`FastFunded50K v10`](FastEval50K-FastFunded50K/FastFunded50K/v10/FastFunded50K.cs) (Preset 11) | 40 | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime $50K** (Rithmic, FREE Boxcar VPS `chi2`) | [`FastEval50K v49`](FastEval50K-FastFunded50K/FastEval50K/v49/FastEval50K.cs) | [`FastFunded50K v10`](FastEval50K-FastFunded50K/FastFunded50K/v10/FastFunded50K.cs) (Preset 11) | 40 | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro $50K** *(pending ToS OK, `chi5`)* | [`FastEval50K v49`](FastEval50K-FastFunded50K/FastEval50K/v49/FastEval50K.cs) | [`FastFunded50K v10`](FastEval50K-FastFunded50K/FastFunded50K/v10/FastFunded50K.cs) (Preset 11) | 40 | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD $50K** (Tradovate, `chi4`) | [`FastEval50K_MFFU v3`](FastEval50K-FastFunded50K/FastEval50K_MFFU/v3/FastEval50K_MFFU.cs) (30% cons cap `875`/`650`) | [`FastFunded50K_MFFU v3`](FastEval50K-FastFunded50K/FastFunded50K_MFFU/v3/FastFunded50K_MFFU.cs) (Preset 21 + Tier-1 news blackout) | 30 | `mffu_e*` / `mffu_f*` |

Everything (all strategies including frozen `v46`/`v7`, live active `v48`, archived `v9`, verified `v49`/`v10` + MFFU `v3` reliability builds, continuous-improvement telemetry suite `tools/impl_telemetry/`, Fleet v2 multi-firm monitoring in `tools/impl_fleet/`, Eval → Funded promotion kit `tools/impl_promote/`, frozen Monday `v46` single-account tools, reviews, log, and state) lives in [`FastEval50K-FastFunded50K/`](FastEval50K-FastFunded50K/README.md); offline research, optimization, and bit-exact C# parity for this suite run as the `packs/mnq_fast50k/` pack inside the top-level generic [`research-harness/`](research-harness/README.md) (with [`V1_DECISION_REPORT.md`](research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md)). Start with [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md), [`FastEval50K-FastFunded50K/README.md`](FastEval50K-FastFunded50K/README.md), [`research-harness/PLAYBOOK.md`](research-harness/PLAYBOOK.md), and [`FastEval50K-FastFunded50K/STATE.md`](FastEval50K-FastFunded50K/STATE.md). Production suite mirroring targets the three private repositories (`ats-strategies`, `ninja-bot`, `orderflox-strategies`) via reviewed pull requests; check each repository's `PROP_FIRM_STRATEGY_MAP.md` and `fleet_eval.py` for per-repo sync state.
<!-- fast50k-bots:end -->

<!-- per-future-optimization:start -->
## Best strategies for each future, and the $50 million basket

- **[Ranking of every strategy for each future, with all statistics](PER-FUTURE-RANKINGS.md)**
- **[The basket to trade, the capital for each strategy, and how far to trust the numbers](PER-FUTURE-RESULTS.md)**

55 open-source strategy versions of the three repositories (ATS, NinjaBot, OrderFlox) were tested on 18 futures. On six of them a strategy passed, and on four (MNQ, ES, MES and NQ) at least one of them can trade a contract within the study's volume limit.

**The basket for $50 million:** **4 ES** with [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1Optimized_ES_S0.cs), **6 MES** with [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs), **11 MNQ** with [OrderFlox VBreak2](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2_MNQ_S0.cs) and **3 NQ** with [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs). In the back-test it made $321,837 a year with a Sharpe ratio of 2.66 and a largest drawdown of $69,472, using $956,682 (1.9% of the pool). With the estimated price impact of its own orders it made $290,300 a year with 2.40. The basket page says how to set the number of contracts in each file and how far to trust these numbers.

**The three best strategies for prop-firm accounts:** 1. [VORB on MNQ](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORB_MNQ_S0.cs), 2. [VORB Optimized on MNQ](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs), 3. [Momentum on MNQ](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentum_MNQ_S0.cs) (for research only: it lost money before 2024) ([all figures](PER-FUTURE-RESULTS.md#the-three-best-strategies-for-prop-firm-accounts)). Get each firm's written approval before you pay.

The basket does not always use a future's number one: on ES and MNQ another strategy that passed fits the others better.

| Future | First in the ranking (file with the settings) | Passed the tests? | Score | Sharpe, all years | Sharpe since 2024 | Net a year | Largest drawdown | Second (result, score) | Third (result, score) |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| **MNQ** Micro E-mini Nasdaq-100 | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs) | **yes**, one setting | 2.40 | 2.19 | 2.60 | $5,964 | $1,857 | OrderFlox VORB (passed, 2.38) | OrderFlox VBreak2 (passed, 2.16) |
| **ZN** 10-Year T-Note | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/ZN/Strategy4EnhancedOptimized_ZN.cs) | no, don't trade it | -0.48 | -0.53 | -0.43 | -$1,109 | $9,947 | ATS Strategy 159 Optimized (failed, -0.60) | ATS Strategy 4455 Optimized (failed, -0.70) |
| **ZF** 5-Year T-Note | [ATS Strategy 134 Optimized](independent-strategies/per-future/ZF/Strategy134Optimized_ZF.cs) | no, don't trade it | 0.28 | 0.14 | 0.42 | $106 | $1,704 | ATS Strategy 4 Enhanced Optimized (failed, -0.37) | ATS Strategy 223 (published rules) (failed, -0.63) |
| **ZT** 2-Year T-Note | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/ZT/Strategy101v2Optimized_ZT.cs) | no, don't trade it | -0.05 | 0.13 | -0.24 | $86 | $1,491 | ATS Strategy 4 Enhanced Optimized (failed, -0.05) | ATS Strategy 4455 Optimized (failed, -0.09) |
| **ES** E-mini S&P 500 | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlowOptimized_ES.cs) | **yes**, one setting | 1.46 | 1.00 | 1.92 | $8,385 | $15,232 | OrderFlox VORB Optimized (passed, 1.41) | ATS Strategy 2 Enhanced Optimized (passed, 1.40) |
| **MES** Micro E-mini S&P 500 | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs) | **yes**, one setting | 1.33 | 0.92 | 1.75 | $792 | $1,682 | OrderFlox VBreak2 Optimized (passed, 1.18) | OrderFlox VBreak1 Optimized (passed, 1.13) |
| **TN** Ultra 10-Year T-Note | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/TN/OpenPressureFlow_TN.cs) | no, don't trade it | 0.11 | 0.16 | 0.06 | $232 | $4,165 | ATS Strategy 4 Enhanced Optimized (failed, 0.06) | ATS Strategy 134 Optimized (failed, -0.11) |
| **FGBL** Euro-Bund | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/FGBL/OpenImpulseOptimized_FGBL.cs) | no, don't trade it | 0.45 | 0.07 | 0.83 | $170 | $5,030 | ATS Strategy 101v2 Optimized (failed, 0.40) | ATS Strategy 134 Optimized (failed, 0.05) |
| **CL** Crude Oil (WTI) | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlow_CL.cs) | yes, but the size limit is 0 | 0.78 | 0.75 | 0.81 | $4,562 | $5,214 | ATS Strategy 182 (published rules) (passed, size limit 0, 0.44) | ATS Strategy 134 Optimized (passed, size limit 0, 0.39) |
| **FGBM** Euro-Bobl | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/FGBM/Strategy101v2Optimized_FGBM.cs) | no, don't trade it | -0.43 | -0.56 | -0.29 | -$1,155 | $12,092 | ATS Strategy 134 Optimized (failed, -0.78) | ATS Strategy 159 Optimized (failed, -0.85) |
| **NQ** E-mini Nasdaq-100 | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs) | **yes**, one setting | 2.39 | 2.39 | 2.39 | $72,190 | $22,901 | OrderFlox VORB Optimized (passed, 2.35) | OrderFlox PressureFlow (passed, size limit 0, 2.19) |
| **UB** Ultra T-Bond | [ATS Strategy 223 (published rules)](independent-strategies/per-future/UB/Strategy223WednesdayShort_UB.cs) | no, don't trade it | -0.31 | -0.32 | -0.30 | -$1,264 | $18,380 | OrderFlox PressureFlow (failed, -0.35) | ATS Strategy 101v2 Optimized (failed, -0.41) |
| **FGBS** Euro-Schatz | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/FGBS/Strategy101v2Optimized_FGBS.cs) | no, don't trade it | -0.10 | -0.17 | -0.03 | -$104 | $2,044 | ATS Strategy 1 Enhanced Optimized (failed, -0.85) | ATS Strategy 185 (published rules) (failed, -0.87) |
| **ZB** 30-Year T-Bond | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/ZB/Strategy4EnhancedOptimized_ZB.cs) | no, don't trade it | -0.11 | -0.26 | 0.04 | -$1,030 | $17,100 | OrderFlox PressureFlow (failed, -0.39) | ATS Strategy 134 Optimized (failed, -0.67) |
| **FESX** Euro Stoxx 50 | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/FESX/OpenPressureFlow_FESX_S0.cs) | no, don't trade it | 0.69 | -0.02 | 1.39 | -$43 | $11,058 | ATS Strategy 185 (published rules) (failed, 0.43) | ATS Strategy 134 Optimized (failed, 0.42) |
| **ZQ** 30-Day Fed Funds | [ATS Strategy 112 Optimized](independent-strategies/per-future/ZQ/Strategy112Optimized_ZQ.cs) | no, don't trade it | -0.89 | -1.18 | -0.60 | -$127 | $1,078 | NinjaBot Range Optimized (failed, -2.35) | ATS Strategy 101v2 Optimized (failed, -2.92) |
| **NG** Natural Gas | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenPressureFlow_NG.cs) | yes, but the size limit is 0 | 0.84 | 0.60 | 1.07 | $5,467 | $14,201 | ATS Strategy 115 Optimized (passed, size limit 0, 0.43) | ATS Strategy 134 Optimized (passed, size limit 0, 0.28) |
| **ZC** Corn | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/ZC/Strategy101v2Optimized_ZC.cs) | no, don't trade it | -0.45 | -0.87 | -0.03 | -$1,071 | $8,539 | NinjaBot Impulse Optimized (failed, -0.69) | ATS Strategy 4455 Optimized (failed, -0.77) |

The table is for one contract, in US dollars after modeled fees and slippage: back-tests from 1 May 2019 to 8 December 2026 with settings chosen on the same years, so expect less in real trading. Score = average of the Sharpe ratio over all years and since 2024.
<!-- per-future-optimization:end -->

## Start here

| I want to… | Go to |
|---|---|
| find a strategy by number | [`strategies/README.md`](strategies/README.md), one page per strategy: its posts, its files, where it is mentioned later |
| read the posts | [`content/README.md`](content/README.md), one folder per post, grouped by section |
| get the NinjaTrader files | [`downloads/README.md`](downloads/README.md), every linked file, with the source code unpacked next to each zip, each labelled open source or license-key build |
| know which files need my license key | [`strategies/license-keys.md`](strategies/license-keys.md): every protected build, what it contains and why it is marked |
| see how each strategy does in the forward test | [`forwardtest/README.md`](forwardtest/README.md): every deployment on atsforwardtest.com (simulated, on live data), best first, with what this archive holds for each |
| see every open-source strategy: the replicas of the license-key builds, the author's own open-source classes, and their optimized versions | [`independent-strategies/CATALOGUE.md`](independent-strategies/CATALOGUE.md): every open-source strategy class, with its name, versions, figures and description; the author's own classes have one page for each strategy number under [`independent-strategies/catalogue/`](independent-strategies/catalogue/README.md) |
| search or ask a question | `uv run ats search "…"` / `uv run ats ask "…"` (below) |
| let Claude Code use the archive | open this folder in Claude Code; the `ats-archive` MCP server in [`.mcp.json`](.mcp.json) gives it `search`, `read` and `strategy` tools |

## What is in it

Counts as of the last sync (2026-12-10 UTC); `uv run ats verify` prints the current ones.

| | |
|---|---|
| Posts and pages | **422**: Strategy Descriptions 127, ATS Research 109, The Mudder Report 96, newsletter 83, podcast 5, standalone pages 2 (January 2021 to December 2026) |
| Read in full | 416. Six are previews only (see [Known gaps](#known-gaps)) |
| Comment threads | 88 threads, 300 comments |
| Images | 2,123, stored next to the post that uses them; 1,134 screenshots with readable text are OCR'd so their contents are searchable |
| Audio and video | 10 files, with Substack's transcripts for the 5 podcast episodes |
| Linked files | 228 of 231 Google Drive / Sheets / Slides links downloaded: strategy zips, exports, spreadsheets (as `.xlsx` plus one `.csv` per tab), PDFs |
| Strategy source | 745 NinjaScript `.cs` files unpacked from the zips (347 distinct) |
| Strategy catalog | 254 strategy numbers (268 counting variants such as 83c or 101v2): 119 introduced in posts, 135 known only from the forward test; 111 with NinjaScript files |
| Code labels | of the downloads, 137 are open source, 19 are protected builds that need your license key, 1 is source code that asks for one, 3 are compiled builds whose posts don't say; 68 hold no code (sheets, PDFs) |
| Forward test | atsforwardtest.com as saved on 2026-12-10 (UTC): the members' table of 284 deployments of 192 strategy numbers, 81 strategy pages, 36 selection-model pages (including retained earlier pages), the research lab, FAQ and terms |

### Layout

```
strategies/           catalog: README.md (the index) + strategy-<n>.md per strategy + license-keys.md
forwardtest/          atsforwardtest.com: README.md (overview), book.csv (every deployment), strategies.csv,
                      members.md (research lab), strategy/<slug>.md, model/<slug>.md
independent-strategies/
                      open-source NinjaTrader classes written here. CATALOGUE.md: every strategy, its versions,
                      figures and description; catalogue/: one page per strategy number for the author's own
                      open-source classes; <class>.cs + .md: the replicas of the license-key builds;
                      optimized/: their optimized versions and the study behind them (tick-and-replay/:
                      121 A, B, C and 132, studied outside the Strategy Analyzer);
                      optimized-originals/: the optimized versions of the author's own open-source classes
                      (README.md, BOOK.md: capacity, DECISIONS.md, reviews/); order-worker/: an add-on
                      that works the orders of running strategies over minutes; replay/RESULTS.md:
                      the record of every comparison with the license-key builds
content/<section>/<date>-<slug>/
    index.md          the post (front matter: title, date, url, audience, strategies, downloads…)
    comments.md       the comment thread, if any
    images/           every image in the post, original resolution
    media/            audio/video and transcripts
downloads/gdrive/<name>__<id>/     the file as downloaded; zips also unpacked to src/
downloads/gsheet/<name>__<id>/     .xlsx plus sheets/<tab>.csv
data/raw/             the API payloads and saved pages everything above is generated from
data/manual/          strategy-files.json: links a post states in words ("Strategy3v2 = Strategy 00"), edited by hand
data/manifests/       what was fetched, from where, sizes and hashes; what failed and why
data/ocr/             text recognised in images
rag/index/ats.db      the search index (SQLite: full text + embeddings)
rag/eval/             question set and scores used to tune retrieval
src/ats/              the tool that built all of this
```

Links inside posts are rewritten to the local copies: a link to another post opens that post's `index.md`, a Google Drive link opens the downloaded file (the original address is kept as the link title).

## Search and ask

Setup once: `uv sync` (Python 3.11+, [uv](https://docs.astral.sh/uv/)). `search` runs completely locally on the committed index; `ask` sends retrieved passages externally to Claude and requires explicit user authorization under `AGENTS.md`.

```bash
uv run ats search "which strategies trade crude oil"
uv run ats search "stop loss" --strategy 83c            # only passages tagged with a strategy
uv run ats search "SetProfitTarget" --kind code         # only source code
uv run ats search "turtle soup" --section ats-research --full
uv run ats search "strategy 188 worst stretch" --section forwardtest   # only the saved forward test
uv run ats ask "How does Strategy 77c decide when to exit, and how did it do in the forward test?"
```

`search` combines keyword search (SQLite FTS5 / BM25) with semantic search (local `bge-small` embeddings), fuses the two rankings, and prints passages with `file:start-end` line citations. Passages come from posts, comments, transcripts, the catalog, strategy source code, spreadsheets and the saved forward test; text inside screenshots is included through OCR. A question that names a strategy number also brings up that strategy's own posts and files.

The embedding model ([`BAAI/bge-small-en-v1.5`](https://huggingface.co/BAAI/bge-small-en-v1.5), about 65 MB) is downloaded once, on first use, into `.cache/models/` (git-ignored; set `FASTEMBED_CACHE_PATH` to keep it elsewhere) and loaded from there afterwards, also offline. Without the model and without a connection, `search` falls back to keyword search and says so in a `note:` line.

`ask` retrieves passages the same way and sends the question plus retrieved subscriber passages externally to Claude to answer with numbered citations (requires explicit user authorization under `AGENTS.md` private-archive rules). It uses the Anthropic API when `ANTHROPIC_API_KEY` is set, otherwise the `claude` CLI you are already logged into (`--backend api|claude-code` to force one). Only the question and the retrieved passages are sent.

How well it finds things is measured, not assumed: [`rag/eval/questions.jsonl`](rag/eval/questions.jsonl) holds 121 questions (11 of them about the forward test and the license labels), each with the file and the phrase that answer it, and `uv run ats eval` scores every search mode against them (saved 2026-12-10 benchmark in [`rag/eval/results.json`](rag/eval/results.json); re-run `uv run ats eval --save` after archive edits to refresh):

| Mode | Right file first | Right file in top 5 | Answering passage first | Answering passage in top 5 | Per query |
|---|---:|---:|---:|---:|---:|
| hybrid (default) | 76 % | 93 % | 68 % | 90 % | 0.24 s |
| keywords only (`--mode bm25`) | 69 % | 85 % | 61 % | 81 % | 0.02 s |
| meaning only (`--mode dense`) | 57 % | 77 % | 50 % | 74 % | 0.16 s |
| hybrid, reranked (`--rerank`) | 70 % | 90 % | 63 % | 86 % | 4.6 s |

Adding the forward test (about 200 more documents) cost the original 110 questions one first place: the right file now comes first for 85 of them instead of 86, and within the top 5 for the same 102. Reranking with a cross-encoder made the results worse on this set and is about 20 times slower, so it is off by default. A question asking for a complete list ("which strategies trade crude oil") gets the best-matching passages, not an exhaustive list; `ask` answers from those passages only.

In Claude Code the same search is available as tools (`search`, `read`, `strategy`, `list_strategies`, `archive_overview`) through the MCP server declared in `.mcp.json`; [`CLAUDE.md`](CLAUDE.md) tells the agent how to use them.

## Known gaps

Everything the subscription can read was archived. What is missing, and why:

- **One founding-member post is a preview.** [Strategy 83c is up $18k in the Q1…](content/newsletter/2025-02-28-strategy-83c-is-up-18k-in-the-q1/index.md) is restricted to founding members; the archived subscription is a regular paid one, so only the public part (707 of about 1,529 words) is here.
- **Eleven posts were deleted by the publisher** and no copy exists anywhere: the links to them from other posts still point at Substack and are labelled as deleted. They are listed in [`data/manifests/missing-posts.json`](data/manifests/missing-posts.json).
- **Eight more deleted posts were recovered from the Internet Archive**, marked as such at the top of each. Three are complete (the original *Strategy #4*, *Optimizing Trading Strategy #1* and the original welcome post, *Welcome to Automated Trading Strategies*). Five were paid posts, so only the public preview was ever saved: Strategies #15, #16–22, #44, #77 (back-test post) and one that was re-sent and exists in full under its new address. The 12 comments on #44 are lost.
- **Three linked files could not be downloaded**: two Google Sheets that are not link-shared (they ask for a Google sign-in) and the Drive file from the deleted *Strategy #4* post, which no longer exists. See the "Not downloaded" table in [`downloads/README.md`](downloads/README.md).
- **Not archived by design**: Substack's text-to-speech audio, Substack Chat, and third-party sites the posts link to (YouTube videos, other newsletters). Compiled NinjaTrader assemblies (`.dll`) stay inside their zips and are never opened.
- **Forward test.** Detail pages cover only part of the book; every current deployment is a row in the members' table (saved, with all its measures, in [`forwardtest/book.csv`](forwardtest/book.csv)). Pages no longer linked by the site are retained with their earlier capture dates. The members' retired-strategy table is also saved, and the previous book is retained in [`data/raw/forwardtest/history/`](data/raw/forwardtest/history/). Per-purchase pages (orders and their setup guides) are not part of the site anyone can browse and are not archived.
- **Selection models.** The current members' scoreboard covers 13 models (9 weekly, 4 daily). Their pages are saved alongside 23 earlier model pages that are no longer linked, for 36 archived pages in total; their capture dates distinguish current and historical records.
- **114 current forward-tested strategy numbers have no code here**: no archived post or comment links a file for them. They are listed in [`forwardtest/README.md`](forwardtest/README.md#forward-tested-strategies-with-no-code-in-this-archive); the site's terms describe leases and purchases outside the Substack.

Seven posts exist on the site but appear in no listing (free-tier "public" versions of early strategy posts and one FAQ). They were found by following links, by probing the address patterns they use, and through the Internet Archive's index, and are marked *unlisted*. Others of that kind may exist that nothing links to.

What the publisher changes later does not shrink the archive: a post deleted after it was archived keeps its archived text and is marked *Deleted from the site*; a post taken out of the listings is marked *Unlisted*; a post moved to a tier the subscription does not include keeps its complete copy and is marked *Access changed*; a comment thread that disappears upstream is kept and marked as such.

## Keeping it current

1. In a browser where you are logged in to Substack, open the publication, open DevTools → Network, reload, and save everything as a HAR file ("Save all as HAR with content"). The HAR contains your session cookie: keep it outside the repository (`*.har` is git-ignored as a safety net) and delete it when done.
2. Download what is new, rebuild everything offline, check, commit:

```bash
uv run ats sync --har ~/Downloads/automatedtradingstrategies.substack.com.har
uv run ats forwardtest --har ~/Downloads/atsforwardtest.com.har
uv run ats build --har ~/Downloads/automatedtradingstrategies.substack.com.har --har ~/Downloads/atsforwardtest.com.har
# Proceed only if `ats build` exits 0 with `"ok": true`; inspect `git status` and stage only reviewed archive paths:
git status --short
```

For `forwardtest`, save the HAR the same way from a tab signed in to [atsforwardtest.com/members](https://atsforwardtest.com/members). Its `ats_member` cookie is only ever sent, over HTTPS, to atsforwardtest.com. The download is GET requests only, one every 1.5 seconds, members' area first: when the session has expired the site shows its sign-in page there, and the command stops without overwriting any stored raw pages (note: `forwardtest.py` still updates `data/manifests/forwardtest.json` on exit, so inspect manifest timestamps before committing after a failed session). A stored page is never replaced by a much smaller one without its tables, and pages the site drops are kept and marked. It saves the pages as served (minus the analytics script) under `data/raw/forwardtest/`; `ats catalog` (part of `build`) turns them into `forwardtest/`.

`sync` is incremental: it fetches new and changed posts, new comments, and only the images and files it does not have yet (stored images are checked against their recorded SHA-256 and fetched again when damaged; `verify` checks the hashes of everything). It stops, keeping everything stored so far, when three requests in a row get no answer at all; run it again later. Only run `--probe-hidden` when explicitly requested (it issues several hundred extra requests). `build` runs OCR on new images, re-renders the Markdown, rebuilds the catalog and the search index (passages whose text did not change keep their embeddings, so this takes seconds unless much changed), and finishes with `verify`, which checks every file against the manifests and every relative link, checks that the search index still matches the files (otherwise its line citations would be off), and scans the tree for anything from the HAR (cookie values, account id, e-mail) that must not be committed.

Each step is also a command of its own: `ats ocr`, `ats render`, `ats catalog`, `ats index`, `ats verify`, `ats eval`. `--har` can be given more than once; `verify` scans the tree for the secrets of each. `uv run pytest` runs the test-suite.

OCR needs `tesseract` on the PATH (`apt install tesseract-ocr`); without it `build` skips that step and screenshots are simply not searchable by their text.

## How it works

- **Download** (`src/ats/sync.py`): replays the logged-in session against the publication's own JSON API, the same calls the website makes, throttled to under two requests a second. The session cookie is only ever sent, over HTTPS, to the publication's host; images, Google files and Internet Archive lookups get no cookies. Reader-specific fields (read state, account ids, signed share and media tokens) are stripped before anything is written. Nothing stored is replaced by something worse: a complete post is never overwritten by a preview, a failed refresh keeps the file it was refreshing, and a re-downloaded zip replaces its folder only once the new copy is unpacked.
- **Render** (`src/ats/render.py`): `body_html` → Markdown, with embeds, polls, galleries, audio/video and footnotes converted to readable Markdown and every link localised where a local copy exists.
- **Catalog** (`src/ats/catalog.py`): the publisher's own *Strategy Links* index post is the authority for which post describes which strategy; titles, file names and zip contents fill in the rest, and [`data/manual/strategy-files.json`](data/manual/strategy-files.json) adds the links a post states only in words, each with the line that states it. Every download is labelled from text alone (its file name, the posts that link it, its unpacked source): a compiled add-on with no source is a protected build that needs the license key when its name, a linking post or its source says it is licensed. The forward test adds a page for every strategy number it runs.
- **Forward test** (`src/ats/forwardtest.py`): reads the saved pages into numbers (the members' table row by row from its `data-*` attributes, each strategy page's measures) and writes the Markdown, the two CSV tables and the overview. *Auto Strategy* rows are NinjaTrader's AI Generate numbering and are kept apart from the ATS numbers.
- **Index** (`src/ats/rag/`): Markdown-aware chunks of at most 1,900 characters for prose (source files: whole-line windows up to 3,200 characters; spreadsheets: rows under their header up to 2,600 characters) that remember their line ranges (code is cut at exact character offsets, never re-spaced), an FTS5 index weighting title, heading, text and tags 4 : 2 : 1 : 1, 384-dimension embeddings stored as float16 in the same SQLite file, reciprocal-rank fusion at query time. NinjaTrader's machine-written XML blocks are left out of the source code, and a file shipped in several zips is indexed once. Each vector is stored with a digest of the text it was made from, which is how a rebuild knows which ones it can keep.

Performance figures quoted throughout the archive are the author's back-tests and simulated forward tests unless a post says otherwise. Nothing here is financial advice.
