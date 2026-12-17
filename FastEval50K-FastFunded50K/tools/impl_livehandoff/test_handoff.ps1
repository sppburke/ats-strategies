# Offline Linux fixtures only. test_offline.sh supplies an isolated HOME.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version 3
$docs = [Environment]::GetFolderPath('MyDocuments')
if (!$IsLinux -or [IO.Path]::GetDirectoryName($env:HOME) -cne $PSScriptRoot -or
    [IO.Path]::GetFileName($env:HOME) -cnotmatch '^\.handoff-test\.[a-zA-Z0-9]{8}$' -or
    $docs -cne "$env:HOME/Documents" -or [IO.Directory]::GetFileSystemEntries($docs).Length) {
    throw 'Requires a fresh local fake Documents folder from test_offline.sh'
}
$nt = "$docs/NinjaTrader 8"
$on = "$PSScriptRoot/manual_on_live.ps1"
$off = "$PSScriptRoot/manual_release_live.ps1"
$run = 'a1b2c3d4' * 4
$account = 'QX-private-672985164'
$stem = 'QX_private_672985164'
$second = 'HX_second_45732109'
$canaries = @($account, $stem, $second, $run, 'POISON', 'QX', '07890241293', 'dEmOforbid', 'sIMforbid', $docs)
$stop = "2026-12-16 17:00:01.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=$run"
$log = "2026-12-16 17:00:00.000 POISON $account`r`n$stop`r`n"
$hb = "dispatchUtc=2026-12-16T22:59:59.0000000Z`nlastCompletedAuditUtc=2026-12-16T22:59:59.0000000Z`ncompleted=True`nheld=True`nrun=$run`nmanualHold=True`nstateOk=True`nvalidated=True`nrecoveryRequired=False`n"
$record = @"
format=9
account=$account
mode=evaluation
FundedVersion=10
start=50000
floor=-2000
status=
lastEod=2026-12-16
confirmedProfit=0
confirmedDate=2026-12-16
modelProfit=0
modelDate=2026-12-16
dayPnl=0
dayPnlDate=2026-12-16
recoveryRequired=0
pendingSignal=
pendingDate=

"@
$caseNumber = $passed = $refused = 0
$probes = @{Waits=0; Locks=0; Deletes=0}

function Assert-True($ok, $message) {
    if (!$ok) { throw "FAIL in fixture $caseNumber ($case) - $message" }
}

function New-Case($label, [switch]$Ready, [switch]$Empty) {
    $script:case = $label
    $script:caseNumber++
    if ([IO.Directory]::Exists($nt)) { [IO.Directory]::Move($nt, "$env:HOME/old-$caseNumber") }
    $script:dir = "$nt/$bot"
    $script:b = "$dir/$stem"
    $script:change = ''
    $global:LiveHandoffStop = $null
    [void][IO.Directory]::CreateDirectory($dir)
    if ($Empty) { return }
    [IO.File]::WriteAllText("$b.txt", $record)
    [IO.File]::WriteAllText("$b.lock", 'POISON lock')
    [IO.File]::WriteAllText("$b.log", $log)
    [IO.File]::WriteAllText("$b.txt.heartbeat", $hb)
    if ($Ready) {
        [IO.File]::WriteAllText("$b.manual", 'POISON existing switch')
        [IO.File]::WriteAllText("$b.manual.gate", 'POISON gate')
    }
}

# Inspect every PowerShell stream and every exit code, including refused commands.
function Invoke-Checked($action, $expect, $which = $bot) {
    $output = @(switch ($action) {
        'on'    { & $on -Bot $which *>&1 }
        'check' { & $off -Bot $which -CheckStop *>&1 }
        'off'   { & $off -Bot $which *>&1 }
    })
    $code = $LASTEXITCODE
    Assert-True ($output.Count -eq 1 -and $output[0] -is [string] -and $output[0] -cmatch '^LIVE [^\r\n]+\z') 'expected one result line'
    foreach ($secret in $canaries) {
        Assert-True (!$output[0].Contains($secret, [StringComparison]::OrdinalIgnoreCase)) 'private output'
    }
    $fail = $expect.StartsWith('REFUSED')
    Assert-True (($code -eq 0) -eq (!$fail)) "unexpected exit $code on $action ($($output[0]))"
    Assert-True ($output[0].Contains($expect)) "unexpected result on $action ($($output[0]))"
    if ($fail) { $script:refused++ }
    $script:passed++
}

