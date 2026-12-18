# The observed full run took 14 minutes. Reserve 20 for a new run and
# recheck remaining headroom before each dispatch, including after sleeps.
within_break() {
    local stamp d dow hh mm ss
    stamp=$(TZ=America/Chicago date '+%Y%m%d %u %H %M %S') || return 1
    read -r d dow hh mm ss <<< "$stamp"
    [[ $d == "${2:-$d}" && $dow =~ ^[1-5]$ && $hh == 16 && $mm$ss =~ ^[0-9]{4}$ ]] &&
        (( 10#$mm * 60 + 10#$ss + $1 < 3000 ))
}
