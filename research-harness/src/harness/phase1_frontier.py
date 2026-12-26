"""Host-owned Phase 1 design history, dispatch accounting and one-use validation."""
from __future__ import annotations

import argparse
import ast
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import numpy as np

from . import data, registry, stats
from .registry import normalize_family as _key

_GENESIS = "0" * 64
_MINIMUM = {f"{series}{i:02d}" for series, n in (("S", 46), ("F", 14)) for i in range(1, n + 1)}
_REQUEST_FIELDS = {"arms", "mode", "eval_mode", "param_grid", "settings", "kill_rule"}


def _state() -> Path:
    return Path(os.environ.get("HARNESS_STATE") or data.STATE_ROOT)


def _frontier() -> registry.Phase1Registry:
    return registry.Phase1Registry(_state() / "registry/phase1_frontier.jsonl")


def _read(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError(f"Expected a regular, unaliased file: {path}")
    return path.read_bytes()


def _sha(path: Path) -> str:
    return hashlib.sha256(_read(path)).hexdigest()


def _check_pack(pack: Path) -> None:
    if not re.fullmatch("[a-z0-9][a-z0-9_-]{0,63}", pack.name):
        raise ValueError("Invalid pack name")
    for folder in (pack, pack / "ledger", pack / "reports"):
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"Invalid pack directory: {folder}")


def _strategy_inputs(pack: Path) -> dict:
    source = _read(pack / "strategy.py")
    auxiliary = {str(path.relative_to(pack)): _sha(path) for path in pack.rglob("*")
                 if path.suffix in (".py", ".pyc", ".so") and path != pack / "strategy.py"}
    local = {"packs", *(Path(name).parts[0].split(".")[0] for name in auxiliary)}
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                raise ValueError("Frozen strategy must be self-contained")
            names = [node.module]
        else:
            continue
        if any(name.split(".")[0] in local for name in names):
            raise ValueError("Frozen strategy must be self-contained")
    return dict(strategy_sha256=hashlib.sha256(source).hexdigest(),
                auxiliary_sha256=registry.params_digest(auxiliary))


def _ledger(pack: Path) -> list[dict]:
    path = pack / "ledger/trials.jsonl"
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Invalid trial ledger path")
    if not path.exists():
        return []
    with path.open("rb") as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        if os.fstat(stream.fileno()).st_nlink != 1:
            raise ValueError("Aliased trial ledger")
        return stats._verified_rows(stream.read())


def _snapshot(rows: list[dict]) -> dict:
    if not rows:
        return dict(head=_GENESIS, terminal=0, open=0, prior_trials=0, rows=0)
    first = rows[0]
    prior = first.get("prior_trials")
    if (first.get("status") != "GENESIS" or not isinstance(prior, dict)
            or any(type(n) is not int or n < 0 for n in prior.values())
            or sum(prior.values()) != first.get("n_trials")):
        raise ValueError("Invalid trial genesis")
    pending, closed = set(), set()
    for row in rows[1:]:
        trial, status = row.get("trial_id"), row.get("status")
        if status == "PRE_REGISTERED" and trial and trial not in pending and trial not in closed:
            pending.add(trial)
        elif status in ("COMPLETED", "FAILED") and trial in pending:
            pending.remove(trial)
            closed.add(trial)
        else:
            raise ValueError("Invalid trial lifecycle")
        if row.get("n_trials") != first["n_trials"] + len(closed):
            raise ValueError("Invalid running trial count")
    return dict(head=rows[-1]["entry_hash"], terminal=len(closed), open=len(pending),
                prior_trials=first["n_trials"], rows=len(rows))


def ledger_snapshot(pack_dir: str | Path) -> dict:
    return _snapshot(_ledger(Path(pack_dir)))


def clean_discovery_snapshot(pack_dir: str | Path) -> dict:
    """Discovery mounts the whole pack, so even an old report can leak later outcomes."""
    pack = Path(pack_dir)
    _check_pack(pack)
    ledger = pack / "ledger/trials.jsonl"
    if (set(pack.iterdir()) != {pack / "reports", ledger.parent} or any((pack / "reports").iterdir())
            or any(p != ledger or not p.is_file() for p in ledger.parent.iterdir())):
        raise ValueError("Clean discovery requires an empty pack except for prior trial initialization")
    rows = _ledger(pack)
    if len(rows) > 1 or rows and set(rows[0]) != {
        "seq", "utc", "status", "n_trials", "prior_trials", "prev_hash", "entry_hash",
    }:
        raise ValueError("Clean discovery permits only a prior trial genesis")
    return _snapshot(rows)


def batch_evidence(rows, claim_id, params, data_id, revision):
    """Verify the frozen batch of registrations followed by the corresponding terminal records."""
    n = len(params)
    registered, terminal = rows[-2 * n:-n], rows[-n:]
    if len(registered) != n or {row.get("hypothesis_id") for row in registered} != set(params):
        raise ValueError("Missing registered development arms")
    evidence = {}
    for start, end in zip(registered, terminal):
        arm = start["hypothesis_id"]
        if (start["status"] != "PRE_REGISTERED" or end["status"] != "COMPLETED"
                or start["trial_id"] != end["trial_id"] or start["study_id"] != claim_id
                or start["dataset_id"] != data_id or start["git_sha"] != revision
                or registry.params_digest(start["params"]) != registry.params_digest(params[arm])):
            raise ValueError("Invalid terminal development trial")
        evidence[arm] = end["metrics"], end["verdict"] == "PASS"
    return evidence


def _continuation(rows: list[dict], start: dict, claim_id: str, scored: bool) -> tuple[dict, list[dict]]:
    if _snapshot(rows[:start["rows"]]) != start:
        raise ValueError("Trial chain does not continue the dispatch head")
    end = _snapshot(rows)
    if end["open"]:
        raise ValueError("Open trials remain")
    tail = rows[start["rows"]:]
    new = [row for row in tail if row["status"] == "PRE_REGISTERED"]
    if scored and (not new or end["terminal"] <= start["terminal"]):
        raise ValueError("Scored dispatch requires a newly registered terminal trial")
    for row in new:
        study = row.get("study_id", "")
        if study != claim_id and not study.startswith(claim_id + "-"):
            raise ValueError("New trials must use HARNESS_CLAIM_ID as study_id or prefix")
    return end, tail


def _f02(path: Path) -> list[str]:
    # The pack's work/verify_ledger.py documents one row hashed before JSON
    # coerced its integer seed keys to strings. Never execute pack code here.
    def seed_keys(value):
        if isinstance(value, dict):
            return {int(k) if k.isdigit() else k: seed_keys(v) for k, v in value.items()}
        if isinstance(value, list):
            return [seed_keys(v) for v in value]
        return value

    heads = [_GENESIS]
    lines = _read(path).splitlines()
    for i, line in enumerate(lines, 1):
        row = json.loads(line)
        digest = row.pop("hash", None)
        if (row.get("seq") != i or row.get("prev") != heads[-1]
                or (stats._hash(row) != digest and stats._hash(seed_keys(row)) != digest)):
            raise ValueError(f"Broken F02 provenance chain at row {i}")
        heads.append(digest)
    return heads


