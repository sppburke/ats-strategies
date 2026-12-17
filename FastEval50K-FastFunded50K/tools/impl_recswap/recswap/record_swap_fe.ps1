$ErrorActionPreference='Stop'
$e='proof'
$k=@()
try{
 $p='__SINCE__'
 if($p -cne 'CHECK'){
  if($p -cnotmatch '\Acal_recovery_20261218:[0-9]{10}(:[a-f0-9]{64}){4}(:-?[0-9]{1,4}(\.[0-9]{1,2})?){2}\z'){throw}
  $tag,$ts,$o,$j,$g,$hb,$c,$m=$p.Split(':')
 }
 function G{
  $t=[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([datetime]::UtcNow,'Central Standard Time')
  $w=[int]$t.DayOfWeek;$n=$t.Hour*100+$t.Minute
  if(($w -in 1..5 -and $n -in (625..645+725..745+810..830)) -or ($w -eq 6 -and $n -in 955..1020) -or ($t.Date -eq '2026-12-14' -and $n -le 640)){throw}
 }
 $e='guard'
 G
 $e='paths'
 $u=$env:USERPROFILE
 $b=[Environment]::GetFolderPath('MyDocuments')
 if(!$u -or $b -ne (Join-Path $u Documents)){throw}
 $n="$b/NinjaTrader 8"
 $d="$n/FastEval50K"
 $a=$d+'_archive'
 foreach($i in $u,$b,$n,$d,$a){
  if((Test-Path -LiteralPath $i) -and ([IO.File]::GetAttributes($i) -band 1024)){throw}
 }
 $e='inventory'
 function Files{Get-ChildItem -LiteralPath $d -Force}
 $f=@(Files)
 $r=$f.Where({$_.Name -cmatch '^DEMO[0-9]+\.txt$'})
 if($r.Count -ne 1 -or $f.Count -ne 5 -or $f.Where({$_.Attributes -band 1040 -or $_.LinkType})){throw}
 $s=$r[0].BaseName
 $z='lock','manual.gate'
 foreach($i in $z+('log','txt.heartbeat')){
  if("$s.$i" -cnotin $f.Name){throw}
 }
 $x="$d/$s"
 $e='lock'
 foreach($i in $z){$k+=[IO.File]::Open("$x.$i",'Open','ReadWrite','None')}
 if(@(Files).Count -ne 5){throw}
 if($p -ceq 'CHECK'){'PATHS OK';return}
 function Sha($i){(Get-FileHash -LiteralPath $i).Hash}
 $e='changed'
 $r="$x.txt"
 if((Sha $r)-ne $o -or (Sha "$x.log")-ne $g -or (Sha "$r.heartbeat")-ne $hb){throw}
 $l=[IO.File]::ReadAllLines($r)
 if($l.Count -ne 17 -or $l[1] -cne "account=$s" -or $l[6] -cne 'status=RECOVERY'){throw}
 $l[6]='status='
 $l[8]="confirmedProfit=$c"
 $l[10]="modelProfit=$m"
 $l[12]="dayPnl=$m"
 $l[14]='recoveryRequired=0'
 $l[15]='pendingSignal='
 $l[16]='pendingDate='
 $v=[Text.Encoding]::UTF8.GetBytes(($l -join "`n")+"`n")
 $e='replacement'
 if((Get-FileHash -InputStream ([IO.MemoryStream]::new($v))).Hash -ne $j){throw}
 $e='guard'
 G
 if(([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()-[long]$ts) -notin 0..120){throw}
 $e='archive'
 $to="$a/$tag"
 $null=New-Item -Path $to -ItemType Directory
 $y="$to/$s.txt.marked"
 [IO.File]::Copy($r,$y)
 if((Sha $y)-ne $o){throw}
 $e='write'
 $q=$r+[guid]::NewGuid()+'.tmp'
 $h=[IO.File]::Open($q,'CreateNew','Write','None')
 try{
  try{$h.Write($v,0,$v.Length);$h.Flush($true)}finally{$h.Dispose()}
  if((Sha $q)-ne $j -or (Sha $r)-ne $o){throw}
  $e='guard';G
  $e='replace'
  [IO.File]::Replace($q,$r,[NullString]::Value)
  if((Sha $r)-ne $j){throw}
 }finally{[IO.File]::Delete($q)}
 'SWAP OK'
}catch{"STOP: $e";exit 1}finally{foreach($i in $k){$i.Dispose()}}
