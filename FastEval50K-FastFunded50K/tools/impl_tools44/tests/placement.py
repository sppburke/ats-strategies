"""Offline stand-in for the two versions of step 4. Read predicates from the emitted PowerShell."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import sys

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def place(ps):
    text = Path(ps).read_text()
    home = Path(os.environ['HOME'])
    fp = home/'FastPass50K.cs'
    fe = home/'FastEval50K.cs'
    src = home/'upload'
    assert "Join-Path $dir 'FastPass50K.cs'" in text and "$dst = Join-Path $dir 'FastEval50K.cs'" in text
    assert 'if (Test-Path -LiteralPath $dst) {' in text and 'Copy-Item' not in text
    assert ', $dst, $false)' in text
    old = sha(fp)
    print('installed before:', old)
    allow, error = re.search(r"if \(\$old -notin (.+?)\) { throw '([^']+)' }", text).groups()
    if old not in re.findall(r"'([0-9a-f]{64})'", allow):
        sys.exit(error)
    if fe.exists():
        before = sha(fe)
        if '$current -notin' in text:
            assert "$current = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()" in text
            new = re.search(r"if \(\$current -ne '([a-f0-9]{64})'\) {", text)[1]
            allowed, error = re.search(r"if \(\$current -notin @\((.*?)\)\) { throw '([^']+)' }", text).groups()
            assert text.index('$current -ne') < text.index('$current -notin') < text.index('Get-FileHash -LiteralPath $src') < text.index('[IO.File]::Copy($src, $dst, $true)')
            assert text.count('::Copy(') == 2 and '} else {\n    [IO.File]::Copy($src, $dst, $false)' in text
            if before != new:
                if before not in re.findall(r"'([a-f0-9]{64})'", allowed):
                    sys.exit(error)
                assert "Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant() -ne '" + new + "'" in text
                if sha(src) != new:
                    sys.exit('upload is not NEW')
                shutil.copyfile(src, fe)
                assert '"replaced FastEval50K: $current"' in text
                print('replaced FastEval50K:', before)
        else:
            new, error = re.search(r"Get-FileHash -LiteralPath \$dst -Algorithm SHA256\).Hash.ToLowerInvariant\(\) -ne '([a-f0-9]{64})'\) { throw '([^']+)' }", text).groups()
            if before != new:
                sys.exit(error)
    else:
        shutil.copyfile(src, fe)
    assert '"placed: " + (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()' in text
    print('placed:', sha(fe))
    if os.getenv('BAD_RC'):
        sys.exit(1)

if __name__ == '__main__':
    place(sys.argv[1])
