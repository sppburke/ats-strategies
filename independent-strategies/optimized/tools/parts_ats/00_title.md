# Optimized versions of the independent ATS replicas

First built on 2026-11-29. The verification record below dates this build. **These are not the author's strategies and not the author's settings.** Each class here is a copy of the source of one of the independent replicas in the folder above (`Strategy<n>Indep.cs`) under a new name. It keeps the form of the replica's entry rule, turns some of the replica's fixed numbers into settings (each file's header lists them with the replica's value) and has default settings chosen by the study described below. Every class name ends in `Optimized`, and every file says in its first lines which settings were chosen and for which instruments and bar period.

The optimization studies model trading costs. Most use historical bars. The 121A, 121B and 121C searches used a simulator on exported ticks, and the 132 search used quotes from Market Replay sessions. None is a live result, and none is advice. They are not comparable with the figures on atsforwardtest.com: those are the author's simulated forward tests on live data before costs, and the saved pages of the best-ranked deployments (115 B and 134 B) give results and no settings. Over the days of the forward test most reference set-ups here do not trade as the site's rows of the same name do ("The reference set-ups against the author's forward test").

## In short

<<headline>>

<<headline_numbers>>

<<summary>>

Sharpe is the annualized Sharpe ratio of daily net profit of one contract after modeled costs, 2019 (or the instrument's first day of history) to 2026-11-13, fills on one-minute bars. The **reference set-up** is the comparison every delivered version is measured against: the settings the replica's own page documents, run in the class of this folder ("How the optimization was done"). The last two columns give the most profitable contract count found in the size search and the last consecutive size that passes the model's participation tests. At each size through that limit the model could close every position and flagged no more than a tenth of entries and no more than a tenth of exits needing market execution. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for; see "Carrying capacity".

<<status>>

<<coverage>>
