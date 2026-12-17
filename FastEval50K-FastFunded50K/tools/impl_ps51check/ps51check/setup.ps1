if($PSVersionTable.PSVersion.Major -ne 5 -or $PSVersionTable.PSVersion.Minor -ne 1 -or $PSVersionTable.PSEdition -ne 'Desktop'){
 'WRONG PS';exit 1
}
$null=New-Item -Path $root -ItemType Directory
CheckDirectory $root
[IO.File]::WriteAllText($marker,$owner)
$null=[IO.Directory]::CreateDirectory($dir)
function Seed($path,$data){
 [IO.File]::WriteAllBytes($path,[Convert]::FromBase64String($data))
}
Seed $record '@RECORD@'
Seed "$x.log" '@LOG@'
Seed "$record.heartbeat" '@HEARTBEAT@'
[IO.File]::Create("$x.lock").Dispose()
[IO.File]::Create("$x.manual.gate").Dispose()
'SEEDED'
