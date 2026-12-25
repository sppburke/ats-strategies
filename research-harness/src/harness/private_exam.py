"""Lead-only private unseen exam scorer (2024-01-01..2026-07-31) for locked strategy-research packs.

Evaluates checksum-locked candidates on standardized LucidPro $50K contractual rules
(zero fleet-staggering overrides) strictly outside --dev-train research sandboxes.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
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

from . import data, datasets, lucid_bridge, stats
from .fleet_sim import simulate_fleet_batch
from .instruments import InstrumentSpec, load_instrument
from .optimizer import GENERIC_EVENT_COLUMNS, normalize_generic_events, resolve_code_version
from .signals import build_events, compute_yardstick

EXAM_WINDOW = ("2024-01-01", "2026-07-31")
EXAM_HALVES = {
    "H1": ("2024-01-01", "2025-04-15"),
    "H2": ("2025-04-16", "2026-07-31"),
}
EXAM_WARMUP_END = "2024-01-01"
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
        if not rel or rel_path.is_absolute() or ".." in rel_path.parts or rel in verified:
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
    for required in ("REGISTRATION.md", "strategy.py"):
        if required not in verified:
            raise ValueError(f"REGISTRATION.sha256 must cover {required}")
    return verified


def load_verified_strategy(pack_dir: str | Path) -> tuple[dict[str, str], Any]:
    """Verify REGISTRATION.sha256 first, then import the verified pack_dir/strategy.py module."""
    root = Path(pack_dir)
    manifest = verify_registration_manifest(root)
    strat_path = root / "strategy.py"
    mod_name = f"_private_exam_{root.name}_{manifest['strategy.py'][:12]}"
    spec = importlib.util.spec_from_file_location(mod_name, strat_path)
    if spec is None or spec.loader is None:
        raise ValueError(f"Unable to load verified strategy module: {strat_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if not callable(getattr(module, "generate_events", None)):
        raise ValueError(f"Verified {strat_path} must define callable generate_events(grid, instrument, params)")
    return manifest, module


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


def grade_exam_batch(results: Sequence[Mapping[str, Any]], q_fdr: float = 0.05) -> dict[str, Any]:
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
        non_bh_ok = all(v for k, v in arm_res["marks"].items() if k != "bh_fdr_passed")
        batch_bh_ok = bh_inc[idx]["passed"] and bh_zero[idx]["passed"]
        graded.append({
            "pack_id": pid,
            "arm": arm,
            "batch_bh_vs_inc": bh_inc[idx],
            "batch_bh_vs_zero": bh_zero[idx],
            "batch_verdict": "EXAM_PASS" if (non_bh_ok and batch_bh_ok) else "EXAM_FAIL",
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
    idx = np.flatnonzero((np.asarray(grid.dates) >= start) & (np.asarray(grid.dates) <= end))
    if not len(idx):
        return 0.0
    n_starts = min(max_starts, max(1, len(idx) // 4))
    span = len(idx) - (n_starts - 1)
    seqs = np.stack([idx[o : o + span] for o in range(n_starts)], axis=0)
    return float(simulate_fleet_batch(seqs, A, eo, E, P, ev, policy)[:, 0].mean())


def _read_ledger_rows(ledger_path: Path) -> list[dict[str, Any]]:
    if not ledger_path.is_file():
        return []
    return [json.loads(ln) for ln in ledger_path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _append_private_exam_record(ledger_path: Path, payload: dict[str, Any], *,
                                refuse_duplicate_key: tuple[str, str, str] | None = None) -> dict[str, Any]:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = ledger_path.with_suffix(".lock")
    with open(lock_path, "a+", encoding="utf-8") as lock_fh:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX)
        rows = _read_ledger_rows(ledger_path)
        if refuse_duplicate_key is not None:
            pid, msha, psha = refuse_duplicate_key
            for row in rows:
                if (row.get("event") == "EXAM_START"
                        and row.get("pack_id") == pid
                        and row.get("manifest_sha256") == msha
                        and row.get("params_digest") == psha):
                    raise ValueError(
                        f"Duplicate private exam refused for {pid} (manifest={msha[:12]}, params={psha[:12]}); "
                        "pass allow_reproduce=True for an independent reproduction audit"
                    )
        prev = rows[-1]["entry_hash"] if rows else GENESIS_PREV
        rec = {
            "seq": len(rows) + 1,
            "utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            **payload,
            "prev_hash": prev,
        }
        body = json.dumps(rec, sort_keys=True, separators=(",", ":"), allow_nan=False)
        rec["entry_hash"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
        with open(ledger_path, "a", encoding="utf-8") as out:
            out.write(json.dumps(rec, sort_keys=True, allow_nan=False) + "\n")
            out.flush()
            os.fsync(out.fileno())
    return rec


def verify_private_exam_chain(ledger_path: str | Path | None = None) -> str:
    """Verify hash-chain integrity of the private exam ledger and return the head hash."""
    path = Path(ledger_path) if ledger_path is not None else default_exam_ledger_path()
    if not path.is_file():
        return GENESIS_PREV
    prev = GENESIS_PREV
    for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("seq") != idx or row.get("prev_hash") != prev:
            raise ValueError(f"Private exam chain broken at seq {idx}")
        expected_hash = row.pop("entry_hash", None)
        body = json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False)
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != expected_hash:
            raise ValueError(f"Private exam digest mismatch at seq {idx}")
        prev = expected_hash
    return prev


def run_private_exam(
    pack_dir: str | Path,
    *,
    strategy_fn: Callable[[data.BarGrid, InstrumentSpec, dict], np.ndarray] | None = None,
    param_grid: Mapping[str, dict] | None = None,
    mode: str | None = None,
    eval_mode: str | None = None,
    primary_grid: data.BarGrid | None = None,
    secondary_grid: data.BarGrid | None = None,
    exam_window: tuple[str, str] = EXAM_WINDOW,
    exam_halves: Mapping[str, tuple[str, str]] = EXAM_HALVES,
    warmup_end_date: str = EXAM_WARMUP_END,
    horizon: int = 252,
    bootstrap_stride: int = 21,
    blocks: tuple[int, int] = (21, 63),
    B: int = 2000,
    seed: int = 20261225,
    delta_min: float = 500.0,
    max_outlay: float = 5000.0,
    max_base_ruin: float = 0.0002,
    max_stress_ruin: float = 0.001,
    q_fdr: float = 0.05,
    require_manifest: bool = True,
    allow_reproduce: bool = False,
    exam_ledger_path: str | Path | None = None,
    git_sha: str | None = None,
) -> dict[str, Any]:
    """Run the lead's locked private unseen exam on standardized LucidPro $50K rules."""
    if os.environ.get("HARNESS_DEV_TRAIN") == "1":
        raise RuntimeError("Private exam cannot run inside a --dev-train research worker sandbox")

    pack_path = Path(pack_dir)
    if require_manifest:
        if any(x is not None for x in (strategy_fn, param_grid, mode, eval_mode)):
            raise ValueError(
                "Cannot override strategy_fn, param_grid, mode, or eval_mode when require_manifest=True; "
                "all four must come from the checksum-verified pack_dir/strategy.py"
            )
        manifest, mod = load_verified_strategy(pack_path)
        strategy_fn = mod.generate_events
        missing = [k for k in ("PARAM_GRID", "MODE", "EVAL_MODE") if not hasattr(mod, k)]
        if missing:
            raise ValueError(f"Verified {pack_path / 'strategy.py'} is missing required constants: {missing}")
        param_grid = mod.PARAM_GRID
        mode = mod.MODE
        eval_mode = mod.EVAL_MODE
    else:
        manifest = {}
        if strategy_fn is None:
            raise ValueError("strategy_fn is required when require_manifest=False")
        mode = mode or "standalone"
        eval_mode = eval_mode or "same"

    if mode not in ("standalone", "composite"):
        raise ValueError(f"mode must be 'standalone' or 'composite' (got {mode!r})")
    if eval_mode not in ("same", "incumbent_v48"):
        raise ValueError(f"eval_mode must be 'same' or 'incumbent_v48' (got {eval_mode!r})")
    if not (math.isfinite(max_base_ruin) and 0.0 <= max_base_ruin <= 1.0):
        raise ValueError(f"max_base_ruin must be in [0, 1] (got {max_base_ruin!r})")
    if not (math.isfinite(max_stress_ruin) and 0.0 <= max_stress_ruin <= 1.0):
        raise ValueError(f"max_stress_ruin must be in [0, 1] (got {max_stress_ruin!r})")
    if not param_grid:
        raise ValueError("param_grid must be non-empty")
    arms = list(param_grid.keys())
    if any(a in lucid_bridge.RESERVED_BASELINE_ARMS for a in arms):
        raise ValueError("param_grid cannot reuse reserved baseline arm names")

    manifest_digest = hashlib.sha256(
        json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest() if manifest else ""
    params_digest = hashlib.sha256(
        json.dumps(
            {"mode": mode, "eval_mode": eval_mode, "param_grid": param_grid, "exam_window": list(exam_window)},
            sort_keys=True, separators=(",", ":"), allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()
    code_ver = resolve_code_version(git_sha)
    ledger_path = Path(exam_ledger_path) if exam_ledger_path is not None else default_exam_ledger_path()

    p_grid = primary_grid if primary_grid is not None else data.load_unadj_dev(path=data.UNADJ_DEV)
    s_grid = secondary_grid if secondary_grid is not None else data.load_nt_backadj("research", path=data.NT_BACKADJ_DEV)
    if primary_grid is None and secondary_grid is None:
        dataset_hashes = datasets.verified_dataset_hashes("phase1")
        ctx_hashes = datasets.verified_context_hashes(dev_train=False)
        for name, digest in ctx_hashes.items():
            dataset_hashes[f"context/{name}"] = digest
    else:
        dataset_hashes = {"primary": p_grid.dataset_id, "secondary": s_grid.dataset_id}

    start_entry = _append_private_exam_record(
        ledger_path,
        {
            "event": "EXAM_START",
            "pack_id": pack_path.name,
            "mode": mode,
            "eval_mode": eval_mode,
            "exam_window": list(exam_window),
            "manifest_sha256": manifest_digest,
            "params_digest": params_digest,
            "code_version": code_ver,
            "dataset_hashes": dataset_hashes,
            "is_reproduction": bool(allow_reproduce),
            "B": B,
            "q_fdr": q_fdr,
        },
        refuse_duplicate_key=None if allow_reproduce else (pack_path.name, manifest_digest, params_digest),
    )

    try:
        mnq = load_instrument("MNQ")
        causality = {"primary": {}, "secondary": {}}
        for arm, params in param_grid.items():
            causality["primary"][arm] = lucid_bridge.verify_causality_suite(p_grid, mnq, strategy_fn, params)
            causality["secondary"][arm] = lucid_bridge.verify_causality_suite(s_grid, mnq, strategy_fn, params)

        eval_inc_only = eval_mode == "incumbent_v48"
        tape_mode = "composite" if (mode == "composite" or eval_inc_only) else "standalone"
        funded_gen_only = mode == "standalone" and eval_inc_only
        A_p, A_s = compute_yardstick(p_grid), compute_yardstick(s_grid)
        empty_ev = np.empty((0, len(GENERIC_EVENT_COLUMNS)), dtype=np.int64)

        def _window_indices(grid: data.BarGrid, L: int, rng_seed: int) -> np.ndarray:
            idx = np.flatnonzero((np.asarray(grid.dates) >= exam_window[0]) & (np.asarray(grid.dates) <= exam_window[1]))
            if len(idx) < horizon:
                raise ValueError(f"Exam window {exam_window} has only {len(idx)} sessions (< horizon {horizon})")
            return idx[stats.era_bootstrap_paths(len(idx), L, horizon=horizon, stride=bootstrap_stride, B=B, seed=rng_seed)]

        years_p = {L: _window_indices(p_grid, L, seed + L) for L in blocks}
        years_s = _window_indices(s_grid, blocks[0], seed + 1000 + blocks[0])

        _, inc_events_p = build_events(p_grid, include_s6=False)
        tapes_p: dict[str, tuple] = {"incumbent_v9": lucid_bridge.build_phase1_tape(p_grid, A_p, empty_ev, mode="composite")}
        tapes_s: dict[str, tuple] = {"incumbent_v9": lucid_bridge.build_phase1_tape(s_grid, A_s, empty_ev, mode="composite")}
        tapes_delay: dict[str, tuple] = {}
        preserved_inc_counts: dict[str, int] = {}
        for arm, params in param_grid.items():
            ev_p = lucid_bridge.validate_generic_events(strategy_fn(p_grid, mnq, params), p_grid)
            ev_s = lucid_bridge.validate_generic_events(strategy_fn(s_grid, mnq, params), s_grid)
            tapes_p[arm] = lucid_bridge.build_phase1_tape(p_grid, A_p, ev_p, mode=tape_mode)
            tapes_s[arm] = lucid_bridge.build_phase1_tape(s_grid, A_s, ev_s, mode=tape_mode)
            if mode == "standalone":
                ev_del, n_pres = shift_new_events_entry_delay(ev_p, inc_events_p, 1)
            else:
                ev_del, n_pres = shift_events_entry_delay(ev_p, 1), 0
            tapes_delay[arm] = lucid_bridge.build_phase1_tape(p_grid, A_p, ev_del, mode=tape_mode)
            preserved_inc_counts[arm] = n_pres

        def _price(grid: data.BarGrid, A: np.ndarray, arm_name: str, tape: tuple, sc: dict[str, Any]):
            is_inc = arm_name == "incumbent_v9"
            return lucid_bridge.price_phase1_tape(
                grid, A, *tape, sc, warmup_end_date=warmup_end_date,
                eval_incumbent_only=(False if is_inc else eval_inc_only),
                funded_generic_only=(False if is_inc else funded_gen_only),
            )

        scenarios = ("base", *lucid_bridge.MANDATORY_STRESSES, "target_first", "measured_1")
        primary_rows: dict[tuple[str, int], dict[str, dict[str, Any]]] = {}
        primary_cash: dict[tuple[str, int], dict[str, np.ndarray]] = {}

        for sc_name in scenarios:
            sc = lucid_bridge.SCENARIOS[sc_name]
            pol = lucid_bridge.lucid_phase1_policy(eval_fee=sc["eval_fee"], real_rt_fee=sc["rt_fee"])
            l_list = blocks if sc_name == "base" else (blocks[0],)
            for L in l_list:
                primary_rows[(sc_name, L)] = {}
                primary_cash[(sc_name, L)] = {}
            for arm_name, tape in tapes_p.items():
                P, ev, _ = _price(p_grid, A_p, arm_name, tape, sc)
                for L in l_list:
                    cash, row = lucid_bridge._simulate_fleet_matrix(years_p[L], A_p, tape[0], tape[1], P, ev, pol)
                    primary_rows[(sc_name, L)][arm_name] = row
                    primary_cash[(sc_name, L)][arm_name] = cash

        base_sc = lucid_bridge.SCENARIOS["base"]
        base_pol = lucid_bridge.lucid_phase1_policy(eval_fee=base_sc["eval_fee"], real_rt_fee=base_sc["rt_fee"])
        secondary_base: dict[str, dict[str, Any]] = {}
        for arm_name, tape in tapes_s.items():
            P, ev, _ = _price(s_grid, A_s, arm_name, tape, base_sc)
            _, row = lucid_bridge._simulate_fleet_matrix(years_s, A_s, tape[0], tape[1], P, ev, base_pol)
            secondary_base[arm_name] = row

        delayed_base: dict[str, dict[str, Any]] = {}
        for arm in arms:
            tape = tapes_delay[arm]
            P, ev, _ = _price(p_grid, A_p, arm, tape, base_sc)
            _, row = lucid_bridge._simulate_fleet_matrix(years_p[blocks[0]], A_p, tape[0], tape[1], P, ev, base_pol)
            delayed_base[arm] = row

        # When a standalone arm surgically preserves exact incumbent entry timestamps, also run a symmetric
        # +1-bar latency comparison (all candidate entries delayed vs all incumbent entries delayed).
        sym_delayed_base: dict[str, dict[str, Any]] = {}
        inc_sym_delayed_row: dict[str, Any] | None = None
        if any(preserved_inc_counts[arm] > 0 for arm in arms):
            inc_del_tape = shift_tape_entry_delay(tapes_p["incumbent_v9"], len(p_grid.days), 1)
            P_id, ev_id, _ = _price(p_grid, A_p, "incumbent_v9", inc_del_tape, base_sc)
            _, inc_sym_delayed_row = lucid_bridge._simulate_fleet_matrix(
                years_p[blocks[0]], A_p, inc_del_tape[0], inc_del_tape[1], P_id, ev_id, base_pol,
            )
            for arm in arms:
                if preserved_inc_counts[arm] > 0:
                    arm_del_tape = shift_tape_entry_delay(tapes_p[arm], len(p_grid.days), 1)
                    P_ad, ev_ad, _ = _price(p_grid, A_p, arm, arm_del_tape, base_sc)
                    _, sym_delayed_base[arm] = lucid_bridge._simulate_fleet_matrix(
                        years_p[blocks[0]], A_p, arm_del_tape[0], arm_del_tape[1], P_ad, ev_ad, base_pol,
                    )

        halves_cash: dict[str, dict[str, float]] = {}
        for arm_name, tape in tapes_p.items():
            P, ev, _ = _price(p_grid, A_p, arm_name, tape, base_sc)
            halves_cash[arm_name] = {
                hname: _chronological_cash(p_grid, A_p, tape[0], tape[1], P, ev, base_pol, hbounds[0], hbounds[1])
                for hname, hbounds in exam_halves.items()
            }

        p_inc_raw = []
        p_zero_raw = []
        zero_template = np.zeros_like(primary_cash[("base", blocks[0])]["incumbent_v9"])
        for arm in arms:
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

        inc_p = primary_rows[("base", blocks[0])]["incumbent_v9"]["mean"]
        inc_s = secondary_base["incumbent_v9"]["mean"]
        inc_tf = primary_rows[("target_first", blocks[0])]["incumbent_v9"]["mean"]
        arm_results: dict[str, dict[str, Any]] = {}
        for idx, arm in enumerate(arms):
            p_row = primary_rows[("base", blocks[0])][arm]
            s_row = secondary_base[arm]
            d_row = delayed_base[arm]
            tf_row = primary_rows[("target_first", blocks[0])][arm]
            delta_p = p_row["mean"] - inc_p
            delta_s = s_row["mean"] - inc_s
            delta_delay = d_row["mean"] - inc_p

            all_rows = [
                *(primary_rows[(sc, blocks[0])][arm] for sc in scenarios),
                primary_rows[("base", blocks[1])][arm],
                s_row,
                d_row,
            ]
            # Base runs require p_ruin <= incumbent_p_ruin (exact 0.0 whenever stock is 0.0) and <= max_base_ruin.
            base_pairs = [
                (primary_rows[("base", blocks[0])][arm], primary_rows[("base", blocks[0])]["incumbent_v9"]),
                (primary_rows[("base", blocks[1])][arm], primary_rows[("base", blocks[1])]["incumbent_v9"]),
                (primary_rows[("target_first", blocks[0])][arm], primary_rows[("target_first", blocks[0])]["incumbent_v9"]),
                (s_row, secondary_base["incumbent_v9"]),
                (d_row, primary_rows[("base", blocks[0])]["incumbent_v9"]),
            ]
            sym_row = sym_delayed_base.get(arm)
            if sym_row is not None and inc_sym_delayed_row is not None:
                all_rows.append(sym_row)
                base_pairs.append((sym_row, inc_sym_delayed_row))
            base_ruin_ok = all(
                c_row["p_ruin"] <= i_row["p_ruin"] and c_row["p_ruin"] <= max_base_ruin
                for c_row, i_row in base_pairs
            )
            # Mandatory stresses plus diagnostic measured_1 must be no riskier than unmodified stock and capped by max_stress_ruin.
            stress_ruin_ok = all(
                primary_rows[(sc, blocks[0])][arm]["p_ruin"]
                <= primary_rows[(sc, blocks[0])]["incumbent_v9"]["p_ruin"]
                and primary_rows[(sc, blocks[0])][arm]["p_ruin"] <= max_stress_ruin
                for sc in (*lucid_bridge.MANDATORY_STRESSES, "measured_1")
            )
            outlay_ok = all(r["worst5_outlay"] <= max_outlay for r in all_rows)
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
            bh_ok = bh_inc[idx]["passed"] and bh_zero[idx]["passed"]
            marks = {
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
                "stresses": {
                    sc: {
                        "mean": primary_rows[(sc, blocks[0])][arm]["mean"],
                        "delta_vs_inc": primary_rows[(sc, blocks[0])][arm]["mean"] - primary_rows[(sc, blocks[0])]["incumbent_v9"]["mean"],
                        "p_ruin": primary_rows[(sc, blocks[0])][arm]["p_ruin"],
                        "incumbent_p_ruin": primary_rows[(sc, blocks[0])]["incumbent_v9"]["p_ruin"],
                        "worst5_outlay": primary_rows[(sc, blocks[0])][arm]["worst5_outlay"],
                    }
                    for sc in (*lucid_bridge.MANDATORY_STRESSES, "target_first", "measured_1")
                },
                "bh_vs_inc": bh_inc[idx],
                "bh_vs_zero": bh_zero[idx],
            }

        passing = [a for a in arms if arm_results[a]["verdict"] == "EXAM_PASS"]
        lead = max(passing, key=lambda a: arm_results[a]["primary_base_mean"]) if passing else max(
            arms, key=lambda a: arm_results[a]["primary_base_mean"]
        )
        overall = "EXAM_PASS" if passing else "EXAM_FAIL"
        end_entry = _append_private_exam_record(
            ledger_path,
            {
                "event": "EXAM_COMPLETE",
                "start_seq": start_entry["seq"],
                "pack_id": pack_path.name,
                "manifest_sha256": manifest_digest,
                "params_digest": params_digest,
                "overall_verdict": overall,
                "lead": lead,
                "arm_verdicts": {a: arm_results[a]["verdict"] for a in arms},
                "is_reproduction": bool(allow_reproduce),
            },
        )
    except BaseException as exc:
        _append_private_exam_record(
            ledger_path,
            {
                "event": "EXAM_FAILED",
                "start_seq": start_entry["seq"],
                "pack_id": pack_path.name,
                "manifest_sha256": manifest_digest,
                "params_digest": params_digest,
                "error_type": type(exc).__name__,
                "error": str(exc)[:300],
            },
        )
        raise

    return {
        "pack_id": pack_path.name,
        "mode": mode,
        "eval_mode": eval_mode,
        "exam_window": list(exam_window),
        "exam_halves": {k: list(v) for k, v in exam_halves.items()},
        "incumbent_primary_base_mean": inc_p,
        "incumbent_secondary_base_mean": inc_s,
        "incumbent_halves_cash": halves_cash["incumbent_v9"],
        "overall_verdict": overall,
        "lead": lead,
        "passing_arms": passing,
        "arms": arm_results,
        "causality": causality,
        "manifest": manifest,
        "params_digest": params_digest,
        "ledger_entry_hash": end_entry["entry_hash"],
    }