def _historical(pack: Path) -> tuple[dict, list[str]]:
    matched = re.fullmatch(r"sr_([sf]\d+)(?:_(.+))?", pack.name)
    code = matched[1].upper() if matched else pack.name
    name = matched[2] if matched and matched[2] else pack.name.removeprefix("sr_")
    path = pack / "ledger/trials.jsonl"
    if pack.is_symlink() or path.parent.is_symlink():
        raise ValueError(f"Symlinked pack or ledger: {pack}")
    if code == "F02":
        heads = _f02(path)
        ledger = dict(head=heads[-1], rows=len(heads) - 1, terminal=0, open=0, prior_trials=0,
                      format="F02_HASH_PREV", preregistration="POST_HOC", unlogged_configurations=141)
    else:
        rows = _ledger(pack)
        heads = [_GENESIS, *(r["entry_hash"] for r in rows)]
        ledger = _snapshot(rows)
        # A valid chain alone cannot establish that every historical score
        # was prospectively registered. Keep the original audit trail pinned.
        ledger.update(format="TrialLedger" if rows else "NONE", preregistration={
            "F01": "AGGREGATED_AND_RETROSPECTIVE", "F03": "MIXED", "F04": "AGGREGATED",
        }.get(code, "SEE_PACK_RECORDS"))
    files = {rel: _sha(pack / rel) for rel in (
        "RESULT.md", "HYPOTHESIS.md", "DESIGN.md", "PLAN.md", "PREREG.md",
        "ledger/FREEZE.json", "ledger/OPEN.json",
    ) if (pack / rel).is_file()}
    if ledger["open"] or code == "F11":
        status = "PARTIAL/OPEN_TRIALS"
    elif "RESULT.md" in files and (ledger["terminal"] or code == "F02"):
        status = "CLOSED"
    else:
        status = "PARTIAL"
    return dict(code=code, mechanism=_key(name), files=files, status=status, **ledger), heads


def _reconcile(copies: list[Path], previous: dict | None) -> dict:
    histories = [_historical(pack) for pack in sorted(copies)]
    entry, heads = max(histories, key=lambda item: (
        item[0]["rows"], "RESULT.md" in item[0]["files"], len(item[0]["files"])))
    # Every verified tip, including the last host pin, must occur at its exact depth.
    pins = [record for record, _ in histories]
    if previous:
        pins.append(previous)
    for pin in pins:
        if pin["rows"] >= len(heads) or heads[pin["rows"]] != pin["head"]:
            raise ValueError(f"Historical chain changed for {copies[0].name}")
    if entry["code"] in _MINIMUM and (not entry["rows"] or "RESULT.md" not in entry["files"]):
        raise ValueError(f"Missing historical trial or result evidence for {entry['code']}")
    return entry


def _inventory(rows: list[dict]) -> dict:
    inventory = {}
    for row in rows:
        if row["event"] == "SEED":
            inventory.update(row["packs"])
    return inventory


def status() -> dict:
    rows = _frontier()._rows()
    inventory = _inventory(rows)
    for row in rows:
        if "pack" in row:
            entry = inventory.setdefault(row["pack"], {})
            entry.update({key: value for key, value in row.items()
                          if key not in ("seq", "entry_hash", "prev_hash", "event", "pack")})
            entry["status"] = row["event"]
    return inventory


def seed(roots: list[Path]) -> dict:
    """Reconcile sr_* across historical worktrees, appending only changed evidence."""
    frontier = _frontier()
    with frontier._locked() as (rows, append):
        previous = _inventory(rows)
        copies = {}
        for root in roots:
            if not Path(root).is_dir():
                raise ValueError(f"Missing pack root: {root}")
            for pack in sorted(Path(root).glob("sr_*")):
                if pack.is_dir():
                    copies.setdefault(pack.name, []).append(pack)
        changes, seen = {}, set()
        owners = {item["code"]: name for name, item in previous.items()}
        for name, paths in copies.items():
            entry = _reconcile(paths, previous.get(name))
            code = entry["code"]
            if owners.setdefault(code, name) != name:
                raise ValueError(f"Duplicate historical identifier: {code}")
            seen.add(code)
            if entry != previous.get(name):
                changes[name] = entry
        if missing := _MINIMUM.difference(seen):
            raise ValueError(f"Incomplete historical inventory: {sorted(missing)}")
        if not rows:
            append(event="GENESIS", phase=frontier.name)
        if changes:
            append(event="SEED", packs=changes)
        return {**previous, **changes}


def verify_inputs(inputs: list[str], *, pass1_only: bool) -> str:
    """Check observed values on the same aligned grids that strategy callbacks receive."""
    from . import context, datasets

    with context.development_only(pass1_only=pass1_only):
        market = datasets.verified_train_hashes()
        layers = datasets.verified_context_hashes(dev_train=True)
        if not layers:
            raise ValueError("Missing active context manifest")
        for loader in (data.load_unadj_train, data.load_nt_backadj_train):
            grid = loader()
            start = np.searchsorted(grid.dates, "2020-01-01" if pass1_only else "2022-01-01")
            daily = None
            for name in inputs:
                if name in data.OHLCV:
                    values = getattr(grid, name[0].upper())[start:]
                elif "." in name:
                    layer, col = name.split(".", 1)
                    if layer == "pre_nq" and col in data.OHLCV and "nq_pre2019_ohlcv_1m.parquet" in layers:
                        pre = context.load_pre2019_nq_grid()
                        values = getattr(pre, col[0].upper())[np.searchsorted(pre.dates, "2011-01-01"):]
                    elif layer in context.MINUTE_CONTEXT_SPECS and context.MINUTE_CONTEXT_SPECS[layer][0] in layers:
                        values = context.load_minute_context(grid, layer, [col])[col][start:]
                    else:
                        raise ValueError(f"Unverified context input {name}")
                else:
                    if daily is None and "daily_context.parquet" in layers:
                        daily = context.load_daily_context(grid)
                    if daily is None or name not in daily:
                        raise ValueError(f"Missing verified input {name}")
                    values = daily[name].to_numpy(dtype=float, na_value=np.nan)[start:]
                if not np.isfinite(values).any():
                    raise ValueError(f"No finite observations for {name} in active pass")
    return registry.params_digest([market, layers])


_VERSION = "v3_recursive"
_SOURCES = ("academic_paper", "failure_autopsy", "component_synthesis", "orthogonal_exploration", "prior_followup")
_WASTE = {"blocked_missing_spec", "blocked_infra", "timeout_wallclock", "duplicate_claim"}
_FAILURES = _WASTE | {
    "failed_nq_durability", "failed_clock_invariance", "failed_base_ev", "failed_chronology",
    "failed_base_ruin", "failed_stress_ruin", "failed_delay", "failed_plateau", "failed_hedging",
}
_ACTIONS = ("preflight_guard", "pass1_prior_rule", "shared_harness_unlock", "targeted_paper_query")
_COHORT = 20


