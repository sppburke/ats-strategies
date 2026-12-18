"""Offline regression tests. Execute only the pin block, PS predicate and step 12 on fixtures."""
import hashlib
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]
INSTALL = (KIT / "install_ff.sh").read_text()
OLD = hashlib.sha256(b"old fixture").hexdigest()
NEW = hashlib.sha256(b"new fixture").hexdigest()


class InstallTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        (self.root / "install_fe").mkdir()

    def check_pin(self, lines, installed=b"new fixture", error=None, mismatch=False):
        (self.root / "install_fe/pins.env").write_text(lines)
        (self.root / "FastEval50K.cs").write_bytes(installed)
        # Extract the real Bash loader and expand only the real step-4 check.
        # No target.env, guard, transfer, job or installer entry point is run.
        loader = INSTALL[INSTALL.index('[ -r "$B/install_fe/pins.env"'):INSTALL.index('[[ "${NEW:-}')]
        predicate, = [line for line in INSTALL.splitlines() if line.startswith(r'if (\$fe ')]
        script = ('set -uo pipefail\nB=$PWD\nstop() { echo "$*"; exit 9; }\n' + loader
                  + 'cat <<PS\n' + predicate + '\nPS\n')
        result = subprocess.run(["bash", "-c", script], cwd=self.root, text=True, capture_output=True,
                                env=dict(os.environ, V45=NEW), timeout=10)
        if error:
            self.assertEqual(result.returncode, 9)
            self.assertIn("V45", result.stdout)
            self.assertIn(error, result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        code = "$ErrorActionPreference='Stop'\n$fe=(Get-FileHash ./FastEval50K.cs -Algorithm SHA256).Hash.ToLowerInvariant()\n"
        check = subprocess.run(["pwsh", "-NoProfile", "-NonInteractive", "-Command", code + result.stdout],
                               cwd=self.root, text=True, capture_output=True, timeout=20)
        if mismatch:
            self.assertNotEqual(check.returncode, 0)
            self.assertIn("FastEval50K.cs", check.stderr)
        else:
            self.assertEqual(check.returncode, 0, check.stderr)

    def test_v45(self):
        self.check_pin(f"V44={OLD}\nV45={NEW}\n")

    def test_placeholder(self):
        self.check_pin(f"V44={OLD}\nV45=UNREVIEWED_DO_NOT_INSTALL\n", error="not pinned")

    def test_invalid(self):
        for value in ("", "abcd", "z" * 64, NEW + "0", "'bad\npin'"):
            with self.subTest(length=len(value)):
                self.check_pin(f"V44={OLD}\nV45={value}\n", error="not pinned" if not value else "sha256")

    def test_bad_declaration_cannot_fall_back(self):
        self.check_pin(f"V45 =invalid\nV44={OLD}\n", error="malformed")
        self.check_pin(f"V45=UNREVIEWED_DO_NOT_INSTALL\nV45={NEW}\n", error="duplicated")

    def test_complete_declarations(self):
        for line in (f"V45=UNREVIEWED_DO_NOT_INSTALL V45={NEW}",
                     f"V45={OLD}; V45={NEW}",
                     f"export V45={OLD} V45={NEW}",
                     f"export V45={OLD}; export V45={NEW}",
                     f"V44={OLD} V45={NEW}",
                     f"export V45={NEW} V45",
                     f"V45={NEW} V45 =bad",
                     f"export V45= {NEW}",
                     f"export V45 =bad"):
            with self.subTest(line=line):
                self.check_pin(f"{line}\nV44={OLD}\n", error="malformed")

    def test_exported_v45(self):
        self.check_pin(f"V44={OLD}\nexport V45={NEW}\n")

    def test_legacy_without_v45(self):
        self.check_pin(f"V44={OLD}\n", installed=b"old fixture")

    def test_old_install_refused(self):
        self.check_pin(f"V45={NEW}\nV44={OLD}\n", installed=b"old fixture", mismatch=True)

    def test_fresh_funded_folder(self):
        nt = self.root / "Documents/NinjaTrader 8"
        (nt / "db").mkdir(parents=True)
        synthetic = "DEMO" + str(7)
        with sqlite3.connect(nt / "db/NinjaTrader.sqlite") as db:
            db.execute("CREATE TABLE Accounts(Name,DisplayName)")
            db.execute("INSERT INTO Accounts VALUES (?,?)", (synthetic, synthetic))
        (nt / "FastEval50K").mkdir()
        (nt / "FastEval50K" / (synthetic + ".txt")).touch()
        funded = nt / "FastFunded50K"
        funded.mkdir()
        for count in (0, 1):
            if count:
                (funded / (synthetic + ".txt")).touch()
            check = subprocess.run([sys.executable, "-IB", KIT / "12_state_check.py"], cwd=self.root,
                                   env=dict(os.environ, HOME=str(self.root)), text=True, capture_output=True, timeout=10)
            self.assertEqual(check.returncode, count)
            self.assertTrue(f"DEMO files now: {count}" in check.stdout)
            self.assertFalse(synthetic in check.stdout + check.stderr)
        self.assertIn('job_ok $I/12_state_check.txt && grep -qx "DEMO files now: 0"', INSTALL)


if __name__ == "__main__":
    unittest.main(verbosity=2)
