#!/usr/bin/env bash
# Offline user service. Only the optional SSH log pull, bar pull and ops sample perform network I/O.
set -eu
# Shell diagnostics can contain private source paths. CLI summaries carry error counts.
exec 2>/dev/null
umask 077
cd -- "$(dirname -- "$0")"
export ATS_TELEMETRY_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
reports="$ATS_TELEMETRY_DIR/reports"
mkdir -p -- "$reports"
day=$(TZ=America/Chicago date +%F)
started=$(date +%s)
errors=0
fresh=0
bar_refresh=
if [[ -n "${ATS_DEPLOYMENT_DIR:-}" ]]; then
    for mode in broker_sim real_money; do
        rm -f -- "$ATS_DEPLOYMENT_DIR/ready_${mode}.json" || errors=1
    done
fi
ingest_source() {
    if ! python3 -B ingest.py "$@" --json; then
        errors=1
    fi
}
# Refresh remote snapshots first. An unreachable host never stops local evidence or the report.
pull_map="${ATS_TELEMETRY_PULL_MAP:-$ATS_TELEMETRY_DIR/pull_map.tsv}"
bars_host="${ATS_TELEMETRY_SSH_HOST:-}"
if [[ -f "$pull_map" ]]; then
    pulled=$(bash log_pull.sh) || errors=1
    [[ -z "$pulled" ]] || printf '%s\n' "$pulled"
    if [[ -z "$bars_host" ]]; then
        # Bars come from the first mapped host. Do not ask again right after SSH failed there.
        IFS=$'\t' read -r bars_host _ alias bot < <(python3 -B - "$pull_map" <<'PY'
import sys
from ingest import source_labels
print("\t".join(next(source_labels(sys.argv[1], pull=True), ())))
PY
        ) || :
        if grep -qF "{\"alias\":\"$alias\",\"bot\":\"$bot\",\"error\":\"pull failed\",\"status\":255}" <<< "$pulled"; then
            bars_host=
        fi
    fi
elif [[ -n "${ATS_TELEMETRY_PULL_MAP:-}" ]]; then
    errors=1
fi
# Cached bars remain useful for monitoring. Publication needs this sync's successful bar pull.
if [[ "${ATS_TELEMETRY_BARS_PULL:-1}" != 0 && -n "$bars_host" ]] && (( SECONDS < 300 )); then
    if bars=$(ATS_TELEMETRY_SSH_HOST="$bars_host" bash bars_pull.sh); then
        bar_refresh=$bars
    fi
    printf '%s\n' "$bars"
fi
sources="${ATS_TELEMETRY_SOURCES:-$ATS_TELEMETRY_DIR/sources.tsv}"
if [[ -f "$sources" ]]; then
    # read with a tab IFS collapses adjacent tabs and drops trailing empty columns.
    tab=$'\t'
    field="([^$tab]+)"
    row="^$field$tab$field$tab$field$tab$field($tab(broker_sim|real_money))?$"
    while IFS= read -r source || [[ -n "$source" ]]; do
        [[ ! "$source" =~ ^[[:space:]]*(#|$) ]] || continue
        if [[ ! "$source" =~ $row ]]; then
            errors=1
            continue
        fi
        args=(--strategy-log "${BASH_REMATCH[1]}" --firm "${BASH_REMATCH[2]}"
              --alias "${BASH_REMATCH[3]}" --bot "${BASH_REMATCH[4]}")
        [[ -z "${BASH_REMATCH[6]}" ]] || args+=(--trading-mode "${BASH_REMATCH[6]}")
        ingest_source "${args[@]}"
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
        ingest_source --ops-json "$scratch/ops.json" --alias "$ATS_TELEMETRY_SSH_HOST"
    else
        errors=1
    fi
fi
# Replay once for both windows. Reserve time for reporting and two bounded validation handoffs.
legacy=("$ATS_TELEMETRY_DIR"/snapshots/*_v46.log)
if [[ -f "$ATS_TELEMETRY_DIR/bars/MNQ_live_1m.parquet" || -f "${legacy[0]}" ]] && (( SECONDS < 530 )); then
    if timeout -k 5 "$((530 - SECONDS))" python3 -B drift_audit.py --days "${ATS_TELEMETRY_DAYS:-30}" --through "$day" \
        --write-cumulative "$ATS_TELEMETRY_DIR/drift_cumulative.json" \
        --write-json "$ATS_TELEMETRY_DIR/drift_latest.json" >/dev/null; then
        fresh=1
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
if [[ -z "${ATS_EXECUTION_PHYSICS_DIR:-}" || -z "${ATS_DEPLOYMENT_DIR:-}" ]]; then
    echo '{"publication":"skipped_unconfigured"}'
elif (( errors || !fresh || SECONDS >= 555 )); then
    echo '{"publication":"skipped_incomplete_or_timeout"}'
elif [[ -z "$bar_refresh" ]]; then
    echo '{"publication":"skipped_no_bar_refresh"}'
elif ! timeout -k 5 "$((580 - SECONDS))" python3 -B drift_audit.py --publish-since "$started" --bar-refresh "$bar_refresh"; then
    echo '{"publication":"failed"}'
    errors=1
fi
# Optional bounded macro-calendar cache refresh runs last so network latency never delays reporting or physics export.
macro_env="${ATS_MACRO_CALENDAR_ENV:-$HOME/.config/ats-strategies/macro_calendar.env}"
if [[ "${ATS_MACRO_CALENDAR_REFRESH:-1}" != 0 && -f "$macro_env" ]] && (( SECONDS < 540 )); then
    rem=$((560 - SECONDS))
    timeout -k 5 "$((rem < 20 ? rem : 20))" python3 -B macro_calendar.py refresh \
        --out "$ATS_TELEMETRY_DIR/us_macro_calendar.json" >/dev/null || :
fi
exit "$errors"
