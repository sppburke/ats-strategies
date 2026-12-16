"""check_funded.py <chain.csv> <payouts.csv> <output.txt> <status_verified.txt> <meta.json> [--build vN] [--ref-dir DIR] [--compare-funded PATH]:
RFF2 section 6 box acceptance checks for FastFunded50K: Output completion line and absence of forbidden failures/exceptions,
compare_funded.py summary, and exact Decimal comparison of both CSVs against the v11 reference with the four documented exceptions."""
import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

DEFAULT_REF = Path('/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214')
DEFAULT_COMPARE = Path('/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/compare_funded.py')

COMPLETION_BODY = (
    ' funded range COMPLETE, requested 2026-12-08, '
    'primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True'
)
COMPLETION = 'FastEval50K:' + COMPLETION_BODY
FORBIDDEN_RE = re.compile(
    r'FAILED|Unbound funded FPX|Reused funded FPX|unconfirmed|'
    r'Error on calling|callback exception|\b\w*Exception\b',
    re.I,
)
GAPS = [('2020-09-10', '2020-09-11'), ('2020-09-11', '2020-09-14'),
        ('2020-10-23', '2020-10-26'), ('2025-08-29', '2025-09-01')]
MARKERS = [f'# HISTORICAL DATA EXCEPTION {d} missing session-end bar, flat rollover to {n}, diagnostic run only'
           for d, n in GAPS]
FIELDS = ['entry_time', 'exit_time', 'side', 'n', 'entry', 'exit', 'type', 'account', 'x_after',
          'why', 'stop_ticks', 'floor']
PAY = ['date', 'account', 'amount', 'balance_after']
RENAME = {'type': 'typ', 'account': 'acc', 'stop_ticks': 'stop_t'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def expected_prefix(build):
    if build is None:
        return 'FastEval50K:'
    m = re.fullmatch(r'v([1-9]\d*)', build)
    require(m is not None, f'invalid --build: {build!r}')
    return 'FastFunded50K:' if int(m.group(1)) >= 4 else 'FastEval50K:'


def check_output(output_path, status_path, meta_path, build=None):
    prefix = expected_prefix(build)
    completion = prefix + COMPLETION_BODY
    for label, path, exact_all in (('verified output', status_path, True), ('captured output', output_path, False)):
        lines = [line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
        bad = [line for line in lines if FORBIDDEN_RE.search(line)]
        if bad:
            raise ValueError(f'{label} contains forbidden line: {bad[0][:160]}')
        fl = lines if exact_all else [line for line in lines if line.startswith(prefix)]
        require(fl == [completion], f'{label} missing or unexpected completion line: {fl[:3]}')
    meta = json.loads(meta_path.read_text(encoding='utf-8-sig'))
    require(meta.get('status') == 'ok' and not meta.get('error'),
            f'meta error: {(meta.get("status"), meta.get("error"))}')
    errs = meta.get('ntlog_errors') or []
    bad_err = [str(l) for l in errs if FORBIDDEN_RE.search(str(l)) or 'FastFunded50K' in str(l) or 'FastEval50K' in str(l) or '|3|' in str(l)]
    require(not bad_err, f'meta ntlog_errors contains {len(bad_err)} forbidden line(s)')
    print('OUTPUT CHECK: OK (exact completion line in verified and captured Output, no forbidden errors)')


def read(path, fields, reference=False, markers=()):
    lines = path.read_text(encoding='utf-8-sig').splitlines()
    found = [line for line in lines if line.startswith('#')]
    require(found == list(markers), f'{path} unexpected diagnostic markers {found}')
    data = '\n'.join(line for line in lines if not line.startswith('#')) + '\n'
    reader = csv.DictReader(io.StringIO(data))
    names = [RENAME.get(f, f) if reference else f for f in fields]
    require(reader.fieldnames is not None and set(names) <= set(reader.fieldnames)
            and len(set(reader.fieldnames)) == len(reader.fieldnames), f'{path} bad header')
    rows = {}
    for row in reader:
        require(None not in row and None not in row.values(), f'{path} malformed row {row}')
        key = row[names[0]]
        require(key and key not in rows, f'{path} duplicate or empty key {key}')
        rows[key] = tuple(row[n] if n in ('entry_time', 'exit_time', 'date') else Decimal(row[n]) for n in names)
    return rows, data


def exact(actual, expected, fields):
    require(actual.keys() == expected.keys(),
            f'{fields[0]} missing {sorted(expected.keys() - actual.keys())[:5]} extra {sorted(actual.keys() - expected.keys())[:5]}')
    for key, values in actual.items():
        for field, val, ref in zip(fields, values, expected[key]):
            require(val == ref, f'{key} {field} {val} != {ref}')
    require(list(actual) == list(expected), f'{fields[0]} order differs')


def original(compare_script, ref_dir, version, chain, payout_data):
    src = compare_script.read_text(encoding='utf-8')
    anchor, = [line for line in src.splitlines() if line.startswith('B = ')]
    src = src.replace(anchor, 'B = ' + repr(ref_dir.as_posix() + '/'))
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / 'payments.csv'
        path.write_text(payout_data, encoding='utf-8')
        saved = sys.argv
        try:
            sys.argv = [str(compare_script), str(chain), str(path), version]
            exec(compile(src, str(compare_script), 'exec'), {'__name__': '__main__'})
        finally:
            sys.argv = saved


def check_csvs(chain, payouts, ref_dir, compare_script):
    trades, _ = read(chain, FIELDS)
    payments, data = read(payouts, PAY, markers=MARKERS)
    ref_trades, _ = read(ref_dir / 'funded_chain_v11.csv', FIELDS, True)
    ref_pay, _ = read(ref_dir / 'funded_payouts_v11.csv', PAY, True)
    original(compare_script, ref_dir, 'v11', chain, data)
    exact(trades, ref_trades, FIELDS)
    exact(payments, ref_pay, PAY)
    require({row[7] for row in trades.values()} == {1}, 'unexpected accounts')
    total = sum((p[2] for p in payments.values()), Decimal(0))
    require(len(trades) == 3173 and len(payments) == 45 and total == Decimal('110612.00'),
            f'unexpected v11 totals: {len(trades)} trades, {len(payments)} payouts, ${total:,.2f}')
    print(f'v11 full: {len(trades)} trades, 1 account, {len(payments)} payouts, ${total:,.2f}, {len(MARKERS)} exceptions')
    print(f'{len(trades)*len(FIELDS):,} trade values + {len(payments)*len(PAY)} payout values, 0 differences')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('chain', type=Path)
    ap.add_argument('payouts', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('status_verified', type=Path)
    ap.add_argument('meta', type=Path)
    ap.add_argument('--build', default=None)
    ap.add_argument('--ref-dir', type=Path, default=DEFAULT_REF)
    ap.add_argument('--compare-funded', type=Path, default=DEFAULT_COMPARE)
    args = ap.parse_args()
    try:
        check_output(args.output, args.status_verified, args.meta, args.build)
        check_csvs(args.chain, args.payouts, args.ref_dir, args.compare_funded)
    except Exception as exc:
        print('FAIL:', exc)
        print('RESULT: NOT IDENTICAL')
        sys.exit(1)
    print('RESULT: IDENTICAL')


if __name__ == '__main__':
    main()
