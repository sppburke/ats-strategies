#!/usr/bin/env python3
"""Fleet wake notifications and independent, read-only heartbeat checks."""

import base64
from concurrent.futures import ThreadPoolExecutor, wait
from datetime import datetime, time as clock
import gzip
import os
from pathlib import Path
import re
import select
import subprocess
import sys
import time

import fleet_eval as ev

DELIVERY_RESERVE = 15.0
SSH_HOST = r"[A-Za-z][A-Za-z0-9_-]{0,62}"
FLAGS = dict(completed=True, held=False, manualHold=False, stateOk=True, validated=True)


def telegram(message, timeout):
    script = os.environ.get("ATS_TELEGRAM_SCRIPT") or Path.home() / ".local/lib/ats_telemetry/send_telegram.py"
    try:
        sent = subprocess.run(
            ["python3", str(script), message],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=timeout,
        )
        return sent.returncode == 0 and ev.decode(sent.stdout).get("ok") is True
    except Exception:
        return False


def mapping(profiles):
    file = os.environ.get("ATS_TELEMETRY_PULL_MAP") or Path.home() / ".local/state/ats_telemetry/pull_map.tsv"
    try:
        lines = Path(file).read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return {}
    result, seen = {}, set()
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        fields = line.split("\t")
        if len(fields) < 3 or fields[2] not in profiles:
            continue
        host, firm, alias = fields[:3]
        if alias in seen:
            result.pop(alias, None)
            continue
        seen.add(alias)
        c = profiles[alias]
        if re.fullmatch(SSH_HOST, host) and firm == c["firm"] and fields[3:] == [c["bot"]]:
            result[alias] = host
    return result


