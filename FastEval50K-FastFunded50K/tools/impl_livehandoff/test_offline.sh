#!/usr/bin/env bash
# From impl_livehandoff. A fresh home keeps pwsh and all fixtures under this folder.
set -eu
cd -- "$(dirname -- "$0")"
pwsh=${1:-"$HOME/.local/pwsh/pwsh"}
export DOTNET_ROOT=${DOTNET_ROOT:-"$HOME/.dotnet-sdk"}
export PATH="$DOTNET_ROOT:$PATH"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 POWERSHELL_TELEMETRY_OPTOUT=1 POWERSHELL_UPDATECHECK=Off
scratch=$(mktemp -d "$PWD/.handoff-test.XXXXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
export HOME="$scratch" TMPDIR="$scratch" XDG_CONFIG_HOME="$scratch/.config"
export XDG_CACHE_HOME="$scratch/.cache" XDG_DATA_HOME="$scratch/.local/share"
mkdir -p "$HOME/Documents" "$XDG_CONFIG_HOME"
printf 'XDG_DOCUMENTS_DIR="$HOME/Documents"\n' > "$XDG_CONFIG_HOME/user-dirs.dirs"
"$pwsh" -NoLogo -NoProfile -NonInteractive -File ./test_handoff.ps1