function Assert-Locked {
    foreach ($file in "$b.manual.gate","$b.lock") {
        $busy = $false
        try { [IO.File]::Open($file,'Open','ReadWrite','None').Dispose() }
        catch [IO.IOException] { $busy = $true }
        Assert-True $busy 'exclusive handle absent'
    }
    Assert-True ([IO.File]::Exists("$b.manual")) 'switch disappeared early'
    $probes.Locks++
}

# Observe real sharing at the wait and the deletion. Only fault injections skip elapsed time.
function Start-Sleep([int]$Seconds) {
    Assert-True ($Seconds -eq 20) 'wrong still interval'
    Assert-Locked
    switch ($change) {
        'heartbeat time' { [IO.File]::SetLastWriteTimeUtc("$b.txt.heartbeat",[DateTime]::UtcNow.AddMinutes(1)) }
        'heartbeat bytes' {
            $time = [IO.File]::GetLastWriteTimeUtc("$b.txt.heartbeat")
            [IO.File]::WriteAllText("$b.txt.heartbeat",$hb.Replace('completed=True','completed=False'))
            [IO.File]::SetLastWriteTimeUtc("$b.txt.heartbeat",$time)
        }
        'log' { [IO.File]::WriteAllText("$b.log", $log.Replace('POISON','CHANGED')) }
        'extra stem' { [IO.File]::WriteAllText("$dir/$second.txt",$record) }
        'link' { New-Item -ItemType SymbolicLink -Path "$dir/other.log" -Target "$b.log" | Out-Null }
        default {
            $timer = [Diagnostics.Stopwatch]::StartNew()
            Microsoft.PowerShell.Utility\Start-Sleep -Seconds $Seconds
            Assert-True ($timer.Elapsed.TotalSeconds -ge 20) 'short real wait'
            $probes.Waits++
        }
    }
    Assert-Locked
}

function Remove-Item($LiteralPath) {
    $probes.Deletes++
    Assert-True ($LiteralPath -ceq "$b.manual" -and !$change) 'unexpected deletion'
    Assert-Locked
    Microsoft.PowerShell.Management\Remove-Item -LiteralPath $LiteralPath
}

function Get-State {
    # Compare all current files, including the retained gate and lock.
    return (@(foreach ($f in Get-ChildItem -LiteralPath $dir -File -Force | Sort-Object Name) {
        $f.Name + '/' + $f.LastWriteTimeUtc.Ticks + '/' + (Get-FileHash -LiteralPath $f.FullName).Hash
    }) -join '|')
}

$bot = 'FastEval50K'
New-Case 'empty' -Empty
Invoke-Checked on 'REFUSED - single'
Invoke-Checked off 'REFUSED - single'
Invoke-Checked on 'REFUSED - use' $account
Invoke-Checked off 'REFUSED - use' '../FastEval50K'
Assert-True (![IO.Directory]::GetFileSystemEntries($dir).Length) 'created something without a record'

foreach ($bad in 'dEmOforbid','sIMforbid','07890241293') {
    New-Case 'forbidden stem' -Empty
    [IO.File]::WriteAllText("$dir/$bad.txt",$record.Replace($account,$bad))
    Invoke-Checked on 'REFUSED - invalid'
    Invoke-Checked off 'REFUSED - invalid'
    Assert-True ([IO.Directory]::GetFileSystemEntries($dir).Length -eq 1) 'forbidden stem touched'
}

foreach ($other in "$second.txt","$second.log",'sIMforbid.txt','.hidden.txt') {
    New-Case 'ambiguous'
    [IO.File]::WriteAllText("$dir/$other",$record.Replace($account,$second))
    Invoke-Checked on 'REFUSED'
    Invoke-Checked off 'REFUSED'
    Assert-True (![IO.File]::Exists("$b.manual.gate")) 'gate created in ambiguous set'
}
foreach ($bad in $record.Replace('format=9','format=90'),$record.Replace('account=','Account='),
    $record.Replace($account,$second),($record + "account=$account`n"),($record + "format=9`n")) {
    New-Case 'bad record'
    [IO.File]::WriteAllText("$b.txt",$bad)
    Invoke-Checked on 'REFUSED'
    Assert-True (![IO.File]::Exists("$b.manual")) 'bad record got switch'
}

