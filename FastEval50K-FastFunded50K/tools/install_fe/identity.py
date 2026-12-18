"""Offline install identity, one-time Thursday freeze and first Analyzer attempt."""
import hashlib
import json
import fcntl
from pathlib import Path
import re
import sys
import tempfile

I = Path(__file__).resolve().parent
ARCHIVE = I / "archive_v44_20261217"
SEEDS = ("10_seed_attempt.txt", "10_seed_output_verified.txt", "10_loaded_mvid.txt")
CSV = ("10_eval_base.csv", "10_eval_extreme.csv")
CSV_HASH = "43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937"
GUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
FIRST = I / "first_v45"
V39 = "15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a"
# Step 10 dispatches these active jobs on both attempts. They are never retired.
OUTPUT_JOBS = {
    "output_clear.py": "c93779912aec453646f4726fd73865554635fd8b0d26ecfa21f8904d8a35ee6c",
    "output_read.py": "504f7dfd7c8d1b825df330fdfc95325d0fecef169bc6f7df715ef84889083f15",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size, "missing or invalid " + path.name)
    return path.read_bytes()


def digest(b):
    return hashlib.sha256(b).hexdigest()


def verify_output_jobs():
    folder = I / "outclear"
    require(folder.is_dir() and not folder.is_symlink(), "invalid outclear directory")
    for job, expected in OUTPUT_JOBS.items():
        require(digest(read(folder / job)) == expected, "changed Output job: " + job)


def pins(build):
    values = {"v39": V39}
    for line in read(I / "pins.env").decode().splitlines():
        key, _, value = line.partition("=")
        require(key in ("V40", "V41", "V43", "V44", "V45") and key.lower() not in values, "bad or duplicate pin")
        if key == "V45" and build != "v45" and value == "UNREVIEWED_DO_NOT_INSTALL":
            values["v45"] = None
            continue
        require(re.fullmatch("[0-9a-f]{64}", value) and value not in values.values(), "invalid " + key)
        values[key.lower()] = value
    require(build in values, "no reviewed pin")
    if build == "v45":
        verify_output_jobs()
        require(len(values) == 6, "missing predecessor pin")
        require(digest(read(I / "pins.env").split(b"V45=")[0]) == frozen()["pins.env"], "predecessor pins changed")
        require(values["v44"] == frozen()["FastEval50K_v44_1217.cs"], "changed V44")
    return values


def frozen():
    hashes = {}
    for line in read(I / "v44.sha256").decode().splitlines():
        sha, name = line.split("  ")
        require(re.fullmatch(r"[0-9a-f]{64}", sha) and name not in hashes
                and re.fullmatch(r"(?:08_fwd/(?:[\w-]+/)*)?[\w-][\w.-]*", name), "invalid v44 manifest")
        hashes[name] = sha
    return hashes


def receipt_files(folder, readonly=False):
    """Walk only the forward receipts or the published archive, never through links."""
    require(folder.is_dir() and not folder.is_symlink(), "invalid directory " + folder.name)
    if readonly:
        require(not folder.stat().st_mode & 0o222, "writable archive directory")
    children = list(folder.iterdir())
    require(children, "empty directory " + folder.name)
    for child in children:
        require(not child.is_symlink() and not re.search(r"[\\\r\n]", child.name), "invalid receipt path")
        if child.is_dir():
            yield from receipt_files(child, readonly)
        else:
            if readonly:
                require(not child.stat().st_mode & 0o222, "writable archive file")
            yield child


def generated():
    names = set()
    for entry in I.iterdir():
        if entry.name == "08_fwd":
            names.update(item.relative_to(I).as_posix() for item in receipt_files(entry))
        elif (re.match(r"[01][0-9]_", entry.name) and entry.suffix not in (".py", ".sh")
              or entry.name in ("install_run_160022.log", "target.env", "ntlog_count.ps1")
              or "manifest" in entry.name.lower() and entry.is_file()):
            names.add(entry.name)
    return names


def manifest(data):
    return "".join(f"{digest(data[k])}  {k}\n" for k in sorted(data)).encode()


