"""Lead-only private unseen exam scorer (2024-01-01..2026-07-31) for locked strategy-research packs.

Evaluates checksum-locked candidates on standardized LucidPro $50K contractual rules
(zero fleet-staggering overrides) strictly outside --dev-train research sandboxes.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from contextlib import contextmanager
import datetime as dt
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
from typing import Any

import numpy as np

from . import data, datasets, lucid_bridge, registry, stats
from .fleet_sim import OpposingExposureError, simulate_fleet_batch
from .instruments import InstrumentSpec, load_instrument
from .optimizer import normalize_generic_events, resolve_code_version
from .signals import compute_yardstick

EXAM_WINDOW = ("2024-01-01", "2026-07-31")
EXAM_HALVES = {
    "H1": ("2024-01-01", "2025-04-15"),
    "H2": ("2025-04-16", "2026-07-31"),
}
EXAM_WARMUP_END = "2024-01-01"
EXAM_B = 2000
EXAM_FDR = 0.05
GENESIS_PREV = "0" * 64


def default_exam_ledger_path() -> Path:
    state = Path(os.environ["HARNESS_STATE"]) if os.environ.get("HARNESS_STATE") else data.STATE_ROOT
    return state / "registry" / "private_exam" / "phase1_private_exam.jsonl"


def verify_registration_manifest(pack_dir: str | Path) -> dict[str, str]:
    """Verify REGISTRATION.sha256 byte-for-byte; refuse symlinks, path escapes, or missing lock files."""
    root = Path(pack_dir)
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Invalid pack directory: {root}")
    root_real = root.resolve(strict=True)
    manifest = root / "REGISTRATION.sha256"
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError(f"Missing or invalid REGISTRATION.sha256 in {root}")
    lines = [ln for ln in manifest.read_text(encoding="utf-8").splitlines() if ln.strip()]
    if not lines:
        raise ValueError("REGISTRATION.sha256 is empty")
    verified: dict[str, str] = {}
    for line in lines:
        if "  " not in line:
            raise ValueError(f"Malformed REGISTRATION.sha256 line: {line!r}")
        expected, rel = line.split("  ", 1)
        if len(expected) != 64 or any(c not in "0123456789abcdef" for c in expected.lower()):
            raise ValueError(f"Invalid SHA-256 digest in REGISTRATION.sha256: {expected!r}")
        rel_path = Path(rel)
        if not rel or rel_path.is_absolute() or str(rel_path) != rel or ".." in rel_path.parts or rel in verified:
            raise ValueError(f"Invalid or duplicate path in REGISTRATION.sha256: {rel!r}")
        target = root / rel_path
        if target.is_symlink() or not target.is_file():
            raise ValueError(f"Missing or symlinked registered file: {rel}")
        if not target.resolve(strict=True).is_relative_to(root_real):
            raise ValueError(f"Registered file escapes pack root: {rel}")
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != expected.lower():
            raise ValueError(f"SHA-256 mismatch for registered file {rel}: expected {expected}, got {actual}")
        verified[rel] = actual
    for required in ("REGISTRATION.md", "strategy.py", "DEV_ADMISSION_RECEIPT.json"):
        if required not in verified:
            raise ValueError(f"REGISTRATION.sha256 must cover {required}")
    return verified


def load_verified_strategy(pack_dir: str | Path) -> tuple[dict[str, str], Any]:
    """Verify REGISTRATION.sha256 first, then import the verified pack_dir/strategy.py module."""
    root = Path(pack_dir)
    manifest = verify_registration_manifest(root)
    return manifest, load_strategy_bytes(root, manifest["strategy.py"])


def load_strategy_bytes(pack_dir: Path, strategy_sha256: str) -> Any:
    """Execute the checked bytes directly so a timestamp-valid .pyc cannot replace a locked strategy."""
    strat_path = pack_dir / "strategy.py"
    if strat_path.is_symlink() or not strat_path.is_file():
        raise ValueError(f"Invalid strategy file: {strat_path}")
    source = strat_path.read_bytes()
    if hashlib.sha256(source).hexdigest() != strategy_sha256:
        raise ValueError("Strategy digest mismatch")
    mod_name = f"_private_exam_{pack_dir.name}_{strategy_sha256[:12]}"
    spec = importlib.util.spec_from_file_location(mod_name, strat_path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Unable to load verified strategy module: {strat_path}")
    module = importlib.util.module_from_spec(spec)
    exec(compile(source, str(strat_path), "exec", dont_inherit=True), module.__dict__)
    if not callable(getattr(module, "generate_events", None)):
        raise ValueError(f"Verified {strat_path} must define callable generate_events(grid, instrument, params)")
    strategy = module.generate_events
    if hasattr(module, "modify_native_events"):
        if getattr(module, "MODE", None) != "composite" or not callable(module.modify_native_events):
            raise ValueError("Native modifications require a composite strategy and callable modify_native_events")
        strategy.modify_native_events = module.modify_native_events
    strategy.max_fills_per_day = getattr(module, "MAX_FILLS_PER_DAY", 0)
    strategy.fill_sleeves = getattr(module, "FILL_SLEEVES", ())
    settings = lucid_bridge.execution_config(strategy, eval_risk_scale_bps=getattr(module, "EVAL_RISK_SCALE_BPS", None))
    strategy.eval_risk_scale_bps = settings.get("eval_risk_scale_bps")
    return module


def shift_events_entry_delay(events: np.ndarray, delay_bars: int = 1) -> np.ndarray:
    """Shift decision minutes forward by delay_bars, dropping events that reach exit_m."""
    if delay_bars < 0:
        raise ValueError(f"delay_bars must be >= 0 (got {delay_bars})")
    arr = normalize_generic_events(events).copy()
    if not len(arr) or delay_bars == 0:
        return arr
    arr[:, 1] += int(delay_bars)
    return arr[arr[:, 1] < arr[:, 6]]


def shift_new_events_entry_delay(
    events: np.ndarray,
    inc_events: np.ndarray,
    delay_bars: int = 1,
) -> tuple[np.ndarray, int]:
    """Shift non-incumbent-matched entries by delay_bars while preserving exact incumbent (day, dec_m, sleeve, side) keys.

    Matches at most one candidate row per incumbent key so duplicate rows cannot evade entry delay.
    """
    if delay_bars < 0:
        raise ValueError(f"delay_bars must be >= 0 (got {delay_bars})")
    arr = normalize_generic_events(events).copy()
    if not len(arr):
        return arr, 0
    remaining = {(int(r[0]), int(r[1]), int(r[2]), int(r[3])) for r in inc_events}
    if not remaining:
        return shift_events_entry_delay(arr, delay_bars), 0
    keep = np.ones(len(arr), dtype=bool)
    n_preserved = 0
    for i in range(len(arr)):
        key = (int(arr[i, 0]), int(arr[i, 1]), int(arr[i, 2]), int(arr[i, 3]))
        if key in remaining:
            remaining.remove(key)
            n_preserved += 1
        elif delay_bars > 0:
            arr[i, 1] += int(delay_bars)
            if arr[i, 1] >= arr[i, 6]:
                keep[i] = False
    return arr[keep], n_preserved


def shift_tape_entry_delay(
    tape: tuple[np.ndarray, np.ndarray, np.ndarray, dict[int, str]],
    n_days: int,
    delay_bars: int = 1,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, dict[int, str]]:
    """Shift every event on a built Phase-1 tape forward by delay_bars for symmetric latency comparison."""
    if delay_bars < 0:
        raise ValueError(f"delay_bars must be >= 0 (got {delay_bars})")
    eo, E, inc_flag, sleeve_names = tape
    if not len(E) or delay_bars == 0:
        return eo, E, inc_flag, sleeve_names
    E_del = E.copy()
    E_del[:, 1] += float(delay_bars)
    keep = (inc_flag != 0) | (E_del[:, 1] < E_del[:, 6])
    if E_del.shape[1] == 13:
        keep &= (inc_flag == 0) | (E_del[:, 12] < 0) | (E_del[:, 1] < E_del[:, 12])
    E_k = E_del[keep]
    f_k = inc_flag[keep]
    if len(E_k):
        order = np.lexsort((E_k[:, 2], -f_k, E_k[:, 1], E_k[:, 0]))
        E_k = E_k[order]
        f_k = f_k[order]
    eo_k = np.searchsorted(E_k[:, 0], np.arange(n_days + 1)).astype(np.int64)
    return eo_k, E_k, f_k, sleeve_names


def benjamini_hochberg(p_values: Sequence[float], q: float = 0.05) -> list[dict[str, Any]]:
    """Step-up Benjamini-Hochberg false-discovery control across all registered batch entries."""
    if not (math.isfinite(q) and 0.0 < q <= 1.0):
        raise ValueError(f"q must be in (0, 1] (got {q!r})")
    m = len(p_values)
    if m == 0:
        return []
    cleaned = []
    for i, raw in enumerate(p_values):
        p = float(raw)
        if not (math.isfinite(p) and 0.0 <= p <= 1.0):
            raise ValueError(f"p_values[{i}] must be in [0, 1] (got {raw!r})")
        cleaned.append((p, i))
    order = sorted(cleaned, key=lambda item: (item[0], item[1]))
    k_max = 0
    for rank, (p, _) in enumerate(order, start=1):
        if p <= q * rank / m:
            k_max = rank
    adj_sorted = [0.0] * m
    running = 1.0
    for rank in range(m, 0, -1):
        p = order[rank - 1][0]
        running = min(running, min(1.0, p * m / rank))
        adj_sorted[rank - 1] = running
    out: list[dict[str, Any]] = [{} for _ in range(m)]
    for rank, (p, orig_idx) in enumerate(order, start=1):
        out[orig_idx] = {
            "rank": rank,
            "p_raw": p,
            "p_bh": adj_sorted[rank - 1],
            "threshold": q * rank / m,
            "passed": rank <= k_max,
        }
    return out


def _batch_scores(results: Sequence[Mapping[str, Any]], q_fdr: float = EXAM_FDR) -> dict[str, Any]:
    """Apply cross-pack batch Benjamini-Hochberg across every arm in all registered packs."""
    entries: list[tuple[str, str, dict[str, Any]]] = []
    for res in results:
        pid = str(res["pack_id"])
        for arm, arm_res in res["arms"].items():
            entries.append((pid, arm, arm_res))
    bh_inc = benjamini_hochberg([e[2]["bh_vs_inc"]["p_raw"] for e in entries], q=q_fdr)
    bh_zero = benjamini_hochberg([e[2]["bh_vs_zero"]["p_raw"] for e in entries], q=q_fdr)
    graded = []
    for idx, (pid, arm, arm_res) in enumerate(entries):
        indiv_ok = arm_res["verdict"] == "EXAM_PASS" and all(arm_res["marks"].values())
        batch_bh_ok = bh_inc[idx]["passed"] and bh_zero[idx]["passed"]
        graded.append({
            "pack_id": pid,
            "arm": arm,
            "batch_bh_vs_inc": bh_inc[idx],
            "batch_bh_vs_zero": bh_zero[idx],
            "batch_verdict": "EXAM_PASS" if (indiv_ok and batch_bh_ok) else "EXAM_FAIL",
        })
    return {
        "q_fdr": q_fdr,
        "total_arms": len(entries),
        "passing": [g for g in graded if g["batch_verdict"] == "EXAM_PASS"],
        "arms": graded,
    }


def one_sided_paired_p(cand_cash: np.ndarray, base_cash: np.ndarray) -> float:
    """Centered paired bootstrap one-sided p-value (exact, strictly positive, scale-free)."""
    diffs = (np.asarray(cand_cash, dtype=np.float64) - np.asarray(base_cash, dtype=np.float64)).mean(axis=1)
    b = len(diffs)
    if b == 0:
        return 1.0
    obs = float(diffs.mean())
    if not math.isfinite(obs) or obs <= 0.0:
        return 1.0
    centered = diffs - obs
    return float((1 + int(np.sum(centered >= obs - 1e-12))) / (b + 1))


def _chronological_cash(grid: data.BarGrid, A: np.ndarray, eo: np.ndarray, E: np.ndarray,
                        P: np.ndarray, ev: Any, policy: Any, start: str, end: str,
                        max_starts: int = 21) -> float:
    """Mean chronological fleet cash across consecutive equal-length start offsets (zero resampling)."""
    seqs = lucid_bridge._chronological_paths(grid, start, end, max_starts)
    if not len(seqs):
        return 0.0
    return float(simulate_fleet_batch(seqs, A, eo, E, P, ev, policy, check_hedging=True)[:, 0].mean())


def _require_private_exam() -> None:
    if (os.environ.get("HARNESS_PRIVATE_EXAM") != "1" or os.environ.get("HARNESS_DEV_TRAIN") == "1"
            or os.environ.get("HARNESS_PASS1_ONLY") == "1"):
        raise RuntimeError("Requires lead-only --private-exam outside --dev-train")


def _read_ledger_rows(ledger_path: Path) -> list[dict[str, Any]]:
    if not ledger_path.is_file():
        return []
    rows = []
    prev = GENESIS_PREV
    with ledger_path.open(encoding="utf-8") as source:
        for idx, line in enumerate(source, start=1):
            row = json.loads(line)
            if not line.endswith("\n") or row.get("seq") != idx or row.get("prev_hash") != prev:
                raise ValueError(f"Private exam chain broken at seq {idx}")
            expected_hash = row.pop("entry_hash", None)
            if registry.params_digest(row) != expected_hash:
                raise ValueError(f"Private exam digest mismatch at seq {idx}")
            rows.append({**row, "entry_hash": expected_hash})
            prev = expected_hash
    return rows


def verify_private_exam_chain(ledger_path: str | Path | None = None) -> str:
    """Verify hash-chain integrity of the private exam ledger and return the head hash."""
    rows = _read_ledger_rows(Path(ledger_path) if ledger_path is not None else default_exam_ledger_path())
    return rows[-1]["entry_hash"] if rows else GENESIS_PREV


def examination_outcomes() -> dict[str, dict]:
    """Host view of original discoveries. Only a complete, reproducible batch grade is final."""
    path = default_exam_ledger_path()
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("Invalid private registry path")
    if not path.exists():
        return {}
    with path.with_suffix(".lock").open("a+") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH)
        rows = _read_ledger_rows(path)
    batches, starts, discoveries, outcomes = {}, {}, {}, {}
    for row in rows:
        event = row["event"]
        if event == "EXAM_BATCH_FROZEN":
            batches[row["entry_hash"]] = row["members"]
        elif event == "EXAM_BATCH_COMPLETE":
            members = batches.pop(row["batch_id"], None)
            if not members or row["discoveries"].keys() != members.keys():
                raise ValueError("Invalid frozen exam grade")
            originals = []
            for pack, pin in sorted(members.items()):
                original = discoveries.get(row["discoveries"][pack])
                if not original or original["pack_id"] != pack or original["registration_sha256"] != pin:
                    raise ValueError("Grade does not match frozen discovery")
                originals.append(original)
            grade = _batch_scores(originals)
            if any(registry.params_digest(row[k]) != registry.params_digest(v) for k, v in grade.items()):
                raise ValueError("Private batch grade failed reproduction")
            passing = {arm["pack_id"] for arm in grade["passing"]}
            for pack in members:
                outcomes[pack]["status"] = "PASS" if pack in passing else "FAIL"
        elif event in ("EXAM_START", "EXAM_COMPLETE", "EXAM_FAILED") and row["is_reproduction"] is False:
            pack = row["pack_id"]
            pins = {key: row[key] for key in ("registration_sha256", "receipt_sha256")}
            if event == "EXAM_START":
                if pack in outcomes or not any(members.get(pack) == pins["registration_sha256"]
                                               for members in batches.values()):
                    raise ValueError("Duplicate or unfrozen original exam")
                starts[row["seq"]] = (pack, pins)
                outcomes[pack] = dict(status="PENDING", **pins)
            elif starts.pop(row["start_seq"], None) != (pack, pins):
                raise ValueError("Unmatched exam terminal record")
            elif event == "EXAM_FAILED":
                outcomes[pack]["status"] = "ABORTED"
            else:
                discoveries[row["entry_hash"]] = row
    return outcomes


@contextmanager
def _locked_exam_ledger():
    _require_private_exam()
    ledger_path = default_exam_ledger_path()
    registry.record_private_state_root(ledger_path.parents[2])
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.with_suffix(".lock").open("a+") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        rows = _read_ledger_rows(ledger_path)

        def append(event: str, **payload):
            rec = {
                "seq": len(rows) + 1,
                "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                "event": event,
                **payload,
                "prev_hash": rows[-1]["entry_hash"] if rows else GENESIS_PREV,
            }
            rec["entry_hash"] = registry.params_digest(rec)
            with ledger_path.open("a", encoding="utf-8") as out:
                out.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
                out.flush()
                os.fsync(out.fileno())
            return rec

        yield rows, append


def freeze_exam_batch(members: Mapping[str, str]) -> str:
    """Before seeing any scores, commit pack IDs and their REGISTRATION.sha256 file digests."""
    members = dict(members)
    if not members or any(not pid or Path(pid).name != pid or len(pin) != 64
                          or any(c not in "0123456789abcdef" for c in pin) for pid, pin in members.items()):
        raise ValueError("Expected pack IDs and pinned registration digests")
    with _locked_exam_ledger() as (rows, append):
        for row in rows:
            if (row["event"] == "EXAM_START" and row["pack_id"] in members
                    or row["event"] == "EXAM_BATCH_FROZEN" and members.keys() & row["members"].keys()):
                raise ValueError("Batch members must be new, unexamined packs")
        return append("EXAM_BATCH_FROZEN", members=members)["entry_hash"]


def grade_exam_batch(batch_id: str) -> dict[str, Any]:
    """Grade once from the verified discovery records for the entire precommitted batch."""
    with _locked_exam_ledger() as (rows, append):
        members = None
        completed = {}
        for row in rows:
            if row["event"] == "EXAM_BATCH_FROZEN" and row["entry_hash"] == batch_id:
                members = row["members"]
            elif row["event"] == "EXAM_BATCH_COMPLETE" and row["batch_id"] == batch_id:
                raise ValueError("Batch already graded")
            elif (members and row["event"] == "EXAM_COMPLETE" and not row["is_reproduction"]
                  and row["pack_id"] in members):
                pid = row["pack_id"]
                if members[pid] != row["registration_sha256"] or pid in completed:
                    raise ValueError(f"Invalid batch discovery record for {pid}")
                completed[pid] = row
        if not members or completed.keys() != members.keys():
            raise ValueError("Unknown or incomplete frozen exam batch")
        result = _batch_scores([completed[pid] for pid in sorted(members)])
        recorded = append("EXAM_BATCH_COMPLETE", batch_id=batch_id,
                          discoveries={pid: r["entry_hash"] for pid, r in completed.items()}, **result)
        return {**result, "batch_id": batch_id, "ledger_entry_hash": recorded["entry_hash"]}


def verify_exam_pass(pack_dir, *, registration_sha256, receipt_sha256, arms, reservation_hashes=None):
    """Return the verified host batch grade without disclosing private outcomes to a study worker."""
    pack_id = Path(pack_dir).name
    rows = _read_ledger_rows(default_exam_ledger_path())
    starts, discoveries = {}, {}
    for row in rows:
        if (row["event"] in ("EXAM_START", "EXAM_COMPLETE") and row["pack_id"] == pack_id
                and not row["is_reproduction"] and row["registration_sha256"] == registration_sha256
                and row["receipt_sha256"] == receipt_sha256):
            if row["event"] == "EXAM_START":
                starts[row["seq"]] = row
            elif row.get("start_seq") in starts:
                discoveries[row["entry_hash"]] = starts[row["start_seq"]]
        if row["event"] == "EXAM_BATCH_COMPLETE" and row["discoveries"].get(pack_id) in discoveries:
            passed = {r["arm"] for r in row["passing"] if r["pack_id"] == pack_id}
            if arms and set(arms) <= passed:
                start = discoveries[row["discoveries"][pack_id]]
                hashes = datasets.verified_exam_hashes()
                if hashes != start["dataset_hashes"] or (reservation_hashes is not None and reservation_hashes != hashes):
                    raise ValueError("Registered dataset_hashes differ from private exam inputs")
                return row["entry_hash"]
    raise ValueError("Registered arms require a matching passing private exam batch")


def run_private_exam(
    pack_dir: str | Path,
    *,
    registration_sha256: str,
    receipt_sha256: str,
    allow_reproduce: bool = False,
) -> dict[str, Any]:
    """Admit one independently reproduced development winner, then score the locked exam."""
    _require_private_exam()
    from . import research_lab

    if type(allow_reproduce) is not bool:
        raise ValueError("allow_reproduce must be a boolean")
    pack = Path(pack_dir)
    pins = {"registration_sha256": registration_sha256, "receipt_sha256": receipt_sha256}
    admission = research_lab.verify_post_freeze_measured_cost(pack, **pins)
    manifest = verify_registration_manifest(pack)
    if (hashlib.sha256((pack / "REGISTRATION.sha256").read_bytes()).hexdigest() != registration_sha256
            or manifest["DEV_ADMISSION_RECEIPT.json"] != receipt_sha256
            or manifest["strategy.py"] != admission["strategy_sha256"]):
        raise ValueError("Admission lock changed after independent reproduction")
    param_grid = admission["param_grid"]
    mode, eval_mode = admission["mode"], admission["eval_mode"]
    params_digest = registry.params_digest({
        "mode": mode, "eval_mode": eval_mode, "param_grid": param_grid, "exam_window": list(EXAM_WINDOW),
    })
    identity = {
        "pack_id": pack.name, **pins, "manifest_sha256": registry.params_digest(manifest),
        "params_digest": params_digest, "is_reproduction": allow_reproduce,
        "strategy_sha256": admission["strategy_sha256"],
        "plateau_sha256": registry.params_digest(admission["plateau_evidence"]),
        "execution_config": admission["execution_config"],
    }
    with _locked_exam_ledger() as (rows, append):
        if not any(row["event"] == "EXAM_BATCH_FROZEN" and row["members"].get(pack.name) == registration_sha256
                   for row in rows):
            raise ValueError("Registration requires matching frozen batch membership")
        prior = False
        for row in rows:
            if row["event"] == "EXAM_START" and row["pack_id"] == pack.name:
                if not allow_reproduce:
                    raise ValueError(f"Duplicate private exam refused for {pack.name}")
                if any(row.get(key) != identity[key] for key in (*pins, "params_digest", "execution_config")):
                    raise ValueError("Reproduction must use the original locked registration")
                prior = True
        if allow_reproduce and not prior:
            raise ValueError("Reproduction requires a prior private exam")
        mod = load_strategy_bytes(pack, admission["strategy_sha256"])
        if (mod.MODE != mode or mod.EVAL_MODE != eval_mode or not 1 <= len(param_grid) <= 2
                or lucid_bridge.execution_config(mod.generate_events) != admission["execution_config"]
                or any(mod.PARAM_GRID.get(arm) != params for arm, params in param_grid.items())):
            raise ValueError("Strategy does not match admitted modes and arms")
        code_version = resolve_code_version()
        dataset_hashes = datasets.verified_exam_hashes()
        start = append(
            "EXAM_START", **identity, mode=mode, eval_mode=eval_mode, exam_window=list(EXAM_WINDOW),
            measured_cost_sha256=admission["measured_cost"], code_version=code_version,
            dataset_hashes=dataset_hashes, B=EXAM_B, q_fdr=EXAM_FDR,
        )

    try:
        result = _score_grids(
            strategy_fn=mod.generate_events, param_grid=param_grid, mode=mode, eval_mode=eval_mode,
            p_grid=data.load_unadj_dev(), s_grid=data.load_nt_backadj("research"),
        )
        with _locked_exam_ledger() as (_, append):
            end = append("EXAM_COMPLETE", **identity, start_seq=start["seq"], **result,
                         arm_verdicts={arm: r["verdict"] for arm, r in result["arms"].items()})
    except BaseException as exc:
        with _locked_exam_ledger() as (_, append):
            append("EXAM_FAILED", **identity, start_seq=start["seq"], error_type=type(exc).__name__,
                   error=str(exc)[:300])
        raise
    return {**result, **identity, "manifest": manifest, "ledger_entry_hash": end["entry_hash"]}


def _score_grids(
    *,
    strategy_fn: Callable[[data.BarGrid, InstrumentSpec, dict], np.ndarray],
    param_grid: Mapping[str, dict],
    mode: str,
    eval_mode: str,
    p_grid: data.BarGrid,
    s_grid: data.BarGrid,
    exam_window: tuple[str, str] = EXAM_WINDOW,
    exam_halves: Mapping[str, tuple[str, str]] = EXAM_HALVES,
    warmup_end_date: str = EXAM_WARMUP_END,
    horizon: int = 252,
    bootstrap_stride: int = 21,
    blocks: tuple[int, int] = (21, 63),
    B: int = EXAM_B,
    seed: int = 20261225,
    delta_min: float = 500.0,
    q_fdr: float = EXAM_FDR,
) -> dict[str, Any]:
    """Compute scores only. Both grids are mandatory and no ledger is opened."""
    if mode not in ("standalone", "composite"):
        raise ValueError(f"mode must be 'standalone' or 'composite' (got {mode!r})")
    if eval_mode not in lucid_bridge.VALID_EVAL_MODES:
        raise ValueError(f"Invalid eval_mode {eval_mode!r}")
    if not param_grid:
        raise ValueError("param_grid must be non-empty")
    arms = list(param_grid.keys())
    if any(a in lucid_bridge.RESERVED_BASELINE_ARMS for a in arms):
        raise ValueError("param_grid cannot reuse reserved baseline arm names")

    mnq = load_instrument("MNQ")
    causality = {"primary": {}, "secondary": {}}
    for arm, params in param_grid.items():
        causality["primary"][arm] = lucid_bridge.verify_causality_suite(p_grid, mnq, strategy_fn, params)
        causality["secondary"][arm] = lucid_bridge.verify_causality_suite(s_grid, mnq, strategy_fn, params)

    A_p, A_s = compute_yardstick(p_grid), compute_yardstick(s_grid)

    def _window_indices(grid: data.BarGrid, L: int, rng_seed: int) -> np.ndarray:
        idx = np.flatnonzero((np.asarray(grid.dates) >= exam_window[0]) & (np.asarray(grid.dates) <= exam_window[1]))
        if len(idx) < horizon:
            raise ValueError(f"Exam window {exam_window} has only {len(idx)} sessions (< horizon {horizon})")
        return idx[stats.era_bootstrap_paths(len(idx), L, horizon=horizon, stride=bootstrap_stride, B=B, seed=rng_seed)]

    years_p = {L: _window_indices(p_grid, L, seed + L) for L in blocks}
    years_s = _window_indices(s_grid, blocks[0], seed + 1000 + blocks[0])

    def tapes(grid, A):
        stock = lucid_bridge.build_phase1_tape(grid, A, None, mode="incumbent")
        challengers = {
            arm: lucid_bridge.build_challenger_tape(grid, A, strategy_fn, params, mode=mode, instrument=mnq)[0]
            for arm, params in param_grid.items()
        }
        return {"incumbent_v9": stock, **challengers}

    rejected = set()

    def price(grid, A, source, scenario):
        sc = lucid_bridge.SCENARIOS[scenario]
        policy = lucid_bridge.lucid_phase1_policy(eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"])
        priced = {}
        for arm, tape in source.items():
            if arm in rejected:
                continue
            priced[arm] = lucid_bridge.price_roles(
                grid, A, source["incumbent_v9"], tape, sc, policy, strategy_fn=strategy_fn,
                eval_mode="stock" if arm == "incumbent_v9" else eval_mode, warmup_end_date=warmup_end_date,
                priced_stock=priced.get("incumbent_v9"),
            )
        return priced

    def simulate(years, A, priced):
        rows, cash = {}, {}
        for arm, replay in priced.items():
            if arm in rejected:
                continue
            try:
                cash[arm], rows[arm] = lucid_bridge._simulate_fleet_matrix(years, A, *replay)
            except OpposingExposureError:
                if arm == "incumbent_v9":
                    raise
                rejected.add(arm)
        return rows, cash

    tapes_p, tapes_s = tapes(p_grid, A_p), tapes(s_grid, A_s)
    primary_rows = {}
    primary_cash = {}
    halves_cash = {}
    halves_paired = {}
    for sc_name in ("base", *lucid_bridge.MANDATORY_STRESSES, "target_first", "measured_1"):
        priced = price(p_grid, A_p, tapes_p, sc_name)
        for L in blocks if sc_name == "base" else blocks[:1]:
            primary_rows[sc_name, L], primary_cash[sc_name, L] = simulate(years_p[L], A_p, priced)
        if sc_name == "base":
            for arm in arms:
                if arm in rejected:
                    continue
                try:
                    halves_paired[arm] = {
                        half: lucid_bridge._paired_chronological(
                            p_grid, A_p, priced[arm], priced["incumbent_v9"], *bounds, rolling=True,
                        ) for half, bounds in exam_halves.items()
                    }
                except OpposingExposureError:
                    rejected.add(arm)
                    continue
                halves_cash[arm] = {h: row["cand"] for h, row in halves_paired[arm].items()}
                halves_cash["incumbent_v9"] = {h: r["incumbent"] for h, r in halves_paired[arm].items()}

    secondary_base, _ = simulate(years_s, A_s, price(s_grid, A_s, tapes_s, "base"))
    preserved_inc_counts = {}
    delayed = {"incumbent_v9": tapes_p["incumbent_v9"]}
    for arm, params in param_grid.items():
        if arm in rejected:
            continue
        delayed[arm], preserved_inc_counts[arm] = lucid_bridge.build_challenger_tape(
            p_grid, A_p, strategy_fn, params, mode=mode, instrument=mnq, delay=True,
        )

    def delayed_rows(source):
        return simulate(years_p[blocks[0]], A_p, price(p_grid, A_p, source, "base"))[0]

    delayed_base = delayed_rows(delayed)
    sym_delayed_base = {}
    preserved = {arm for arm, count in preserved_inc_counts.items() if count and arm not in rejected}
    if preserved:
        symmetric = {arm: shift_tape_entry_delay(tape, len(p_grid.days))
                     for arm, tape in tapes_p.items() if arm == "incumbent_v9" or arm in preserved}
        sym_delayed_base = delayed_rows(symmetric)
    inc_sym_delayed_row = sym_delayed_base.get("incumbent_v9")

    p_inc_raw = []
    p_zero_raw = []
    zero_template = np.zeros_like(primary_cash[("base", blocks[0])]["incumbent_v9"])
    for arm in arms:
        if arm in rejected:
            # No valid cash outcome. Keep the arm in both pack and batch corrections.
            p_inc_raw.append(1.0)
            p_zero_raw.append(1.0)
            continue
        p_inc = max(
            one_sided_paired_p(primary_cash[("base", L)][arm], primary_cash[("base", L)]["incumbent_v9"])
            for L in blocks
        )
        p_zero = max(
            one_sided_paired_p(primary_cash[("base", L)][arm], zero_template)
            for L in blocks
        )
        p_inc_raw.append(p_inc)
        p_zero_raw.append(p_zero)

    bh_inc = benjamini_hochberg(p_inc_raw, q=q_fdr)
    bh_zero = benjamini_hochberg(p_zero_raw, q=q_fdr)

    def comparison(candidate, incumbent):
        return {
            **candidate,
            "delta_vs_inc": candidate["mean"] - incumbent["mean"],
            "p_ruin": candidate["p_ruin"],
            "incumbent_p_ruin": incumbent["p_ruin"],
            "worst5_outlay": candidate["worst5_outlay"],
        }

    inc_p = primary_rows[("base", blocks[0])]["incumbent_v9"]["mean"]
    inc_s = secondary_base["incumbent_v9"]["mean"]
    inc_tf = primary_rows[("target_first", blocks[0])]["incumbent_v9"]["mean"]
    arm_results: dict[str, dict[str, Any]] = {}
    for idx, arm in enumerate(arms):
        bh_ok = bh_inc[idx]["passed"] and bh_zero[idx]["passed"]
        bh = {"bh_fdr_passed": bh_ok, "bh_vs_inc": bh_inc[idx], "bh_vs_zero": bh_zero[idx]}
        if arm in rejected:
            arm_results[arm] = {
                "verdict": "EXAM_FAIL", "admissible": False, "reason": "Opposing cross-account exposure",
                "marks": {"zero_cross_account_hedging": False, "bh_fdr_passed": bh_ok},
                **bh,
            }
            continue
        p_row = primary_rows[("base", blocks[0])][arm]
        s_row = secondary_base[arm]
        d_row = delayed_base[arm]
        tf_row = primary_rows[("target_first", blocks[0])][arm]
        delta_p = p_row["mean"] - inc_p
        delta_s = s_row["mean"] - inc_s
        delta_delay = d_row["mean"] - inc_p

        stock = primary_rows[("base", blocks[0])]["incumbent_v9"]
        base_and_delay = {
            f"primary_L{L}": comparison(primary_rows[("base", L)][arm], primary_rows[("base", L)]["incumbent_v9"])
            for L in blocks
        }
        base_and_delay["secondary"] = comparison(s_row, secondary_base["incumbent_v9"])
        base_and_delay["delay_base"] = comparison(d_row, stock)
        sym_row = sym_delayed_base.get(arm)
        if sym_row is not None and inc_sym_delayed_row is not None:
            base_and_delay["delay_symmetric"] = comparison(sym_row, inc_sym_delayed_row)
        stresses = {
            sc: comparison(primary_rows[(sc, blocks[0])][arm], primary_rows[(sc, blocks[0])]["incumbent_v9"])
            for sc in (*lucid_bridge.MANDATORY_STRESSES, "target_first", "measured_1")
        }
        base_ruin_ok = (
            all(lucid_bridge.phase1_ruin_ok(cell, "base") for cell in base_and_delay.values())
            and lucid_bridge.phase1_ruin_ok(stresses["target_first"], "target_first")
        )
        stress_ruin_ok = all(lucid_bridge.phase1_ruin_ok(cell, sc)
                             for sc, cell in stresses.items() if sc != "target_first")
        outlay_ok = all(lucid_bridge.phase1_outlay_ok(c) for c in (*base_and_delay.values(), *stresses.values()))
        dual_ok = (p_row["mean"] > 0.0 and delta_p >= delta_min and s_row["mean"] > 0.0 and delta_s >= delta_min)
        halves_ok = all(
            halves_cash[arm][h] > 0.0 and halves_cash[arm][h] > halves_cash["incumbent_v9"][h]
            for h in exam_halves
        )
        delay_ok = (d_row["mean"] > 0.0 and delta_delay > 0.0)
        if sym_row is not None and inc_sym_delayed_row is not None:
            delay_ok = delay_ok and (sym_row["mean"] > 0.0 and (sym_row["mean"] - inc_sym_delayed_row["mean"]) > 0.0)
        stress_ok = (
            all(
                primary_rows[(sc, blocks[0])][arm]["mean"] > 0.0
                and primary_rows[(sc, blocks[0])][arm]["mean"] >= primary_rows[(sc, blocks[0])]["incumbent_v9"]["mean"]
                for sc in lucid_bridge.MANDATORY_STRESSES
            )
            and tf_row["mean"] > 0.0
            and (tf_row["mean"] - inc_tf) >= delta_min
        )
        marks = {
            "zero_cross_account_hedging": True,
            "dual_feed_beat_both": dual_ok,
            "split_halves_positive": halves_ok,
            "delayed_entry_positive": delay_ok,
            "stresses_positive": stress_ok,
            "base_ruin_le_incumbent": base_ruin_ok,
            "stress_ruin_le_incumbent": stress_ruin_ok,
            "outlay_within_cap": outlay_ok,
            "bh_fdr_passed": bh_ok,
        }
        verdict = "EXAM_PASS" if all(marks.values()) else "EXAM_FAIL"
        arm_results[arm] = {
            "verdict": verdict,
            "marks": marks,
            "primary_base_mean": p_row["mean"],
            "primary_delta_vs_inc": delta_p,
            "primary_base_p_ruin": p_row["p_ruin"],
            "incumbent_primary_base_p_ruin": primary_rows[("base", blocks[0])]["incumbent_v9"]["p_ruin"],
            "secondary_base_mean": s_row["mean"],
            "secondary_delta_vs_inc": delta_s,
            "delayed_base_mean": d_row["mean"],
            "delayed_delta_vs_inc": delta_delay,
            "preserved_incumbent_entries": preserved_inc_counts[arm],
            **(
                {
                    "symmetric_delayed_base_mean": sym_row["mean"],
                    "symmetric_delayed_delta_vs_inc": sym_row["mean"] - inc_sym_delayed_row["mean"],
                }
                if (sym_row is not None and inc_sym_delayed_row is not None)
                else {}
            ),
            "halves_cash": halves_cash[arm],
            "halves_21start": halves_paired[arm],
            "base_and_delay": base_and_delay,
            "stresses": stresses,
            **bh,
        }

    passing = [a for a in arms if arm_results[a]["verdict"] == "EXAM_PASS"]
    lead = max(passing or [a for a in arms if a not in rejected],
               key=lambda a: arm_results[a]["primary_base_mean"], default=None)
    overall = "EXAM_PASS" if passing else "EXAM_FAIL"

    return {
        "mode": mode,
        "eval_mode": eval_mode,
        "exam_window": list(exam_window),
        "exam_halves": {k: list(v) for k, v in exam_halves.items()},
        "incumbent_primary_base_mean": inc_p,
        "incumbent_secondary_base_mean": inc_s,
        "incumbent_halves_cash": halves_cash.get("incumbent_v9", {}),
        "overall_verdict": overall,
        "lead": lead,
        "passing_arms": passing,
        "arms": arm_results,
        "causality": causality,
    }
