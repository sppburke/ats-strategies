"""Local v6 stage and resume tests. Stop the installer before its first job."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

KIT = Path(__file__).resolve().parents[1]
FUNDED = b"funded fixture"
EVAL = b"evaluation fixture"
PASS = b"pass fixture"


def digest(data):
    return hashlib.sha256(data).hexdigest()


class InstallV6(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.inst = self.root / "install_ff"
        self.inst.mkdir()
        for folder in ("install_fe", "src", "review_ff6", "impl_ff6", "installed"):
            (self.root / folder).mkdir()
        self.pins = self.inst / "pins_ff.env"
        shutil.copy(KIT / self.pins.name, self.pins)
        self.review = self.root / "review_ff6/FastFunded50K_v6.cs"
        self.impl = self.root / "impl_ff6/FastFunded50K.cs"
        self.source = self.root / "src/FastFunded50K.cs"
        self.target = self.inst / "target.env"
        self.fe = self.inst / "04_fe_sha256.txt"
        self.fp = self.inst / "04_fp_sha256.txt"
        for path in (self.review, self.impl, self.source):
            path.write_bytes(FUNDED)
        for name, data in (("FastFunded", FUNDED), ("FastEval", EVAL), ("FastPass", PASS)):
            (self.root / f"installed/{name}50K.cs").write_bytes(data)
        (self.root / "install_fe/pins.env").write_text(f"V44={digest(b'old')}\nV45={digest(EVAL)}\n")
        self.fe.write_text(digest(EVAL) + "\n")
        self.fp.write_text(digest(PASS) + "\n")
        self.target.write_text(f"BUILD=v6\nNEW={digest(FUNDED)}\nCHECK='FastFunded50K v6, module '\nTAG=1223\n")

        base = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot"
        stage = (KIT / "stage_ff.sh").read_text().replace(base, str(self.root))
        self.assertNotIn("/mnt/", stage)
        (self.inst / "stage_ff.sh").write_text(stage)
        # Use the real pin loader, header, skip condition, receipt comparisons
        # and generated PowerShell against files in this directory only.
        script = (KIT / "install_ff.sh").read_text().split('if step 1 "', 1)[0]
        script = script[script.index("say()"):].replace("bash /mnt/data/orderflox-research/box/guard.sh", "false")
        script = re.sub(r"^V33=.*$", "V33=" + digest(PASS), script, flags=re.M)
        script = re.sub(r"^\\\$dir = Join-Path .*", lambda _: r"\$dir = './installed'", script, flags=re.M)
        self.assertNotIn("/mnt/", script)
        self.assertNotIn("job.sh $", script)
        (self.root / "run.sh").write_text('echo called >> calls\npwsh -NoProfile -NonInteractive -File "$1"\n')
        prefix = 'set -uo pipefail\nB=$PWD; I=$B/install_ff; T=$PWD\nM() { cat; }\n'
        (self.inst / "install_ff.sh").write_text(prefix + script + '\necho "INSTALL $TAG DONE (header)"\n')

    def invoke(self, script, arg, expected=0):
        result = subprocess.run(["bash", str(self.inst / script), str(arg)], cwd=self.root, text=True,
                                capture_output=True, timeout=20,
                                env=dict(os.environ, ANYTIME="1", V6=digest(FUNDED), POWERSHELL_TELEMETRY_OPTOUT="1"))
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def pin(self):
        self.pins.write_text("V6=" + digest(FUNDED) + "\n")

    def mixed_pins(self):
        reviewed = f"V6={digest(FUNDED)}"
        previous = f"V5={digest(b'previous')}"
        for separator in (" ", "; "):
            for hidden in ("V6=UNREVIEWED_DO_NOT_INSTALL", reviewed, "V6 =bad"):
                for pair in ((previous, hidden), (hidden, previous)):
                    mixed = separator.join(pair)
                    yield reviewed + "\n" + mixed + "\n"
                    yield mixed + "\n" + reviewed + "\n"

    def test_v6_stage_complete_declarations(self):
        for declarations in self.mixed_pins():
            with self.subTest(declarations=declarations):
                self.pins.write_text(declarations)
                self.source.write_bytes(b"previous")
                self.target.write_bytes(b"previous target")
                staged = set(self.inst.glob("FastFunded50K_v6_*.cs"))
                self.invoke("stage_ff.sh", "v6", 2)
                self.assertEqual(self.source.read_bytes(), b"previous")
                self.assertEqual(self.target.read_bytes(), b"previous target")
                self.assertEqual(set(self.inst.glob("FastFunded50K_v6_*.cs")), staged)

    def test_v6_header_complete_declarations(self):
        for declarations in self.mixed_pins():
            with self.subTest(declarations=declarations):
                self.pins.write_text(declarations)
                self.invoke("install_ff.sh", 13, 9)
        self.assertFalse((self.root / "calls").exists())

    def test_v6_placeholder_and_stage(self):
        # The deployed file ends with the V6 declaration: the placeholder until the review, then the session's reviewed pin.
        self.assertRegex(self.pins.read_text().splitlines()[-1], r"^V6=(UNREVIEWED_DO_NOT_INSTALL|[0-9a-f]{64})$")
        self.source.write_bytes(b"previous")
        self.target.write_text("previous")
        for pin in ("UNREVIEWED_DO_NOT_INSTALL", "", "bad", "a"*64, digest(FUNDED)+"\nV6="+digest(FUNDED)):
            self.pins.write_text(f"V6={pin}\n")
            self.invoke("stage_ff.sh", "v6", 2)
        self.pin()
        for path in (self.review, self.impl):
            path.unlink()
            self.invoke("stage_ff.sh", "v6", 2)
            path.write_bytes(b"wrong")
            self.invoke("stage_ff.sh", "v6", 2)
            path.write_bytes(FUNDED)
        self.assertEqual(self.source.read_bytes(), b"previous")
        self.assertEqual(self.target.read_text(), "previous")
        self.fe.unlink()
        self.fp.unlink()
        output = self.invoke("stage_ff.sh", "v6")
        self.assertIn("src = v6", output)
        self.assertIn("DONE (header)", output)
        self.assertEqual(self.source.read_bytes(), FUNDED)
        self.assertIn("BUILD=v6\n", self.target.read_text())
        self.assertIn("CHECK='FastFunded50K v6, module '\n", self.target.read_text())
        self.assertIn("NEW=" + digest(FUNDED) + "\n", self.target.read_text())
        self.assertFalse((self.root / "calls").exists())

    def test_v6_header_rechecks_pin(self):
        self.invoke("install_ff.sh", 13, 9)
        self.pins.write_text("V6=" + digest(b"other") + "\n")
        self.invoke("install_ff.sh", 13, 9)
        self.pin()
        self.invoke("install_ff.sh", 13)
        self.target.write_text(self.target.read_text().replace("v6, module", "v5, module"))
        self.invoke("install_ff.sh", 13, 9)

    def test_v6_resume_requires_newest_saved_pin(self):
        self.pin()
        self.fe.write_text(digest(b"old") + "\n")
        for step in range(5, 13):
            self.invoke("install_ff.sh", step, 9)
        self.fe.unlink()
        self.invoke("install_ff.sh", 5, 9)
        for text in ("", "bad", digest(EVAL)+"\n\n", (digest(EVAL)+"\n") * 2):
            self.fe.write_text(text)
            self.invoke("install_ff.sh", 10, 9)
        self.fe.write_text(digest(EVAL) + "\n")
        self.fp.unlink()
        self.invoke("install_ff.sh", 12, 9)
        self.invoke("install_ff.sh", 4)
        self.assertFalse((self.root / "calls").exists())

    def test_v6_resume_checks_installed_files(self):
        self.pin()
        for step, filename in ((5, "FastEval"), (10, "FastPass"), (12, "FastFunded")):
            self.invoke("install_ff.sh", step)
            path = self.root / f"installed/{filename}50K.cs"
            old = path.read_bytes()
            path.write_bytes(b"changed")
            self.invoke("install_ff.sh", step, 9)
            path.write_bytes(old)
        self.assertEqual(len((self.root / "calls").read_text().splitlines()), 6)
        for reply in ("exit 0", "echo 'PLACEMENT OK'; exit 1"):
            (self.root / "run.sh").write_text(reply)
            self.invoke("install_ff.sh", 6, 9)

    def test_resume_binding_during_placement_check(self):
        self.pin()
        loader = self.root / "run.sh"
        original = loader.read_text()
        fe_pins = self.root / "install_fe/pins.env"
        for step, item, replacement in (
                (5, self.fe, digest(b"other")),
                (9, self.fp, digest(b"other")),
                (12, fe_pins, "V45=" + digest(b"other"))):
            with self.subTest(step=step):
                previous = item.read_bytes()
                try:
                    loader.write_text(original + 'exit_code=$?\n' +
                                      f'echo {replacement} > "{item}"\nexit "$exit_code"\n')
                    self.invoke("install_ff.sh", step, 9)
                    self.assertEqual(item.read_text(), replacement + "\n")
                finally:
                    item.write_bytes(previous)
        loader.write_text(original)
        self.invoke("install_ff.sh", 12)

    def test_resume_requires_independent_receipt(self):
        self.pin()
        for receipt in (self.fe, self.fp):
            with self.subTest(receipt=receipt.name):
                substitute = receipt.with_suffix(".other")
                receipt.rename(substitute)
                receipt.symlink_to(substitute)
                try:
                    self.invoke("install_ff.sh", 5, 9)
                finally:
                    substitute.replace(receipt)
        self.assertFalse((self.root / "calls").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
