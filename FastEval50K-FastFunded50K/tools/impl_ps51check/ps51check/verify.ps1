function Digest($path){(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash}
foreach($path in "$root\Documents",$nt,$dir){CheckDirectory $path}
$manual=@MANUAL@
$done=@DONE@
$files=@(Get-ChildItem -LiteralPath $dir -Force)
if($files.Count -ne (5+[int]$manual) -or $files.Where({$_.Attributes -band 1040 -or $_.LinkType})){throw}
$empty='lock','manual.gate'
if($manual){$empty+='manual'}
foreach($ext in $empty){
 if((Get-Item -LiteralPath "$x.$ext" -Force).Length -ne 0){throw}
}
if((Digest "$x.log") -ne '@LG@' -or (Digest "$record.heartbeat") -ne '@HB@'){throw}
$seen=Digest $record
if($seen -ne '@WANT@'){'BAD HASH';exit 1}
if($done){
 CheckDirectory $archive
 $tag="$archive\@TAG@"
 CheckDirectory $tag
 if(@(Get-ChildItem -LiteralPath $archive -Force).Count -ne 1 -or @(Get-ChildItem -LiteralPath $tag -Force).Count -ne 1){throw}
 $saved="$tag\$stem.txt.marked"
 if(([IO.File]::GetAttributes($saved) -band 1040) -or (Digest $saved) -ne '@OLD@'){throw}
 # Reset only from the verified marked bytes. Every refusal starts with a valid record.
 [IO.File]::Copy($saved,$record,$true)
 if((Digest $record) -ne '@OLD@'){throw}
 [IO.File]::Delete($saved)
 [IO.Directory]::Delete($tag)
 [IO.Directory]::Delete($archive)
}
if(Test-Path -LiteralPath $archive){throw}
if(@ADD@){[IO.File]::Open("$x.manual",'CreateNew','Write','None').Dispose()}
"VERIFIED $seen"
