#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/standalone.sh"
"${compiler[@]}" @refs.rsp -target:exe -out:Tests.dll -r:Services.dll -r:Strategy.dll "$tests_dir/MffuFundedTests.cs"
printf '%s\n' '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > Tests.runtimeconfig.json
"$DOTNET_ROOT/dotnet" Tests.dll
python3 -I -B "$tests_dir/../../impl_mffu_eval_v1/tests/check_fleet.py" mffu_f1