New-Case 'record open with delete sharing'
$share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
$held = [IO.File]::Open("$b.txt", 'Open', 'ReadWrite', $share)
try {
    Invoke-Checked on 'request created UTC'
    Assert-True ([IO.FileInfo]::new("$b.manual").Length -eq 0) 'missing or nonempty switch'
} finally { $held.Dispose() }
Assert-True ([IO.File]::ReadAllText("$b.txt") -ceq $record) 'shared record changed'

New-Case 'held gate'
$held = [IO.File]::Open("$b.manual.gate",'OpenOrCreate','ReadWrite','None')
try { Invoke-Checked on 'REFUSED - gate busy' } finally { $held.Dispose() }
Assert-True (![IO.File]::Exists("$b.manual")) 'created without gate'

New-Case 'existing request / missing proof' -Ready
$before = Get-State
Invoke-Checked on 'REFUSED - switch already'
Invoke-Checked off 'REFUSED - missing accepted stop'
Assert-True ((Get-State) -ceq $before) 'preexisting switch or files changed'

foreach ($ext in 'manual.gate','lock','txt.heartbeat','log','manual','txt') {
    New-Case 'missing release file' -Ready
    [IO.File]::Delete("$b.$ext")
    $before = Get-State
    Invoke-Checked check 'REFUSED'
    Assert-True ((Get-State) -ceq $before) 'recreated a missing file'
}
foreach ($ext in 'manual.gate','lock') {
    New-Case 'held during release' -Ready
    Invoke-Checked check 'stop captured'
    $held = [IO.File]::Open("$b.$ext",'Open','ReadWrite','None')
    try { Invoke-Checked off 'REFUSED' } finally { $held.Dispose() }
    Assert-True ([IO.File]::Exists("$b.manual")) 'removed while busy'
    [IO.File]::Open("$b.lock",'Open','ReadWrite','None').Dispose()
}
foreach ($ext in 'txt','manual.gate','manual','lock','log','txt.heartbeat') {
    New-Case 'link' -Ready
    [IO.File]::Move("$b.$ext","$env:HOME/target-$caseNumber")
    New-Item -ItemType SymbolicLink -Path "$b.$ext" -Target "$env:HOME/target-$caseNumber" | Out-Null
    Invoke-Checked on 'REFUSED - linked entry'
    Invoke-Checked check 'REFUSED - linked entry'
    Assert-True ([IO.File]::Exists("$b.manual")) 'linked file touched'
}
New-Case 'dangling gate'
New-Item -ItemType SymbolicLink -Path "$b.manual.gate" -Target "$env:HOME/absent" | Out-Null
Invoke-Checked on 'REFUSED - linked entry'
Assert-True (![IO.File]::Exists("$env:HOME/absent")) 'followed dangling gate'
New-Case 'hard link'
New-Item -ItemType HardLink -Path "$b.manual.gate" -Target "$b.txt" | Out-Null
Invoke-Checked on 'REFUSED - linked entry'
New-Case 'linked directory'
[IO.Directory]::Move($dir,"$env:HOME/target-dir")
New-Item -ItemType SymbolicLink -Path $dir -Target "$env:HOME/target-dir" | Out-Null
Invoke-Checked on 'REFUSED - linked directory'
Invoke-Checked off 'REFUSED - linked directory'
New-Case 'linked ancestor'
[IO.Directory]::Move($nt,"$env:HOME/target-nt")
New-Item -ItemType SymbolicLink -Path $nt -Target "$env:HOME/target-nt" | Out-Null
Invoke-Checked on 'REFUSED - linked directory'
Invoke-Checked off 'REFUSED - linked directory'
[IO.Directory]::Delete($nt)

foreach ($bad in ($log + "POISON`n"), $log.TrimEnd(), $log.Replace($run,('b' * 32))) {
    New-Case 'bad stopped log' -Ready
    [IO.File]::WriteAllText("$b.log",$bad)
    Invoke-Checked check 'REFUSED'
}
New-Case 'changed since review' -Ready
Invoke-Checked check 'stop captured'
[IO.File]::WriteAllText("$b.log",$log.Replace('POISON','CHANGED'))
Invoke-Checked off 'REFUSED - stop evidence changed'
Invoke-Checked off 'REFUSED - missing accepted stop'
Assert-True ([IO.File]::Exists("$b.manual")) 'released across a changed stop'
New-Case 'marked record' -Ready
[IO.File]::WriteAllText("$b.txt",$record.Replace('recoveryRequired=0','recoveryRequired=1'))
Invoke-Checked check 'stop captured'
Invoke-Checked off 'REFUSED - reconcile'
Assert-True ([IO.File]::Exists("$b.manual")) 'removed before reconciliation'