def verify_archive():
    require(ARCHIVE.is_dir() and not ARCHIVE.is_symlink(), "freeze Thursday first")
    data = {p.relative_to(ARCHIVE).as_posix(): read(p) for p in receipt_files(ARCHIVE, readonly=True)}
    checksums = data.pop("SHA256SUMS")
    require(checksums == manifest(data), "archive manifest mismatch")
    verify_thursday(data)


def verify_thursday(data):
    for name, sha in frozen().items():
        require(digest(data[name]) == sha, "Thursday identity changed: " + name)
    for name in CSV:
        require(digest(data[name].replace(b"\r\n", b"\n")) == CSV_HASH, "Thursday CSV changed")


def freeze():
    require(not ARCHIVE.exists() and not ARCHIVE.is_symlink(), "Thursday already frozen")
    verify_output_jobs()
    retire = generated()
    files = set(frozen()) | retire | set(CSV)
    data = {key: read(I / key) for key in sorted(files)}
    # The deployment appends just one V45 line. Keep Thursday's exact original pins.
    data["pins.env"] = re.sub(rb"(?m)^V45=[^\n]*\n\Z", b"", data["pins.env"])
    verify_thursday(data)
    require(not any(filename.endswith(".part") for filename in files), "unfinished attempt")
    # Only the generated forward subtree has directories. Process leaves first.
    parents = {ancestor for item in retire for ancestor in Path(item).parents if ancestor.parts}
    directories = sorted(parents, key=lambda d: len(d.parts), reverse=True)
    stage = Path(tempfile.mkdtemp(dir=I, prefix=".freeze-"))
    for name, contents in {**data, "SHA256SUMS": manifest(data)}.items():
        path = stage / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as output:
            output.write(contents)
        path.chmod(0o400)
    for directory in directories:
        (stage / directory).chmod(0o500)
    stage.chmod(0o500)
    stage.rename(ARCHIVE)
    verify_archive()
    # No reused filenames left in the active kit. Keep reusable queue templates and tagged source.
    require(generated() == retire and all(read(I / active) == data[active] for active in retire),
            "Thursday changed during freeze")
    for name in sorted(retire):
        (I / name).unlink()
    for directory in directories:
        (I / directory).rmdir()
    print("Thursday frozen and seeds retired")


def target():
    lines = read(I / "target.env").decode().splitlines()
    fields = [s for s in lines if not s.startswith("#")]
    require(len(fields) == 4, "target fields")
    build = fields[2].removeprefix("BUILD=")
    tag = fields[3].removeprefix("TAG=")
    sha = pins(build)[build]
    require(fields == [f"NEW={sha}", f"CHECK='FastEval50K {build}, module '", f"BUILD={build}", f"TAG={tag}"]
            and re.fullmatch("[0-9]{4}", tag), "target identity")
    require(digest(read(I / f"FastEval50K_{build}_{tag}.cs")) == sha, "tagged source")
    if build == "v45":
        require(tag in ("1218", "1221"), "wrong v45 install date")
        verify_archive()
    return build, tag, sha


def seed(tag, required=False):
    if not FIRST.exists():
        require(not required and not any((I / k).exists() or (I / k).is_symlink() for k in SEEDS)
                and not list(I.glob("10_eval_*")) and not list(I.glob("10_*.part")), "stale or lost seed")
        return
    require(FIRST.is_dir() and not FIRST.is_symlink(), "first attempt directory")
    for name in SEEDS + ("target.env",):
        require(read(FIRST / name) == read(I / name), "changed or interrupted seed")
    attempt = read(I / SEEDS[0]).decode()
    require(re.fullmatch(f"fasteval_eval_base_{tag}_2026{tag}[0-9]{{9}}\n", attempt), "seed attempt")
    mv = read(I / SEEDS[2]).decode().removesuffix("\n")
    require(re.fullmatch(GUID, mv) and read(I / SEEDS[2]) == (mv+"\n").encode()
            and read(ARCHIVE / SEEDS[2]) != read(I / SEEDS[2]), "loaded module")
    require(read(I / SEEDS[1]) == f"FastEval50K v45, module {mv}, Calculate=OnBarClose\n".encode(), "seed banner")
    return mv


