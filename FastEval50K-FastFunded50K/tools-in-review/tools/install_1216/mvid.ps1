# Module version id of the compiled NinjaScript assembly on disk (R104 7.3). Read-only: the bytes are loaded reflection-only.
$ErrorActionPreference = 'Stop'
$dll = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll'
$fs = New-Object IO.FileStream($dll, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite)
$ms = New-Object IO.MemoryStream; $fs.CopyTo($ms); $fs.Close()
$asm = [Reflection.Assembly]::ReflectionOnlyLoad($ms.ToArray())
"dll module version id: " + $asm.ManifestModule.ModuleVersionId.ToString()
