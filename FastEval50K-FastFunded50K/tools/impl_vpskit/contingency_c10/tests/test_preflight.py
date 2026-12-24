"""Run on the untouched local kits. All writes and PS inputs are disposable fixtures."""
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import textwrap
import unittest

C10 = Path(__file__).resolve().parents[1]
KIT = C10.parent
BOT = KIT.parent
BUNDLE = KIT / "vps_bundle"
SATURDAY = (KIT / "SATURDAY_RUN.md").read_text()


def saturday_notes():
    """The workspace copy (BOT.parent/notes) when present, else the deployed session notes (session fix 18 Dec:
    tests must also run in the deployed layout and in NOTES/run_all_suites.sh copies)."""
    for candidate in (os.environ.get("FE_SATURDAY_NOTES"), BOT.parent / "notes/SATURDAY_1219.md",
                      "/mnt/data/ats-strategies-backtests/NOTES/SATURDAY_1219.md"):
        if candidate and Path(candidate).is_file():
            return Path(candidate)
    raise unittest.SkipTest("SATURDAY_1219.md not found")


def step(number):
    return SATURDAY.split(f"\n{number}. **[", 1)[1].split(f"\n{number+1}. **[", 1)[0]


def ignore_transient(directory, names):
    skipped = set()
    for item in names:
        if item == "__pycache__" or item.startswith(".handoff-test."):
            skipped.add(item)
            continue
        try:
            mode = (Path(directory) / item).lstat().st_mode
        except FileNotFoundError:
            skipped.add(item)
            continue
        if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            skipped.add(item)
    return skipped


def copy_kit(source, destination):
    shutil.copytree(source, destination, ignore=ignore_transient)


