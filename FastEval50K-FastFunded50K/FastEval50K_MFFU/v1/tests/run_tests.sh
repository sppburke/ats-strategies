#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/standalone.sh"
"${compiler[@]}" -target:exe -r:"$build/Strategy.dll" -out:"$build/Tests.dll" MffuEvalTests.cs
echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > "$build/Tests.runtimeconfig.json"
cd -- "$build"
"$DOTNET_ROOT/dotnet" Tests.dll
python3 -I -B "$build/../check_fleet.py" mffu_e1
