---
name: market-data-hub
description: >-
  Use whenever locating, extracting, staging, compacting, querying, or
  quarantining historical or live market data for ats-strategies from the
  canonical local market-data hub at /mnt/data/market-data/local/ while
  enforcing 3-way dev_train / private_exam / sealed_holdout firewalls,
  HARNESS_STATE manifest staging, and the 255 GiB disk floor.
---

# Shared Local Market-Data Hub Consumer (`ats-strategies`)

Canonical read-only consumer workflow for `/mnt/data/market-data/local/` (hub contract: `/mnt/data/market-data/docs/LOCAL_HUB.md`, inventory: `/mnt/data/market-data/local/CATALOG.md`). `AGENTS.md` and `.agents/skills/research-harness/SKILL.md` apply without restatement.

**Hard safety rules (non-negotiable):**
- **Never scatter market data outside `/mnt/data/market-data/local/`** (no raw bars or vendor dumps inside git checkouts or ad-hoc folders).
- **Never mutate Layer-1 raw archives**, **never delete Google Drive data** (`gdrive:market-data`), and **never read or expose `/mnt/data/market-data/.env*`** or vendor credentials.
- **Respect the `255 GiB` free-space floor on `/mnt/data`** before bulk downloads, compaction, or staging.
- **Strict 3-way firewall for `ats-strategies`:**
  - `dev_train`: `<= 2023-12-31` (visible to `--dev-train` `strategy-research` workers only via checksummed `$HARNESS_STATE/data/dev_train/`).
  - `private_exam`: `2024-01-01 .. 2026-07-31` (lead-only via `$HARNESS_STATE/data/` inside `sandbox.sh --mode=sweep --private-exam`).
  - `sealed_holdout`: `>= 2026-08-01` (physically quarantined; single-use Phase-1 veto via `registry.unlock_holdout` only).

## 1. Canonical `ats-strategies` dataset map (`/mnt/data/market-data/local/`)

All market-data source paths for `ats-strategies` resolve from `/mnt/data/market-data/local/` (configured via `MARKET_DATA_ROOT` / `MARKET_DATA_HUB` in `research-harness/src/harness/data.py` and `tbbo.py`, and declared in `research-harness/configs/datasets.json`):

| Logical dataset | Canonical hub path (`/mnt/data/market-data/local/...`) | Contents & firewall note |
|---|---|---|
| Databento CME futures (`GLBX.MDP3`) | `futures/databento/` | 16-yr 1m OHLCV (`NQ`/`ES` `2010–2026-10`, `MNQ`/`MES` `2019–2026-10`), `bbo-1m/`, `statistics/`, `depth/` (`MNQ` Jan–May `2026` TBBO), `derived/` volume-rolled parquets. Files spanning `*20261028*` and `GLBX-20261029-SPNFT74EBM/` contain holdout and are kernel-masked by `sandbox.sh`. |
| NinjaTrader 8 back-adjusted 1m | `futures/ninjatrader-1m/bars/` | 18 futures (`MNQ`, `NQ`, `MES`, `ES`, `ZN`, `ZT`, `ZF`, `ZB`, `UB`, `TN`, `ZQ`, `CL`, `NG`, `FESX`, `FGBL`, `FGBM`, `FGBS`, `ZC`). Raw files run past `2026-07-31`; extract cutoff-bounded dev slices via `harness.data.extract_nt_backadj_dev` / `extract_instrument_dev`. |
| CME 1-second trades, BBO & split 1m | `futures/cme-1s/` | 1s BBO (`bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet` for Gate D) and `DEV`/`holdout` split 1m parquets (`ohlcv_1m/*2026-08-01*` kernel-masked). |
| Causal MNQ multi-layer context | `derived/mnq-context/{dev_train,dev,holdout}/` | Physically split `daily_context.parquet`, cross-asset 1m, BBO-1m, `QQQ` signed order flow, `VXN`/`VVIX` 1m, and `2010–2018` pre-MNQ `NQ`. `holdout/` is kernel-masked by `sandbox.sh`. |
| Harness staged slices (reverse link) | `derived/ats-harness-mnq/` | Reverse link to `$HARNESS_STATE/data/` checksummed parquets (`MANIFEST.sha256`, `dev_train/MANIFEST.sha256`, `phase3/MANIFEST.sha256`) mounted read-only into confined `--worker-pack` sandboxes. |
| Macro, ThetaData & auxiliary lakes | `macro/`, `thetadata-gdrive/`, `thetadata/{bundles,staging}/`, `options/`, `equities/`, `fx/` | Point-in-time US macro/FOMC schedules, SOFR/Treasury yields, `QQQ` options Greeks, `VIX` 1m, and multi-asset archives for future owner-approved phases. |

