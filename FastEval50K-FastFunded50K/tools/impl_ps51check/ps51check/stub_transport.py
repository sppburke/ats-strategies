"""Offline-only stand-in for the two box transports. No production fallback."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys

home = Path(os.environ["HOME"])
kind, source, seconds, arg = sys.argv[1:]
source = Path(source)
name = source.stem.removeprefix(kind+"-")
assert kind in ("swap", "install") and source.stem == kind+"-"+name
assert source.is_relative_to(home) and Path(__file__).resolve().is_relative_to(home)
assert seconds == ("120" if name == "hold" else "30")
assert re.fullmatch(r"[0-9:T.Z+-]*[a-f0-9]*" if kind == "install" else r"[a-zA-Z0-9:_.-]*", arg)
assert bool(arg) == (name == "writer")

# Match the real sed and iconv/base64 pipeline before any Linux adaptation.
data = subprocess.check_output(["sed", "-e", f"s/__SINCE__/{arg}/", source])
utf16 = subprocess.check_output(["iconv", "-f", "UTF-8", "-t", "UTF-16LE"], input=data)
encoded = subprocess.check_output(["base64", "-w0"], input=utf16)
assert 0 < len(encoded) < 8100
wire = base64.b64decode(encoded, validate=True).decode("utf-16le")
assert data == wire.encode("ascii") and "__SINCE__" not in wire
uid, = set(re.findall(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", wire))
audit = home / "audit"
i = len(list(audit.glob("*.wire")))
stem = f"{i:02d}-{kind}-{name}"
(audit / (stem+".wire")).write_bytes(data)
with (home/"calls").open("a") as f:
    print(json.dumps([stem, uid, len(encoded), arg]), file=f)

fault = os.environ.get("FAULT")
# A fast dummy reply is enough to test the local decision to recheck a guard.
if fault in ("guard_next", "guard_cleanup"):
    print("SEEDED" if name == "setup" else "GONE")
    sys.exit(0)

root = home / "ats/tmp/ps51check" / uid
env = dict(os.environ, SYNTHETIC=str(root), DOCS=str(root/"Documents"))
if name == "writer":
    # All non-path, non-clock bytes must survive, including Get-Process.
    local = wire.replace("'C:\\ats\\tmp\\ps51check\\" + uid + "'", "$env:SYNTHETIC")
    local = local.replace(r'"$u\Documents"', "$env:DOCS")
    local = local.replace("[DateTimeOffset]::UtcNow", "$clock").replace("[datetime]::UtcNow", "$clock.UtcDateTime")
    assert "GetFolderPath" not in local and "USERPROFILE" not in local and "C:\\" not in local
    assert local.count("$env:SYNTHETIC") == local.count("$env:DOCS") == 1
else:
    # Helpers have no regexes. Map the sandbox drive and host-version object.
    local = wire.replace(r"C:\ats", str(home/"ats")).replace("\\", "/")
    if fault != "version":
        local = local.replace("$PSVersionTable", "$fixtureVersion")
path = audit / (stem+".ps1")
path.write_bytes(local.encode("ascii"))
p = subprocess.run([os.environ["PWSH"], "-NoLogo", "-NoProfile", "-NonInteractive",
                    "-File", home/"host.ps1", path], env=env, capture_output=True, timeout=int(seconds))
(audit / (stem+".out")).write_bytes(str(p.returncode).encode()+b"\n"+p.stdout+p.stderr)
out, err, rc = p.stdout, p.stderr, p.returncode
if name == "writer" and out == b"SWAP OK\n":
    folder = root / "Documents/NinjaTrader 8/FastEval50K"
    if fault == "corrupt":
        (folder/"DEMO12345678.txt").write_bytes(b"corrupted\n")
    if fault == "archive":
        next((folder.parent/"FastEval50K_archive").glob("*/*.marked")).write_bytes(b"bad")
    if fault == "noise":
        out += b"PRIVATE DEMO98765432\n"
    if fault == "stderr":
        err += b"PRIVATE DEMO98765432\n"
if name == "writer" and out == b"STOP: changed\n":
    if fault == "false_exit":
        rc = 0
    if fault == "changed_sidecar":
        (root/"Documents/NinjaTrader 8/FastEval50K/DEMO12345678.log").write_bytes(b"bad")
if name == "setup" and fault == "owner":
    (root/"owner").write_text("different")
    rc = 1
if name == "setup" and fault == "link":
    (root/"unexpected").symlink_to(home/"canary", target_is_directory=True)
    rc = 1
if name == "cleanup" and fault == "lost_cleanup":
    out = b""
sys.stdout.buffer.write(out)
sys.stderr.buffer.write(err)
sys.exit(rc)
