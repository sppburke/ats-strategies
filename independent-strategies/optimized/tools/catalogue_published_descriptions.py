"""Descriptions of the six published-rule classes for the catalogue (catalogue_published_rules.py), written from the sources at commit c714808d26c1."""

CLASSES = [{'class': 'Strategy182PortfolioAcceleration',
  'files': 'published-rules/Strategy182PortfolioAcceleration.cs',
  'kind': 'strategy',
  'targets': 'The December 6 array description follows portfolio P&L when gains or losses accelerate.',
  'summary': 'Trades in the direction of two successive gains or losses in hourly portfolio P&L when the newer move is larger.',
  'entry_rule': 'At each eligible chart close, sum realized portfolio P&L in each of two adjacent blocks of `ComparisonHours=6`. Buy if both sums '
                'are positive and the recent sum is greater. Sell short if both sums are negative and the recent sum is more negative. Other cases '
                'signal flat.',
  'exit_rules': 'A flat signal, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. '
                'NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.',
  'filters_and_limits': 'Both blocks must fit in the same uninterrupted run of hourly input. At `ContractsPerEntry=1` and `MaxContracts=1`, the '
                        'class holds at most one contract. Raising the cap allows additions on later same-direction signals up to the cap.',
  'documented_setup': 'NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. '
                      'Session ends on the reference instrument must also align to a whole UTC hour.',
  'dependencies': '[`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `seven_hourly.csv`, built from '
                  'seven archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py '
                  '"$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute '
                  'path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use '
                  '[`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and '
                  'the interval of continuous observation.',
  'caveats': "The published deployment used the author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived "
             'deployments on every tested future. The hourly matching and order handling are choices made here.',
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy182PortfolioAcceleration.cs:1-3',
               'published-rules/Strategy182PortfolioAcceleration.cs:10-37',
               'published-rules/README.md:9-14',
               'published-rules/prepare_archive_inputs.py:17-29',
               'published-rules/prepare_archive_inputs.py:93-101',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409',
               'published-rules/README.md:20-24',
               'published-rules/README.md:26-52',
               'published-rules/README.md:83-88',
               'published-rules/build_hourly_pnl.py:23-62',
               '../PER-FUTURE-OPTIMIZATION.md:176-178']},
 {'class': 'Strategy184PortfolioMomentum8',
  'files': 'published-rules/Strategy184PortfolioMomentum8.cs',
  'kind': 'strategy',
  'targets': 'The December 6 array description follows eight-hour portfolio momentum when it clears a noise threshold.',
  'summary': 'Uses hourly portfolio results to take long, short or flat positions on the chart instrument.',
  'entry_rule': 'At each eligible chart close, sum portfolio P&L over `LookbackHours=8`. Estimate hourly noise as the sample standard deviation over '
                '`NoiseWindowHours=168`. Buy above the positive threshold and sell short below the negative threshold. The threshold magnitude is '
                '`NoiseMultiplier=1` times that deviation times the square root of the lookback in hours.',
  'exit_rules': 'A sum at or inside the threshold, missing input or the terminal session bar requests a market exit. An opposite signal uses a '
                'managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and '
                '`ExitOnSessionCloseSeconds=30`.',
  'filters_and_limits': 'The lookback and noise windows must both be complete. A signal needs contiguous hourly input. At `ContractsPerEntry=1` and '
                        '`MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up '
                        'to the cap.',
  'documented_setup': 'NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. '
                      'Session ends on the reference instrument must also align to a whole UTC hour.',
  'dependencies': '[`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `seven_hourly.csv`, built from '
                  'seven archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py '
                  '"$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute '
                  'path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use '
                  '[`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and '
                  'the interval of continuous observation.',
  'caveats': 'The sample standard deviation, its estimation window and order handling are choices made here. The published deployment used the '
             "author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived deployments on every tested future.",
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy184PortfolioMomentum8.cs:1-4',
               'published-rules/Strategy184PortfolioMomentum8.cs:11-42',
               'published-rules/README.md:9-14',
               'published-rules/prepare_archive_inputs.py:17-29',
               'published-rules/prepare_archive_inputs.py:93-101',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409',
               'published-rules/README.md:20-24',
               'published-rules/README.md:26-52',
               'published-rules/README.md:83-88',
               'published-rules/build_hourly_pnl.py:23-62',
               '../PER-FUTURE-OPTIMIZATION.md:176-178',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428']},
 {'class': 'Strategy185PortfolioMomentum36',
  'files': 'published-rules/Strategy185PortfolioMomentum36.cs',
  'kind': 'strategy',
  'targets': 'The December 6 array description specifies the longer, 36-hour version of the portfolio momentum rule.',
  'summary': 'Uses the same momentum rule and order handling as 184 with a longer lookback.',
  'entry_rule': 'At each eligible chart close, sum portfolio P&L over `LookbackHours=36`. Estimate hourly noise as the sample standard deviation '
                'over `NoiseWindowHours=168`. Buy above the positive threshold and sell short below the negative threshold. The threshold magnitude '
                'is `NoiseMultiplier=1` times that deviation times the square root of the lookback in hours.',
  'exit_rules': 'A sum at or inside the threshold, missing input or the terminal session bar requests a market exit. An opposite signal uses a '
                'managed market reversal. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and '
                '`ExitOnSessionCloseSeconds=30`.',
  'filters_and_limits': 'The lookback and noise windows must both be complete. A signal needs contiguous hourly input. At `ContractsPerEntry=1` and '
                        '`MaxContracts=1`, the class holds at most one contract. Raising the cap allows additions on later same-direction signals up '
                        'to the cap.',
  'documented_setup': 'NQ with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. '
                      'Session ends on the reference instrument must also align to a whole UTC hour.',
  'dependencies': '[`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs), '
                  '[`Strategy184PortfolioMomentum8.cs`](published-rules/Strategy184PortfolioMomentum8.cs), and `seven_hourly.csv`, built from seven '
                  'archived deployments. The hourly CSV is absent from the repository. To rebuild it, run `python3 prepare_archive_inputs.py '
                  '"$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set `InputCsvPath` to the absolute '
                  'path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use '
                  '[`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with a closed-trade ledger containing offset-aware timestamps and '
                  'the interval of continuous observation.',
  'caveats': 'The class inherits the noise estimate and order handling from 184. Those are choices made here. The published deployment used the '
             "author's forward-test book. The study uses a fixed, retrospectively chosen book of seven archived deployments on every tested future.",
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy185PortfolioMomentum36.cs:1-13',
               'published-rules/Strategy184PortfolioMomentum8.cs:1-4',
               'published-rules/Strategy184PortfolioMomentum8.cs:11-42',
               'published-rules/README.md:9-14',
               'published-rules/prepare_archive_inputs.py:17-29',
               'published-rules/prepare_archive_inputs.py:93-101',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409',
               'published-rules/README.md:20-24',
               'published-rules/README.md:26-52',
               'published-rules/README.md:83-88',
               'published-rules/build_hourly_pnl.py:23-62',
               '../PER-FUTURE-OPTIMIZATION.md:176-178',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428']},
 {'class': 'Strategy223WednesdayShort',
  'files': 'published-rules/Strategy223WednesdayShort.cs',
  'kind': 'strategy',
  'targets': 'The December 6 array description calls for a multi-asset short from Wednesday 19:00 to 20:00 UTC and leaves the basket unspecified.',
  'summary': 'Shorts the chart instrument during a weekly UTC window and targets flat outside it.',
  'entry_rule': 'At each one-minute bar close, convert the platform timestamp to UTC. If flat with no active entry or exit, submit a market short '
                'for `OrderQuantity=1` inside the window. The start is inclusive and the end is exclusive.',
  'exit_rules': 'Outside the window, cancel a working entry and flatten any short at market. The execution handler also rechecks the window to close '
                'a late fill. NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and '
                '`ExitOnSessionCloseSeconds=30`. There is no price stop or target.',
  'filters_and_limits': '`TradingDayUtc=Wednesday`, `StartHourUtc=19`, `StartMinuteUtc=0`, `DurationMinutes=60` and `BarsRequiredToTrade=0`. Skip '
                        'fresh entries on the terminal session bar. An ambiguous or invalid platform timestamp signals flat.',
  'documented_setup': 'One instrument per run on one-minute Last bars. The calendar uses UTC even when the platform runs on US Central time.',
  'dependencies': 'NinjaTrader price bars and the platform time-zone setting.',
  'caveats': 'The repository chooses the chart instrument, order size and bar-close execution. A missing boundary bar can delay a historical market '
             'fill. Native session-close handling can leave the trade before the window ends.',
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy223WednesdayShort.cs:1-8',
               'published-rules/Strategy223WednesdayShort.cs:26-65',
               'published-rules/Strategy223WednesdayShort.cs:76-126',
               'published-rules/Strategy223WednesdayShort.cs:129-146',
               'published-rules/README.md:9-18',
               '../PER-FUTURE-OPTIMIZATION.md:176-178']},
 {'class': 'Strategy287AdaptiveCrude',
  'files': 'published-rules/Strategy287AdaptiveCrude.cs',
  'kind': 'strategy',
  'targets': 'The December 6 array description uses CL-strategy P&L to generate momentum signals and chooses a signal by recent performance.',
  'summary': 'Builds 25 signals from hourly P&L of a CL book and follows the candidate with the highest recent score.',
  'entry_rule': 'At each eligible close, sum `cl_pnl` over five lookbacks. Each is `LookbackBaseHours=3` times 1, 2, 4, 8 or 16. For each lookback, '
                'test five multipliers starting at `NoiseStart=0` and increasing by `NoiseStep=0.5`. The threshold is that multiplier times the '
                'sample standard deviation over `NoiseWindowHours=168` times the square root of the lookback. Positive and negative sums beyond the '
                'threshold signal long and short. A sum at or inside the threshold signals flat.',
  'exit_rules': 'A flat signal, missing input or the terminal session bar requests a market exit. An opposite signal uses a managed market reversal. '
                'NinjaTrader session-close handling is enabled with `IsExitOnSessionCloseStrategy=true` and `ExitOnSessionCloseSeconds=30`.',
  'filters_and_limits': "Score each previously issued candidate by multiplying its direction by the following contiguous chart bar's close minus "
                        'open. Skip rewards across breaks and gaps. Rank by summed gross points over the latest `TrainingBars=120` eligible rewards. '
                        'Wait for `MinimumTrainingBars=24` rewards before trading. Ties favor the shorter lookback, then the smaller noise '
                        'multiplier. Missing input or an incomplete signal window clears the training history, as does an invalid or partial hourly '
                        'bar on CL. At `ContractsPerEntry=1` and `MaxContracts=1`, the class holds at most '
                        'one contract. Raising the cap allows additions on later same-direction signals up to the cap.',
  'documented_setup': 'CL with 60-minute Last bars and decisions at bar close. Use extended trading hours with sessions starting on whole UTC hours. '
                      'Session ends on the reference instrument must also align to a whole UTC hour. On another future the signal input is still the '
                      'CL book, and scoring uses the traded chart.',
  'dependencies': '[`PublishedPortfolioCsvStrategyBase.cs`](published-rules/PublishedPortfolioCsvStrategyBase.cs) and `cl_example_hourly.csv`, built '
                  'from archived CL runs of Strategies 3, 30 and 31. The hourly CSV is absent from the repository. To rebuild it, run `python3 '
                  'prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs` from `published-rules/` (`ARCHIVE_ROOT`: the folder of the back-tests of 17 November 2026) and set '
                  '`InputCsvPath` to the absolute path of the resulting file. The standalone default is `InputCsvPath=""`. For a different book, use '
                  '[`build_hourly_pnl.py`](published-rules/build_hourly_pnl.py) with `--cl-feed`, a closed-trade ledger with offset-aware '
                  'timestamps, and the interval of continuous observation.',
  'caveats': 'The grid, sample deviation, training length, tie rule and use of gross chart points are choices made here. The study uses an '
             'illustrative CL book. The candidate score excludes commissions and slippage.',
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy287AdaptiveCrude.cs:1-7',
               'published-rules/Strategy287AdaptiveCrude.cs:15-48',
               'published-rules/Strategy287AdaptiveCrude.cs:50-105',
               'published-rules/README.md:9-22',
               'published-rules/prepare_archive_inputs.py:17-33',
               'published-rules/prepare_archive_inputs.py:120-126',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:45-103',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:116-182',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:218-272',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:343-409',
               'published-rules/README.md:20-24',
               'published-rules/README.md:26-52',
               'published-rules/README.md:83-88',
               'published-rules/build_hourly_pnl.py:23-62',
               '../PER-FUTURE-OPTIMIZATION.md:176-178',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:205-211',
               'published-rules/PublishedPortfolioCsvStrategyBase.cs:411-428']},
 {'class': 'Strategy292ConfirmedFlow',
  'files': 'published-rules/Strategy292ConfirmedFlow.cs',
  'kind': 'strategy',
  'targets': 'The December 4 description calls for one-minute 210A entries confirmed by longer-timeframe flow. It leaves the confirmation settings '
             'unpublished.',
  'summary': 'Adds a higher-timeframe direction check to the independent 210A flow entry.',
  'entry_rule': 'While flat at a one-minute close, use the sign of Close[0] minus Close[Window] with `Window=8`. Require positive ATR(14) and mean '
                'absolute close-to-close change divided by ATR within `MinFlowAtr=0.55` to `MaxFlowAtr=1.5`, inclusive. Enter with `OrderQuantity=1` '
                'only if the sign agrees with the nonzero close-to-close displacement across `ConfirmationWindow=8` completed intervals of '
                '`ConfirmationMinutes=15`.',
  'exit_rules': 'The inherited flow exit triggers when primary displacement turns strictly against the position. The stop is the greater of '
                '`MinimumStopPoints=1.0` and `StopAtrMult=1` times signal ATR. The target is `TargetAtrMult=4` times signal ATR. Round both '
                'distances to the nearest tick, with ties away from zero and a one-tick minimum. `IsExitOnSessionCloseStrategy=true` and '
                '`ExitOnSessionCloseSeconds=30`. Higher-timeframe confirmation gates entries only.',
  'filters_and_limits': 'Wait for `BarsRequiredToTrade=40` and enough primary history. Use `StartTime=93500` to `EndTime=155500`, inclusive on the '
                        'platform clock. Historical runs skip new entries on the last bar of the session. Per platform date, allow '
                        '`MaxTradesPerDay=6` qualifying attempts and block new ones at realized P&L of '
                        'minus `DailyLossLimit=1000` or lower. The inherited historical target-conflict rule can block an attempt and still count '
                        'it. Default confirmation needs nine full higher bars and first takes effect on a subsequent primary minute. A new session '
                        'or a gap in primary minutes clears it. `LaminarRe=99` and `TurbulentRe=199` have no effect on orders.',
  'documented_setup': 'NQ, one-minute Last bars with bar-close calculation and a trading-hours template. The default inherited entry window is '
                      '09:35–15:55 on the platform clock. The study used US Central time.',
  'dependencies': 'The supplied [`Strategy210AIndep.cs`](Strategy210AIndep.cs) with the `AllowEntry`, `MinimumStopDistance` and `EntryQuantity` '
                  'hooks. NinjaTrader supplies ATR and the session iterator.',
  'caveats': 'The session-aligned aggregation, displacement lookback, delayed confirmation and reset policy are choices made here. The inherited '
             "bracket and exit rules come from the repository's 210A implementation.",
  'replication_status': 'No licensed comparison.',
  'evidence': ['published-rules/Strategy292ConfirmedFlow.cs:1-9',
               'published-rules/Strategy292ConfirmedFlow.cs:31-87',
               'published-rules/Strategy292ConfirmedFlow.cs:89-152',
               'Strategy210AIndep.cs:22-27',
               'Strategy210AIndep.cs:40-88',
               'Strategy210AIndep.cs:91-156',
               'Strategy210AIndep.cs:158-197',
               'published-rules/README.md:9-18',
               'published-rules/README.md:83-88',
               '../PER-FUTURE-OPTIMIZATION.md:176-178']}]
