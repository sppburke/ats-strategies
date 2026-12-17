# Prefix of fixture helpers only. Never prepend this to a writer.
$ErrorActionPreference='Stop'
$base='C:\ats\tmp\ps51check'
$root="$base\@UUID@"
$owner='@OWNER@'
$marker="$root\owner"
$nt="$root\Documents\NinjaTrader 8"
$dir="$nt\FastEval50K"
$archive=$dir+'_archive'
$stem='DEMO12345678'
$x="$dir\$stem"
$record="$x.txt"
$ready="$root\ready"
$release="$root\release"
function CheckDirectory($path){
 $item=Get-Item -LiteralPath $path -Force
 if(!$item.PSIsContainer -or ($item.Attributes -band 1024) -or $item.LinkType){throw}
}
foreach($parent in 'C:\ats','C:\ats\tmp',$base){
 if(@CREATE@ -and !(Test-Path -LiteralPath $parent)){
  $null=New-Item -Path $parent -ItemType Directory
 }
 CheckDirectory $parent
}
if(!@CREATE@){
 CheckDirectory $root
 if([IO.File]::GetAttributes($marker) -band 1040){throw}
 if([IO.File]::ReadAllText($marker) -cne $owner){throw}
}