class _AdmissionRefusal(ValueError):
    """Stable launcher status for a duplicate, malformed design or governance refusal."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _identity(pack, mechanism, params, pipeline_version, mechanism_family, idea_source, design_id):
    try:
        family = _key(mechanism_family or mechanism)
        mechanism = _key(mechanism)
    except ValueError as exc:
        raise _AdmissionRefusal(48, str(exc)) from exc
    if idea_source not in _SOURCES or not pipeline_version.strip():
        raise _AdmissionRefusal(48, "Invalid idea source or pipeline version")
    if design_id is None:
        design_id = registry.params_digest([pack, mechanism, params])
    if not design_id.strip():
        raise _AdmissionRefusal(48, "Empty design identity")
    return dict(pipeline_version=pipeline_version, mechanism_family=family,
                idea_source=idea_source, design_id=design_id)


def _history(rows):
    """Fold claims and their continuations once. A missing launcher footer is unmeasured time."""
    designs, attempts = {}, {}
    for row in rows:
        event = row["event"]
        if event == "ATTEMPT":
            key = row["attempt_id"]
            if attempts.get(key, {}).get("event") == event:
                raise _AdmissionRefusal(47, "Duplicate attempt")
            origin = attempts.get(key, row)
            attempts[key] = {**row, "dispatch_seq": row.get("dispatch_seq", origin["seq"]),
                             "unscored": origin.get("unscored", False)}
        elif event == "CLAIM":
            claim = row["claim_id"]
            designs[claim] = dict(
                pack=row["pack"], claim_id=claim, design_id=row.get("design_id", claim),
                pipeline_version=row.get("pipeline_version", "legacy"),
                mechanism_family=row.get("mechanism_family", row["mechanism"]), idea_source=row.get("idea_source"),
                unscored=row.get("unscored", False), completed=None, survivor=False, admitted=False,
                full={}, failures=[], receipt_sha256=None, exam=None,
            )
        if event in ("CLAIM", "CONSUMED"):
            d = designs[row["claim_id"]]
            key = row.get("attempt_id") or row["entry_hash"]
            attempts[key] = dict(event=event, seq=row["seq"], dispatch_seq=row["seq"], attempt_id=key,
                                 design_id=d["design_id"], pipeline_version=d["pipeline_version"],
                                 mechanism_family=d["mechanism_family"], validation=event == "CONSUMED",
                                 wall_seconds=None, token_count=None, failure_code=None, unscored=d["unscored"])
        elif event in ("PASS1_DONE", "FROZEN", "REJECTED", "VALIDATED", "INTERRUPTED"):
            d = designs[row["claim_id"]]
            if event == "INTERRUPTED":
                continue
            if event == "VALIDATED":
                d.update(admitted=True, receipt_sha256=row["receipt_sha256"])
            elif not d["unscored"] and not row.get("awaiting_screen") and "rejection_sha256" not in row:
                if d["completed"] is None:
                    d["completed"] = row["seq"]
                if event == "FROZEN":
                    d["survivor"] = True
                for key in ("full", "failures", "autopsy_sha256"):
                    if key in row:
                        d[key] = row[key]
    return list(designs.values()), list(attempts.values())


def _completed(designs):
    by_id = {}
    for d in sorted((x for x in designs if x["completed"] is not None), key=lambda x: x["completed"]):
        by_id.setdefault(d["design_id"], d)
    return list(by_id.values())


def _attribute_exams(designs):
    if not any(d["admitted"] for d in designs):
        return
    from .private_exam import examination_outcomes

    exams = examination_outcomes()
    seen = set()
    priority = {"PASS": 0, "FAIL": 0, "ABORTED": 1, "PENDING": 2}
    candidates = [d for d in _completed(designs) if d["admitted"] and d["pack"] in exams]
    for d in sorted(candidates, key=lambda x: priority[exams[x["pack"]]["status"]]):
        exam = exams[d["pack"]]
        if exam["receipt_sha256"] != d["receipt_sha256"]:
            raise ValueError("Exam does not match admitted receipt")
        pin = exam["registration_sha256"]
        if pin not in seen:
            d.update(exam=exam["status"], registration_sha256=pin)
            seen.add(pin)


def _failures(completed, attempts, *, since=0, until=math.inf):
    # Include operational attempts between designs, including the time since the last completion.
    floor = max(since, completed[-_COHORT - 1]["completed"] if len(completed) > _COHORT else 0)
    events = [(d["completed"], code) for d in completed[-_COHORT:] if floor < d["completed"] <= until
              for code in set(d["failures"]) if code in _FAILURES]
    events.extend((a["dispatch_seq"], a["failure_code"]) for a in attempts
                  if not a["validation"] and a["failure_code"] in _WASTE and floor < a["dispatch_seq"] <= until)
    return Counter(code for _, code in sorted(events))


def _mutations(rows, append):
    pending, disposed = {}, {}
    for row in rows:
        if row["event"] == "FORCED_MUTATION_REQUIRED":
            pending[row["entry_hash"]] = row["cause"]
        elif row["event"] == "FORCED_MUTATION_DISPOSED":
            disposed[pending.pop(row["requirement"])] = row["seq"]
    designs, attempts = _history(rows)
    completed = _completed(designs)
    for cause, count in sorted(_failures(completed, attempts).items()):
        if count < 5 or cause in pending.values():
            continue
        recent = _failures(completed, attempts, since=disposed.get(cause, 0))[cause]
        if recent >= 5:
            requirement = append(event="FORCED_MUTATION_REQUIRED", cause=cause, count=recent,
                                 window=[d["design_id"] for d in completed[-_COHORT:]])
            pending[requirement["entry_hash"]] = cause
    return pending


def dispose_mutation(requirement: str, action: str, evidence: str) -> None:
    if action not in _ACTIONS or not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Mutation disposition requires a concrete action and evidence")
    with _frontier()._locked() as (rows, append):
        if requirement not in _mutations(rows, append):
            raise ValueError("Unknown or already disposed requirement")
        append(event="FORCED_MUTATION_DISPOSED", requirement=requirement, action=action, evidence=evidence)


def record_attempt(pack_dir, attempt_id, exit_code, wall_seconds, *, token_count=None, failure_code=None,
                   mechanism=None, params=None, pipeline_version=_VERSION, mechanism_family=None,
                   idea_source="orthogonal_exploration", design_id=None, validation=False, dispatch_index=None,
                   unscored=False):
    """Launcher EXIT receipt. Claim identity always wins over mutable caller defaults."""
    if (not attempt_id or failure_code is not None and failure_code not in _WASTE
            or wall_seconds is not None and (type(wall_seconds) not in (int, float)
                                             or not math.isfinite(wall_seconds) or wall_seconds < 0)
            or token_count is not None and (type(token_count) is not int or token_count < 0)):
        raise ValueError("Invalid attempt measurement")
    name = Path(pack_dir).name
    with _frontier()._locked() as (rows, append):
        if not rows:
            append(event="GENESIS", phase=_frontier().name)
        matches = [r for r in rows if r.get("attempt_id") == attempt_id]
        if any(r["event"] == "ATTEMPT" for r in matches):
            raise _AdmissionRefusal(47, "Duplicate attempt")
        claim = next((r for r in rows if r["event"] == "CLAIM" and r["pack"] == name), None)
        if matches and (not claim or matches[0]["claim_id"] != claim["claim_id"]):
            raise ValueError("Attempt belongs to another claim")
        if claim and (matches or validation):
            identity = dict(pipeline_version=claim.get("pipeline_version", "legacy"),
                            mechanism_family=claim.get("mechanism_family", claim["mechanism"]),
                            idea_source=claim.get("idea_source"), design_id=claim.get("design_id", claim["claim_id"]))
            validation = not matches or matches[0]["event"] == "CONSUMED"
            unscored = claim.get("unscored", False)
        else:
            try:
                identity = _identity(name, mechanism or name, params, pipeline_version, mechanism_family,
                                     idea_source, design_id)
            except _AdmissionRefusal:
                if not exit_code:
                    raise
                # Bad metadata can prevent a claim, never the receipt for its rejected dispatch.
                identity = _identity(name, name, params, pipeline_version.strip() or _VERSION, None,
                                     idea_source if idea_source in _SOURCES else "orthogonal_exploration", None)
        if exit_code and exit_code != 49 and not failure_code:
            failure_code = "timeout_wallclock" if exit_code in (124, 137, 143) else (
                {47: "duplicate_claim", 48: "blocked_missing_spec"}.get(exit_code, "blocked_infra"))
        if dispatch_index is not None and not 0 <= dispatch_index <= len(rows):
            raise ValueError("Invalid frontier position at dispatch")
        dispatch = (max(0.5, dispatch_index - 0.5) if dispatch_index is not None else
                    matches[0]["seq"] if matches else len(rows))
        append(event="ATTEMPT", attempt_id=attempt_id, dispatch_pack=name, exit_code=exit_code,
               dispatch_seq=dispatch, unscored=unscored,
               failure_code=failure_code, wall_seconds=None if wall_seconds is None else float(wall_seconds),
               token_count=token_count, validation=validation, **identity)
        _mutations(rows, append)
        if matches and not validation and not exit_code:
            done = _completed(_history(rows)[0])
            return any(d["pack"] == name for d in done[_COHORT - 1::_COHORT])
        return False


def _families(designs):
    grouped = {}
    for d in designs:
        if not d["unscored"]:
            grouped.setdefault(d["mechanism_family"], []).append(d)
    result = {}
    for name, group in grouped.items():
        done = _completed(group)
        winners = []
        for d in done:
            if d["full"]:
                best = min(d["full"].items(), key=lambda pair: (
                    -pair[1]["base_gain"], pair[1]["excess_cells"], pair[0]))
                winners.append(best[1])
        near = sum(a["near_miss"] for a in winners)
        survivors = sum(d["survivor"] for d in done)
        exams = Counter(d["exam"] for d in done)
        score = None
        if winners:
            n = len(winners)
            score = (3.0 * (near / n)
                     + sum(a["base_ruins"] == 0 for a in winners) / n
                     + (1 - min(1, sum(a["excess_cells"] for a in winners) / n / 84)))
        state = "OPEN"
        if exams["FAIL"] >= 2 and not exams["PASS"]:
            state = "META_OVERFIT_FROZEN"
        elif len(done) >= 12 and not survivors and not near:
            state = "COOLED"
        result[name] = dict(completed_pass1=len(done), survivors=survivors, near_misses=near,
                            full_verified=len(winners), score=score, state=state,
                            exam_passes=exams["PASS"], exam_failures=exams["FAIL"],
                            academic_paper=any(d["idea_source"] == "academic_paper" for d in group))
    return result


def recommend_allocation(n_slots: int) -> list[str]:
    if type(n_slots) is not int or n_slots < 1:
        raise ValueError("Expected positive slot count")
    phase = registry.Phase1Registry()
    with phase._admission_lock():
        state = phase._compute_state(phase._rows())
        designs, _ = _history(_frontier()._rows())
        _attribute_exams(designs)
        families = _families(designs)
        eligible = []
        for name, family in families.items():
            try:
                registry._check_open_families(state, [name])
            except ValueError:
                continue
            if family["state"] == "OPEN":
                eligible.append(name)
    ranked = sorted((name for name in eligible if families[name]["score"] is not None),
                    key=lambda k: (-families[k]["score"], families[k]["completed_pass1"], k))
    wild = sorted((name for name in eligible if families[name]["score"] is None or families[name]["academic_paper"]),
                  key=lambda k: (families[k]["completed_pass1"], k))
    reserve = max(1, math.ceil(n_slots / 5))
    # Reserve wildcard capacity first, preferring unranked families to avoid consuming a ranked pick.
    unranked = [name for name in wild if families[name]["score"] is None]
    reserved = (unranked + [name for name in reversed(ranked) if name in wild])[:reserve]
    picks = [name for name in ranked if name not in reserved][:n_slots - reserve]
    picks += ["UNASSIGNED"] * (n_slots - reserve - len(picks))
    picks += [name for name in wild if name in reserved]
    return picks + ["UNASSIGNED"] * (n_slots - len(picks))


def _admit_family(rows, append, family, keys, unlock_cooled, changed_premise, unlock_frozen):
    if _mutations(rows, append):
        raise _AdmissionRefusal(49, "FORCED_MUTATION_REQUIRED")
    designs, _ = _history(rows)
    _attribute_exams(designs)
    families = _families(designs)
    blocked = {name for name in keys | {family} if families.get(name, {}).get("state", "OPEN") != "OPEN"}
    state = families.get(family, {}).get("state")
    if blocked - {family}:
        raise _AdmissionRefusal(49, "A component family is unavailable")
    if state == "META_OVERFIT_FROZEN":
        if unlock_cooled or changed_premise or not re.fullmatch("[0-9a-f]{64}", unlock_frozen or ""):
            raise _AdmissionRefusal(49, "META_OVERFIT_FROZEN requires a structural autopsy")
        path = _state() / "registry/private_exam/phase1_reopen" / f"{unlock_frozen}.json"
        try:
            raw = _read(path)
            artifact = json.loads(raw)
        except (OSError, ValueError):
            raise _AdmissionRefusal(49, "Missing or invalid structural autopsy") from None
        if (hashlib.sha256(raw).hexdigest() != unlock_frozen or not isinstance(artifact, dict)
                or artifact.get("mechanism_family") != family
                or not all(isinstance(artifact.get(k), str) and artifact[k].strip()
                           for k in ("structural_autopsy", "evidence"))
                or path.with_suffix(".used").exists()):
            raise _AdmissionRefusal(49, "Invalid or reused structural autopsy")
        return path
    elif state == "COOLED":
        if not unlock_cooled or not (changed_premise or "").strip() or unlock_frozen:
            raise _AdmissionRefusal(49, "COOLED requires --unlock-cooled and a changed premise")
    elif unlock_cooled or changed_premise or unlock_frozen:
        raise _AdmissionRefusal(49, "Unlock does not match family state")


def _ratio(n, denominator):
    return n / denominator if denominator else None


def _metrics(done, attempts):
    measured = [a for a in attempts if a["wall_seconds"] is not None]
    tokens = [a["token_count"] for a in attempts if a["token_count"] is not None]
    elapsed = math.fsum(a["wall_seconds"] for a in measured)
    wasted = math.fsum(a["wall_seconds"] for a in measured if a["failure_code"] in _WASTE)
    waste_codes = Counter(a["failure_code"] for a in attempts if a["failure_code"] in _WASTE)
    exams = Counter(d["exam"] for d in done)
    finalized = exams["PASS"] + exams["FAIL"]
    admissions = sum(d["admitted"] for d in done)
    result = dict(completed_pass1=len(done), attempts=len(attempts), wall_seconds=elapsed if measured else None,
                  token_count=sum(tokens) if tokens else None, measured_wall_coverage=_ratio(len(measured), len(attempts)),
                  measured_token_coverage=_ratio(len(tokens), len(attempts)), wasted_attempts=dict(waste_codes),
                  wasted_attempt_share=_ratio(waste_codes.total(), len(attempts)), wasted_time_share=_ratio(wasted, elapsed),
                  pending_exams=exams["PENDING"], aborted_exams=exams["ABORTED"],
                  pending_exam_coverage=_ratio(exams["PENDING"], admissions), finalized_unique_examinations=finalized,
                  finalized_unique_passes=exams["PASS"], exam_retention=_ratio(exams["PASS"], finalized))
    for key, value in (("pass1_survivors", sum(d["survivor"] for d in done)), ("dev_admissions", admissions),
                       ("exam_passes", exams["PASS"])):
        result[key] = value
        result[key + "_per_100_designs"] = _ratio(value * 100, len(done))
        result[key + "_per_100_worker_hours"] = _ratio(value * 360000, elapsed)
        result[key + "_per_10m_tokens"] = _ratio(value * 10000000, sum(tokens))
    return result


def _verdict(current, previous):
    if not previous or any(c["completed_pass1"] != _COHORT or c["measured_wall_coverage"] != 1
                           or not c["wall_seconds"] or c["finalized_unique_examinations"] < 2
                           for c in (current, previous)):
        return "INSUFFICIENT_EVIDENCE"
    metric = "dev_admissions_per_100_worker_hours"
    if (current[metric] > previous[metric] and current["exam_retention"] >= previous["exam_retention"]
            and Decimal(str(current["wasted_time_share"])) - Decimal(str(previous["wasted_time_share"])) < Decimal("0.05")):
        return "KEEP"
    return "REVERT_RECOMMENDED"


def _follows_design(attempt):
    # Governance refusals are unsuccessful dispatches even though they are not wasted compute.
    return not attempt.get("exit_code") and not attempt["failure_code"]


def _scorecard(rows):
    designs, attempts = _history(rows)
    _attribute_exams(designs)
    done = _completed(designs)
    scored = [a for a in attempts if not a["unscored"]]
    cohorts = []
    previous = None
    for version in dict.fromkeys(a["pipeline_version"] for a in scored):
        group = [d for d in done if d["pipeline_version"] == version]
        assigned = {d["design_id"]: i // _COHORT for i, d in enumerate(group)}
        buckets = defaultdict(list)
        endings = [d["completed"] for d in group[_COHORT - 1::_COHORT]]
        for attempt in scored:
            if attempt["pipeline_version"] != version:
                continue
            index = bisect_right(endings, attempt["dispatch_seq"])
            if _follows_design(attempt):
                index = assigned.get(attempt["design_id"], index)
            buckets[index].append(attempt)
        baseline = previous
        for index in range(max(len(endings), max(buckets, default=-1) + 1)):
            batch = group[index * _COHORT:(index + 1) * _COHORT]
            row = dict(pipeline_version=version, cohort=index + 1, design_ids=[d["design_id"] for d in batch],
                       **_metrics(batch, buckets[index]))
            row["verdict"] = _verdict(row, baseline)
            cohorts.append(row)
            if len(batch) == _COHORT:
                previous = row
    rolling = []
    for end in range(_COHORT, len(done) + 1):
        window = done[end - _COHORT:end]
        lower = done[end - _COHORT - 1]["completed"] if end > _COHORT else 0
        upper = window[-1]["completed"]
        ids = {d["design_id"] for d in window}
        sample = [a for a in scored if (a["design_id"] in ids if _follows_design(a)
                                        else lower < a["dispatch_seq"] <= upper)]
        rolling.append(dict(through=end, failures=dict(_failures(done[:end], sample, until=upper)),
                            **_metrics(window, sample)))
    return dict(schema="research-yield/v1", frontier_head=rows[-1]["entry_hash"] if rows else _GENESIS,
                totals=_metrics(done, attempts), cohorts=cohorts, rolling=rolling, families=_families(designs),
                designs=done, attempts=attempts, active_failures=dict(_failures(done, attempts)),
                historical_inventory=len(_inventory(rows)))


def _private_dir():
    if any(os.environ.get(k) == "1" for k in ("HARNESS_DEV_TRAIN", "HARNESS_PASS1_ONLY", "HARNESS_PRIVATE_EXAM")):
        raise PermissionError("Host-only research accounting")
    folder = _state() / "registry/private_exam"
    if folder.is_symlink():
        raise ValueError("Invalid private registry")
    registry.record_private_state_root(_state())
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    return folder


def _publish(path, text):
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False, encoding="utf-8") as out:
        try:
            out.write(text)
            out.flush()
            os.fsync(out.fileno())
            os.replace(out.name, path)
        finally:
            Path(out.name).unlink(missing_ok=True)


def yield_scorecard() -> dict:
    folder = _private_dir()
    with _frontier()._locked() as (rows, _):
        card = _scorecard(rows)
        lines = ["# Research yield", "", f"Frontier `{card['frontier_head']}`", "",
                 "| Version | Cohort | Completed | Attempts | Time coverage | Admissions / 100 hours | Exam retention | Waste share by time | Verdict |",
                 "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for row in card["cohorts"]:
            values = [row[k] for k in ("pipeline_version", "cohort", "completed_pass1", "attempts",
                                        "measured_wall_coverage", "dev_admissions_per_100_worker_hours",
                                        "exam_retention", "wasted_time_share", "verdict")]
            lines.append("| " + " | ".join("—" if v is None else str(v) for v in values) + " |")
        for suffix, content in (("json", json.dumps(card, sort_keys=True, allow_nan=False)), ("md", "\n".join(lines))):
            _publish(folder / f"RESEARCH_YIELD_SCORECARD.{suffix}", content + "\n")
        return card


def retrospective(packs: Path = data.ROOT / "packs"):
    """Read one outstanding group of twenty. No strategy code or later reports are opened."""
    folder = _private_dir()
    card_path = folder / "RESEARCH_YIELD_SCORECARD.json"
    with (folder / "retrospective.lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        with _frontier()._locked() as (rows, _):
            snapshot = _read(card_path)
            card = json.loads(snapshot)
            if not rows or card["frontier_head"] != rows[-1]["entry_hash"]:
                raise ValueError("Refresh the research yield scorecard first")
            for window in card["rolling"]:
                end = window["through"]
                path = folder / f"RETROSPECTIVE_{end:06d}.json"
                if end % _COHORT == 0 and not path.exists():
                    break
            else:
                return None
            summaries = {}
            for d in card["designs"][end - _COHORT:end]:
                if d.get("autopsy_sha256"):
                    raw = _read(packs / d["pack"] / "reports/NEAR_MISS_AUTOPSY.json")
                    if hashlib.sha256(raw).hexdigest() != d["autopsy_sha256"]:
                        raise ValueError("Changed near-miss evidence")
                    summaries[d["design_id"]] = json.loads(raw)["arms"]
        db = _state() / "inputs/academic_pre2022.db"
        digest = _sha(db)
        if _read(db.with_suffix(".db.sha256")).decode().strip() != f"{digest}  {db.name}":
            raise ValueError("Unverified literature snapshot")
        failures = window["failures"]
        cause = min(failures, key=lambda k: (-failures[k], k)) if failures else None
        topic = (cause or "research validation").replace("_", " ")
        query = [sys.executable, "-B", str(data.ROOT / "scripts/query_papers_ro.py"), "--db", str(db),
                 "query", "--query", f"futures slippage {topic}", "--top-k", "8", "--json"]
        citations = json.loads(subprocess.check_output(query, timeout=30))
        review = dict(through=end, scorecard_sha256=hashlib.sha256(snapshot).hexdigest(),
                      frontier_head=card["frontier_head"], dominant_failure=cause, counts=failures,
                      autopsies=summaries, database_sha256=digest, literature=citations)
        _publish(path, json.dumps(review, allow_nan=False, sort_keys=True) + "\n")
        return review


def check_rollback(packs, supported_execution_keys):
    """Read-only compatibility check against the target reader's declared execution fields."""
    from .private_exam import examination_outcomes, verify_registration_manifest

    def check(config):
        if not set(config) <= set(supported_execution_keys):
            raise ValueError("Incompatible registered execution configuration")

    rows = _frontier()._rows()
    examination_outcomes()
    for row in rows:
        if row["event"] == "FROZEN":
            frozen = _frozen(Path(packs) / row["pack"], row, False)
            check({k: v for k, v in frozen["settings"].items() if k == "eval_risk_scale_bps"})
        if row["event"] == "VALIDATED":
            pack = Path(packs) / row["pack"]
            if _sha(pack / "DEV_ADMISSION_RECEIPT.json") != row["receipt_sha256"]:
                raise ValueError("Changed admission receipt")
            check(json.loads(_read(pack / "DEV_ADMISSION_RECEIPT.json"))["execution_config"])
            if (pack / "REGISTRATION.sha256").exists():
                verify_registration_manifest(pack)
    for row in registry.Phase1Registry()._rows():
        if row["event"] == "RESERVE":
            if registry.params_digest(row["params"]) != row["params_hash"]:
                raise ValueError("Changed reservation")
            if isinstance(row["params"], dict):
                check(row["params"].get("execution_config", {}))