## 2. How `ats-strategies` consumes hub data safely

1. **Inside confined research workers (`sandbox.sh --worker-pack <pack>`):** Workers NEVER read `/mnt/data/market-data/` directly (`--tmpfs /mnt/data` hides the entire hub). Workers consume ONLY checksum-verified, cutoff-bounded slices staged under `$HARNESS_STATE/data/` (`dev_train/` for `--mode=agent --dev-train`, or phase-scoped `data/` for `--mode=sweep`), loaded through `harness.data` and `harness.context`.
2. **Host-side extraction & Gate D / Gate A preparation:** Always source raw files from `/mnt/data/market-data/local/` (via `harness.data.MARKET_DATA_HUB`, `harness.tbbo`, and `research-harness/configs/datasets.json`), cut physically byte-bounded slices with `harness.data.extract_instrument_dev` / `extract_nt_backadj_dev` / `extract_mnq_dev_train`, and write SHA-256 manifests (`MANIFEST.sha256`) before admitting workers.
3. **General-mode `sandbox.sh` quarantine:** General mode masks `/mnt/data/market-data/.env*`, `/mnt/data/market-data/bundles/*/year=2026/*`, `derived/mnq-context/holdout/*`, `derived/qqq-orderflow-1m/*2026*`, `thetadata-gdrive/*/*/*/year=2026/*`, `futures/cme-1s/*/*2026-08-01*`, `futures/cme-1s/*/*20261028*`, `futures/databento/**/*20261028*`, `futures/databento/GLBX-20261029-SPNFT74EBM/*`, and (in `--mode=sweep`) `futures/ninjatrader-1m/bars/*` except `MNQ_m1.parquet` (which must still be masked via `HARNESS_QUARANTINE_FILES` for novel MNQ sleeves).
4. **Daily-partitioned hub datasets (`hub_compact.py` / `hub_stage.py`):** When onboarding any daily-partitioned dataset from `local/clean/` (or building temporary DuckDB views across new asset classes), follow `/mnt/data/market-data/docs/LOCAL_HUB.md` §§3–4:

```bash
HUB_PY=/mnt/data/market-data/.venv/bin/python
HUB_ROOT=/mnt/data/market-data

# Compact raw small-file downloads into daily sorted ZSTD Parquets under local/clean/
"$HUB_PY" "$HUB_ROOT/scripts/hub_compact.py" compact --src <raw_dir> --dest <clean_dir> --sort-by "<cols>"

# Stage zero-copy hard-linked split views + cutoff-filtered metadata + read-only DuckDB catalog
"$HUB_PY" "$HUB_ROOT/scripts/hub_stage.py" build \
  --batch ats-<wave> --manifest research-harness/configs/datasets.json --stage dev_train

# Clean up ephemeral batch workspaces immediately after the wave finishes
"$HUB_PY" "$HUB_ROOT/scripts/hub_stage.py" cleanup ats-<wave>
```

## 3. Adding new datasets to the hub (host operator only)

1. Land new vendor downloads cleanly under `/mnt/data/market-data/local/<domain>/<provider>/` in UTC with exact price/size precision (never inside `ats-strategies/`).
2. Update `/mnt/data/market-data/local/CATALOG.md` (and `inventory.json` if tracked) plus `research-harness/configs/datasets.json` with explicit `dev_train`, `private_exam`, and `sealed_holdout_from` dates.
3. If the new raw files span past `2026-07-31`, verify `research-harness/scripts/sandbox.sh` masks their post-cutoff files in general mode before running any research command.
