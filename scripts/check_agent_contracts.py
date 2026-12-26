#!/usr/bin/env python3
"""Validate ats-strategies agent contracts, skill projections, links, CI YAML, and hygiene."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL_SKILLS = ROOT / ".agents" / "skills"
CLAUDE_SKILLS = ROOT / ".claude" / "skills"
REQUIRED_SKILLS = (
    "continuous-research",
    "dev-cycle",
    "feature-spec",
    "market-data-hub",
    "plan-review",
    "research-harness",
    "strategy-portfolio",
    "strategy-research",
)
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FENCE_RE = re.compile(r"```.*?```", re.S)
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")

FORBIDDEN_CONTRACT_TOKENS = (
    "pocket-demo/",
    "deriv-sota-",
    "deriv_trade_executor",
    "sentry-cli",
    "/home/",
    "/Users/",
)

SECRET_PATTERNS = (
    ("private_key", re.compile(r"BEGIN [A-Z ]*PRIVATE KEY")),
    (
        "cloud_or_api_token",
        re.compile(
            r"\b(?:AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|gh[pousr]_[0-9A-Za-z]{30,}|sk-ant-[A-Za-z0-9_-]{20,}|sk-[0-9A-Za-z]{32,})\b"
        ),
    ),
    (
        "session_cookie",
        re.compile(
            r"(?:substack\.sid|substack\.lli|cf_clearance|__cf_bm|connect\.sid|ats_member)[\"']?\s*[=:]\s*[\"']?[A-Za-z0-9%._-]{16,}"
        ),
    ),
    (
        "bearer_token",
        re.compile(r"Authorization[\"']?\s*[:=]\s*[\"']?Bearer\s+(?!\{|SECRET_TOKEN|<|\$)[A-Za-z0-9._~+/-]{20,}", re.I),
    ),
)

SHELL_SCRIPTS = (
    "scripts/ci_local.sh",
    "research-harness/scripts/sandbox.sh",
    "research-harness/scripts/run_phase1_worker.sh",
)

WORKFLOW_FILES = (
    ".github/workflows/ci.yml",
)


def fail(errors: list[str], path: Path | str, msg: str) -> None:
    rel = path.relative_to(ROOT) if isinstance(path, Path) and path.is_relative_to(ROOT) else path
    errors.append(f"{rel}: {msg}")


def _load_yaml(text: str) -> object:
    try:
        import yaml  # type: ignore
    except ImportError:
        return None
    return yaml.safe_load(text)


def parse_frontmatter(path: Path, expected_name: str, errors: list[str]) -> str | None:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        fail(errors, path, f"unreadable: {exc}")
        return None
    if not raw.startswith("---\n"):
        fail(errors, path, "missing opening YAML frontmatter '---'")
        return None
    end = raw.find("\n---\n", 4)
    if end == -1:
        fail(errors, path, "missing closing YAML frontmatter '---'")
        return None
    fm_text = raw[4:end]
    body = raw[end + 5 :]

    parsed = _load_yaml(fm_text)
    if parsed is not None:
        if not isinstance(parsed, dict):
            fail(errors, path, "frontmatter must parse as a YAML mapping")
        else:
            if parsed.get("name") != expected_name:
                fail(errors, path, f"frontmatter name must equal {expected_name!r}")
            desc = parsed.get("description")
            if not isinstance(desc, str) or not desc.strip():
                fail(errors, path, "frontmatter description must be a non-empty string")
    else:
        name_m = re.search(r"^name:\s*(\S+)\s*$", fm_text, re.M)
        if not name_m or name_m.group(1).strip("'\"") != expected_name:
            fail(errors, path, f"frontmatter name must equal {expected_name!r}")
        desc_m = re.search(r"^description:\s*(.+)$", fm_text, re.M)
        if not desc_m:
            fail(errors, path, "missing frontmatter description")
        else:
            val = desc_m.group(1).strip()
            if val in ("null", "~", "''", '""'):
                fail(errors, path, "empty or null frontmatter description")
            elif val in (">-", "|", ">", "|-"):
                after = fm_text[desc_m.end() :]
                block_lines = []
                for line in after.splitlines():
                    if not line.strip():
                        continue
                    if line.startswith((" ", "\t")):
                        block_lines.append(line.strip())
                    else:
                        break
                if not " ".join(block_lines).strip():
                    fail(errors, path, "empty multiline frontmatter description")

    if not body.strip():
        fail(errors, path, "skill body is empty")
    return raw


def check_markdown_links(path: Path, text: str, errors: list[str]) -> None:
    stripped = FENCE_RE.sub("", text)
    for match in LINK_RE.finditer(stripped):
        target = match.group(1).strip().split("#", 1)[0].strip()
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        if Path(target).is_absolute():
            fail(errors, path, f"absolute markdown link forbidden: {target!r}")
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.is_relative_to(ROOT):
            fail(errors, path, f"markdown link escapes repository root: {target!r}")
            continue
        if not resolved.exists():
            fail(errors, path, f"broken relative link: {target!r}")


def check_contract_text(path: Path, text: str, errors: list[str]) -> None:
    for token in FORBIDDEN_CONTRACT_TOKENS:
        if token.lower() in text.lower():
            fail(errors, path, f"forbidden cross-repo or machine-specific token {token!r}")
    for label, rx in SECRET_PATTERNS:
        if rx.search(text):
            fail(errors, path, f"secret pattern {label!r} matched")


def check_pass1_components(path: Path, errors: list[str]) -> None:
    if not path.is_file() or path.is_symlink():
        fail(errors, path, "missing regular Pass 1 component source")
        return
    forbidden = re.compile(
        r"20(?:2[2-9]|[3-9]\d)|(?:private|unseen)[\W_]*exam|(?<![a-z])exam(?:ination)?(?![a-z])"
        r"|research_yield_scorecard|sr_r2_s02|pass[\W_]*2", re.I
    )
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if forbidden.search(line):
            fail(errors, path, f"post-cutoff or private-exam reference on line {number}")


def check_workflows(errors: list[str]) -> None:
    for rel in WORKFLOW_FILES:
        p = ROOT / rel
        if not p.is_file():
            fail(errors, p, "required workflow file is missing")
            continue
        raw = p.read_text(encoding="utf-8")
        try:
            parsed = _load_yaml(raw)
        except Exception as exc:
            fail(errors, p, f"invalid YAML: {exc}")
            continue
        if parsed is None:
            fail(errors, p, "workflow YAML parser unavailable (install PyYAML)")
        elif not isinstance(parsed, dict):
            fail(errors, p, "workflow YAML must parse as a mapping")
        else:
            jobs = parsed.get("jobs", {})
            if isinstance(jobs, dict):
                for jname, job in jobs.items():
                    if not isinstance(job, dict):
                        continue
                    for idx, step in enumerate(job.get("steps", ()) or ()):
                        if isinstance(step, dict) and isinstance(step.get("run"), str):
                            res = subprocess.run(["bash", "-n"], input=step["run"], capture_output=True, text=True)
                            if res.returncode != 0:
                                fail(errors, p, f"job {jname} step {idx} bash -n failed: {res.stderr.strip()}")


def validate() -> list[str]:
    errors: list[str] = []

    agents = ROOT / "AGENTS.md"
    claude = ROOT / "CLAUDE.md"
    agents_txt = ""
    if agents.is_symlink() or not agents.is_file():
        fail(errors, agents, "must be the sole physical root contract file")
    else:
        agents_txt = agents.read_text(encoding="utf-8")
        if not agents_txt.strip():
            fail(errors, agents, "root contract file is empty")
        else:
            check_markdown_links(agents, agents_txt, errors)
            check_contract_text(agents, agents_txt, errors)

    if not claude.is_symlink():
        fail(errors, claude, "must be a relative symlink to AGENTS.md")
    else:
        target = str(claude.readlink())
        if target != "AGENTS.md":
            fail(errors, claude, f"expected symlink target 'AGENTS.md', got {target!r}")
        if claude.resolve() != agents.resolve():
            fail(errors, claude, "does not resolve to AGENTS.md")

    if CANONICAL_SKILLS.is_symlink() or not CANONICAL_SKILLS.is_dir():
        fail(errors, CANONICAL_SKILLS, "must be a physical directory")
        return errors
    if CLAUDE_SKILLS.is_symlink() or not CLAUDE_SKILLS.is_dir():
        fail(errors, CLAUDE_SKILLS, "must be a physical projection directory")
        return errors

    found_skills: list[str] = []
    for entry in sorted(CANONICAL_SKILLS.iterdir(), key=lambda p: p.name):
        name = entry.name
        if not NAME_RE.fullmatch(name):
            fail(errors, entry, "skill directory must be lowercase kebab-case")
            continue
        if entry.is_symlink() or not entry.is_dir():
            fail(errors, entry, "canonical skill entry must be a physical directory")
            continue
        found_skills.append(name)
        for child in entry.rglob("*"):
            if child.is_symlink():
                fail(errors, child, "canonical skill tree must not contain symlinks")
        skill_md = entry / "SKILL.md"
        if skill_md.is_symlink() or not skill_md.is_file():
            fail(errors, skill_md, "must be a regular file")
            continue
        raw = parse_frontmatter(skill_md, name, errors)
        if raw is not None:
            check_markdown_links(skill_md, raw, errors)
            check_contract_text(skill_md, raw, errors)

    for req in sorted(set(REQUIRED_SKILLS) - set(found_skills)):
        fail(errors, CANONICAL_SKILLS / req, "required skill is missing")

    if agents_txt.strip():
        routing_m = re.search(r"^##\s+Workflow routing\s*$([\s\S]*?)(?=^#{1,2}\s+|\Z)", agents_txt, re.M)
        if routing_m is None:
            fail(errors, agents, "missing '## Workflow routing' section")
        else:
            routing_body = routing_m.group(1)
            for skill in found_skills:
                ref = f".agents/skills/{skill}/SKILL.md"
                if ref not in routing_body:
                    fail(errors, agents, f"missing routing reference to {ref!r} inside '## Workflow routing'")

    projected = sorted(CLAUDE_SKILLS.iterdir(), key=lambda p: p.name)
    projected_names = [p.name for p in projected]
    if projected_names != found_skills:
        fail(errors, CLAUDE_SKILLS, f"projection names {projected_names!r} != canonical {found_skills!r}")

    for name in found_skills:
        proj = CLAUDE_SKILLS / name
        canon = CANONICAL_SKILLS / name
        expected = f"../../.agents/skills/{name}"
        if not proj.is_symlink():
            fail(errors, proj, "must be a relative directory symlink")
            continue
        if str(proj.readlink()) != expected:
            fail(errors, proj, f"expected symlink target {expected!r}, got {str(proj.readlink())!r}")
        if proj.resolve() != canon.resolve():
            fail(errors, proj, "does not resolve to canonical skill directory")

    # Hygiene scan using NUL-delimited git ls-files aligned with .gitignore.
    tracked_raw = subprocess.check_output(
        ["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
    )
    tracked = [p for p in tracked_raw.decode("utf-8", errors="surrogateescape").split("\0") if p]
    for rel in tracked:
        name_low = Path(rel).name.lower()
        low = rel.lower()
        if (
            low.endswith(".har")
            or name_low == ".env"
            or name_low.startswith(".env.")
            or (name_low.startswith("cookies") and name_low.endswith(".json"))
            or "/.secrets/" in f"/{low}"
            or low.startswith(".secrets/")
        ):
            fail(errors, rel, "forbidden session/secret file tracked or unignored")
        if rel.startswith(("scripts/", ".github/workflows/")):
            p = ROOT / rel
            if p.is_file():
                try:
                    txt = p.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    fail(errors, p, "non-UTF8 file in scripts/workflows")
                    continue
                for label, rx in SECRET_PATTERNS:
                    if rx.search(txt):
                        fail(errors, p, f"secret pattern {label!r} matched")

    for rel in SHELL_SCRIPTS:
        p = ROOT / rel
        if not p.is_file():
            fail(errors, p, "required shell script is missing")
            continue
        res = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            fail(errors, p, f"bash -n failed: {res.stderr.strip()}")

    for name, cutoff in (("DEV_TRAIN_PASS1_PRIORS.md", 2021), ("DEV_TRAIN_PRIORS.md", 2023)):
        path = ROOT / "research-harness" / "packs" / name
        if not path.is_file():
            fail(errors, path, "missing pass-specific priors")
            continue
        text = path.read_text(encoding="utf-8")
        for token in ("EXAM_PASS", "EXAM_FAIL", "sr_r2_s02"):
            if token in text:
                fail(errors, path, f"private-exam token {token!r} in development priors")
        for year in set(re.findall(r"(?<!seed )(?<!\d)20[2-9]\d(?!\d)", text)):
            if int(year) > cutoff:
                fail(errors, path, f"year {year} outside the development cutoff {cutoff}")

    check_pass1_components(ROOT / "research-harness/src/harness/pass1_components.py", errors)
    check_workflows(errors)
    return errors


def main() -> int:
    errors = validate()
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    found = [p.name for p in CANONICAL_SKILLS.iterdir() if p.is_dir()] if CANONICAL_SKILLS.is_dir() else []
    print(f"OK: agent contracts, {len(found)} skills, symlinks, links, CI YAML, shell syntax, and hygiene verified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