def _check_reopening(digest: str | None, design: dict, overlaps: dict) -> None:
    if not overlaps and digest is None:
        return
    if not overlaps or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        raise _AdmissionRefusal(47, "Overlapping design requires verified changed-premise evidence")
    raw = _read(_state() / "inputs/phase1_reopen" / f"{digest}.json")
    evidence = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != digest
            or not all(isinstance(evidence.get(k), str) and evidence.pop(k).strip() for k in ("reason", "evidence"))
            or evidence != {**design, "previous": overlaps}):
        raise ValueError("Unverified changed-premise evidence")


def claim(pack_dir: str | Path, mechanism: str, params: dict, *, unscored: bool = False,
          pipeline_version=_VERSION, mechanism_family=None, idea_source="orthogonal_exploration", design_id=None,
          attempt_id=None, component=(), unlock_cooled=False, changed_premise=None, unlock_frozen=None) -> str:
    pack = Path(pack_dir)
    if (not isinstance(params, dict) or set(params) - {"inputs", "components", "reopen_sha256"}
            or not all(isinstance(params.get(k), list) and params[k] for k in ("inputs", "components"))
            or not all(isinstance(k, str) and k.strip() for k in params["inputs"])):
        raise _AdmissionRefusal(48, "Expected nonempty inputs and components")
    try:
        design = dict(mechanism=_key(mechanism), components=sorted(set(map(_key, params["components"]))),
                      inputs=sorted(set(params["inputs"])))
    except ValueError as exc:
        raise _AdmissionRefusal(48, str(exc)) from exc
    if component:
        # Inspect the audited public functions without loading the simulator or Numba during admission.
        module = ast.parse(_read(Path(__file__).with_name("pass1_components.py")))
        names = {fn.name for fn in module.body if isinstance(fn, ast.FunctionDef) and not fn.name.startswith("_")}
        if unknown := set(component) - names:
            raise _AdmissionRefusal(48, f"Unknown Pass-1 component: {sorted(unknown)}")
    identity = _identity(pack.name, mechanism, params, pipeline_version, mechanism_family, idea_source, design_id)
    family = identity["mechanism_family"]
    keys = {design["mechanism"], *design["components"]}
    data_digest = verify_inputs(design["inputs"], pass1_only=True)
    with registry.Phase1Registry().admit_discovery(keys | {family}), _frontier()._locked() as (rows, append):
        inventory = _inventory(rows)
        if not inventory:
            raise ValueError("Seed the verified frontier before claiming work")
        autopsy = _admit_family(rows, append, family, keys, unlock_cooled, changed_premise, unlock_frozen)
        if attempt_id and any(r.get("attempt_id") == attempt_id for r in rows):
            raise _AdmissionRefusal(47, "Duplicate attempt")
        if any(r["event"] == "CLAIM" and r.get("design_id") == identity["design_id"] for r in rows):
            raise _AdmissionRefusal(47, "Design already claimed")
        if pack.name in inventory or any(r.get("pack") == pack.name for r in rows):
            raise _AdmissionRefusal(47, "Pack already claimed")
        overlaps = {}
        for name, item in inventory.items():
            if keys.intersection({item["mechanism"], _key(name), _key(item["code"])}):
                if item["status"] != "CLOSED":
                    raise _AdmissionRefusal(47, f"Overlapping incomplete pack: {name}")
                overlaps[name] = item["head"]
        for row in rows:
            if row["event"] != "CLAIM" or not keys.intersection({row["mechanism"], *row["components"]}):
                continue
            last = _latest(rows, row["pack"])
            if last["event"] not in ("PASS1_DONE", "VALIDATED", "REJECTED"):
                raise _AdmissionRefusal(47, "Overlapping active claim")
            overlaps[row["pack"]] = last["ledger"]["head"]
        _check_reopening(params.get("reopen_sha256"), design, overlaps)
        start = clean_discovery_snapshot(pack)
        claim_id = registry.params_digest([pack.name, design, rows[-1]["entry_hash"]])
        if autopsy:
            registry.record_private_state_root(_state())
            _publish(autopsy.with_suffix(".used"), claim_id + "\n")
        append(event="CLAIM", pack=pack.name, claim_id=claim_id, ledger=start, unscored=unscored,
               pass1_data=data_digest, reopen_sha256=params.get("reopen_sha256"), **design, **identity,
               attempt_id=attempt_id, library_components=sorted(set(component)),
               changed_premise=changed_premise)
        return claim_id