# Ordinal, duplicate-rejecting keys prevent alternate spellings from redirecting a read.
READER = r"""
$ErrorActionPreference='Stop'
$failure=3
function Read-SharedText($path) {
    for ($p=$path; $p; $p=[IO.Path]::GetDirectoryName($p)) {
        if ([IO.File]::GetAttributes($p) -band [IO.FileAttributes]::ReparsePoint) {exit $failure}
    }
    $share=[IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
    $f=[IO.File]::Open($path,'Open','Read',$share)
    try {
        $n=$f.Length
        if (!$n -or $n -gt 8192) {exit $failure}
        $b=[IO.BinaryReader]::new($f).ReadBytes($n)
        if ($b.Length -ne $n -or $f.Length -ne $n) {exit $failure}
        [Text.UTF8Encoding]::new($false,$true).GetString($b)
    } finally {$f.Dispose()}
}
function Convert-RegistryNode($e) {
    switch ($e.ValueKind) {
        Object {
            $o=[hashtable]::new([StringComparer]::Ordinal)
            foreach ($p in $e.EnumerateObject()) {$o.Add($p.Name,(Convert-RegistryNode $p.Value))}
            return $o
        }
        String {return $e.GetString()}
        Number {return $e.GetInt32()}
        default {exit 3}
    }
}
function Assert-Fields($map, $fields) {
    if ($map -isnot [hashtable] -or $map.psbase.Count -ne $fields.Count) {exit 3}
    foreach ($key in $fields) {
        if (!$map.ContainsKey($key)) {exit 3}
    }
}
try {
    $text=Read-SharedText 'C:\ats-fleet\private\fleet_accounts.json'
    $doc=[Text.Json.JsonDocument]::Parse($text,[Text.Json.JsonDocumentOptions]::new())
    $r=Convert-RegistryNode $doc.RootElement
    Assert-Fields $r ('schema','host','firm','feed','revision','contract','accounts')
    foreach ($k in 'host','firm','feed','contract') {if ($r[$k] -isnot [string]) {exit 3}}
    if ($r.schema -isnot [int] -or $r.schema -ne 2 -or !$HostName.Equals($r.host) -or !$Firm.Equals($r.firm)) {exit 3}
    if ($r.host -cnotmatch '\A[a-z][a-z0-9-]{0,31}\z' -or $r.revision -isnot [int] -or $r.revision -le 0) {exit 3}
    if ($r.contract -cnotmatch '\AMNQ (?:(?:03|06|09|12)-|MAR|JUN|SEP|DEC)[0-9]{2}\z') {exit 3}
    $feeds = switch -CaseSensitive ($Firm) {
        mffu {'tradovate'}
        boxcar {'rithmic'}
        default {'tradovate','cqg'}
    }
    if ($r.feed -cnotin $feeds) {exit 3}
    if ($r.accounts -isnot [hashtable] -or !$r.accounts.ContainsKey($Alias)) {exit 3}
    $seen=[Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $aliasPattern='\A(lucid|boxcar|mffu|fundednext)_([ef])[1-9][0-9]?\z'
    foreach ($key in $r.accounts.psbase.Keys) {
        if ($key -cnotmatch $aliasPattern -or $Matches[1] -cne $Firm) {exit 3}
        $expected=if ($Matches[2] -ceq 'e') {'FastEval50K'} else {'FastFunded50K'}
        if ($Firm -ceq 'mffu') {$expected+='_MFFU'}
        $a=$r.accounts[$key]
        Assert-Fields $a ('bot','account','stem','binding','stage')
        foreach ($v in $a.psbase.Values) {if ($v -isnot [string]) {exit 3}}
        if (!$expected.Equals($a.bot) -or $a.stage -cnotin 'observe','calibrate','verified') {exit 3}
        if ($a.binding -cnotmatch '\A[0-9a-f]{32}\z') {exit 3}
        $id=$a.account
        if (!$id -or !$id.Trim().Equals($id) -or $id -match '\A(?:DEMO|Sim|\d+\z)|[=\x00-\x1f]') {exit 3}
        if (!$a.stem.Equals(($id -creplace '[^\p{L}\p{Nd}]','_'))) {exit 3}
        if ($id -match $aliasPattern -or $a.stem -match $aliasPattern) {exit 3}
        if (!$seen.Add("a/$id") -or !$seen.Add("s/$($a.stem)") -or !$seen.Add("b/$($a.binding)")) {exit 3}
    }
    $a=$r.accounts[$Alias]
    if (!$Bot.Equals($a.bot) -or !$Binding.Equals($a.binding)) {exit 3}
    $stem=$a.stem
    $failure=1
    $NtDir="$env:USERPROFILE\Documents\NinjaTrader 8"
    $hb=Read-SharedText "$NtDir\$Bot\$stem.txt.heartbeat"
    $h=[hashtable]::new([StringComparer]::Ordinal)
    foreach ($l in $hb.TrimEnd("`r","`n") -split '\r?\n') {
        if ($l -cnotmatch '\A([^=]+)=([^=]*)\z') {exit 1}
        $h.Add($Matches[1],$Matches[2])
    }
    if ($h.dispatchUtc -cnotmatch '\A[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,7})?(Z|\+00:00)\z') {exit 1}
    $out=@{dispatchUtc=$h.dispatchUtc}
    foreach ($k in 'completed','held','manualHold','stateOk','validated') {
        if ($h[$k] -cnotin 'True','False') {exit 1}
        $out[$k]=$h[$k] -ceq 'True'
    }
    $out | ConvertTo-Json -Compress
} catch {exit $failure}
"""


def powershell(profile):
    values = [profile[k] for k in ("host", "firm", "bot", "alias", "binding")]
    ev.need(all(re.fullmatch(r"[a-zA-Z0-9_-]+", v) for v in values))
    args = "$HostName,$Firm,$Bot,$Alias,$Binding=" + ",".join(f"'{v}'" for v in values)
    return "\n".join([args] + [line.strip() for line in READER.splitlines() if line.strip()])


