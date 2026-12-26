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
errors=0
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
        IFS=$'\t' read -r bars_host _ alias bot < <(grep -vE '^[[:space:]]*(#|$)' "$pull_map") || :
        if grep -qF "{\"alias\":\"$alias\",\"bot\":\"$bot\",\"error\":\"pull failed\",\"status\":255}" <<< "$pulled"; then
            bars_host=
        fi
    fi
elif [[ -n "${ATS_TELEMETRY_PULL_MAP:-}" ]]; then
    errors=1
fi
# The service stops after 10 minutes, so a slow log pull skips the bars. Cached bars stay in use and
# the audit names the day they end, so a failure here does not mark the evidence as incomplete.
if [[ "${ATS_TELEMETRY_BARS_PULL:-1}" != 0 && -n "$bars_host" ]] && (( SECONDS < 300 )); then
    bash bars_pull.sh || :
fi
sources="${ATS_TELEMETRY_SOURCES:-$ATS_TELEMETRY_DIR/sources.tsv}"
if [[ -f "$sources" ]]; then
    while IFS=$'\t' read -r file firm alias bot mode extra || [[ -n "$file" ]]; do
        [[ -n "$file" && "$file" != '#'* ]] || continue
        if [[ -z "$bot" || -n "$extra" ]]; then
            errors=1
            continue
        fi
        if [[ -n "$mode" ]]; then
            if [[ "$mode" != "broker_sim" && "$mode" != "real_money" ]]; then
                errors=1
                continue
            fi
            ingest_source --strategy-log "$file" --firm "$firm" --alias "$alias" --bot "$bot" --trading-mode "$mode"
        else
            ingest_source --strategy-log "$file" --firm "$firm" --alias "$alias" --bot "$bot"
        fi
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
# Compare fills with the backtest model. Without a result the report shows the previous audit date.
legacy=("$ATS_TELEMETRY_DIR"/snapshots/*_v46.log)
if [[ -f "$ATS_TELEMETRY_DIR/bars/MNQ_live_1m.parquet" || -f "${legacy[0]}" ]]; then
    # The first run compiles the model, slowly on a busy host. It may use what is left of the 10 minutes.
    limit=$((560 - SECONDS))
    timeout -k 5 "$((limit > 60 ? limit : 60))" python3 -B drift_audit.py --days "${ATS_TELEMETRY_DAYS:-30}" --through "$day" \
        --write-json "$ATS_TELEMETRY_DIR/drift_latest.json" >/dev/null || :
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
# Publish cumulative (--days all) outcome-blind execution_physics.v1 AFTER daily report so it never delays reporting.
# Default stays inside $ATS_TELEMETRY_DIR so isolated tests never overwrite shared research-harness state.
physics_out="${ATS_EXECUTION_PHYSICS_OUT:-$ATS_TELEMETRY_DIR/execution_physics.json}"
if [[ -f "$ATS_TELEMETRY_DIR/bars/MNQ_live_1m.parquet" || -f "${legacy[0]}" ]] && (( SECONDS < 520 )); then
    limit=$((560 - SECONDS))
    timeout -k 5 "$((limit > 30 ? limit : 30))" python3 -B drift_audit.py --days all --through "$day" \
        --write-json "$ATS_TELEMETRY_DIR/drift_cumulative.json" \
        --write-physics "$physics_out" >/dev/null || :
fi
# Optional bounded macro-calendar cache refresh runs last so network latency never delays reporting or physics export.
macro_env="${ATS_MACRO_CALENDAR_ENV:-$HOME/.config/ats-strategies/macro_calendar.env}"
if [[ "${ATS_MACRO_CALENDAR_REFRESH:-1}" != 0 && -f "$macro_env" ]] && (( SECONDS < 540 )); then
    rem=$((560 - SECONDS))
    timeout -k 5 "$((rem < 20 ? rem : 20))" python3 -B macro_calendar.py refresh \
        --out "$ATS_TELEMETRY_DIR/us_macro_calendar.json" >/dev/null || :
fi
exit "$errors"
