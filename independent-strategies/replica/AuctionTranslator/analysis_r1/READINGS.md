# Fixed readings for the v2 video

Source is the author's local recording `auctiontranslator-v2-chart-659am-to-11am.mp4`. These are five timestamped panel observations transcribed directly from the video. The rightmost footprint is still forming in each frame. From left to right the numbers are the panel's 50-bar and 20-bar CONTEXT, 5-bar STORY price displacement, and 5-bar EVIDENCE POC displacement, all in ticks.

| Video offset | Playback clock on 2026-08-05 | Price 50 | Price 20 | Price 5 | POC 5 |
|---|---|---:|---:|---:|---:|
| 00:00 | 06:58:39 | -398 | +110 | -4 | +11 |
| 00:30 | 07:48:39 | +40 | +247 | +34 | +77 |
| 01:30 | 09:28:39 | +320 | -118 | -19 | -13 |
| 03:00 | 10:28:11 | +437 | +82 | -357 | -148 |
| 03:35 | 10:54:07 | +139 | -150 | -270 | -327 |

Evaluate the Cartesian product below on the five observations. Each scalar gets one point for exact tick equality, for a maximum score of 20. The same fixed reading applies to all five frames and four columns. Scores describe only those columns, not event or state fidelity.

- Replay clock interpretation is Central (the dump clock) or Eastern (subtract one hour).
- Use either the last completed bar (floor the playback clock to a 5-minute boundary) or the finished dump row for the forming bar (ceiling proxy). The latter can disagree with the in-flight price or footprint.
- Compare with the bar N positions back or with the first bar in an inclusive N-bar window (N-1 positions back).
- For price, compare latest close with past close or past open. For value, compare latest single-bar POC with the past single-bar POC.

No time shifts beyond the two clock interpretations, price shifts, scaling, tolerance, alternate samples, or fitted numeric parameters are used. The five time limits are selected video offsets, not chart thresholds.

## Follow-up reading before checking held-out frames

The two best uniform readings each score 10/20 on disjoint columns. Use the column-wise combination supported by those scores: the most recently completed bar, Eastern replay time, latest close minus close 49 and 19 positions back for CONTEXT, latest close minus close 5 positions back for STORY, and latest POC minus POC 5 positions back for EVIDENCE. Score this as one additional reading on both the original five frames and four held-out frames at offsets 00:45, 02:00, 02:30 and 03:20. The four held-out offsets were chosen before transcribing their panels.

## Follow-up checks using visible text

Record `VOL AHEAD` as absent at offsets 00:00, 00:30, 00:45 and 01:30, and present at 02:00, 02:30, 03:00, 03:20 and 03:35. Score the published threshold `abs(delta) >= 156` using the selected closed bar, one closed bar before it, and the ceiling proxy respectively. Score one exact presence/absence decision per frame.

For ACCEPT, the observed sequence in the same order is two-sided, markup, markdown, two-sided, markup, markup, markdown, markdown, markdown. Score one proxy: matching nonzero signs of the 5-bar price and POC displacements imply markup/markdown, and all other cases imply two-sided.

At 00:45 and 03:20, EVIDENCE ends with 19% and 38% buy-side respectively. Score two readings on the selected closed bars. One uses the absolute net delta divided by total volume and names the delta sign, and the other uses the dominant side's gross share of total volume. Both round to the nearest whole percentage and require a match on percent and side. These two observations are insufficient to infer a threshold or a general pressure classifier.
