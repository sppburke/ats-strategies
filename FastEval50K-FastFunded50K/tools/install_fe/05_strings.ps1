$ErrorActionPreference = 'Stop'
$dll = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll'
$fs = New-Object IO.FileStream($dll, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); $ms = New-Object IO.MemoryStream; $fs.CopyTo($ms); $fs.Close(); $b = $ms.ToArray()
$u0 = [Text.Encoding]::Unicode.GetString($b, 0, $b.Length - ($b.Length % 2)); $u1 = [Text.Encoding]::Unicode.GetString($b, 1, $b.Length - 1 - (($b.Length - 1) % 2))
function Has($t) { return $u0.Contains($t) -or $u1.Contains($t) }
"dll written " + (Get-Item -LiteralPath $dll).LastWriteTime.ToString('HH:mm:ss')
"new text: " + (Has 'FastEval50K v43, module ')
"namespace: " + [Text.Encoding]::UTF8.GetString($b).Contains('NinjaTrader.NinjaScript.Strategies.FastEval')
