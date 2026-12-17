#!/usr/bin/env python3
"""Offline stub ssh binary for live_watch tests. Never opens any network connection."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def main() -> int:
    argv = sys.argv[1:]
    # Parse -o options, -i, -p, --, target, remote_cmd
    opts = []
    key_path = None
    port = None
    pos = []
    i = 0
    end_opts = False
    while i < len(argv):
        tok = argv[i]
        if not end_opts and tok == "--":
            end_opts = True
            i += 1
            continue
        if not end_opts and tok in ("-o", "-i", "-p"):
            val = argv[i + 1] if i + 1 < len(argv) else ""
            if tok == "-o":
                opts.append(val)
            elif tok == "-i":
                key_path = val
            elif tok == "-p":
                port = val
            i += 2
            continue
        pos.append(tok)
        i += 1

    target = pos[0] if len(pos) >= 1 else ""
    remote_cmd = pos[1] if len(pos) >= 2 else ""

    log_path = os.environ.get("STUB_SSH_LOG", "")
    if log_path:
        with open(log_path, "a", encoding="utf-8") as fh:
            fh.write(
                json.dumps(
                    {
                        "opts": opts,
                        "key": key_path,
                        "port": port,
                        "target": target,
                        "cmd": remote_cmd,
                    }
                )
                + "\n"
            )

    # Assert required fail-closed SSH options were passed by live_check.sh
    required = {
        "BatchMode=yes",
        "StrictHostKeyChecking=yes",
        "GlobalKnownHostsFile=/dev/null",
        "IdentitiesOnly=yes",
        "PasswordAuthentication=no",
        "RequestTTY=no",
    }
    if not required.issubset(set(opts)) or not any(o.startswith("UserKnownHostsFile=") for o in opts) or not key_path:
        sys.stderr.write("stub_ssh: missing required hardened SSH options\n")
        return 99

    mode = os.environ.get("STUB_SSH_MODE", "file")
    if mode == "fail":
        sys.stderr.write("ssh: connect to host 192.0.2.10 port 22: Connection timed out (secret_stderr_marker)\n")
        return int(os.environ.get("STUB_SSH_RC", "255"))

    if mode == "refused":
        sys.stdout.write("REFUSED: disallowed request\n")
        return 126

    if mode == "file":
        src = Path(os.environ["STUB_SSH_STDOUT_FILE"]).read_text(encoding="utf-8")
        # If remote_cmd includes a numeric offset and STUB_SSH_DYNAMIC_SLICE=1, dynamically slice full fixture output
        m = re.fullmatch(r"state (FastEval50K|FastFunded50K)(?: (0|[1-9][0-9]{0,7}))?", remote_cmd)
        if os.environ.get("STUB_SSH_DYNAMIC_SLICE") == "1" and m and m.group(2):
            offset = int(m.group(2))
            out_lines = []
            logs = []
            for ln in src.splitlines():
                if ln.startswith("log: "):
                    logs.append(ln[5:])
                else:
                    out_lines.append(ln)
            # Re-read raw unmasked hash helper from STUB_SSH_RAW_LOG_FILE if provided
            raw_log_file = os.environ.get("STUB_SSH_RAW_LOG_FILE", "")
            raw_lines = Path(raw_log_file).read_text(encoding="utf-8").splitlines() if raw_log_file else logs
            import hashlib
            if offset > len(raw_lines):
                prefix_sha = "beyond_eof"
                beyond = "True"
                sent = []
            else:
                prefix_sha = hashlib.sha256("\n".join(raw_lines[:offset]).encode("utf-8")).hexdigest()
                beyond = "False"
                sent = logs[offset:]
            patched = []
            for ln in out_lines:
                if ln.startswith("log.prefix_sha256="):
                    patched.append("log.prefix_sha256=" + prefix_sha)
                elif ln.startswith("log.since="):
                    patched.append(f"log.since={offset}")
                elif ln.startswith("log.since_beyond_eof="):
                    patched.append("log.since_beyond_eof=" + beyond)
                elif ln.startswith("log.sent="):
                    patched.append(f"log.sent={len(sent)}")
                else:
                    patched.append(ln)
            for l in sent:
                patched.append("log: " + l)
            sys.stdout.write("\n".join(patched) + "\n")
        else:
            sys.stdout.write(src)
        return int(os.environ.get("STUB_SSH_RC", "0"))

    if mode == "dispatch_pwsh":
        pwsh = os.environ["STUB_PWSH_BIN"]
        dispatch = os.environ["STUB_DISPATCH_PS1"]
        nt_dir = os.environ["STUB_NT_DIR"]
        verify_ps1 = os.environ["STUB_VERIFY_PS1"]
        state_ps1 = os.environ["STUB_STATE_PS1"]
        env = dict(os.environ)
        env["SSH_ORIGINAL_COMMAND"] = remote_cmd
        p = subprocess.run(
            [
                pwsh,
                "-NoProfile",
                "-NonInteractive",
                "-File",
                dispatch,
                "-NinjaTraderDir",
                nt_dir,
                "-VerifyScript",
                verify_ps1,
                "-StateScript",
                state_ps1,
                "-VerifyBot",
                os.environ.get("STUB_VERIFY_BOT", "FastEval50K"),
                "-VerifyBuild",
                os.environ.get("STUB_VERIFY_BUILD", "v44"),
                "-VerifySha256",
                os.environ.get("STUB_VERIFY_SHA256", "a" * 64),
            ],
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )
        out = p.stdout
        if os.environ.get("STUB_SSH_SIMULATE_NT") == "1":
            out = out.replace("nt.running=False\n", "nt.running=True\n").replace(
                "nt.processCount=0\n", "nt.processCount=1\n"
            )
            # Replay the real sampling interval and heartbeat ages at the synthetic slot time.
            from datetime import datetime
            first = re.search(r"^nowUtc=(.+)$", out, re.M)
            if first:
                shift = datetime.fromisoformat(env["LIVE_NOW_UTC"]) - datetime.fromisoformat(first[1])
                def shifted(m):
                    dt = datetime.fromisoformat(m[2]) + shift
                    return m[1] + dt.strftime("%Y-%m-%dT%H:%M:%S.%f") + "0Z"
                out = re.sub(r"^((?:nowUtc2?|hb[12]\.(?:dispatchUtc|lastCompletedAuditUtc))=)(.+)$",
                             shifted, out, flags=re.M)
        sys.stdout.write(out)
        sys.stderr.write(p.stderr)
        return p.returncode

    sys.stderr.write("stub_ssh: unknown mode\n")
    return 98


if __name__ == "__main__":
    sys.exit(main())
