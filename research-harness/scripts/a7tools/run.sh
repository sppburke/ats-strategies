#!/usr/bin/env bash
# Run a local PowerShell script on a7-max as codexops: a7/run.sh <script.ps1>  (sent base64-encoded, UTF-16LE)
# When the time is up, the PowerShell process on a7-max is ended too (2026-11-30: three of mine had stayed there and slowed the bar loads).
set -uo pipefail
b64=$(iconv -f UTF-8 -t UTF-16LE "$1" | base64 -w0) || exit 1
[ -n "$b64" ] || exit 1
SSH=(ssh -6 -o BatchMode=yes -o ConnectTimeout=15 -i ~/.ssh/id_ed25519_codex_nt8_windows -o UserKnownHostsFile=~/.ssh/known_hosts_a7_max codexops@a7-max)
timeout "${A7_TIMEOUT:-300}" "${SSH[@]}" "powershell -NoProfile -NonInteractive -EncodedCommand $b64"
rc=$?
if [ $rc -eq 124 ] && [ -z "${A7_NOKILL:-}" ]; then
  k="Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { \$_.ProcessId -ne \$PID -and \$_.CommandLine -and \$_.CommandLine.TrimEnd().EndsWith('${b64: -160}') } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"
  kb=$(printf '%s' "$k" | iconv -f UTF-8 -t UTF-16LE | base64 -w0)
  timeout 40 "${SSH[@]}" "powershell -NoProfile -NonInteractive -EncodedCommand $kb" >/dev/null 2>&1
fi
exit $rc
