#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/standalone.sh"
"${compiler[@]}" @refs.rsp -target:exe -out:Tests.dll -r:Services.dll -r:Strategy.dll "$tests_dir/MffuFundedTests.cs"
printf '%s\n' '{"runtimeOptions":{"tfm":"net8.0","framework":{"name":"Microsoft.NETCore.App","version":"8.0.0"}}}' > Tests.runtimeconfig.json
"$DOTNET_ROOT/dotnet" Tests.dll