def encoded_command(profile):
    # The UTF-16LE encoded command must fit cmd.exe's command line limit.
    payload = base64.b64encode(gzip.compress(powershell(profile).encode(), mtime=0)).decode("ascii")
    loader = (
        f"$bytes=[Convert]::FromBase64String('{payload}')\n"
        "$stream=[IO.Compression.GZipStream]::new([IO.MemoryStream]::new($bytes),"
        "[IO.Compression.CompressionMode]::Decompress)\n"
        "& ([scriptblock]::Create([IO.StreamReader]::new($stream).ReadToEnd()))"
    )
    encoded = base64.b64encode(loader.encode("utf-16le")).decode("ascii")
    return "pwsh.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + encoded


def healthy(reply, now):
    try:
        ev.keys(reply, "dispatchUtc " + " ".join(FLAGS))
        age = (now - ev.utc(reply["dispatchUtc"])).total_seconds()
        return -10 <= age <= 60 and all(reply[k] is value for k, value in FLAGS.items())
    except (ValueError, TypeError):
        return False


def sample(profile, host, timeout, deadline=None):
    try:
        stop = time.monotonic() + timeout
        if deadline is not None:
            stop = min(stop, deadline)
        command = encoded_command(profile)
        ev.need(len(command) <= 8000 and re.fullmatch(SSH_HOST, host))
        args = [
            os.environ.get("ATS_TELEMETRY_SSH_BIN") or "ssh", "-T", "-oBatchMode=yes",
            "-oConnectionAttempts=1", "-oConnectTimeout=5", "-oStrictHostKeyChecking=yes",
            "-oUpdateHostKeys=no", "-oControlPath=none", "-oClearAllForwardings=yes",
            "-oForwardAgent=no", "-oForwardX11=no", "--", host, command,
        ]
        if time.monotonic() >= stop:
            return "TIMEOUT"
        with subprocess.Popen(
            args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        ) as proc:
            try:
                data = bytearray()
                while select.select([proc.stdout], [], [], max(0.0, stop - time.monotonic()))[0]:
                    chunk = os.read(proc.stdout.fileno(), 8193)
                    if not chunk:
                        break
                    data.extend(chunk)
                    ev.need(len(data) <= 8192)
                else:
                    return "TIMEOUT"
                code = proc.wait(timeout=stop - time.monotonic())
                if time.monotonic() > stop:
                    return "TIMEOUT"
                if code == 3:
                    return "UNMAPPED"
                if code == 0 and healthy(ev.decode(data), datetime.now(ev.UTC)):
                    return "GOOD"
                return "BAD"
            finally:
                if proc.poll() is None:
                    proc.kill()
    except (subprocess.TimeoutExpired, TimeoutError):
        return "TIMEOUT"
    except Exception:
        return "BAD"


def sample_pass(profiles, hosts, deadline):
    def read(alias):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return "TIMEOUT"
        timeout = min(12.0, max(1.0, remaining))
        return sample(profiles[alias], hosts[alias], timeout, deadline)

    result = {a: "TIMEOUT" if a in hosts else "UNMAPPED" for a in profiles}
    pool = ThreadPoolExecutor(max_workers=min(10, max(1, len(profiles))))
    try:
        jobs = {pool.submit(read, a): a for a in profiles if a in hosts}
        done, pending = wait(jobs, timeout=max(0.0, deadline - time.monotonic()))
        for job in pending:
            job.cancel()
        for job in done:
            result[jobs[job]] = "BAD" if job.exception() else job.result()
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
    return result


def scheduled_aliases(root, now):
    try:
        registry, shortened, _, _, off_until = ev.read_registry(root)
    except Exception:
        # A broken registry can itself be the reason for a morning warning.
        return []
    if now.date() in shortened or (off_until and now.date().isoformat() <= off_until):
        return None
    accounts = registry["accounts"]
    return sorted(a for a in accounts if re.fullmatch(ev.ALIAS, a)) if isinstance(accounts, dict) else []


def warn_morning(state, aliases, timeout, message="Warning, morning Fleet check missing or failed."):
    if state.get("morning_alerted") is True:
        return
    if aliases:
        message += " Please check " + ", ".join(aliases) + "."
    if telegram(message, timeout):
        state["morning_alerted"] = True


