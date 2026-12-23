#!/usr/bin/env bash
set -euo pipefail
source "$(dirname -- "${BASH_SOURCE[0]}")/standalone.sh"
"${compiler[@]}" -target:exe -r:"$build/Strategy.dll" -define:MFFU_EVAL -out:"$build/Tests.dll" MffuEvalTests.cs \
    ../../impl_v47/tests/{DispatchTests,SpeedTests,CashTrailTests}.cs
echo '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > "$build/Tests.runtimeconfig.json"
cd -- "$build"
"$DOTNET_ROOT/dotnet" Tests.dll
for mode in ondemand prepared; do DOTNET_TieredCompilation=0 "$DOTNET_ROOT/dotnet" Tests.dll $mode; done
python3 -I -B "$build/../check_fleet.py" mffu_e1
