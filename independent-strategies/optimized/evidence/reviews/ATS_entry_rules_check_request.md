You are checking and rewriting the "entry rule" paragraph that a technical document prints for a NinjaTrader 8 strategy class. You have read-only access to the current directory:

- `registry.json`: one entry per strategy key, with the class name, the file of its C# source under `src/`, the two-sentence description the document uses today (`registry_text`), the reference set-up's settings (`reference_setup`; a clock time such as 83000 is 08:30:00 as the class takes it) and the settings of the first optimizer grid (`first_grid`; a list is a setting the grid varies, a single value is held fixed).
- `src/*.cs`: the class sources. They are the only authority on what a class does.
- `examples.md`: two paragraphs of the kind wanted, already checked against their sources. Follow their style and level of detail.

Cover these strategy keys only, in this order: 5Enh, 210B, 130, 4Enh. (Three sessions got this request, each with four keys: 5Enh, 210B, 130, 4Enh; 4455, 133, 101v2, 120aEnhJuly; 3EnhFeb, 3EnhJuly, 120aJune, 131.)

For each key, read the whole source file before writing anything, then produce a section with exactly this layout:

### <key>

**Registry text checked.** For each statement in `registry_text`: "holds" or what is wrong or missing, with the source line numbers that show it.

**Entry rule.** One paragraph of 120 to 280 words in plain prose, present tense, no bullet points, written for a reader who trades but has not seen the code. With the reference set-up's values, state: the signal (the exact comparisons, strict or inclusive, which bar each value is read on when it is not the bar that just closed, the indicator periods); everything else an entry needs beyond the signal (bars required before the first signal, whether the class must be flat or reverses, the entry hours and which end is included, caps per day, loss or profit limits, weekday or week filters, any rule that applies only in a back-test); the order (type, size, when it is sent); and how a trade ends in the reference set-up (stop, target, trailing, exit signal, session close), in one or two sentences. Name each setting as it is spelled in the source, in backticks, with the reference set-up's value in parentheses. If the source has a setting or field that nothing in the bar logic reads, say so in a last sentence. Do not describe results or quality. Do not guess: where the source does not settle a point, say that it does not.

**Line evidence.** A list: each clause of your paragraph in a few words, followed by the source line numbers it rests on.

**Settings the first grid varies, and what each one moves.** One line per varied setting (the lists in `first_grid`): what in the code reads it (line numbers), and whether changing it changes which signals become entries, only how a trade ends, or both.

Rules: quote identifiers exactly; give line numbers from the files as they are; write nothing about files outside this directory; do not run or modify anything. If two statements in a source conflict (a comment against the code, a default against a description), the code wins and you say so. End your answer after the last section, with no summary.
