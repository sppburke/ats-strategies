$ErrorActionPreference = 'Stop'
$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\Strategies'
$old = (Get-FileHash -LiteralPath (Join-Path $dir 'FastPass50K.cs') -Algorithm SHA256).Hash.ToLowerInvariant()
"installed before: $old"
if ($old -notin 'f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd', 'f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81', 'dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f') { throw 'unknown installed FastPass50K.cs' }
$dst = Join-Path $dir 'FastEval50K.cs'
if (Test-Path -LiteralPath $dst) {
    if ((Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b') { throw 'existing FastEval50K.cs is not NEW' }
} else {
    [IO.File]::Copy('C:\ats\fasteval_FastEval50K_1216.cs', $dst, $false)
}
"placed: " + (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()
