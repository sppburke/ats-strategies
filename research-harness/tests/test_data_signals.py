"""Bar normalization, CME calendar and causal signal tests.

Run from the workspace root: scripts/sandbox.sh --mode=build -- python3 tests/test_data_signals.py -v
"""
import calendar
import datetime as dt
import os
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from harness import context, data, datasets, signals

# (session, minute) bars missing from random_grid: an S6 stamp, a cash bar, a 17:01 bar that is also VORB's reference.
GAPS = ((126, 118), (128, 1000), (130, 1))


def exchange_rules(first: str, last: str) -> dict[str, int]:
    """CME Equity Index early closes worked out from the holiday rules, independently of the pinned table."""
    def nth(month, weekday, n):
        days = [week[weekday] for week in calendar.monthcalendar(year, month) if week[weekday]]
        return dt.date(year, month, days[n])

    def observed(day):
        return day + dt.timedelta(days={5: -1, 6: 1}.get(day.weekday(), 0))

    table = {dt.date(2025, 1, 9): 930}                                                  # National Day of Mourning
    table |= {dt.date(*day): 915 for day in ((2021, 4, 2), (2023, 4, 7), (2026, 4, 3))}     # payrolls on Good Friday
    for year in range(2019, 2027):
        thanksgiving = nth(11, 3, 3)
        noon = [nth(1, 0, 2), nth(2, 0, 2), nth(5, 0, -1), observed(dt.date(year, 7, 4)), nth(9, 0, 0), thanksgiving]
        if year >= 2022:
            noon.append(observed(dt.date(year, 6, 19)))
        table |= dict.fromkeys(noon, 1140)
        for eve in (dt.date(year, 7, 3), thanksgiving + dt.timedelta(days=1), dt.date(year, 12, 24)):
            if eve.weekday() < 5 and eve != observed(dt.date(year, 12, 25)):            # observed Christmas is closed
                table.setdefault(eve, 1155)                                             # an observed July 3 stays 1140
    return {day.isoformat(): end for day, end in table.items() if first <= day.isoformat() <= last}


def bars_at(grid, i):
    return np.flatnonzero(np.isfinite(grid.C[i])).tolist()


def session_minutes(date):
    """Naive CT closing stamps of every minute from 17:01 the evening before to the calendar close."""
    return np.datetime64(date, 's') + 60 * (np.arange(1, data.cme_session_end(date) + 1) - 420)


def stepped_grid(later_price):
    """Sessions that trade at 1000 through m=1080 and at `later_price[date]` from there to the calendar close."""
    stamps = [session_minutes(date) for date in later_price]
    price = np.concatenate([np.where(np.arange(1, s.size + 1) <= 1080, 1000.0, later)
                            for s, later in zip(stamps, later_price.values())])
    bars = pd.DataFrame({'open': price, 'high': price, 'low': price, 'close': price, 'volume': 1.0})
    return data.build_grid(pd.DatetimeIndex(np.concatenate(stamps)), bars, 'synthetic', data.RESEARCH)


def random_grid():
    """150 sessions of a tick-rounded random walk on the 2019 calendar, with six half-days and the three GAPS."""
    rng = np.random.default_rng(7)
    stamps = np.concatenate([session_minutes(d) for d in np.busday_offset('2019-05-06', np.arange(150)).astype(str)])
    close = 7500 + 0.25 * np.cumsum(rng.integers(-24, 25, stamps.size))
    open_ = np.concatenate([[7500.0], close[:-1]])
    wick = 0.25 * rng.integers(0, 9, (2, stamps.size))
    bars = pd.DataFrame({'open': open_, 'high': np.maximum(open_, close) + wick[0],
                         'low': np.minimum(open_, close) - wick[1], 'close': close,
                         'volume': rng.integers(1, 900, stamps.size)})
    grid = data.build_grid(pd.DatetimeIndex(stamps), bars, 'synthetic', data.RESEARCH)
    for d, m in GAPS:
        for name in 'OHLCV':
            getattr(grid, name)[d, m] = np.nan
    return grid


