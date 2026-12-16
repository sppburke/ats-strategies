"""compare_funded.py <bot chain csv> <bot payouts csv> <version v10|v5|v0>: the funded mode in the Strategy Analyzer against funded.py chain.
Trades by entry time: side, micros, entry and exit price, exit time, strategy, account number, balance after; payouts by date."""
import sys, pandas as pd, numpy as np
B = '/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214/'
nt = pd.read_csv(sys.argv[1], parse_dates=['entry_time', 'exit_time']); ntp = pd.read_csv(sys.argv[2]); v = sys.argv[3]
rf = pd.read_csv(B + f'funded_chain_{v}.csv', parse_dates=['entry_time', 'exit_time']); rfp = pd.read_csv(B + f'funded_payouts_{v}.csv')
end = min(nt.entry_time.max(), rf.entry_time.max()); nt = nt[nt.entry_time <= end]; rf = rf[rf.entry_time <= end]
print(f'NinjaTrader {len(nt)} trades, reference {len(rf)} trades, up to {end}')
m = nt.merge(rf, on='entry_time', how='outer', suffixes=('_nt', '_rf'), indicator=True); both = m[m._merge == 'both']
print('entry times: both', len(both), '| only NinjaTrader', int((m._merge == 'left_only').sum()), '| only reference', int((m._merge == 'right_only').sum()))
for nm, ok in (('side', both.side_nt == both.side_rf), ('micros', both.n_nt == both.n_rf), ('entry', (both.entry_nt - both.entry_rf).abs() < 1e-6),
               ('exit time', both.exit_time_nt == both.exit_time_rf), ('exit', (both.exit_nt - both.exit_rf).abs() < 1e-6), ('strategy', both.type == both.typ),
               ('account', both.account == both.acc), ('balance', (both.x_after_nt - both.x_after_rf).abs() < 0.01)):
    print(f'  {nm:10s} equal {ok.mean():.2%}')
bad = m[(m._merge != 'both') | (both.reindex(m.index).pipe(lambda b: (b.side_nt != b.side_rf) | (b.n_nt != b.n_rf) | ((b.x_after_nt - b.x_after_rf).abs() >= .01)).fillna(True))]
print('first differences:'); print(bad.sort_values('entry_time').head(8)[['entry_time', '_merge', 'side_nt', 'side_rf', 'n_nt', 'n_rf', 'entry_nt', 'entry_rf', 'exit_nt', 'exit_rf', 'account', 'acc', 'x_after_nt', 'x_after_rf']].to_string(index=False))
ntp['date'] = ntp['date'].astype(str); rfp['date'] = rfp['date'].astype(str)
pm = ntp.merge(rfp, on='date', how='outer', suffixes=('_nt', '_rf'), indicator=True)
print('payouts: NinjaTrader', len(ntp), 'reference', len(rfp), '| same date', int((pm._merge == 'both').sum()), '| amounts equal', int(((pm.amount_nt - pm.amount_rf).abs() < 0.01).sum()))
