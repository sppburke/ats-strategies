"""Synthetic kit and clock. No production command paths in any invoked script."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
MVID = "abcde123-4567-89ab-cdef-123456789abc"
SOURCE = b"// synthetic FastEval50K v45, module "
PIN = sha256(SOURCE).hexdigest()
ATTEMPT = "fasteval_eval_base_1218_20261218161009452"
BANNER = f"FastEval50K v45, module {MVID}, Calculate=OnBarClose\n"


def put(p, s):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(s if isinstance(s, bytes) else s.encode())


class Mirror(unittest.TestCase):
    kit = ROOT

    def setUp(self):
        self.b = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.i = self.b / "install_fe"
        self.h = self.b / "rehearsal_fe"
        self.arc = self.i / "archive_v44_20261217"
        self.h.mkdir()
        self.assertTrue((self.kit / "install_fe/identity.py").exists(), "no v45 freeze/identity gate")
        shutil.copytree(self.kit / "install_fe", self.i, ignore=shutil.ignore_patterns("tests", "archive_v44_*"))
        self.addCleanup(self.unlock)
        put(self.b / "review_v45/FastEval50K_v45.cs", SOURCE)
        put(self.b / "impl_v45/FastEval50K.cs", SOURCE)
        put(self.b / "src/FastEval50K.cs", b"old")
        self.pin = self.i / "pins.env"
        self.pins = self.pin.read_text().replace("UNREVIEWED_DO_NOT_INSTALL", PIN)
        put(self.pin, self.pins)
        self.env = dict(PATH=str(self.b / "bin") + ":/usr/bin:/bin", HOME=str(self.b), PYTHONDONTWRITEBYTECODE="1",
                        CLOCK="2026-12-18 16:05:15")
        put(self.b / "bin/date", '#!/bin/bash\nexec /usr/bin/date -d "$CLOCK" "$@"\n')
        (self.b / "bin/date").chmod(0o700)
        # A preflight regression cannot dispatch to a real tool.
        p = self.i / "install_fe.sh"
        p.write_text(re.sub(r"/(?:mnt/data|tmp/claude-1000)/[^ ;\n]+", str(self.b/"unavailable"), p.read_text()))
        self.assertNotIn("/mnt/data/", p.read_text())

    def unlock(self):
        if self.arc.exists():
            self.arc.chmod(0o700)
            for folder in self.arc.rglob("*"):
                if not folder.is_symlink() and folder.is_dir():
                    folder.chmod(0o700)

    def call(self, *cmd, ok=True, **env):
        r = subprocess.run(cmd, env={**self.env, **env}, cwd=self.b, capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode == 0, ok, r.stdout[-700:] + r.stderr[-600:])
        return r.stdout

    def ident(self, *args, **kw):
        return self.call(sys.executable, "-IB", self.i / "identity.py", *args, **kw)

    def stage(self, **kw):
        return self.call("bash", self.i / "stage_fe.sh", "v45", **kw)

    def ready(self):
        self.ident("freeze")
        self.stage()

    def seed(self):
        self.ident("pin", ATTEMPT)
        for k,v in (("seed_attempt", ATTEMPT+"\n"), ("loaded_mvid", MVID+"\n"), ("seed_output_verified", BANNER)):
            put(self.i / ("10_"+k+".txt"), v)
        self.ident("seal")

    def generated_receipts(self):
        shutil.copyfile(self.arc/"ntlog_count.ps1", self.i/"ntlog_count.ps1")
        old_id = (self.arc / "10_loaded_mvid.txt").read_text().strip()
        v44 = (self.arc / "target.env").read_text().split("NEW=")[1][:64]
        for src in self.arc.rglob("*"):
            relative = src.relative_to(self.arc)
            if not src.is_file() or not re.match("[01][0-9]_", relative.parts[0]):
                continue
            if relative.parts[0].startswith(("10_seed", "10_loaded", "12_")):
                continue
            # Regressions must reproduce the real CSVs byte for byte, even numeric dates.
            if src.suffix == ".csv":
                shutil.copyfile(src, self.i / relative)
                continue
            raw = src.read_bytes()
            for old, new in ((v44, PIN), (v44[:16], PIN[:16]), (old_id,MVID), (old_id[:8], MVID[:8]),
                             ("v44","v45"), ("1217","1218")):
                raw = raw.replace(old.encode(),new.encode())
            put(self.i / relative, raw)

    def retained(self):
        self.ready()
        self.seed()
        self.generated_receipts()
        put(self.i / "v45.progress", PIN + "-1218-retained 12\n")
        for step in ("00", "12"):
            put(self.i / (step+"_state_check.txt"), "DEMO files now: 5\nRETAINED R3 VERIFIED\n\n[exit 0]\n")
            put(self.i / (step+"_account_check.txt"), "profile: RETAINED_ACCOUNT 2026-12-18\nnew executions 0, new orders 0\n"
                "view: DEMO orders 12, executions 7, cash 50542.70\nchecks: 180, failed 0\nRESULT: RECONCILED\n")
        self.ident("complete")
