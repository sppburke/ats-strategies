---
name: strategy-catalogues
description: "2026-11-29 request for catalogues of the open-source strategies in both repos, kept on main; where they live, how they are generated and published, what is and is not committed, three decisions put to the user"
metadata:
  node_type: memory
  type: project
  originSessionId: 009b0163-9357-4af0-9f3b-29d56c30b290
  modified: 2026-11-29T16:52:33.630Z
---

**Request (user, 2026-11-29, verbatim):** "as part of your work, make sure you have a comprehensive catalogue of stratagies, their names, their versions, their stats, and their descriptions for ATS in the ATS repo and for Ninja in the Ninja repo. this should contain the open source strategies only. make sure that info is referenced to in the README of these repos and make sure all the info gets pushed to main"

**Done 2026-11-29 (about 10:51 CT), both on main and confirmed with `git ls-remote`:**
- ATS `independent-strategies/CATALOGUE.md`, linked from the root `README.md` ("Start here" row and "Layout"); commit `b027908` also carries `independent-strategies/optimized/` (.cs/.md/.py by the ignore rule) and the 101v2 halt correction.
- NinjaBot `/mnt/data/ninja-bot/CATALOGUE.md`, linked from the root `README.md` (section "Open-source strategies"); commit `5b4f702` carries `Open Source Strategies/` in full and of `Optimized Strategies/` the .cs/.md/.py files and the two JSON files of `tools/`.
- Both repos are private (`<owner-handle>/ats-strategies`, `<owner-handle>/ninja-bot`); push over SSH works, `gh` is logged in as another account.

**How they are made (scratchpad `opt/deliver/`, copies in each folder's `tools/`):** `catalogue_ats.py`, `catalogue_nb.py`, shared `catalogue_common.py`. Figures come from the same run folders and functions as the two optimized READMEs; `--check` compares them with the README's "In short" table. Descriptions come from `opt/catalogue/ats_desc_checked.json` / `nb_desc_checked.json` (drafted and checked by read-only Codex sessions, 93 corrections applied; `check_desc.py` checks every quoted `Name=value` against the source). `opt/catalogue/check_links.py` checks link targets; `scan_staged.py` scans staged content for secrets.

**State on 2026-12-01:** the work is finished and the loops are stopped; a rebuild is by hand now (`opt/final_rebuild.sh`, or single pages with `opt/deliver/some_pages.py`; publish with `bash opt/ats_publish.sh`). ATS catalogue: 204 classes on 100 pages, index marks weak evidence. NinjaBot: headline tables dated (cost model of 2026-11-29) with the 12-01 figures beside them; its search index `_rag` is not rebuilt since two README/CATALOGUE notes of 12-01 (`./_rag/ninja-rag build`, about 50 min on a busy machine).

**Kept current automatically (until 2026-12-01):** `install_ats.sh` rewrites the ATS catalogue after every install (decisions of the installed build: `opt/deliver/frozen/installed.json`); the detached loop `opt/ats_autopublish.sh` then runs `opt/ats_publish.sh` (checks: catalogue against README, links, `ats verify`, file kinds, secret scan; commits only `independent-strategies/CATALOGUE.md` and `independent-strategies/optimized`; plain push). Off switch: `touch <scratchpad>/opt/NO_PUBLISH`. Log: `opt/logs/autopilot/publish.log`. The NinjaBot catalogue is static (its study is finished); regenerate by hand with `catalogue_nb.py`.

**Scope I chose without asking (my interpretation):** "open source strategies" = the classes written here (ATS: 31 classes: the independent replicas, their optimized versions, indicators, research records; NinjaBot: 33 classes). The ATS author's own source releases (96 strategy numbers whose "Code" cell in `strategies/README.md` includes "open source") are linked, not catalogued.

**Not in git, and why:**
- ATS: run data under `independent-strategies/` (62.7 MB in `optimized/`), by the repo's ignore rule (commit `0d05f27`, 2026-11-24: only `.py`, `.cs`, `.md`, `LICENSE`).
- NinjaBot `Optimized Strategies/evidence/` data: 384 csv/json/txt files, 45.6 MB (largest 9.4 MB). Left out because adding it cannot be undone without rewriting history. Its README has a "What is in git" paragraph and decisions item 22 saying so; both must be reworded if the data is committed.
- NinjaBot `_rag/index.sqlite3`: tracked at 5.5 MB in HEAD (stale: it predates the two strategy folders); the rebuild that covers them is 272 MB (31,557 of 34,435 chunks are run-data csv/json), over GitHub's 100 MiB per-file block, so it must not be committed as is.

**User's answers, 2026-11-29 about 10:55 CT (AskUserQuestion, option labels verbatim):**
- ATS scope: "Full entries for the 96" (option text: a description of each of the author's 96 open-source strategies, written from its source code and checked like the others, plus the author's published figures: the author's back-tests and simulated forward tests, not runs of mine).
- NinjaBot run data: "Commit it (Recommended)" (384 files, 46 MB under `Optimized Strategies/evidence/`).
- NinjaBot index: "Skip run data, rebuild (Recommended)" (change `_rag/rag.py` to leave out the run-data files of the two evidence folders, rebuild, commit).

Related: [[strategy-optimization-phase]], [[ninja-bot-replication]], [[ask-with-options]].

**Update 2026-11-29 12:00 CT.** The three decisions are answered and done: NinjaBot run data committed (05606bf), NinjaBot search index rebuilt without run data and pushed (173a009, 20 MB), ATS scope "Full entries for the 96" (the user's choice): the author's own open-source classes (204 classes, 94 pages) are catalogued under `independent-strategies/catalogue/` with an index section in `CATALOGUE.md`; first published as 0ef094d, README pointer e2ea572. Generator `opt/deliver/catalogue_orig.py` (figures: forward-test book, the author's sheet rows from the 2026-11-17 report's `recipes.jsonl`, the back-test at code defaults, state of the optimized version); `opt/orig_autocatalogue.sh` rewrites pages every 30 min and `ats_publish.sh` now also stages `independent-strategies/catalogue` (Markdown only). Descriptions are filled in as the batches of [[strategy-optimization-phase]] are accepted (25 of 204 at 12:00). Never print the parser's free-text row location on a page: it can carry the author's simulated account labels.