def _latest(rows: list[dict], pack: str) -> dict:
    for row in reversed(rows):
        if row.get("pack") == pack:
            return row
    raise ValueError(f"No claim for {pack}")


def _screen_metrics(pack, request, screened):
    full, failures = {}, set()
    for name, (metrics, _) in screened.items():
        config = metrics.get("design", {}).get("execution_config", {})
        if config.get("eval_risk_scale_bps") != request["settings"].get("eval_risk_scale_bps"):
            raise ValueError("Screening execution scale differs from request")
        if metrics.get("full") is not None:
            from .research_lab import pass1_summary

            full[name] = pass1_summary(metrics["full"]["cells"])
        if metrics.get("failure") in _FAILURES:
            failures.add(metrics["failure"])
    result = dict(full=full, failures=sorted(failures))
    if any(a["near_miss"] for a in full.values()):
        result["autopsy_sha256"] = _sha(pack / "reports/NEAR_MISS_AUTOPSY.json")
    return result


def finish(pack_dir: str | Path, claim_id: str, exit_code: int) -> None:
    pack = Path(pack_dir)
    with _frontier()._locked() as (rows, append):
        last = _latest(rows, pack.name)
        if last["claim_id"] != claim_id or last["event"] not in ("CLAIM", "CONSUMED", "SCREEN"):
            raise ValueError("No matching active dispatch")
        ref = dict(pack=pack.name, claim_id=claim_id)
        if exit_code:
            append(event="INTERRUPTED", exit_code=exit_code, **ref)
            return
        _check_pack(pack)
        end, tail = _continuation(_ledger(pack), last["ledger"], claim_id, not last.get("unscored"))
        outcomes = Counter(str(r["verdict"]) for r in tail if r["status"] in ("COMPLETED", "FAILED"))
        if last["event"] == "SCREEN":
            original = next(r for r in rows if r.get("claim_id") == claim_id)
            request = last["request"]
            if len(tail) != 2 * len(request["param_grid"]) or set(outcomes) - {"PASS", "FAIL"}:
                raise ValueError("Invalid completed screening batch")
            revision = os.environ.get("HARNESS_CODE_VERSION") or tail[0]["git_sha"]
            screened = batch_evidence(tail, claim_id, request["param_grid"], original["pass1_data"], revision)
            if all(screened[arm][1] for arm in request["arms"]):
                raise ValueError("Successful screening must be frozen")
            append(event="REJECTED", ledger=end, outcomes=dict(outcomes), **ref,
                   **_screen_metrics(pack, request, screened))
            _mutations(rows, append)
            return
        if last["event"] == "CONSUMED":
            frozen = _frozen(pack, last, False)
            selected = {a: frozen["param_grid"][a] for a in frozen["arms"]}
            if len(tail) != 2 * len(selected):
                raise ValueError("Unexpected validation trial count")
            batch_evidence(tail, claim_id, selected, last["validation_data"], frozen["revision"])
            receipt = _read(pack / "DEV_ADMISSION_RECEIPT.json")
            if outcomes == {"FAIL": len(selected)}:
                raw = _read(pack / "reports/DEV_REJECTED.json")
                rejected = json.loads(raw)
                if (receipt or rejected["claim_id"] != claim_id or rejected["ledger"]["head"] != end["head"]
                        or rejected["param_grid"] != {} or set(rejected["selection"]) != set(selected)
                        or any(arm["passed"] is not False for arm in rejected["selection"].values())):
                    raise ValueError("Invalid completed rejection evidence")
                append(event="REJECTED", ledger=end, outcomes=dict(outcomes),
                       rejection_sha256=hashlib.sha256(raw).hexdigest(), **ref)
                return
            if not receipt.strip():
                raise ValueError("Empty admission receipt")
            if (json.loads(receipt).get("execution_config", {}).get("eval_risk_scale_bps")
                    != frozen["settings"].get("eval_risk_scale_bps")):
                raise ValueError("Admission scale differs from freeze")
            ref["receipt_sha256"] = hashlib.sha256(receipt).hexdigest()
        else:
            ref["awaiting_screen"] = (pack / "reports/FREEZE.json").exists()
            ref["failures"] = sorted({r["metrics"]["failure"] for r in tail
                                      if r.get("metrics", {}).get("failure") in _FAILURES})
        append(event="PASS1_DONE" if last["event"] == "CLAIM" else "VALIDATED",
               ledger=end, outcomes=dict(outcomes), **ref)
        _mutations(rows, append)


