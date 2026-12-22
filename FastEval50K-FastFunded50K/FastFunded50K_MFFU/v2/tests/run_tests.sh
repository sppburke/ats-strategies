#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/standalone.sh"
"${compiler[@]}" @refs.rsp -target:exe -out:Tests.dll -r:Services.dll -r:Strategy.dll \
    -define:MFFU_FUNDED "$tests_dir/MffuFundedTests.cs" "$tests_dir"/../../impl_v47/tests/{DispatchTests,SpeedTests,CashTrailTests}.cs
printf '%s\n' '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > Tests.runtimeconfig.json
"$DOTNET_ROOT/dotnet" Tests.dll
for mode in ondemand prepared; do DOTNET_TieredCompilation=0 "$DOTNET_ROOT/dotnet" Tests.dll $mode; done
python3 -I -B "$tests_dir/../../impl_mffu_eval_v1/tests/check_fleet.py" mffu_f1