def alternate_futures(grid, d, m, rng):
    """The grid with every bar strictly after (d, m) moved to unrelated prices, and with all of them missing."""
    future = np.zeros(grid.C.shape, dtype=bool)
    future[d, m + 1:] = future[d + 1:] = True
    for factor in (rng.uniform(0.5, 1.5, future.sum()), np.nan):
        bars = {name: getattr(grid, name).copy() for name in 'OHLCV'}
        for values in bars.values():
            values[future] *= factor
        yield replace(grid, **bars)


def through(events, d, m):
    return events[(events[:, 0] < d) | ((events[:, 0] == d) & (events[:, 1] <= m))]


class CalendarTest(unittest.TestCase):
    def test_pinned_table_matches_the_exchange_rules(self):
        self.assertEqual(data.CME_HALF_DAYS, exchange_rules(data.FIRST_SESSION, data.PARITY[0]))
        self.assertEqual(len(data.CME_HALF_DAYS), 71)

    def test_special_closes(self):
        ends = {'2025-01-09': 930, '2021-04-02': 915, '2023-04-07': 915, '2026-04-03': 915,
                '2020-07-03': 1140, '2026-07-03': 1140, '2021-07-05': 1140,             # Independence Day observed
                '2019-07-03': 1155, '2023-07-03': 1155, '2025-07-03': 1155,             # the day before it
                '2020-07-02': 1380, '2021-07-02': 1380, '2025-01-10': 1380}
        for day, end in ends.items():
            with self.subTest(day):
                self.assertEqual(data.cme_session_end(day), end)
                self.assertEqual(data.is_shortened_session(day), end < 1380)

    def test_dates_outside_the_verified_calendar_are_refused(self):
        for day in ('2019-01-21', '2026-12-24'):
            with self.subTest(day), self.assertRaises(ValueError):
                data.cme_session_end(day)

    @unittest.skipUnless(data.UNADJ_DEV.exists(), 'DEV slice not extracted')
    def test_pinned_closes_are_exactly_the_early_last_bars_of_the_real_dev_slice(self):
        grid = data.load_unadj_dev()
        last = data.LAST_M - np.isfinite(grid.C[:, :0:-1]).argmax(axis=1)
        early = {date: int(m) for date, m in zip(grid.dates, last) if m in (915, 930, 1140, 1155)}
        self.assertEqual(early, {day: end for day, end in data.CME_HALF_DAYS.items() if day <= data.RESEARCH[0]})


class LoaderTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, column, stamps):
        path = self.folder / 'bars.parquet'
        bars = pd.DataFrame({column: stamps, 'open': 2.0, 'high': 4.0, 'low': 1.0, 'close': 3.0, 'volume': 5.0})
        bars.to_parquet(path)
        return path

    def unadj(self, opens_utc, **options):
        return data.load_unadj_dev(self.write('ts', pd.to_datetime(opens_utc, utc=True)), **options)

    def nt(self, mode, closes_ct):
        return data.load_nt_backadj(mode, self.write('time', pd.to_datetime(closes_ct)))

    def test_dst_moves_the_utc_open_and_the_reference_minute(self):
        grid = self.unadj(['2024-03-07T23:00Z',                                 # Friday in CST: 17:00 CT
                           '2024-03-10T22:00Z', '2024-03-10T23:00Z',            # Monday in CDT: 17:00 and 18:00 CT
                           '2024-10-31T22:00Z', '2024-10-31T23:00Z',            # Friday in CDT
                           '2024-11-03T23:00Z'])                                # Monday in CST
        self.assertEqual(grid.dates, ['2024-03-08', '2024-03-11', '2024-11-01', '2024-11-04'])
        self.assertEqual(grid.ref.tolist(), [1, 61, 61, 1])
        self.assertEqual([bars_at(grid, i) for i in range(4)], [[1], [1, 61], [1, 61], [1]])

    def test_open_stamps_become_closes_and_the_maintenance_minute_is_dropped(self):
        grid = self.unadj(['2020-03-31T13:30Z', '2020-03-31T20:59Z', '2020-03-31T21:59Z', '2020-03-31T22:00Z'])
        self.assertEqual(grid.dates, ['2020-03-31', '2020-04-01'])
        self.assertEqual(bars_at(grid, 0), [931, 1380])                         # closes 08:31 and 16:00; 17:00 is gone
        self.assertEqual(bars_at(grid, 1), [1])

    def test_quarantined_bar_is_refused(self):
        self.assertEqual(self.unadj(['2026-07-31T20:59Z']).dates, ['2026-07-31'])
        with self.assertRaises(data.QuarantineError):
            self.unadj(['2026-07-31T20:59Z', '2026-08-01T00:00Z'])

    def test_defective_sessions_never_reach_the_grid(self):
        opens = ['2020-02-28T15:00Z', '2020-03-02T15:00Z', '2020-06-30T14:00Z']
        self.assertEqual(self.unadj(opens).dates, ['2020-03-02'])
        self.assertEqual(self.unadj(opens, drop_anomalies=False).dates, ['2020-02-28', '2020-03-02', '2020-06-30'])

    def test_nt_modes(self):
        closes = ['2025-08-29 10:00', '2026-07-31 10:00', '2026-08-03 10:00', '2026-12-08 16:00', '2026-12-08 17:01']
        self.assertEqual(self.nt('parity', closes).dates, ['2025-08-29', '2026-07-31', '2026-08-03', '2026-12-08'])
        with self.assertRaises(data.QuarantineError):
            self.nt('research', closes)
        self.assertEqual(self.nt('research', closes[:2]).dates, ['2026-07-31'])

    def test_research_never_falls_back_to_raw_or_reads_unbounded_payload(self):
        stamps = pd.to_datetime(['2026-07-31 08:30', '2026-07-31 17:01'])
        path = self.write('time', stamps)
        with mock.patch.object(data, 'NT_BACKADJ', path), mock.patch.object(
                data, 'NT_BACKADJ_DEV', self.folder / 'missing.parquet'):
            self.assertEqual(data.load_nt_backadj('parity').dates, ['2026-07-31'])
            with self.assertRaises(FileNotFoundError):
                data.load_nt_backadj('research')
        with mock.patch.object(pd, 'read_parquet', side_effect=AssertionError('payload read')), \
                mock.patch.object(data.pq, 'read_table', side_effect=AssertionError('payload read')):
            with self.assertRaises(data.QuarantineError):
                data.load_nt_backadj('research', path)
            with self.assertRaises(data.QuarantineError):
                data.load_instrument_bars(path, data.load_instrument('MNQ'), time_col='time', timestamp_mode='close')
            pd.DataFrame({'time': stamps[:1]}).to_parquet(path, write_statistics=False)
            with self.assertRaisesRegex(ValueError, 'min/max statistics'):
                data.load_nt_backadj('research', path)
            path = self.write('ts', pd.to_datetime(['2021-12-31 23:00Z']))
            with self.assertRaises(data.QuarantineError):
                data.load_unadj_train(path, pass1_only=True)

    def test_pass1_stages_both_feeds_without_losing_grid_metadata(self):
        closes = pd.to_datetime(['2021-03-15 08:31', '2021-11-26 10:31', '2021-12-31 08:31',
                                '2021-12-31 17:01', '2022-01-03 08:31', '2024-01-03 08:31'])
        opens = closes.tz_localize(data.CHICAGO).tz_convert('UTC') - pd.Timedelta(minutes=1)
        u = self.write('ts', opens).rename(self.folder / 'unadj.parquet')
        n = self.write('time', closes)
        with mock.patch.object(data, 'STATE_ROOT', self.folder):
            data.extract_mnq_dev_train(u, n)
            full = data.load_unadj_train(), data.load_nt_backadj_train()
            self.assertEqual(full[0].dates[-1], '2022-01-03')
            result = data.extract_mnq_pass1()
            digests = datasets.verified_train_hashes(pass1_only=True)
            self.assertEqual(set(digests), set(datasets.PASS1_BARS))
            for label, expected in [('unadj', opens[:3]), ('nt_backadj', closes[:3])]:
                info = result[label]
                path = Path(info['path'])
                self.assertEqual(path.parent, self.folder / 'data' / 'dev_train_pass1')
                self.assertEqual(info['sha256'], digests[path.name])
                self.assertEqual(info['last_date'], '2021-12-31')
                np.testing.assert_array_equal(pd.read_parquet(path).iloc[:, 0], expected)
            with mock.patch.dict(os.environ, HARNESS_PASS1_ONLY='1'):
                for first, source in zip((data.load_unadj_train(), data.load_nt_backadj_train()), full):
                    self.assertEqual(first.dates, source.dates[:3])
                    for field in ('days', 'ref', 'session_end', 'is_shortened', *'OHLCV'):
                        np.testing.assert_array_equal(getattr(first, field), getattr(source, field)[:3])
                    self.assertEqual(first.price_adjustment, source.price_adjustment)
                    self.assertEqual(first.cutoff_utc, data.PASS1_CUTOFF[1])
                with self.assertRaises(PermissionError):
                    data.load_unadj_train(pass1_only=False)
                with self.assertRaises(PermissionError):
                    data.load_nt_backadj('parity')

            with context.development_only():
                self.assertEqual(data.load_unadj_dev().dates, full[0].dates)
                self.assertEqual(data.load_nt_backadj('research').dates, full[1].dates)
                with self.assertRaises(PermissionError):
                    data.load_unadj_dev(u)
            train_path = data.train_dir() / data.UNADJ_TRAIN.name
            pd.read_parquet(train_path).assign(volume=0.).to_parquet(train_path)
            with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
                data.extract_mnq_pass1()

    def test_a_bar_after_the_pinned_close_is_refused(self):
        with self.assertRaisesRegex(ValueError, '2020-11-27'):
            self.nt('parity', ['2020-11-27 12:16'])

    def test_bardump_with_and_without_header(self):
        row = '0,2019-05-05 17:04:00.000,7800.25,7801,7799.5,7800,12\r\n'
        for text in ('bar,time,open,high,low,close,volume\r\n' + row, row):
            path = self.folder / 'dump.csv'
            path.write_bytes(text.encode())
            grid = data.load_bardump_csv(path)
            self.assertEqual((grid.dates, bars_at(grid, 0)), (['2019-05-06'], [4]))
            self.assertEqual([getattr(grid, name)[0, 4] for name in 'OHLCV'], [7800.25, 7801, 7799.5, 7800, 12])

    def test_bars_bin_endpoint_comes_from_the_calendar(self):
        # 2020-10-23 lost its bars after m=709 and is still a full session; 2020-11-27 is a real 12:15 close.
        grid = self.nt('parity', ['2020-10-23 04:48', '2020-10-23 04:49', '2020-11-27 12:15'])
        path = self.folder / 'bars.bin'
        self.assertEqual(data.write_bars_bin(grid, path), 3)
        raw = path.read_bytes()
        self.assertEqual(len(raw), 2 * 12 + 3 * 48)
        self.assertEqual(np.frombuffer(raw, '<i4', 3).tolist(), [grid.days[0], 1380, 2])
        self.assertEqual(np.frombuffer(raw, '<f8', 12, 12).tolist(), [708, 2, 4, 1, 3, 5, 709, 2, 4, 1, 3, 5])
        self.assertEqual(np.frombuffer(raw, '<i4', 3, 108).tolist(), [grid.days[1], 1155, 1])
        self.assertEqual(data.write_bars_bin(grid, path, max_date='2020-10-23'), 2)


