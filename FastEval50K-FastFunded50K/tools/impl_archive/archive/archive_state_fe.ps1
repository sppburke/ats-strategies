$ErrorActionPreference='Stop'
# box_ps.sh supplies the tag, checks, box time and SHA256 from the full read.
$why='proof'
try {
 $proof='__SINCE__'
 if($proof -cne 'CHECK'){
  if($proof -cnotmatch '\A(v[0-9]{1,6}_[0-9]{4}):OFF:STOPPED:([0-9]{10}):([a-f0-9]{64})\z'){throw}
  $tag=$Matches[1]; $stamp=[long]$Matches[2]; $sha=$Matches[3]
 }
 $why='paths'
 $docs=[Environment]::GetFolderPath('MyDocuments')
 if(!$env:USERPROFILE -or $docs -ne (Join-Path $env:USERPROFILE Documents)){throw}
 $nt=Join-Path $docs 'NinjaTrader 8'
 $d=Join-Path $nt FastEval50K
 $a=$d+'_archive'
 foreach($p in $docs,$nt,$d,$a){
  if((Test-Path -LiteralPath $p) -and ([IO.File]::GetAttributes($p) -band 1024)){throw}
 }
 $why='ambiguous state'
 function Files { Get-ChildItem -LiteralPath $d -Force | Where-Object Name -match '^DEMO\d*\.' }
 $f=@(Files)
 if($f.Where({$_.Attributes -band 1040 -or $_.LinkType})){throw}
 if($proof -ceq 'CHECK'){'PATHS OK'; return}
 $why='destination exists'
 $dest=Join-Path $a $tag
 if(Test-Path -LiteralPath $dest){throw}
 $why='ambiguous state'
 $r=$f.Where({$_.Name -match '^DEMO\d+\.txt$'})
 if($r.Count -ne 1){throw}
 $stem=$r[0].BaseName
 $logs=$f.Where({$_.Name -match '^DEMO\d*\.log$'})
 if($logs.Count -ne 1 -or $logs[0].BaseName -ne $stem){throw}
 $locks=$f.Where({$_.Name -match '^DEMO\d*\.lock$'})
 $why='lock'
 if($locks.Name -notcontains "$stem.lock"){throw}
 $held=@()
 try {
  foreach($l in $locks){$held+=[IO.File]::Open($l.FullName,'Open','ReadWrite','None')}
  $why='log'
  if((Get-FileHash -LiteralPath (Join-Path $d "$stem.log") -Algorithm SHA256).Hash -ne $sha){throw}
  $why='guard or stale read'
  $age=[DateTimeOffset]::UtcNow.ToUnixTimeSeconds()-$stamp
  $t=[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow,'Central Standard Time')
  $w=[int]$t.DayOfWeek; $m=$t.Hour*100+$t.Minute
  if($age -lt 0 -or $age -gt 120 -or
   ($w -in (1..5) -and $m -in (625..645+725..745+810..830)) -or
   ($w -eq 6 -and $m -in (955..1020)) -or
   ($t.ToString('yyyyMMdd') -eq '20261214' -and $m -le 640)){throw}
  $why='destination'
  $null=[IO.Directory]::CreateDirectory($a)
  $null=New-Item -ItemType Directory -Path $dest
  $why='partial move possible'
  # File.Move refuses collisions. Keep every lock until only locks remain.
  function MoveFile($x){[IO.File]::Move($x.FullName,(Join-Path $dest $x.Name))}
  foreach($x in $f){if($x -notin $locks){MoveFile $x}}
 } finally {foreach($h in $held){$h.Dispose()}}
 foreach($l in $locks){MoveFile $l}
 if(@(Files).Count -or @(Get-ChildItem -LiteralPath $dest -Force).Count -ne $f.Count){throw}
 foreach($e in '.txt','.log','.lock','.manual','.gate','.heartbeat'){
  $n=@($f.Where({$_.Extension -eq $e})).Count
  if($n){"$e $n"}
 }
 "ARCHIVED $($f.Count) files to FastEval50K_archive\$tag"
 'DEMO files now: 0'
} catch {"STOP: $why"; exit 1}
