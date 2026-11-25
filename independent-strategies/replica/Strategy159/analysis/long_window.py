"""Test the primary oracle's observed silence after supplying its prior closed results.

This diagnostic uses earlier P&L only as conditional state. No pre-December 2022
prices are present, and no trade history is seeded in the independent strategy.
"""
from collections import Counter
from dataclasses import replace

from replay import (BEAR, BULL, DOC, MIXED, RANGE, READINGS, Rule, indicators,
                    oracle, parse_bars, simulate)

BASELINES = ("BG", "BM", "BN", "BO", "BP", "BR", "BS", "BU", "BV")
WARMUP = 300


def seeded(cfg, observed, regime):
    rule = Rule(cfg)
    for trade, future in zip(observed, observed[1:] + [None]):
        reversal = future and future["e"] == trade["x"] and trade["side"] != future["side"]
        following = future["es"] if reversal else None
        if cfg.filing == "latest":
            # Infer the submission label only from the last filled entry or simultaneous
            # reversal. Earlier repeated/ignored submissions cannot be observed.
            rule.latest = (following or trade["es"], MIXED)
        rule.record(trade["es"], MIXED, trade["pnl"], following, MIXED)
    rule.regime = rule.confirmed = regime
    rule.confirmation = cfg.confirmation_bars
    return rule


if __name__ == "__main__":
    bars = parse_bars()
    feats = indicators(bars)
    observed = oracle(DOC)
    print(f"Primary export last close {observed[-1]['x']}, {len(observed)} prior closed trades.")
    print(f"Primary model evaluation starts after {WARMUP} local warm-up bars on {bars[WARMUP][0]}.")
    print("All earlier entries assigned Mixed, implied by the literal-band and current-bar breakout "
          "readings. For tenths bands or prior-bar breakouts this remains an assumption.")
    for cfg in READINGS:
        label = cfg.name.split()[0]
        if label not in BASELINES:
            continue
        print(cfg.name)
        for regime in (MIXED, RANGE, BULL, BEAR):
            rule = seeded(cfg, observed, regime)
            factors = {str(group): round(v, 5) for group, v in rule.factors.items()}
            rows = simulate(cfg, bars, feats, WARMUP, rule=rule)
            print(f"  initial regime {regime:2d}, factors {factors}, {len(rows)} generated trades,"
                  f" {sum(t['pnl'] for t in rows):,.0f} USD, "
                  f"by year {dict(Counter(t['e'].year for t in rows))},"
                  f" first: {rows[0]['e'] if rows else '-'}")
