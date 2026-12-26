"""Host-owned Phase 1 design history, dispatch accounting and one-use validation."""
from __future__ import annotations

import argparse
import ast
from collections import Counter
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re

import numpy as np

from . import context, data, datasets, lucid_bridge, registry, stats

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


def _key(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("Expected a mechanism name")
    return registry.normalize_mechanism_key(re.sub(r"[-_]+", " ", value))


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
    with context.development_only(pass1_only=pass1_only):
        market = datasets.verified_train_hashes()
        layers = datasets.verified_context_hashes(dev_train=True)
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


def _check_reopening(digest: str | None, design: dict, overlaps: dict) -> None:
    if not overlaps and digest is None:
        return
    if not overlaps or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("Overlapping design requires verified changed-premise evidence")
    raw = _read(_state() / "inputs/phase1_reopen" / f"{digest}.json")
    evidence = json.loads(raw)
    if (hashlib.sha256(raw).hexdigest() != digest
            or not all(isinstance(evidence.get(k), str) and evidence.pop(k).strip() for k in ("reason", "evidence"))
            or evidence != {**design, "previous": overlaps}):
        raise ValueError("Unverified changed-premise evidence")


def claim(pack_dir: str | Path, mechanism: str, params: dict, *, unscored: bool = False) -> str:
    pack = Path(pack_dir)
    if (not isinstance(params, dict) or set(params) - {"inputs", "components", "reopen_sha256"}
            or not all(isinstance(params.get(k), list) and params[k] for k in ("inputs", "components"))
            or not all(isinstance(k, str) and k.strip() for k in params["inputs"])):
        raise ValueError("Expected nonempty inputs and components")
    design = dict(mechanism=_key(mechanism), components=sorted(set(map(_key, params["components"]))),
                  inputs=sorted(set(params["inputs"])))
    keys = {design["mechanism"], *design["components"]}
    data_digest = verify_inputs(design["inputs"], pass1_only=True)
    with registry.Phase1Registry().admit_discovery(keys), _frontier()._locked() as (rows, append):
        inventory = _inventory(rows)
        if not inventory:
            raise ValueError("Seed the verified frontier before claiming work")
        if pack.name in inventory or any(r.get("pack") == pack.name for r in rows):
            raise ValueError("Pack already claimed")
        overlaps = {}
        for name, item in inventory.items():
            if keys.intersection({item["mechanism"], _key(name), _key(item["code"])}):
                if item["status"] != "CLOSED":
                    raise ValueError(f"Overlapping incomplete pack: {name}")
                overlaps[name] = item["head"]
        for row in rows:
            if row["event"] != "CLAIM" or not keys.intersection({row["mechanism"], *row["components"]}):
                continue
            last = _latest(rows, row["pack"])
            if last["event"] not in ("PASS1_DONE", "VALIDATED", "REJECTED"):
                raise ValueError("Overlapping active claim")
            overlaps[row["pack"]] = last["ledger"]["head"]
        _check_reopening(params.get("reopen_sha256"), design, overlaps)
        start = clean_discovery_snapshot(pack)
        claim_id = registry.params_digest([pack.name, design, rows[-1]["entry_hash"]])
        append(event="CLAIM", pack=pack.name, claim_id=claim_id, ledger=start, unscored=unscored,
               pass1_data=data_digest, reopen_sha256=params.get("reopen_sha256"), **design)
        return claim_id


def _latest(rows: list[dict], pack: str) -> dict:
    for row in reversed(rows):
        if row.get("pack") == pack:
            return row
    raise ValueError(f"No claim for {pack}")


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
            append(event="REJECTED", ledger=end, outcomes=dict(outcomes), **ref)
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
            ref["receipt_sha256"] = hashlib.sha256(receipt).hexdigest()
        append(event="PASS1_DONE" if last["event"] == "CLAIM" else "VALIDATED",
               ledger=end, outcomes=dict(outcomes), **ref)


def screen(pack_dir: str | Path) -> str:
    """Pin the request immediately before the host-selected, confined first-pass replay."""
    pack = Path(pack_dir)
    _check_pack(pack)
    request = json.loads(_read(pack / "reports/FREEZE.json"))
    if set(request) != _REQUEST_FIELDS or request["settings"] != {} or request["kill_rule"] != "all_dev_gates":
        raise ValueError("Invalid frozen evaluation settings")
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
        registry.check_prior_trials(registry.MNQ_FAMILY, last["ledger"]["prior_trials"])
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
                      **{k: original[k] for k in ("pack", "claim_id", "mechanism", "inputs", "pass1_data")}}
        path = pack / "FREEZE_TRANSITION.json"
        with path.open("x", encoding="utf-8") as stream:
            json.dump(transition, stream, sort_keys=True, allow_nan=False)
            stream.flush()
            os.fsync(stream.fileno())
        append(event="FROZEN", pack=pack.name, claim_id=last["claim_id"], freeze_sha256=_sha(path), ledger=end)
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


def consume(pack_dir: str | Path) -> str:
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
        append(event="CONSUMED", pack=pack.name, claim_id=last["claim_id"], ledger=last["ledger"],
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


def main() -> None:
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("seed").add_argument("roots", type=Path, nargs="+")
    commands.add_parser("status")
    for name in ("claim", "finish", "screen", "freeze", "consume"):
        sub = commands.add_parser(name)
        sub.add_argument("pack", type=Path)
        if name == "claim":
            sub.add_argument("--mechanism", required=True)
            sub.add_argument("--params-json", required=True, type=json.loads)
            sub.add_argument("--unscored", action="store_true")
        if name == "finish":
            sub.add_argument("--claim-id", required=True)
            sub.add_argument("--exit-code", required=True, type=int)
    args = cli.parse_args()
    if args.command == "seed":
        print(json.dumps(seed(args.roots), sort_keys=True))
    elif args.command == "status":
        print(json.dumps(status(), sort_keys=True))
    elif args.command == "claim":
        print(claim(args.pack, args.mechanism, args.params_json, unscored=args.unscored))
    elif args.command == "finish":
        finish(args.pack, args.claim_id, args.exit_code)
    elif args.command == "freeze":
        freeze(args.pack)
    elif args.command == "screen":
        print(screen(args.pack))
    else:
        print(consume(args.pack))


if __name__ == "__main__":
    main()