class CausalityTest(unittest.TestCase):
    def test_bars_after_m_never_change_a_decision_through_m(self):
        grid, rng = random_grid(), np.random.default_rng(1)
        _, events = signals.build_events(grid, include_s6=True)
        yardstick = signals.compute_yardstick(grid)
        vorb = events[:, 2] == signals.VORB
        self.assertEqual(set(events[:, 2]), {signals.S6, signals.VORB, signals.VBREAK2})    # or the test proves nothing

        others = events[~vorb][rng.choice((~vorb).sum(), 20, replace=False)]
        cuts = [*GAPS, (126, 119), *np.concatenate([events[vorb], others])[:, :2].astype(int).tolist()]
        for d, m in cuts:
            for future in alternate_futures(grid, d, m, rng):
                with self.subTest(day=d, m=m, bars_left=int(np.isfinite(future.C).sum())):
                    _, replayed = signals.build_events(future, include_s6=True)
                    np.testing.assert_array_equal(through(replayed, d, m), through(events, d, m))
                    np.testing.assert_array_equal(signals.compute_yardstick(future)[:d + 1], yardstick[:d + 1])


class ShortenedSessionTest(unittest.TestCase):
    def test_vbreak2_is_suppressed_but_the_range_feeds_the_next_session(self):
        # Labor Day closes at m=1140 with a range of 50. Against it Tuesday's 30-point move is a breakout; against
        # Friday's range of 100 it would not be.
        grid = stepped_grid({'2019-08-30': 1100.0, '2019-09-02': 1050.0, '2019-09-03': 1030.0})
        tuesday = [[2, m, signals.VBREAK2, 1] for m in range(1110, 1261, 30)]
        self.assertEqual(signals.compute_vbreak2_signals(grid)[:, :4].tolist(), tuesday)
        # Without suppression the holiday trades too, and its last bar decides although no bar follows it.
        holiday = [[1, m, signals.VBREAK2, 1] for m in (1110, 1140)]
        unsuppressed = signals.compute_vbreak2_signals(grid, suppress_shortened=False)
        self.assertEqual(unsuppressed[:, :4].tolist(), holiday + tuesday)

    def test_yardstick_counts_shortened_sessions_that_have_cash_bars(self):
        def yardstick(first):
            dates = np.busday_offset(first, np.arange(11)).astype(str)
            return signals.compute_yardstick(stepped_grid({date: 1010.0 + 10 * i for i, date in enumerate(dates)}))

        labor_day_sixth = yardstick('2019-08-26')
        self.assertTrue(np.isnan(labor_day_sixth[:10]).all())
        self.assertEqual(labor_day_sixth[10], 55.0)             # median of 10, 20 ... 100: all ten sessions counted
        self.assertTrue(np.isnan(yardstick('2025-01-06')).all())    # 2025-01-09 closed at 08:30, so only nine count

    def test_vorb_neither_trades_nor_remembers_shortened_sessions(self):
        grid = random_grid()
        days = signals.compute_vorb_signals(grid)[:, 0].astype(int)
        self.assertFalse(grid.is_shortened[days].any())
        self.assertGreaterEqual(days.min(), 124)                # four half-days among the first 124 leave 120 completed


