"""End-to-end checks for the standalone CSV reporter. All input is synthetic."""
import csv
import io
import math
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tca


class CostReport(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent)
        self.addCleanup(self.dir.cleanup)
        self.path = Path(self.dir.name) / 'synthetic.csv'
        self.fields = sorted(tca.REQUIRED | {'style', 'sigma', 'fast', 'session_end', 'order', 'reason'})

    def row(self, ev, n, price=100, **over):
        row = dict.fromkeys(self.fields, '')
        row.update(time='2026-04-01T10:00:00.000', event=ev, route='r1', target_account='target 1',
                   instrument='ES 06-26', parent='p1', quantity=n, price=price, signal_price=100,
                   decision_bid=99.75, decision_ask=100.25, fill_bid=100.25, fill_ask=100.75,
                   forecast=100, sigma=2, fast='False', deadline='2026-04-01T10:01:00.000', kind='Entry',
                   session_end='2026-04-01T16:00:00.000')
        row.update(over)
        return row

    def write(self, rows):
        with self.path.open('w', newline='') as stream:
            w = csv.DictWriter(stream, self.fields)
            w.writeheader()
            w.writerows(rows)

    def test_costs_and_deadline(self):
        self.write([self.row('parent', 5), self.row('fill', 2, 100.75), self.row('fill', 1, 100.75),
                    self.row('fill', 1, 100.50, time='2026-04-01T10:01:00'),
                    self.row('cancel', 5), self.row('unfilled', 1)])
        stats, unknown = tca.summarize(tca.read_logs([self.path]), {})
        s = stats['all']
        self.assertEqual((5, 4, 3, 1, 0), (s.intended, s.contracts, s.ontime, s.cancelled, unknown))
        self.assertEqual((11, 137.5, 11), (s.sig.ticks, s.sig.dollars, s.mid.ticks))
        self.assertAlmostEqual(s.modeled.ticks,
                               4*(2+1+.2) + 3*2.4*math.sqrt(.03) + 2.4*math.sqrt(.01))
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(tca.main([str(self.path)]), 0)
        self.assertIn('all\t5\t4\t0\t60.0%\t20.0%', out.getvalue())

    def test_cross_sell_passive_and_missing(self):
        self.write([self.row('parent', -4, kind='Target'), self.row('order', -2, 99.5, style='Mirror', order='o'),
                    self.row('fill', -2, 99.5, style='Mirror', order='o'),
                    self.row('cross', -1, 99.75), self.row('fill', -1, 100, forecast=-1),
                    self.row('fill', 1, 100, parent='missing', signal_price='')])
        s, orphan = tca.summarize(tca.read_logs([self.path]), {})
        self.assertEqual(orphan, 1)
        self.assertEqual((5, 1, 4, 5, 3, 3), (s['all'].contracts, s['all'].internal,
                         s['all'].sig.n, s['all'].sig.ticks, s['all'].modeled.n, s['all'].paid.n))
        self.assertAlmostEqual(s['all'].modeled.dollars, 5*12.5 + 5)

    def test_limit_improvement_without_a_signal_close(self):
        self.write([self.row('order', -2, 101, style='Near', order='near'),
                    self.row('fill', -2, 101.25, style='Near', order='near', signal_price=0)])
        g = tca.summarize(tca.read_logs([self.path]), {})[0]['all']
        self.assertEqual((g.modeled.n, g.modeled_mid.n, g.paid_mid.n), (0, 2, 2))
        self.assertAlmostEqual(g.modeled_mid.ticks, 2*(-4 + .2))
        self.assertAlmostEqual(g.paid_mid.ticks, 2*(-5 + .2))

    def test_family_parent_floor(self):
        daily = Path(self.dir.name) / 'daily.csv'
        daily.write_text('family,expiry,session,sigma_d,mini_volume,micro_volume\n'
                         'ES,06-26,2026-04-01,20,100,0\n', encoding='utf-8')
        self.write([self.row('fill', 2), self.row('fill', 10, instrument='MES 06-26', parent='micro'),
                    self.row('fill', 2, time='2026-04-01T10:09:01')])
        rows = tca.read_logs([self.path])
        local, floors = tca.impact_batches(rows, tca.daily_coefficients(daily))
        self.assertEqual(local[('ES 06-26', rows[0].minute, 1)], 2)
        self.assertAlmostEqual(floors[(rows[0].minute, rows[0].family_key)], 2.3*math.sqrt(3))
        self.assertAlmostEqual(floors[(rows[-1].minute, rows[-1].family_key)],
                               2.3*(5**1.5 - 3**1.5)/2)

    def test_poll_after_deadline(self):
        self.write([self.row('parent', 3),
                    self.row('fill', 2, time='2026-04-01T10:01:01',
                             reason='Inventory poll, exact event time unavailable'),
                    self.row('fill', 1, time='2026-04-01T10:01:01',
                             reason='Cumulative order report, execution time unverified')])
        s = tca.summarize(tca.read_logs([self.path]), {})[0]['all']
        self.assertEqual((s.ontime, s.uncertain, s.timed), (0, 3, 3))

    def test_duplicate_log_and_truncated_row(self):
        self.write([self.row('fill', 1)])
        with self.assertRaisesRegex(ValueError, 'duplicate log'):
            tca.read_logs([self.path, self.path])
        with self.path.open('a') as stream:
            stream.write('bad,tail\n')
        with self.assertRaisesRegex(ValueError, 'line 3'):
            tca.read_logs([self.path])

    def test_locked_quote_and_missing_cost_inputs(self):
        self.write([self.row('fill', 1, fill_bid=100.25, fill_ask=100.25),
                    self.row('fill', 1, fast='')])
        g = tca.summarize(tca.read_logs([self.path]), {})[0]['all']
        self.assertEqual((g.contracts, g.sig.n, g.modeled.n), (2, 2, 0))

    def test_parent_conservation(self):
        for tail in ([self.row('fill', 2), self.row('unfilled', 1)], [self.row('fill', -1)]):
            self.write([self.row('parent', 2)] + tail)
            with self.assertRaisesRegex(ValueError, 'allocation'):
                tca.summarize(tca.read_logs([self.path]), {})

    def test_overlapping_family_parents(self):
        self.write([self.row('fill', 1),
                    self.row('fill', 1, parent='other', time='2026-04-01T10:08:00'),
                    self.row('fill', 1, time='2026-04-01T10:16:00')])
        rows = tca.read_logs([self.path])
        last = rows[-1]
        _, floors = tca.impact_batches(rows, {('ES', '06-26', last.at.date()): 1.0})
        self.assertAlmostEqual(floors[(last.minute, last.family_key)], 3**1.5 - 2**1.5)

    def test_absent_session_cannot_select_daily_floor(self):
        self.write([self.row('fill', 1, session_end='')])
        rows = tca.read_logs([self.path])
        _, floors = tca.impact_batches(rows, {('ES', '06-26', rows[0].at.date()): 100})
        self.assertEqual(floors, {})


if __name__ == '__main__':
    unittest.main()
