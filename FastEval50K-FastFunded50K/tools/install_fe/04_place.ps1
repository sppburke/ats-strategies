$ErrorActionPreference = 'Stop'
$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\Strategies'
$old = (Get-FileHash -LiteralPath (Join-Path $dir 'FastPass50K.cs') -Algorithm SHA256).Hash.ToLowerInvariant()
"installed before: $old"
if ($old -notin 'f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd', 'f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81', 'dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f') { throw 'unknown installed FastPass50K.cs' }
$dst = Join-Path $dir 'FastEval50K.cs'
$src = 'C:\ats\fasteval_FastEval50K_1218.cs'
if ((Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant() -ne '6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a') { throw 'upload is not NEW' }
if (Test-Path -LiteralPath $dst) {
    $current = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($current -ne '6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a') {
        if ($current -notin @('5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4', 'f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b', '0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5', 'bb0f4b29a28ec0f26af8c46032061cf31faab14a3b5e682f915898d79a358bf9')) { throw 'existing FastEval50K.cs is not NEW or a pinned predecessor' }
        [IO.File]::Copy($src, $dst, $true)
        "replaced FastEval50K: $current"
    }
} else {
    [IO.File]::Copy($src, $dst, $false)
}
"placed: " + (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()