def wake(message):
    match = re.fullmatch(r"FLEET (OK|ATTENTION) (morning|open|midday|close)(?: [^\r\n]*)?", message)
    if not match:
        return 2
    status, slot = match.groups()
    if status == "OK" or slot not in re.split(r"[,\s]+", os.environ.get("FLEET_ALERT_SLOTS", "morning")):
        return 0
    now = datetime.now(ev.CT)
    if now.weekday() >= 5 or now.time() <= clock(8, 30):
        return 0
    aliases = scheduled_aliases(ev.config_root(), now)
    if aliases is None:
        return 0
    affected = [a for a in aliases if f" {a}=" in message] or aliases
    if slot == "morning":
        with ev.pulse_state(now.date().isoformat()) as state:
            warn_morning(state, affected, 4.0)
    else:
        text = f"The {slot} Fleet check needs attention."
        if affected:
            text += " Please check " + ", ".join(affected) + "."
        telegram(text, 4.0)
    return 0


def morning_ok(state, now):
    try:
        stamp = ev.utc(state.get("recorded_utc"))
    except (ValueError, TypeError):
        return False
    boundary = now.replace(hour=8, minute=30, second=0, microsecond=0)
    return state.get("morning_status") == "OK" and boundary < stamp <= now


def delivery_timeout(deadline):
    return min(10.0, max(2.0, deadline - time.monotonic()))


def notify_changes(incidents, first, second, deadline):
    changes = {True: [], False: []}
    for alias in sorted(first):
        active = incidents.get(alias, {}).get("incident") is True
        bad1, bad2 = first[alias] != "GOOD", second[alias] != "GOOD"
        if not active and bad1 and bad2:
            changes[True].append(alias)
        elif active and not bad1 and not bad2:
            changes[False].append(alias)
    for bad, aliases in changes.items():
        if not aliases or deadline - time.monotonic() < 2.0:
            continue
        names = ", ".join(aliases)
        if bad:
            message = f"Both heartbeat checks failed for {names}. Please check Fleet."
        else:
            message = f"Fleet all clear for {names}. Both heartbeat checks passed."
        if telegram(message, delivery_timeout(deadline)):
            for alias in aliases:
                incidents.setdefault(alias, {})["incident"] = bad


def pulse():
    deadline = time.monotonic() + 110.0
    now = datetime.now(ev.CT)
    if now.weekday() >= 5 or not clock(9) <= now.time() < clock(14, 38):
        return 0
    today = now.date().isoformat()
    root = ev.config_root()
    aliases = scheduled_aliases(root, now)
    if aliases is None:
        return 0

    def check_morning(state):
        if morning_ok(state, datetime.now(ev.CT)):
            return True
        warn_morning(state, aliases, delivery_timeout(deadline))
        return False

    # Release the pulse lock during both passes so a new morning result can land.
    with ev.pulse_state(today) as state:
        if not check_morning(state):
            return 0
        if not aliases:
            warn_morning(state, [], delivery_timeout(deadline), "Fleet could not verify the active roster. Please check.")
            return 0
    try:
        profiles, _, _, _ = ev.load_roster(root)
        hosts = mapping(profiles)
    except Exception:
        profiles, hosts = dict.fromkeys(aliases), {}
    read_deadline = deadline - DELIVERY_RESERVE
    first = sample_pass(profiles, hosts, min(time.monotonic() + 25.0, read_deadline - 45.0))
    if time.monotonic() + 45.0 <= read_deadline:
        time.sleep(45.0)
        with ev.pulse_state(today) as state:
            if not check_morning(state):
                return 0
        second = sample_pass(profiles, hosts, min(time.monotonic() + 25.0, read_deadline))
    else:
        second = dict.fromkeys(profiles, "TIMEOUT")
    with ev.pulse_state(today) as state:
        if check_morning(state):
            notify_changes(state["aliases"], first, second, deadline)
    return 0


def main(args):
    os.umask(0o077)
    if len(args) != 1:
        return 2
    try:
        return pulse() if args == ["--pulse"] else wake(args[0])
    except Exception:
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