class Preflight(unittest.TestCase):
    def test_copy_kit_ignores_transient_files(self):
        with tempfile.TemporaryDirectory() as scratch:
            source_tree = Path(scratch) / "source"
            copied = Path(scratch) / "copied"
            nested = source_tree / "nested"
            nested.mkdir(parents=True)
            (nested / "keep").touch()
            for transient in (source_tree / ".handoff-test.offline", nested / "__pycache__"):
                transient.mkdir()
                (transient / "scratch").touch()
            (nested / "alias").symlink_to("keep")
            os.mkfifo(nested / "pipe")
            copy_kit(source_tree, copied)
            self.assertEqual({str(entry.relative_to(copied)) for entry in copied.rglob("*")},
                             {"nested", "nested/keep"})

    def test_before_writes(self):
        block = (C10 / "APPLY.md").read_text().split("```bash\n", 1)[1].split("```", 1)[0]
        for choice, change in (("case1", "omit"), ("case1", "reorder"), ("case2", "reorder"),
                               ("case1", "extra"), ("case2", "nested")):
            with self.subTest(choice=choice, change=change), tempfile.TemporaryDirectory() as temp:
                root = Path(temp)
                for name in ("impl_vpskit", "impl_livewatch", "impl_livehandoff"):
                    copy_kit(BOT / name, root / name)
                work = root / "impl_vpskit/contingency_c10"
                manifest = work / choice / "SHA256SUMS"
                rows = manifest.read_bytes().splitlines(keepends=True)
                if change == "omit":
                    manifest.write_bytes(b"".join(rows[:-1]))
                elif change == "reorder":
                    manifest.write_bytes(b"".join(reversed(rows)))
                else:
                    folder = work.parent / "vps_bundle"
                    if change == "nested":
                        folder /= "later_funded"
                    (folder / ".unlisted").touch()
                before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                result = subprocess.run(["bash"], cwd=work, input=f"choice={choice}\n" + block,
                                        text=True, capture_output=True, timeout=15)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
                self.assertNotIn("checking file", result.stdout)

    def test_transfer_inventory(self):
        block = textwrap.dedent(step(15).split("```bash\n", 1)[1].split("```", 1)[0])
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "staging"
            shutil.copytree(BUNDLE, folder)
            for extra in (False, True):
                if extra:
                    (folder / "later_funded/.extra").touch()
                result = subprocess.run(["bash"], cwd=folder, input=block, text=True,
                                        capture_output=True, timeout=10)
                self.assertEqual(result.returncode == 0, not extra)

    def invoke(self, folder, script, *args):
        result = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-File", BUNDLE / script,
                                 "-Bot", "FastEval50K", "-NinjaTraderDir", folder, *args],
                                text=True, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 1)
        self.assertFalse(result.stderr)
        return result.stdout.splitlines()

    def test_state_folder(self):
        with tempfile.TemporaryDirectory() as temp:
            state = Path(temp) / "FastEval50K"
            for expected in ("state_dir_missing", "no_live_stem"):
                if expected == "no_live_stem":
                    state.mkdir()
                self.assertIn("error=" + expected, self.invoke(temp, "live_state_read.ps1"))
        self.assertNotIn("or pre-create", step(18))
        self.assertIn("state_dir_missing", step(20))
        self.assertIn("no_live_stem", step(20))
        self.assertIn("state_folder_exists: no", step(26))
        for phrase in ("NinjaTrader creates", "permissions", "livewatch_ro", "read-only"):
            self.assertIn(phrase, step(29))

    def test_preinstall(self):
        guide = (KIT / "docs/SETUP_HOST.md").read_text()
        verify = next(line for line in guide.splitlines() if "`verify` must run" in line)
        pin = (BUNDLE / "SHA256SUMS").read_text().split()[0]
        with tempfile.TemporaryDirectory() as temp:
            custom = Path(temp) / "bin/Custom"
            (custom / "Strategies").mkdir(parents=True)
            for present in (False, True):
                with self.subTest(present=present):
                    reasons = {"source_missing", "unexpected_matching_source_count"}
                    if present:
                        (custom / "NinjaTrader.Custom.dll").write_bytes(b"unrelated local fixture")
                        reasons.update(("dll_missing_build_text", "unexpected_matching_bot_build_texts_count",
                                        "dll_missing_namespace"))
                    else:
                        reasons.add("dll_missing")
                    lines = self.invoke(temp, "verify_live_install.ps1", "-Build", "v45", "-ExpectedSha256", pin)
                    self.assertIn("RESULT: FAIL", lines)
                    self.assertIn("source_exists: no", lines)
                    self.assertEqual({s.split(": ")[1] for s in lines if s.startswith("failed_check: ")}, reasons)
                    for reason in sorted(reasons):
                        self.assertIn(reason, verify)

    def test_fleet_restart_checklists(self):
        for guide in (KIT / "MONDAY_GOLIVE_V46.md", KIT / "docs/SETUP_HOST.md"):
            with self.subTest(guide=guide.name):
                checks = guide.read_text().split("**Before enabling trading on Jan 4", 1)[1]
                restart, morning = checks.split("**At 08:31 CT**", 1)
                procedure = os.path.relpath(BOT / "impl_fleet/README.md", guide.parent)
                for phrase in ("preserve all prior Fleet evidence", "flat and stopped", f"]({procedure}#L114)",
                               "missed closes", "changed `runTag`", "verify the strategy build and source SHA-256 pins",
                               'history.tradeDate = "2027-01-04"', "off_until"):
                    self.assertIn(phrase, restart)
                self.assertIn("FLEET OK morning", morning)

    def test_friday_branches(self):
        schedule = saturday_notes().read_text().split("## D.")[1].split("## E.")[0]
        self.assertIn("decision 31", schedule)
        success, fallback = schedule.split("If Friday’s v45 install fails")
        for text in ("If Friday’s v45 install succeeds", "reverify", "A2–A13"):
            self.assertIn(text, success)
        for text in ("v44 installed and off", "install v45", "Monday 21 Dec", "16:00 CT", "prerequisites"):
            self.assertIn(text, fallback.split("**Monday 21 Dec.**")[0])

    def test_first_trade_instructions(self):
        guide = (BOT / "impl_livewatch/live_watch/RUNBOOK_live_watch.md").read_text()
        for passage in (guide, step(19), step(30), step(34)):
            self.assertIn("LIVE_EXPECTED_VERIFIED_FEE=-1", passage)
        self.assertNotIn("temporarily acknowledging", guide)
        self.assertIn("CashOnlyEntryPerMicro=-1", guide)
        self.assertIn("CashOnlyEntryPerMicro=-1", step(32))
        self.assertIn("LIVE_EXPECTED_VERIFIED_FEE=<verified live round turn>", step(34))


if __name__ == "__main__":
    unittest.main(verbosity=2)