def stage(build):
    require(not (I / "install_run_160022.log").exists(), "unarchived Thursday evidence")
    value = pins(build)[build]
    if build == "v45":
        verify_archive()
        require(not generated() - {"target.env"} and not FIRST.exists()
                and not (I / "v45.progress").exists() and not (I / "v45_complete.sha256").exists(), "active receipts or stale seed")
        if (I / "target.env").exists():
            require(target()[0] == build, "unarchived target")
    else:
        require(not ARCHIVE.exists() and not FIRST.exists(), "would reuse v45 receipts")
    return value


def completed(tag, sha):
    """Close A1 over all generated receipts, including the loaded identity of both queues."""
    mv = seed(tag, True)
    names = set(frozen()) - {"FastEval50K_v44_1217.cs", "install_run_160022.log", "04_fe_replaced_sha256.txt"}
    names.update(CSV)
    names.update(("00_account_check.txt", "00_state_check.txt", f"FastEval50K_v45_{tag}.cs"))
    data = {name: read(I / name) for name in names | generated()}
    dll = data["05_dll.txt"].split()[0].decode()
    require(re.fullmatch("[0-9a-f]{64}", dll) and data["09_snapshot_check.txt"].decode().lower().splitlines() ==
            [f"snapshot fasteval50k.cs {sha[:16]} | dll {dll[:16]}", "snapshot ok"], "snapshot identity")
    require(sha.encode() in data["04_place.ps1"] and b"FastEval50K v45, module " in data["05_strings.ps1"]
            and b"compiled: Custom.dll rewritten" in data["05_compile.txt"], "placement or compile identity")
    for mode in ("base", "extreme"):
        prefix = "10_eval_" + mode
        meta = json.loads(data[prefix + "_meta.json"])
        q, = json.loads(data[prefix + "_queue_attempt.json"])
        require(re.fullmatch(f"fasteval_eval_{mode}_{tag}_2026{tag}[0-9]{{9}}", q["run_id"])
                and q["run_id"] == meta["run_id"] and meta["strategy_display"] == "FastEval50K"
                and meta["status"] == "ok", "wrong Analyzer attempt")
        checks = data[prefix + "_meta_check.txt"].decode().splitlines()
        require(checks[-1] == "META: OK" and all(l.startswith("PASS ") for l in checks[:-1])
                and f"PASS exactly one build line in the run's output: FastEval50K v45, module {mv[:8]}, Calculate=OnBarClose" in checks
                and data[prefix + "_output_verified.txt"] == data[SEEDS[1]], "Analyzer loaded module")
        csv = data[prefix + ".csv"]
        comparison = data["10_compare_" + mode + ".txt"]
        require(digest(csv.replace(b"\r\n", b"\n")) == CSV_HASH
                and b"sha256 new " + digest(csv)[:16].encode() in comparison
                and comparison.rstrip().endswith(b"RESULT: IDENTICAL"), "Analyzer comparison")
    return manifest(data)


def main(action, *args):
    if action == "freeze":
        with (I / ".install.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return freeze()
    if action == "stage":
        return print(stage(*args))
    build, tag, sha = target()
    if action == "target":
        if build == "v45":
            seed(tag)
            require(not (I / "install_run_160022.log").exists(), "active Thursday receipts")
        else:
            require(not ARCHIVE.exists() and not FIRST.exists(), "v45 workspace")
        print(build, tag, sha)
    elif action == "allow":
        values = pins(build)
        print(", ".join("'" + values[v] + "'" for v in ("v44", "v43", "v41", "v40")
                        if v in values and int(v[1:]) < int(build[1:])))
    elif action == "pin":
        require(build == "v45" and not FIRST.exists(), "attempt already pinned")
        FIRST.mkdir(mode=0o700)
        (FIRST / "target.env").write_bytes(read(I / "target.env"))
        (FIRST / SEEDS[0]).write_text(args[0] + "\n")
    elif action == "seal":
        for k in SEEDS[1:]:
            with (FIRST / k).open("xb") as f:
                f.write(read(I / k))
        seed(tag, True)
    elif action == "complete":
        require(build == "v45", "only v45")
        proof = completed(tag, sha)
        with (I / "v45_complete.sha256").open("xb") as f:
            f.write(proof)
    elif action == "seed":
        print(seed(tag, True))
    else:
        raise ValueError("action")


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError, KeyError, IndexError) as exc:
        sys.exit("STOP: " + str(exc))
