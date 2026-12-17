$ErrorActionPreference='Stop'
$e='proof'
$k=@()
try{
$p='__SINCE__'
if($p-cnotmatch '\A[12]:[01]:\d{4}-\d\d-\d\d:\d{10}:[012](:-?\d{1,8}\.\d\d){3}:[a-f0-9]{256}\z'){throw}
$b,$w,$day,$ts,$st,$c,$m,$v,$p=$p.Split(':')
$o,$j=$p.Substring(0,64),$p.Substring(64,64)
function G{
$script:e='guard'
$t=[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([datetime]::UtcNow,'Central Standard Time')
$i=[int]$t.DayOfWeek;$n=$t.Hour*100+$t.Minute
if(($i-in 1..5-and $n-in (625..645+725..745+810..830))-or ($i-eq 6-and $n-in 955..1020)-or ($t.Date-eq '2026-12-14'-and $n-le 640)-or ([DateTimeOffset]::UtcNow.ToUnixTimeSeconds()-$ts)-notin 0..120){throw}
$script:e='nt'
if(@(Get-Process NinjaTrader).Count-ne 1){throw}
}
G
$e='paths'
$u=$env:USERPROFILE
$l=[Environment]::GetFolderPath('MyDocuments')
if(!$u-or $l-ne (Join-Path $u Documents)){throw}
$n="$l/NinjaTrader 8"
$d="$n/FastEval50K"
$a=$d+'_archive'
foreach($i in $u,$l,$n,$d){
if((Get-Item -Lit $i -Force).Attributes-band 1024){throw}
}
$e='inventory'
$z='lock','manual.gate'
function F{
$f=@(Get-ChildItem -Lit $d -Force)
if($f.Where({$_.Attributes-band 1040-or $_.LinkType})){throw}
$f.Name
}
$s=@(F)-cmatch '^DEMO[0-9]+\.txt$'
if($s.Count-ne 1){throw}
$s=$s[0].Split('.')[0]
$x="$d/$s"
$r="$x.txt"
$e='lock'
foreach($i in $z){$k+=[IO.File]::Open("$x.$i",'Open','ReadWrite','None')}
function I($n){
$f=@(F)
if($f.Count-ne $n+$w){throw}
foreach($i in $z+('txt','log','txt.heartbeat','manual')[0..(2+$w)]){
if("$s.$i"-cnotin $f){throw}
}
}
$e='inventory';I 5
function Hx($i){(Get-FileHash -Lit $i).Hash}
$e='changed'
function V{
if((Hx $r)-ne $o-or (Hx "$x.log")+(Hx "$r.heartbeat")-ne $p.Substring(128)){throw}
}
V
$t=[IO.File]::ReadAllLines($r)
if($t[1]-cne "account=$s"-or $t[6]-cne 'status=RECOVERY'){throw}
$t[6]='status='+('','PASSED','FAILED')[$st]
$t[8]="confirmedProfit=$c"
$t[10]="modelProfit=$m"
$t[12]="dayPnl=$v"
$t[14]='recoveryRequired=0'
$t[15]='pendingSignal='
$t[16]='pendingDate='
$v=[Text.Encoding]::UTF8.GetBytes(($t -join "`n")+"`n")
$e='write'
$q=$r+[guid]::NewGuid()+'.tmp'
$h=[IO.File]::Open($q,'CreateNew','Write','None')
try{
try{$h.Write($v,0,$v.Length);$h.Flush($true)}finally{$h.Dispose()}
$e='replacement'
if((Hx $q)-ne $j){throw}
G
$e='archive'
$to="$a/drill_D${b}_${day}_$((Get-Content -Lit "$r.heartbeat")[4].Substring(4,8))"
if([IO.Directory]::CreateDirectory($a).Attributes-band 1024){throw}
$null=New-Item $to -ItemType Directory
$y="$to/$s.txt.marked"
[IO.File]::Copy($r,$y)
if((Hx $y)-ne $o-or (Hx $q)-ne $j){throw}
I 6
V
G
$e='replace'
[IO.File]::Replace($q,$r,[NullString]::Value)
if((Hx $r)-ne $j){throw}
}finally{[IO.File]::Delete($q)}
'INSTALL OK'
}catch{"STOP: $e";exit 1}finally{foreach($i in $k){$i.Dispose()}}
