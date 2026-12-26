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
| NinjaTrader 8 back-adjusted 1m | `futures/ninjatrader-1m/bars/` | 18 futures (`MNQ`, `NQ`, `MES`, `ES`, `ZN`, `ZT`, `ZF`, `ZB`, `UB`, `TN`, `ZQ`, `CL`, `NG`, `FESX`, `FGBL`, `FGBM`, `FGBS`, `ZC`). Raw files run past `2026-07-31`; extract physically byte-bounded dev slices via `harness.data.extract_instrument_dev` (do NOT use `extract_nt_backadj_dev` on mixed-horizon raw files, because it reads the full Parquet into pandas before filtering). |
| CME 1-second trades, BBO & split 1m | `futures/cme-1s/` | 1s BBO (`bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet` for Gate D) and `DEV`/`holdout` split 1m parquets (`ohlcv_1m/*2026-08-01*` kernel-masked). |
| Causal MNQ multi-layer context | `derived/mnq-context/{dev_train,dev,holdout}/` | Physically split `daily_context.parquet`, cross-asset 1m, BBO-1m, `QQQ` signed order flow, `VXN`/`VVIX` 1m, and `2010–2018` pre-MNQ `NQ`. `holdout/` is kernel-masked by `sandbox.sh`. |
| Harness staged slices (reverse link) | `derived/ats-harness-mnq/` | Reverse link to `$HARNESS_STATE/data/` checksummed parquets (`MANIFEST.sha256`, `dev_train/MANIFEST.sha256`, `phase3/MANIFEST.sha256`) mounted read-only into confined `--worker-pack` sandboxes. |
| Macro, ThetaData & auxiliary lakes | `macro/`, `thetadata-gdrive/`, `thetadata/{bundles,staging}/`, `options/`, `equities/`, `fx/` | Point-in-time US macro/FOMC schedules, SOFR/Treasury yields, `QQQ` options Greeks, `VIX` 1m, and multi-asset archives for future owner-approved phases. |

## 2. How `ats-strategies` consumes hub data safely

1. **Inside confined research workers (`sandbox.sh --worker-pack <pack>`):** Workers NEVER read `/mnt/data/market-data/` directly (`--tmpfs /mnt/data` hides the entire hub). `--mode=agent --dev-train` verifies `dev_train/MANIFEST.sha256` (and optional `dev_train/context/MANIFEST.sha256`) and `--mode=sweep` verifies phase manifests and quote hashes during reservation; general/worker `quick` and `build` modes mount existing Phase-1 slices without re-hashing every file. Load slices strictly through `harness.data` and `harness.context`.
2. **Host-side extraction & Gate D / Gate A preparation:** Source raw files from `/mnt/data/market-data/local/` (via `harness.data.MARKET_DATA_HUB`, `harness.tbbo`, and `research-harness/configs/datasets.json`; `data.py` and `tbbo.py` retain explicit environment overrides and legacy fallback paths for backwards compatibility). For mixed-horizon raw files spanning past `2026-07-31`, extract physically byte-bounded slices strictly with `harness.data.extract_instrument_dev` (reserve `extract_mnq_dev_train` for cutting `<= 2023-12-31` slices from already-bounded `<= 2026-07-31` dev files), and write SHA-256 manifests (`MANIFEST.sha256`) before admitting workers.
3. **General-mode `sandbox.sh` quarantine:** General mode replaces matched files with `/dev/null`: `/mnt/data/market-data/.env*`, `/mnt/data/market-data/bundles/*/year=2026/*`, `derived/mnq-context/holdout/*`, `derived/qqq-orderflow-1m/*2026*`, `thetadata-gdrive/*/*/*/year=2026/*`, `futures/cme-1s/*/*2026-08-01*`, `futures/cme-1s/*/*20261028*`, `futures/databento/*20261028*`, `futures/databento/*/*20261028*`, `futures/databento/GLBX-20261029-SPNFT74EBM/*` (two explicit depths plus that named bundle — not recursive globbing), raw drift files, and (in `--mode=sweep`) `futures/ninjatrader-1m/bars/*` except `MNQ_m1.parquet` (which must still be masked via `HARNESS_QUARANTINE_FILES` for novel MNQ sleeves).
4. **Daily-partitioned hub datasets (`hub_compact.py` / `hub_stage.py`):** Only for daily-partitioned datasets registered under `local/clean/` (none of the 7 current futures/macro entries in `research-harness/configs/datasets.json` live under `local/clean/`; keep temporary hub batches separate from checksummed `$HARNESS_STATE/data/` staging). Register the specific daily dataset first and select it explicitly with `--datasets`:

```bash
HUB_PY=/mnt/data/market-data/.venv/bin/python
HUB_ROOT=/mnt/data/market-data

# Compact raw small-file downloads into daily sorted ZSTD Parquets under local/clean/
"$HUB_PY" "$HUB_ROOT/scripts/hub_compact.py" compact --src <raw_dir> --dest <clean_dir> --sort-by "<cols>"

# Stage zero-copy hard-linked split views + read-only DuckDB catalog for explicitly registered daily dataset(s)
"$HUB_PY" "$HUB_ROOT/scripts/hub_stage.py" build \
  --batch ats-<wave> --manifest <daily_manifest.json> --datasets <dataset_id> --stage dev_train

# Clean up ephemeral batch workspaces immediately after the wave finishes
"$HUB_PY" "$HUB_ROOT/scripts/hub_stage.py" cleanup ats-<wave>
```

## 3. Adding new datasets to the hub (host operator only)

1. Land new vendor downloads cleanly under `/mnt/data/market-data/local/<domain>/<provider>/` in UTC with exact price/size precision (never inside `ats-strategies/`).
2. Update `/mnt/data/market-data/local/CATALOG.md` (and `inventory.json` if tracked) plus `research-harness/configs/datasets.json` with explicit `dev_train`, `private_exam`, and `sealed_holdout_from` dates.
3. If the new raw files span past `2026-07-31`, verify `research-harness/scripts/sandbox.sh` masks their post-cutoff files in general mode before running any research command.