def screen(pack_dir: str | Path) -> str:
    """Pin the request immediately before the host-selected, confined first-pass replay."""
    pack = Path(pack_dir)
    _check_pack(pack)
    request = json.loads(_read(pack / "reports/FREEZE.json"))
    from . import fleet_sim, lucid_bridge

    settings = request.get("settings")
    if (set(request) != _REQUEST_FIELDS or not isinstance(settings, dict)
            or settings.keys() - {"eval_risk_scale_bps", "hypothesis_family"}
            or request["kill_rule"] != "all_dev_gates"):
        raise ValueError("Invalid frozen evaluation settings")
    fleet_sim.eval_scale_bps(settings.get("eval_risk_scale_bps"))
    family = settings.get("hypothesis_family", registry.MNQ_FAMILY)
    if not isinstance(family, str) or not family.strip():
        raise ValueError("Invalid hypothesis family")
    family = registry.discovery_family(family)
    arms, grid = request["arms"], request["param_grid"]
    if (request["mode"] not in ("standalone", "composite") or request["eval_mode"] not in lucid_bridge.VALID_EVAL_MODES
            or not isinstance(grid, dict) or not 1 <= len(grid) <= 4
            or not isinstance(arms, list) or not 1 <= len(arms) <= 3 or len(set(arms)) != len(arms)
            or not set(arms).issubset(grid) or not all(k.strip() and isinstance(v, dict) for k, v in grid.items())):
        raise ValueError("Invalid modes, arms or parameter grid")
    json.dumps(request, allow_nan=False)
    if (pack / "reports/PASS1.json").exists() or (pack / "FREEZE_TRANSITION.json").exists():
        raise ValueError("Stale screening or freeze evidence")
    with _frontier()._locked() as (rows, append):
        last = _latest(rows, pack.name)
        trials = _ledger(pack)
        if last["event"] != "PASS1_DONE" or _snapshot(trials) != last["ledger"]:
            raise ValueError("First pass is incomplete or its ledger changed")
        original = next(r for r in rows if r.get("claim_id") == last["claim_id"])
        if original["unscored"]:
            raise ValueError("Unscored claim cannot be frozen")
        if len(arms) == 3 and len(original["components"]) < 2:
            raise ValueError("Three frozen arms require multiple distinct components")
        if family != registry.MNQ_FAMILY and (request["mode"] != "standalone" or request["eval_mode"] != "same"
                                               or family != original.get("mechanism_family")):
            raise ValueError("Independent trial family must match its standalone claim")
        registry.check_prior_trials(family, last["ledger"]["prior_trials"])
        for row in trials:
            config = row.get("metrics", {}).get("design", {}).get("execution_config")
            if config is not None and config.get("eval_risk_scale_bps") != settings.get("eval_risk_scale_bps"):
                raise ValueError("Execution scale changed since the scout trial")
        # Selecting the winner before reporting the tested grid would defeat
        # the workbench's joint Romano-Wolf correction. Retries use the same arm.
        for row in trials[original["ledger"]["rows"]:]:
            if row["status"] == "PRE_REGISTERED":
                arm = row["hypothesis_id"]
                if arm not in grid or registry.params_digest(row["params"]) != registry.params_digest(grid[arm]):
                    raise ValueError("Screening grid must cover every tested arm and its exact parameters")
        if original["pass1_data"] != verify_inputs(original["inputs"], pass1_only=True):
            raise ValueError("Changed first-pass data")
        append(event="SCREEN", claim_id=last["claim_id"], pack=pack.name, ledger=last["ledger"],
               request=request, **_strategy_inputs(pack))
        return last["claim_id"]