foreach ($partial in "run=$run`n",($hb + "run=$run`n")) {
    New-Case 'partial or duplicated heartbeat' -Ready
    [IO.File]::WriteAllText("$b.txt.heartbeat",$partial)
    Invoke-Checked check 'REFUSED - incomplete heartbeat'
}
New-Case 'partial reconciled record' -Ready
Invoke-Checked check 'stop captured'
[IO.File]::WriteAllText("$b.txt",$record.Replace("start=50000`n",""))
Invoke-Checked off 'REFUSED - incomplete record'
New-Case 'same stem, changed account' -Ready
Invoke-Checked check 'stop captured'
[IO.File]::WriteAllText("$b.txt",$record.Replace($account,$stem))
Invoke-Checked off 'REFUSED - stop evidence changed'
Assert-True ([IO.File]::Exists("$b.manual")) 'released after account changed'

foreach ($fault in 'heartbeat time','heartbeat bytes','log','extra stem','link') {
    New-Case 'changed in wait' -Ready
    Invoke-Checked check 'stop captured'
    $change = $fault
    $checks = $probes.Locks
    Invoke-Checked off 'REFUSED'
    Assert-True ($probes.Deletes -eq 0) 'removal attempted after failed check'
    Assert-True ($probes.Locks -eq ($checks + 2)) 'missed lock probe'
    Assert-True ([IO.File]::ReadAllText("$b.manual") -ceq 'POISON existing switch') 'removed after change'
}

Write-Output "Refusal scenarios passed ($refused refusals). Starting real timed runs."
foreach ($bot in 'FastEval50K','FastFunded50K') {
    if ($bot -eq 'FastFunded50K') { $record = $record.Replace('mode=evaluation','mode=funded') }
    New-Case $bot
    if ($bot -eq 'FastFunded50K') {
        [IO.File]::WriteAllText("$b.manual.gate",'POISON retained gate')
        [IO.File]::WriteAllText("$b.log",$log.Replace('False , stateOk=',('True FPL1_' + $run + ', stateOk=')))
        [IO.File]::WriteAllText("$b.txt.heartbeat",$hb.Replace('recoveryRequired=False','recoveryRequired=True'))
    }
    $before = Get-State
    $owner = [IO.File]::Open("$b.lock",'Open','ReadWrite','None')
    try { Invoke-Checked on 'request created UTC' } finally { $owner.Dispose() }
    Assert-True ([IO.FileInfo]::new("$b.manual").Length -eq 0) 'missing or nonempty switch'
    Assert-True ([IO.File]::Exists("$b.manual.gate")) 'gate missing after request'
    if ($bot -eq 'FastEval50K') {
        Assert-True ([IO.FileInfo]::new("$b.manual.gate").Length -eq 0) 'new gate not empty'
        $before = Get-State
    }
    if ($bot -eq 'FastFunded50K') {
        $marked = $record.Replace('recoveryRequired=0','recoveryRequired=1').Replace('status=','status=RECOVERY')
        [IO.File]::WriteAllText("$b.txt",$marked.Replace('pendingDate=','pendingDate=2026-12-16').Replace('pendingSignal=',"pendingSignal=FPL1_$run"))
    }
    Invoke-Checked check 'stop captured'
    if ($bot -eq 'FastFunded50K') {
        [IO.File]::WriteAllText("$b.txt",$record)
        $before = Get-State
    }
    Assert-True ([IO.File]::Exists("$b.manual")) 'stopped read deleted switch'
    Invoke-Checked off 'switch removed after 20 seconds still'
    Assert-True (![IO.File]::Exists("$b.manual")) 'switch still present'
    $before = $before -replace '\|[^|]*\.manual/[^|]+',''
    Assert-True ((Get-State) -ceq $before) 'unexpected file or metadata change'
    foreach ($ext in 'manual.gate','lock') { [IO.File]::Open("$b.$ext",'Open','ReadWrite','None').Dispose() }
    Write-Output "$bot request, stopped read and release passed"
}
Assert-True ($probes.Waits -eq 2 -and $probes.Deletes -eq 2) 'wrong real wait or deletion count'
Write-Output "PASS $passed helper calls in $caseNumber fixtures, $refused refusals, $($probes.Waits) real 20 s waits, $($probes.Locks) dual lock probes, $($probes.Deletes) removals, 0 unmasked results, 0 failures"
