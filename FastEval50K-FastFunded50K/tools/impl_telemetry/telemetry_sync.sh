#!/usr/bin/env bash
# Offline user service. Only the optional SSH log pull and ops sample perform network I/O.
set -eu
# Shell diagnostics can contain private source paths. CLI summaries carry error counts.
exec 2>/dev/null
umask 077
cd -- "$(dirname -- "$0")"
export ATS_TELEMETRY_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
reports="$ATS_TELEMETRY_DIR/reports"
mkdir -p -- "$reports"
day=$(TZ=America/Chicago date +%F)
errors=0
ingest_source() {
    if ! python3 -B ingest.py "$@" --json; then
        errors=1
    fi
}
# Refresh remote snapshots first. An unreachable host never stops local evidence or the report.
pull_map="${ATS_TELEMETRY_PULL_MAP:-$ATS_TELEMETRY_DIR/pull_map.tsv}"
if [[ -f "$pull_map" ]]; then
    bash log_pull.sh || errors=1
elif [[ -n "${ATS_TELEMETRY_PULL_MAP:-}" ]]; then
    errors=1
fi
sources="${ATS_TELEMETRY_SOURCES:-$ATS_TELEMETRY_DIR/sources.tsv}"
if [[ -f "$sources" ]]; then
    while IFS=$'\t' read -r file firm alias bot extra || [[ -n "$file" ]]; do
        [[ -n "$file" && "$file" != '#'* ]] || continue
        if [[ -z "$bot" || -n "$extra" ]]; then
            errors=1
            continue
        fi
        ingest_source --strategy-log "$file" --firm "$firm" --alias "$alias" --bot "$bot"
    done < "$sources"
elif [[ -n "${ATS_TELEMETRY_SOURCES:-}" ]]; then
    errors=1
fi
fleet="${ATS_TELEMETRY_FLEET_DIR:-$HOME/.local/state/live_watch_fleet/checks}"
live="${ATS_TELEMETRY_LIVEWATCH_DIR:-$HOME/.local/state/live_watch}"
if [[ -d "$fleet" || -n "${ATS_TELEMETRY_FLEET_DIR:-}" ]]; then
    ingest_source --fleet-dir "$fleet"
fi
if [[ -d "$live" || -n "${ATS_TELEMETRY_LIVEWATCH_DIR:-}" ]]; then
    ingest_source --livewatch-dir "$live"
fi
if [[ -n "${ATS_TELEMETRY_OPS_JSON:-}" ]]; then
    ingest_source --ops-json "$ATS_TELEMETRY_OPS_JSON"
fi
scratch=$(mktemp -d "$ATS_TELEMETRY_DIR/.sync.XXXXXXXX")
# Invoked by the EXIT trap.
# shellcheck disable=SC2317
cleanup_telemetry() {
    rm -f -- "$scratch/report.md" "$scratch/ops.json"
    rmdir -- "$scratch"
}
trap cleanup_telemetry EXIT
if [[ -n "${ATS_TELEMETRY_SSH_HOST:-}" ]]; then
    if bash ops_probe.sh > "$scratch/ops.json"; then
        ingest_source --ops-json "$scratch/ops.json"
    else
        errors=1
    fi
fi
if python3 -B report.py --through "$day" --days "${ATS_TELEMETRY_DAYS:-30}" \
    --tick-usd "${ATS_TELEMETRY_TICK_USD:-0.50}" --win-rate-floor "${ATS_TELEMETRY_WIN_FLOOR:-0.50}" > "$scratch/report.md"; then
    if (( errors )); then
        printf '\n> Incomplete evidence. One or more ingestion jobs failed.\n' >> "$scratch/report.md"
    fi
    mv -- "$scratch/report.md" "$reports/$day.md"
else
    errors=1
fi
exit "$errors"