def freeze(pack_dir: str | Path) -> dict:
    pack = Path(pack_dir)
    _check_pack(pack)
    with _frontier()._locked() as (rows, append):
        last = _latest(rows, pack.name)
        if last["event"] != "SCREEN":
            raise ValueError("Expected a single first-pass screening dispatch")
        original = next(r for r in rows if r.get("claim_id") == last["claim_id"])
        evidence = json.loads(_read(pack / "reports/PASS1.json"))
        deltas = evidence.pop("pass1")
        expected = {**last["request"], "strategy_sha256": last["strategy_sha256"]}
        if (registry.params_digest(evidence) != registry.params_digest(expected)
                or any(last[k] != value for k, value in _strategy_inputs(pack).items())
                or registry.params_digest(json.loads(_read(pack / "reports/FREEZE.json"))) != registry.params_digest(last["request"])
                or set(deltas) != set(evidence["arms"])):
            raise ValueError("Changed strategy, request or screening evidence")
        end, trials = _continuation(_ledger(pack), last["ledger"], last["claim_id"], True)
        if len(trials) != 2 * len(evidence["param_grid"]):
            raise ValueError("Unexpected screening trial count")
        revision = os.environ.get("HARNESS_CODE_VERSION") or trials[0]["git_sha"]
        screened = batch_evidence(trials, last["claim_id"], evidence["param_grid"], original["pass1_data"], revision)
        for arm, gains in deltas.items():
            if (set(gains) != {"unadj", "nt"}
                    or not all(type(x) in (int, float) and math.isfinite(x) and x > 0 for x in gains.values())):
                raise ValueError("Positive first-pass chronological gain required on both feeds")
            metrics, passed = screened[arm]
            if not passed or registry.params_digest(metrics["chronological_delta"]) != registry.params_digest(gains):
                raise ValueError("Missing terminal screening trial for frozen arm")
        transition = {**expected, "auxiliary_sha256": last["auxiliary_sha256"], "revision": revision,
                      "pass1": deltas, "trial_head": end["head"], "trial_count": end["terminal"],
                      **{k: original[k] for k in ("pack", "claim_id", "mechanism", "inputs", "pass1_data",
                                                  "design_id", "mechanism_family", "pipeline_version", "idea_source")
                         if k in original}}
        summary = _screen_metrics(pack, last["request"], screened)
        path = pack / "FREEZE_TRANSITION.json"
        with path.open("x", encoding="utf-8") as stream:
            json.dump(transition, stream, sort_keys=True, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        append(event="FROZEN", pack=pack.name, claim_id=last["claim_id"], freeze_sha256=_sha(path), ledger=end, **summary)
        _mutations(rows, append)
        return transition


def _frozen(pack: Path, record: dict, opening: bool) -> dict:
    _check_pack(pack)
    raw = _read(pack / "FREEZE_TRANSITION.json")
    if hashlib.sha256(raw).hexdigest() != record["freeze_sha256"]:
        raise ValueError("Changed freeze manifest")
    frozen = json.loads(raw)
    if (frozen["claim_id"] != record["claim_id"] or frozen["pack"] != pack.name
            or any(frozen[k] != value for k, value in _strategy_inputs(pack).items())):
        raise ValueError("Changed frozen strategy or claim")
    trials = _ledger(pack)
    start = record["ledger"]
    if _snapshot(trials[:start["rows"]]) != start or (opening and _snapshot(trials) != start):
        raise ValueError("Frozen trial ledger changed")
    return frozen


def consume(pack_dir: str | Path, *, attempt_id=None) -> str:
    """Spend the only validation opening under the same lock, before mounting later data."""
    pack = Path(pack_dir)
    with _frontier()._locked() as (rows, append):
        last = _latest(rows, pack.name)
        if last["event"] != "FROZEN":
            raise ValueError("No unused freeze transition")
        frozen = _frozen(pack, last, True)
        if os.environ.get("HARNESS_CODE_VERSION") and os.environ["HARNESS_CODE_VERSION"] != frozen["revision"]:
            raise ValueError("Changed frozen evaluation revision")
        validation_data = verify_inputs(frozen["inputs"], pass1_only=False)
        if attempt_id and any(r.get("attempt_id") == attempt_id for r in rows):
            raise _AdmissionRefusal(47, "Duplicate attempt")
        append(event="CONSUMED", pack=pack.name, claim_id=last["claim_id"], ledger=last["ledger"], attempt_id=attempt_id,
               freeze_sha256=last["freeze_sha256"], validation_data=validation_data)
        return last["claim_id"]


def verify_freeze(pack_dir: str | Path, *, opening: bool = False) -> dict:
    """Verify the consumed host pin without requiring write access to the frontier."""
    pack = Path(pack_dir)
    rows = _frontier()._rows()
    last = _latest(rows, pack.name)
    if last["event"] != ("CONSUMED" if opening else "VALIDATED"):
        raise ValueError("No consumed freeze for the requested validation stage")
    if last["event"] == "VALIDATED":
        if ledger_snapshot(pack) != last["ledger"]:
            raise ValueError("Validated ledger changed")
        if _sha(pack / "DEV_ADMISSION_RECEIPT.json") != last["receipt_sha256"]:
            raise ValueError("Validated receipt changed")
    pin = next(r for r in rows if r.get("pack") == pack.name and r["event"] == "CONSUMED")
    return _frozen(pack, pin, opening)


def main(argv=None) -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("seed").add_argument("roots", type=Path, nargs="+")
    commands.add_parser("status")
    commands.add_parser("scorecard")
    commands.add_parser("allocate").add_argument("--slots", type=int, required=True)
    dispose = commands.add_parser("dispose")
    dispose.add_argument("--requirement", required=True)
    dispose.add_argument("--action", choices=_ACTIONS, required=True)
    dispose.add_argument("--evidence", required=True)
    commands.add_parser("retrospective").add_argument("--packs", type=Path, default=data.ROOT / "packs")
    rollback = commands.add_parser("check-rollback")
    rollback.add_argument("--packs", type=Path, required=True)
    rollback.add_argument("--supported-execution-key", action="append", default=[])
    for name in ("claim", "finish", "screen", "freeze", "consume", "attempt"):
        sub = commands.add_parser(name)
        sub.add_argument("pack", type=Path)
        if name in ("claim", "consume", "attempt"):
            sub.add_argument("--attempt-id", required=name == "attempt")
        if name in ("claim", "attempt"):
            sub.add_argument("--mechanism", required=name == "claim")
            sub.add_argument("--params-json", required=name == "claim")
            sub.add_argument("--mechanism-family")
            sub.add_argument("--pipeline-version", default=_VERSION)
            sub.add_argument("--idea-source", default="orthogonal_exploration")
            sub.add_argument("--design-id")
            sub.add_argument("--unscored", action="store_true")
        if name == "claim":
            sub.add_argument("--component", action="append", default=[])
            sub.add_argument("--unlock-cooled", action="store_true")
            sub.add_argument("--changed-premise")
            sub.add_argument("--unlock-frozen")
        if name == "finish":
            sub.add_argument("--claim-id", required=True)
        if name in ("finish", "attempt"):
            sub.add_argument("--exit-code", required=True, type=int)
        if name == "attempt":
            sub.add_argument("--dispatch-index", type=int)
            sub.add_argument("--wall-seconds", type=float, required=True)
            sub.add_argument("--token-count", type=int)
            sub.add_argument("--validation", action="store_true")
            sub.add_argument("--failure-code", choices=sorted(_WASTE))
    options = vars(cli.parse_args(argv))
    command = options.pop("command")
    if command == "seed":
        print(json.dumps(seed(**options), sort_keys=True))
    elif command == "status":
        print(json.dumps(status(), sort_keys=True))
    elif command == "scorecard":
        yield_scorecard()
    elif command == "allocate":
        print(json.dumps(recommend_allocation(options["slots"])))
    elif command == "dispose":
        dispose_mutation(**options)
    elif command == "retrospective":
        retrospective(**options)
    elif command == "check-rollback":
        check_rollback(options["packs"], options["supported_execution_key"])
    else:
        pack = options.pop("pack")
        if command == "attempt":
            raw = options.pop("params_json")
            try:
                options["params"] = json.loads(raw) if raw else None
            except json.JSONDecodeError:
                options["params"] = raw
            if record_attempt(pack, **options):
                yield_scorecard()
                retrospective(pack.parent)
        elif command == "claim":
            try:
                print(claim(pack, params=json.loads(options.pop("params_json")), **options))
            except ValueError as exc:
                print(str(exc), file=sys.stderr)
                if isinstance(exc, _AdmissionRefusal):
                    raise SystemExit(exc.code)
                if isinstance(exc, json.JSONDecodeError):
                    raise SystemExit(48)
                raise SystemExit(1)
        elif command == "finish":
            finish(pack, **options)
        elif command == "freeze":
            freeze(pack)
        elif command == "screen":
            print(screen(pack))
        else:
            print(consume(pack, **options))


if __name__ == "__main__":
    main()
