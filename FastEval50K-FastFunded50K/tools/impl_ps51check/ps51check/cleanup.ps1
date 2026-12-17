# Validate the entire owned tree without following junctions or symlinks.
function CheckTree($path){
 foreach($item in Get-ChildItem -LiteralPath $path -Force){
  if(($item.Attributes -band 1024) -or $item.LinkType){throw}
  if($item.PSIsContainer){CheckTree $item.FullName}
 }
}
CheckTree $root
[IO.Directory]::Delete($root,$true)
CheckDirectory $base
if((Test-Path -LiteralPath $root) -or ('@UUID@' -in @(Get-ChildItem -LiteralPath $base -Force).Name)){throw}
'GONE'