class MarketDataHubContractTest(unittest.TestCase):
    def test_datasets_manifest_and_hub_path_resolution(self):
        import json
        from unittest import mock
        from harness import shadow_forward

        manifest_path = data.ROOT / 'configs' / 'datasets.json'
        self.assertTrue(manifest_path.is_file(), f'missing hub split manifest: {manifest_path}')
        doc = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertEqual(doc['hub_root'], '/mnt/data/market-data/local')
        self.assertEqual(doc['split_policy']['dev_train'][1], data.TRAIN_CUTOFF[0])
        self.assertEqual(doc['split_policy']['private_exam'][1], data.RESEARCH[0])
        self.assertEqual(doc['split_policy']['sealed_holdout_from'], '2026-08-01')
        self.assertGreaterEqual(len(doc['datasets']), 5)
        for name, entry in doc['datasets'].items():
            self.assertTrue(entry['path'].startswith('/mnt/data/market-data/local/'), (name, entry['path']))
            self.assertEqual(entry['sealed_holdout_from'], '2026-08-01', name)
            if entry.get('dev_train') is not None:
                self.assertLessEqual(entry['dev_train'][1], data.TRAIN_CUTOFF[0], name)
            if entry.get('private_exam') is not None:
                self.assertLessEqual(entry['private_exam'][1], data.RESEARCH[0], name)

        with tempfile.TemporaryDirectory() as td:
            hub = Path(td) / 'local'
            hub_file = hub / 'futures' / 'ninjatrader-1m' / 'bars' / 'MNQ_m1.parquet'
            legacy = Path(td) / 'legacy' / 'MNQ_m1.parquet'
            with mock.patch.object(data, 'MARKET_DATA_HUB', hub):
                self.assertEqual(data._resolve_hub_path('futures/ninjatrader-1m/bars/MNQ_m1.parquet', legacy), legacy)
                hub_file.parent.mkdir(parents=True)
                hub_file.write_bytes(b'PARQ')
                self.assertEqual(data._resolve_hub_path('futures/ninjatrader-1m/bars/MNQ_m1.parquet', legacy), hub_file)

        # Shadow forward tracker must refuse paths inside MARKET_DATA_ROOT / MARKET_DATA_HUB.
        with self.assertRaisesRegex(ValueError, 'outside repository and harness research state'):
            shadow_forward._check_not_research_path((data.MARKET_DATA_HUB / 'futures' / 'databento').resolve(), 'test_hub')


if __name__ == '__main__':
    unittest.main()
