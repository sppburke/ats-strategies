---
title: ATS forward test (atsforwardtest.com)
kind: forwardtest-overview
section: Forward test
url: https://atsforwardtest.com
fetched_at: '2026-11-17T01:43:19Z'
---

# ATS forward test

The author's simulated forward test of the ATS strategies on live market data, as published on [atsforwardtest.com](https://atsforwardtest.com) and saved on 2026-11-17: the members' table of every deployment (256 rows, 109 of them in profit, 182 strategy numbers), 56 strategy pages, 35 selection-model pages, and the members' research lab ([members.md](members.md)). The site rebuilds its numbers hourly; `ats forwardtest --har <file>` followed by `ats build` refreshes this copy.

> Simulated results, before commissions, fees and slippage; live execution will differ. A strategy that has run for a few weeks or made a handful of trades says little yet: read *Days* and *Trades* before *Net*. Nothing here is investment advice.

**Evidence stages**, in the site's words (they measure how much evidence there is, not how good a strategy is):

- **Core**: At least 30 days and 75 closed trades - the longest records here. How much evidence is behind this strategy - not how good it is.
- **Qualified**: At least 15 days and 30 closed trades. How much evidence is behind this strategy - not how good it is.
- **Incubator**: At least 5 days and 10 closed trades. How much evidence is behind this strategy - not how good it is.
- **Observe**: Fewer than 5 trading days or fewer than 10 closed trades - too little evidence to judge. How much evidence is behind this strategy - not how good it is.

## Best results among strategies with code in this archive

The 25 best net results among deployments at the *Core* or *Qualified* stage whose strategy number has NinjaScript code in this archive. Variants (A/B, “All Session”, “Reversed”, another instrument) are deployments of the same number; the catalog page lists the files this archive has for it and which of them need your license key.

| Strategy | Instrument | Stage | Days | Trades | Win | Profit factor | Net | Worst stretch | Code in this archive |
|---|---|---|---:|---:|---:|---:|---:|---:|---|
| [Strategy 3 C](strategy/strategy-3-c.md) | NQ | Core | 68 | 363 | 37.5 % | 1.33 | $92,135 | −$23,525 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 113 | 183 | 44.8 % | 1.42 | $90,770 | −$49,140 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 112 | 302 | 46.7 % | 1.33 | $90,500 | −$37,890 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 112 | 87 | 29.9 % | 1.69 | $62,835 | −$20,715 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 114 | 102 | 47.1 % | 1.37 | $56,720 | −$38,510 | [open source](../strategies/strategy-9.md) |
| [Strategy 108 v2 A](strategy/strategy-108-v2-a.md) | NQ | Core | 113 | 799 | 2.9 % | 1.39 | $41,080 | −$32,915 | [open source](../strategies/strategy-108.md) |
| Strategy 105 | NQ | Core | 50 | 789 | 64.3 % | 1.13 | $36,720 | −$17,020 | [open source](../strategies/strategy-105.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Qualified | 113 | 73 | 53.4 % | 1.78 | $36,588 | −$8,725 | [open source](../strategies/strategy-14.md) |
| Strategy 7 | NQ | Core | 50 | 200 | 36 % | 1.11 | $34,630 | −$64,750 | [open source](../strategies/strategy-7.md) |
| [Strategy 108 v2 B](strategy/strategy-108-v2-b.md) | NQ | Core | 113 | 830 | 3.4 % | 1.32 | $28,455 | −$28,365 | [open source](../strategies/strategy-108.md) |
| Strategy 2 Enhanced | NQ | Core | 88 | 1820 | 38.5 % | 1.05 | $26,605 | −$49,990 | [open source + needs license key](../strategies/strategy-2.md) |
| Strategy 132 — All Session | NQ | Core | 33 | 454 | 51.3 % | 1.13 | $23,550 | −$32,255 | [needs license key](../strategies/strategy-132.md) |
| Strategy 3 A | NQ | Core | 114 | 387 | 37.2 % | 1.06 | $22,710 | −$50,540 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 40 | NQ | Core | 50 | 235 | 52.8 % | 1.13 | $22,115 | −$32,780 | [open source](../strategies/strategy-40.md) |
| Strategy 62 | NQ | Core | 50 | 507 | 50.3 % | 1.14 | $19,610 | −$9,885 | [open source](../strategies/strategy-62.md) |
| [Strategy 210 C](strategy/strategy-210-c.md) | NQ | Core | 46 | 155 | 35.5 % | 1.56 | $17,295 | −$3,630 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 14 A](strategy/strategy-14-a.md) | GC | Qualified | 113 | 35 | 48.6 % | 1.36 | $16,270 | −$23,690 | [open source](../strategies/strategy-14.md) |
| Strategy 115 | NQ | Core | 114 | 118 | 43.2 % | 1.17 | $16,180 | −$19,520 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 210 A](strategy/strategy-210-a.md) | NQ | Core | 46 | 155 | 34.8 % | 1.35 | $11,080 | −$7,655 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 113 | 123 | 39 % | 1.56 | $8,590 | −$2,240 | [open source + needs license key](../strategies/strategy-5.md) |
| Strategy 42 A | NQ | Qualified | 112 | 37 | 64.9 % | 1.16 | $8,570 | −$18,550 | [open source](../strategies/strategy-42.md) |
| [Strategy 210 B](strategy/strategy-210-b.md) | NQ | Core | 43 | 151 | 33.8 % | 1.27 | $8,475 | −$6,330 | [needs license key](../strategies/strategy-210.md) |
| Strategy 43 | NQ | Core | 49 | 309 | 48.5 % | 1.04 | $8,205 | −$29,365 | [open source](../strategies/strategy-43.md) |
| Strategy 42 B | ES | Qualified | 113 | 59 | 50.8 % | 1.12 | $5,238 | −$8,888 | [open source](../strategies/strategy-42.md) |
| Strategy 103 | NQ | Qualified | 50 | 74 | 54.1 % | 1.21 | $5,060 | −$8,090 | [open source](../strategies/strategy-103.md) |

## Every strategy in the forward test

The members' table “Every Strategy in the Book”, best net result first. *Code in this archive* links each strategy number to its catalog page, which lists the files to install and says which of them need your license key.

| Strategy | Instrument | Stage | Days | Trades | Win | Profit factor | Net | $/day | Worst stretch | Code in this archive |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Strategy 188](strategy/strategy-188.md) | NQ | Core | 71 | 743 | 42.7 % | 1.44 | $353,380 | $4,977 | −$149,340 | [none](../strategies/strategy-188.md) |
| [Strategy 195](strategy/strategy-195.md) | Multi-asset | Core | 69 | 314 | 59.9 % | 1.72 | $324,890 | $4,709 | −$106,120 | [none](../strategies/strategy-195.md) |
| [Strategy 192](strategy/strategy-192.md) | Multi-asset | Core | 69 | 253 | 58.9 % | 1.79 | $259,785 | $3,765 | −$126,315 | [none](../strategies/strategy-192.md) |
| [Strategy 3 C](strategy/strategy-3-c.md) | NQ | Core | 68 | 363 | 37.5 % | 1.33 | $92,135 | $1,355 | −$23,525 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 113 | 183 | 44.8 % | 1.42 | $90,770 | $803 | −$49,140 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 112 | 302 | 46.7 % | 1.33 | $90,500 | $808 | −$37,890 | [needs license key](../strategies/strategy-115.md) |
| Strategy 169 NQ | NQ | Core | 112 | 456 | 46.1 % | 1.21 | $79,930 | $714 | −$53,915 | [none](../strategies/strategy-169.md) |
| Strategy 193 | NQ | Core | 71 | 480 | 59.6 % | 1.1 | $76,835 | $1,082 | −$209,745 | [none](../strategies/strategy-193.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 112 | 87 | 29.9 % | 1.69 | $62,835 | $561 | −$20,715 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 93](strategy/strategy-93.md) | NQ | Incubator | 44 | 25 | 56 % | 2.36 | $58,240 | $1,324 | −$14,675 | [open source](../strategies/strategy-93.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 114 | 102 | 47.1 % | 1.37 | $56,720 | $498 | −$38,510 | [open source](../strategies/strategy-9.md) |
| [Strategy 108 v2 A](strategy/strategy-108-v2-a.md) | NQ | Core | 113 | 799 | 2.9 % | 1.39 | $41,080 | $364 | −$32,915 | [open source](../strategies/strategy-108.md) |
| Strategy 175 | GC | Core | 78 | 251 | 43.4 % | 1.22 | $38,090 | $488 | −$17,360 | [none](../strategies/strategy-175.md) |
| Strategy 145 B | NQ | Core | 57 | 2550 | 96.2 % | 1.17 | $36,980 | $649 | −$17,835 | [none](../strategies/strategy-145.md) |
| [Strategy 185](strategy/strategy-185.md) | NQ | Qualified | 63 | 69 | 49.3 % | 1.39 | $36,840 | $585 | −$25,060 | [none](../strategies/strategy-185.md) |
| Strategy 105 | NQ | Core | 50 | 789 | 64.3 % | 1.13 | $36,720 | $734 | −$17,020 | [open source](../strategies/strategy-105.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Qualified | 113 | 73 | 53.4 % | 1.78 | $36,588 | $324 | −$8,725 | [open source](../strategies/strategy-14.md) |
| [Strategy 85](strategy/strategy-85.md) | NQ | Incubator | 44 | 22 | 68.2 % | 2.13 | $34,845 | $792 | −$23,180 | [open source](../strategies/strategy-85.md) |
| Strategy 7 | NQ | Core | 50 | 200 | 36 % | 1.11 | $34,630 | $693 | −$64,750 | [open source](../strategies/strategy-7.md) |
| [Strategy 184](strategy/strategy-184.md) | NQ | Core | 62 | 98 | 51 % | 1.33 | $33,075 | $533 | −$27,145 | [none](../strategies/strategy-184.md) |
| [Strategy 182](strategy/strategy-182.md) | NQ | Core | 62 | 105 | 42.9 % | 1.43 | $28,700 | $463 | −$17,190 | [none](../strategies/strategy-182.md) |
| [Strategy 108 v2 B](strategy/strategy-108-v2-b.md) | NQ | Core | 113 | 830 | 3.4 % | 1.32 | $28,455 | $252 | −$28,365 | [open source](../strategies/strategy-108.md) |
| Strategy 2 Enhanced | NQ | Core | 88 | 1820 | 38.5 % | 1.05 | $26,605 | $302 | −$49,990 | [open source + needs license key](../strategies/strategy-2.md) |
| [Strategy 159](strategy/strategy-159.md) | NQ | Incubator | 109 | 13 | 84.6 % | 10.17 | $26,240 | $241 | −$2,420 | [needs license key](../strategies/strategy-159.md) |
| Strategy 132 — All Session | NQ | Core | 33 | 454 | 51.3 % | 1.13 | $23,550 | $714 | −$32,255 | [needs license key](../strategies/strategy-132.md) |
| Auto Strategy 47 | NQ | Core | 112 | 76 | 53.9 % | 1.12 | $22,910 | $205 | −$73,405 | AutoStrategy series (not an ATS number) |
| Strategy 3 A | NQ | Core | 114 | 387 | 37.2 % | 1.06 | $22,710 | $199 | −$50,540 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 169 SI | SI | Core | 75 | 253 | 45.8 % | 1.1 | $22,275 | $297 | −$30,425 | [none](../strategies/strategy-169.md) |
| Strategy 40 | NQ | Core | 50 | 235 | 52.8 % | 1.13 | $22,115 | $442 | −$32,780 | [open source](../strategies/strategy-40.md) |
| Strategy 62 | NQ | Core | 50 | 507 | 50.3 % | 1.14 | $19,610 | $392 | −$9,885 | [open source](../strategies/strategy-62.md) |
| [Strategy 95](strategy/strategy-95.md) | NQ | Incubator | 49 | 27 | 59.3 % | 1.26 | $19,330 | $394 | −$32,555 | [open source](../strategies/strategy-95.md) |
| [Strategy 96](strategy/strategy-96.md) | NQ | Incubator | 12 | 34 | 41.2 % | 1.88 | $18,690 | $1,558 | −$11,005 | [open source](../strategies/strategy-96.md) |
| [Strategy 245](strategy/strategy-245.md) | ES | Qualified | 56 | 73 | 57.5 % | 1.36 | $18,650 | $333 | −$22,250 | [none](../strategies/strategy-245.md) |
| [Strategy 246](strategy/strategy-246.md) | ES | Qualified | 56 | 72 | 56.9 % | 1.35 | $18,588 | $332 | −$22,362 | [none](../strategies/strategy-246.md) |
| Strategy 198 | Multi-asset | Core | 70 | 127 | 56.7 % | 1.14 | $18,540 | $265 | −$76,175 | [none](../strategies/strategy-198.md) |
| Strategy 194 | YM | Core | 71 | 236 | 61 % | 1.15 | $18,490 | $260 | −$34,665 | [none](../strategies/strategy-194.md) |
| [Strategy 181](strategy/strategy-181.md) | NQ | Incubator | 63 | 18 | 66.7 % | 1.64 | $18,045 | $286 | −$9,600 | [none](../strategies/strategy-181.md) |
| [Strategy 210 C](strategy/strategy-210-c.md) | NQ | Core | 46 | 155 | 35.5 % | 1.56 | $17,295 | $376 | −$3,630 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 14 A](strategy/strategy-14-a.md) | GC | Qualified | 113 | 35 | 48.6 % | 1.36 | $16,270 | $144 | −$23,690 | [open source](../strategies/strategy-14.md) |
| [Strategy 48](strategy/strategy-48.md) | NQ | Incubator | 41 | 21 | 23.8 % | 4.51 | $16,265 | $397 | −$2,230 | [open source](../strategies/strategy-48.md) |
| Strategy 115 | NQ | Core | 114 | 118 | 43.2 % | 1.17 | $16,180 | $142 | −$19,520 | [needs license key](../strategies/strategy-115.md) |
| Strategy 59 | NQ | Observe | 2 | 1 | 100 % | 999 | $15,170 | $7,585 | $0 | [open source](../strategies/strategy-59.md) |
| [Strategy 214](strategy/strategy-214.md) | MNQ | Core | 71 | 291 | 41.2 % | 1.33 | $13,678 | $193 | −$9,484 | [none](../strategies/strategy-214.md) |
| [Strategy 4](strategy/strategy-4.md) | ES | Incubator | 105 | 13 | 30.8 % | 2.38 | $13,062 | $124 | −$4,550 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 160](strategy/strategy-160.md) | NQ | Observe | 61 | 4 | 75 % | 4.9 | $11,940 | $196 | −$3,060 | [none](../strategies/strategy-160.md) |
| [Strategy 134](strategy/strategy-134.md) | NQ | Incubator | 114 | 22 | 50 % | 2.89 | $11,385 | $100 | −$2,675 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 210 A](strategy/strategy-210-a.md) | NQ | Core | 46 | 155 | 34.8 % | 1.35 | $11,080 | $241 | −$7,655 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 98](strategy/strategy-98.md) | NQ | Incubator | 43 | 22 | 63.6 % | 1.9 | $8,885 | $207 | −$5,285 | [none](../strategies/strategy-98.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 113 | 123 | 39 % | 1.56 | $8,590 | $76 | −$2,240 | [open source + needs license key](../strategies/strategy-5.md) |
| Strategy 42 A | NQ | Qualified | 112 | 37 | 64.9 % | 1.16 | $8,570 | $77 | −$18,550 | [open source](../strategies/strategy-42.md) |
| [Strategy 210 B](strategy/strategy-210-b.md) | NQ | Core | 43 | 151 | 33.8 % | 1.27 | $8,475 | $197 | −$6,330 | [needs license key](../strategies/strategy-210.md) |
| Strategy 43 | NQ | Core | 49 | 309 | 48.5 % | 1.04 | $8,205 | $167 | −$29,365 | [open source](../strategies/strategy-43.md) |
| [Strategy 152](strategy/strategy-152.md) | MNQ | Core | 112 | 1173 | 5.7 % | 1.25 | $7,786 | $70 | −$3,440 | [none](../strategies/strategy-152.md) |
| Strategy 204 5x | 6E | Core | 56 | 166 | 45.2 % | 1.15 | $7,512 | $134 | −$13,475 | [none](../strategies/strategy-204.md) |
| Strategy 147 | MNQ | Core | 112 | 1164 | 5.7 % | 1.22 | $7,062 | $63 | −$3,826 | [none](../strategies/strategy-147.md) |
| [Strategy 179](strategy/strategy-179.md) | CL | Qualified | 57 | 37 | 51.4 % | 1.69 | $6,840 | $120 | −$3,580 | [none](../strategies/strategy-179.md) |
| Strategy 150 | MNQ | Core | 112 | 1217 | 5.5 % | 1.19 | $6,190 | $55 | −$4,219 | [none](../strategies/strategy-150.md) |
| [Strategy 247](strategy/strategy-247.md) | MNQ | Qualified | 56 | 65 | 61.5 % | 1.56 | $5,985 | $107 | −$5,038 | [none](../strategies/strategy-247.md) |
| [Strategy 206](strategy/strategy-206.md) | NQ | Qualified | 56 | 37 | 48.6 % | 1.8 | $5,965 | $107 | −$2,715 | [none](../strategies/strategy-206.md) |
| Strategy 213 — Reversed | GC | Core | 41 | 439 | 57.9 % | 1.02 | $5,640 | $138 | −$58,590 | [none](../strategies/strategy-213.md) |
| [Strategy 244](strategy/strategy-244.md) | YM | Incubator | 36 | 23 | 43.5 % | 2.33 | $5,535 | $154 | −$2,315 | [none](../strategies/strategy-244.md) |
| [Strategy 243](strategy/strategy-243.md) | NQ | Incubator | 46 | 28 | 42.9 % | 1.67 | $5,420 | $118 | −$2,190 | [none](../strategies/strategy-243.md) |
| Strategy 42 B | ES | Qualified | 113 | 59 | 50.8 % | 1.12 | $5,238 | $46 | −$8,888 | [open source](../strategies/strategy-42.md) |
| Strategy 103 | NQ | Qualified | 50 | 74 | 54.1 % | 1.21 | $5,060 | $101 | −$8,090 | [open source](../strategies/strategy-103.md) |
| [Strategy 29](strategy/strategy-29.md) | NQ | Observe | 5 | 6 | 50 % | 1.29 | $4,700 | $940 | −$16,210 | [open source](../strategies/strategy-29.md) |
| Strategy 200 | ZN | Core | 71 | 248 | 60.1 % | 1.24 | $4,641 | $65 | −$4,672 | [none](../strategies/strategy-200.md) |
| [Strategy 130](strategy/strategy-130.md) | NQ | Core | 112 | 75 | 42.7 % | 1.38 | $4,595 | $41 | −$2,735 | [needs license key](../strategies/strategy-130.md) |
| [Strategy 99](strategy/strategy-99.md) | NQ | Incubator | 95 | 27 | 55.6 % | 1.49 | $4,560 | $48 | −$5,005 | [none](../strategies/strategy-99.md) |
| [Strategy 4 Enhanced](strategy/strategy-4-enhanced.md) | NQ | Incubator | 112 | 26 | 26.9 % | 2.07 | $4,265 | $38 | −$1,970 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 178](strategy/strategy-178.md) | RTY | Qualified | 62 | 45 | 55.6 % | 1.3 | $4,215 | $68 | −$3,030 | [none](../strategies/strategy-178.md) |
| [Strategy 149](strategy/strategy-149.md) | YM | Qualified | 56 | 53 | 94.3 % | 3.55 | $3,605 | $64 | −$990 | [none](../strategies/strategy-149.md) |
| [Strategy 204](strategy/strategy-204.md) | 6E | Core | 64 | 181 | 45.3 % | 1.29 | $3,500 | $55 | −$2,438 | [none](../strategies/strategy-204.md) |
| [Strategy 47 A](strategy/strategy-47-a.md) | CL | Qualified | 113 | 37 | 94.6 % | 999 | $3,470 | $31 | $0 | [open source](../strategies/strategy-47.md) |
| Strategy 156 ESFix | NQ | Core | 57 | 385 | 95.6 % | 1.1 | $3,240 | $57 | −$5,065 | [none](../strategies/strategy-156.md) |
| Strategy 25 | NQ | Observe | 4 | 2 | 50 % | 1.78 | $3,140 | $785 | −$4,035 | [open source](../strategies/strategy-25.md) |
| [Strategy 223](strategy/strategy-223.md) | Multi-asset | Observe | 69 | 9 | 44.4 % | 2.02 | $3,085 | $45 | −$3,015 | [none](../strategies/strategy-223.md) |
| Strategy 169 | 6E | Core | 75 | 203 | 44.8 % | 1.23 | $3,050 | $41 | −$2,506 | [none](../strategies/strategy-169.md) |
| Strategy 229 C | NQ | Core | 39 | 89 | 42.7 % | 1.14 | $3,025 | $78 | −$5,295 | [none](../strategies/strategy-229.md) |
| [Strategy 102](strategy/strategy-102.md) | NQ | Observe | 48 | 7 | 28.6 % | 2.7 | $2,805 | $58 | −$1,055 | [open source](../strategies/strategy-102.md) |
| [Strategy 158 — BTC](strategy/strategy-158-btc.md) | BTC | Observe | 111 | 7 | 57.1 % | 1.72 | $2,475 | $22 | −$2,075 | [none](../strategies/strategy-158.md) |
| Strategy 179 — 10000 Tick | NQ | Core | 33 | 125 | 44 % | 1.17 | $2,365 | $72 | −$2,305 | [none](../strategies/strategy-179.md) |
| Strategy 23 | NQ | Qualified | 48 | 32 | 40.6 % | 1.16 | $1,890 | $39 | −$5,115 | [open source](../strategies/strategy-23.md) |
| Strategy 162 | NQ | Incubator | 103 | 17 | 64.7 % | 1.2 | $1,865 | $18 | −$8,430 | [none](../strategies/strategy-162.md) |
| Strategy 178 — 10000 Tick | NQ | Core | 33 | 126 | 42.9 % | 1.11 | $1,675 | $51 | −$2,525 | [none](../strategies/strategy-178.md) |
| [Strategy 81](strategy/strategy-81.md) | NQ | Incubator | 39 | 14 | 64.3 % | 1.9 | $1,495 | $38 | −$805 | [open source](../strategies/strategy-81.md) |
| Strategy 178 — 1000 Tick | NQ | Core | 33 | 126 | 41.3 % | 1.1 | $1,455 | $44 | −$1,710 | [none](../strategies/strategy-178.md) |
| [Strategy 228](strategy/strategy-228.md) | NQ | Observe | 39 | 4 | 75 % | 15.45 | $1,445 | $37 | −$100 | [none](../strategies/strategy-228.md) |
| Strategy 237 | MNQ | Qualified | 40 | 59 | 57.6 % | 1.22 | $1,438 | $36 | −$2,829 | [none](../strategies/strategy-237.md) |
| Strategy 65 | NQ | Observe | 4 | 14 | 100 % | 999 | $1,405 | $351 | $0 | [open source](../strategies/strategy-65.md) |
| [Strategy 240](strategy/strategy-240.md) | MNQ | Incubator | 39 | 25 | 52 % | 1.39 | $1,124 | $29 | −$1,811 | [none](../strategies/strategy-240.md) |
| [Strategy 242](strategy/strategy-242.md) | MYM | Incubator | 39 | 25 | 60 % | 3.67 | $1,090 | $28 | −$172 | [none](../strategies/strategy-242.md) |
| Strategy 4455 | NQ | Core | 49 | 120 | 35 % | 1.05 | $820 | $17 | −$2,815 | [needs license key](../strategies/strategy-4455.md) |
| Strategy 249 | NQ | Incubator | 46 | 23 | 26.1 % | 1.09 | $790 | $17 | −$5,865 | [none](../strategies/strategy-249.md) |
| [Strategy 196](strategy/strategy-196.md) | MHG | Qualified | 67 | 44 | 68.2 % | 2.38 | $781 | $12 | −$320 | [none](../strategies/strategy-196.md) |
| Strategy 180 — 1000 Tick | NQ | Core | 33 | 125 | 41.6 % | 1.05 | $775 | $23 | −$2,825 | [none](../strategies/strategy-180.md) |
| Strategy 229 | NQ | Core | 40 | 95 | 41.1 % | 1.02 | $700 | $18 | −$4,220 | [none](../strategies/strategy-229.md) |
| Strategy 28 | NQ | Observe | 4 | 2 | 50 % | 1.23 | $655 | $164 | −$2,870 | [open source](../strategies/strategy-28.md) |
| Strategy 74 | NQ | Observe | 4 | 2 | 50 % | 1.1 | $640 | $160 | −$6,675 | [open source](../strategies/strategy-74.md) |
| [Strategy 87](strategy/strategy-87.md) | NQ | Observe | 49 | 5 | 60 % | 1.98 | $540 | $11 | −$515 | [open source](../strategies/strategy-87.md) |
| Strategy 78 A | NQ | Core | 111 | 96 | 96.9 % | 1.23 | $475 | $4 | −$1,425 | [open source](../strategies/strategy-78.md) |
| Strategy 4 B | ES | Observe | 25 | 3 | 66.7 % | 1.13 | $275 | $11 | −$2,050 | [needs license key](../strategies/strategy-4.md) |
| Strategy 78 B | NQ | Incubator | 102 | 26 | 88.5 % | 1.61 | $265 | $3 | −$435 | [open source](../strategies/strategy-78.md) |
| Strategy 133 — 27 Min | NQ | Incubator | 40 | 13 | 53.8 % | 1.14 | $170 | $4 | −$845 | [needs license key](../strategies/strategy-133.md) |
| Strategy 167 | NQ | Incubator | 110 | 26 | 96.2 % | 1.26 | $130 | $1 | −$505 | [none](../strategies/strategy-167.md) |
| Strategy 228 A | NQ | Incubator | 39 | 10 | 50 % | 1.11 | $115 | $3 | −$725 | [none](../strategies/strategy-228.md) |
| Strategy 78 C | NQ | Observe | 111 | 9 | 77.8 % | 1.33 | $70 | $1 | −$215 | [open source](../strategies/strategy-78.md) |
| Strategy 163 | NQ | Incubator | 110 | 22 | 95.5 % | 1.09 | $45 | $0 | −$500 | [none](../strategies/strategy-163.md) |
| Strategy 47 B Event Gate | RTY | Observe | 5 | 2 | 50 % | 10 | $45 | $9 | −$5 | [open source](../strategies/strategy-47.md) |
| Strategy 179 — 5 Min | NQ | Core | 33 | 126 | 39.7 % | 1 | $10 | $0 | −$1,600 | [none](../strategies/strategy-179.md) |
| Strategy 179 — 1000 Tick | NQ | Core | 33 | 126 | 40.5 % | 1 | −$10 | −$0 | −$2,465 | [none](../strategies/strategy-179.md) |
| Strategy 233 | M2K | Qualified | 41 | 62 | 53.2 % | 1 | −$28 | −$1 | −$2,662 | [none](../strategies/strategy-233.md) |
| Strategy 239 | M2K | Incubator | 40 | 26 | 38.5 % | 0.62 | −$106 | −$3 | −$152 | [none](../strategies/strategy-239.md) |
| Strategy 132 Profit Target | NQ | Core | 46 | 206 | 73.3 % | 1 | −$115 | −$2 | −$7,520 | [needs license key](../strategies/strategy-132.md) |
| Strategy 158 — MBT | MBT | Observe | 111 | 4 | 50 % | 0.22 | −$122 | −$1 | −$156 | [none](../strategies/strategy-158.md) |
| Strategy 228 C | NQ | Observe | 15 | 1 | 0 % | 0 | −$130 | −$9 | −$130 | [none](../strategies/strategy-228.md) |
| Strategy 78 B 5x | NQ | Incubator | 26 | 15 | 80 % | 0.73 | −$145 | −$6 | −$545 | [open source](../strategies/strategy-78.md) |
| Strategy 236 | MYM | Incubator | 40 | 26 | 42.3 % | 0.59 | −$210 | −$5 | −$238 | [none](../strategies/strategy-236.md) |
| Strategy 178 — 5 Min | NQ | Core | 33 | 123 | 39 % | 0.98 | −$230 | −$7 | −$2,490 | [none](../strategies/strategy-178.md) |
| Strategy 232 | MES | Incubator | 41 | 26 | 42.3 % | 0.88 | −$255 | −$6 | −$872 | [none](../strategies/strategy-232.md) |
| Strategy 250 | MNQ | Core | 46 | 99 | 38.4 % | 0.9 | −$332 | −$7 | −$622 | [none](../strategies/strategy-250.md) |
| Strategy 82 Short | NQ | Incubator | 111 | 29 | 58.6 % | 0.99 | −$350 | −$3 | −$27,510 | [open source](../strategies/strategy-82.md) |
| Strategy 47 B | RTY | Incubator | 104 | 14 | 71.4 % | 0.55 | −$450 | −$4 | −$700 | [open source](../strategies/strategy-47.md) |
| Strategy 170 | NQ | Incubator | 111 | 14 | 71.4 % | 0.91 | −$480 | −$4 | −$4,380 | [none](../strategies/strategy-170.md) |
| Strategy 33 | NQ | Observe | 4 | 2 | 50 % | 0.84 | −$485 | −$121 | −$3,115 | [open source](../strategies/strategy-33.md) |
| Strategy 34 | NQ | Observe | 4 | 2 | 50 % | 0.84 | −$485 | −$121 | −$3,115 | [open source](../strategies/strategy-34.md) |
| Strategy 35 | NQ | Observe | 4 | 2 | 50 % | 0.84 | −$485 | −$121 | −$3,115 | [open source](../strategies/strategy-35.md) |
| Strategy 235 | MES | Incubator | 40 | 26 | 38.5 % | 0.49 | −$510 | −$13 | −$556 | [none](../strategies/strategy-235.md) |
| Strategy 121 A | NQ | Core | 113 | 148 | 17.6 % | 0.97 | −$550 | −$5 | −$5,080 | [needs license key](../strategies/strategy-121.md) |
| Strategy 148 | NQ | Qualified | 111 | 35 | 25.7 % | 0.37 | −$570 | −$5 | −$570 | [none](../strategies/strategy-148.md) |
| Strategy 238 | MES | Incubator | 40 | 26 | 34.6 % | 0.26 | −$601 | −$15 | −$635 | [none](../strategies/strategy-238.md) |
| Strategy 187 | NQ | Observe | 63 | 2 | 0 % | 0 | −$715 | −$11 | −$715 | [none](../strategies/strategy-187.md) |
| Strategy 248 | NQ | Core | 56 | 251 | 50.6 % | 1 | −$770 | −$14 | −$71,265 | [none](../strategies/strategy-248.md) |
| Strategy 207 | NQ | Core | 54 | 86 | 15.1 % | 0.93 | −$790 | −$15 | −$3,670 | [none](../strategies/strategy-207.md) |
| Strategy 218 | MCL | Core | 65 | 243 | 40.7 % | 0.89 | −$929 | −$14 | −$2,008 | [none](../strategies/strategy-218.md) |
| Strategy 230 | MNQ | Incubator | 41 | 26 | 38.5 % | 0.84 | −$998 | −$24 | −$3,122 | [none](../strategies/strategy-230.md) |
| Strategy 159 Event Gate | Multi-asset | Observe | 46 | 3 | 66.7 % | 0.58 | −$1,025 | −$22 | −$2,430 | [needs license key](../strategies/strategy-159.md) |
| Strategy 211 | NQ | Incubator | 43 | 28 | 25 % | 0.97 | −$1,195 | −$28 | −$17,995 | [none](../strategies/strategy-211.md) |
| Strategy 101 V3 | NQ | Observe | 113 | 8 | 12.5 % | 0.18 | −$1,260 | −$11 | −$1,535 | [open source + needs license key](../strategies/strategy-101.md) |
| Strategy 180 — 10000 Tick | NQ | Core | 33 | 125 | 38.4 % | 0.92 | −$1,280 | −$39 | −$3,640 | [none](../strategies/strategy-180.md) |
| Strategy 101 V2 | NQ | Observe | 113 | 8 | 12.5 % | 0.18 | −$1,290 | −$11 | −$1,565 | [open source + needs license key](../strategies/strategy-101.md) |
| Strategy 143 | NQ | Core | 114 | 393 | 59.3 % | 0.98 | −$1,375 | −$12 | −$11,660 | [none](../strategies/strategy-143.md) |
| Strategy 78 C2 | NQ | Observe | 99 | 6 | 66.7 % | 0.76 | −$1,425 | −$14 | −$6,040 | [open source](../strategies/strategy-78.md) |
| Strategy 101 V3 — Reversed | NQ | Core | 55 | 108 | 39.8 % | 0.88 | −$1,500 | −$27 | −$4,250 | [open source + needs license key](../strategies/strategy-101.md) |
| Strategy 229 B | NQ | Core | 39 | 81 | 39.5 % | 0.96 | −$1,505 | −$39 | −$9,335 | [none](../strategies/strategy-229.md) |
| Strategy 205 | NQ | Core | 78 | 158 | 40.5 % | 0.95 | −$1,520 | −$19 | −$4,935 | [none](../strategies/strategy-205.md) |
| Strategy 38 | NQ | Observe | 4 | 6 | 0 % | 0 | −$1,530 | −$382 | −$1,530 | [open source](../strategies/strategy-38.md) |
| Strategy 37 | NQ | Observe | 4 | 6 | 0 % | 0 | −$1,535 | −$384 | −$1,535 | [open source](../strategies/strategy-37.md) |
| Strategy 41 | ES | Observe | 113 | 5 | 0 % | 0 | −$1,562 | −$14 | −$1,562 | [open source](../strategies/strategy-41.md) |
| Strategy 106 B | MHG | Core | 114 | 859 | 38 % | 0.94 | −$1,564 | −$14 | −$3,369 | [open source](../strategies/strategy-106.md) |
| Strategy 234 | MNQ | Incubator | 40 | 26 | 38.5 % | 0.32 | −$1,602 | −$40 | −$1,744 | [none](../strategies/strategy-234.md) |
| Strategy 101 V2 — Reversed | NQ | Core | 55 | 112 | 40.2 % | 0.87 | −$1,720 | −$31 | −$4,395 | [open source + needs license key](../strategies/strategy-101.md) |
| Strategy 30 | NQ | Observe | 4 | 1 | 0 % | 0 | −$1,740 | −$435 | −$1,740 | [open source](../strategies/strategy-30.md) |
| Strategy 72 Equities | ES | Incubator | 111 | 10 | 30 % | 0.4 | −$1,838 | −$17 | −$2,475 | [open source](../strategies/strategy-72.md) |
| Strategy 0 B | NQ | Core | 113 | 750 | 74.3 % | 0.97 | −$1,870 | −$17 | −$6,690 | [open source](../strategies/strategy-0.md) |
| Strategy 169 6J | 6J | Core | 75 | 204 | 39.2 % | 0.83 | −$1,894 | −$25 | −$2,575 | [none](../strategies/strategy-169.md) |
| Strategy 161 | MNQ | Core | 112 | 6369 | 57.5 % | 0.98 | −$2,200 | −$20 | −$4,073 | [none](../strategies/strategy-161.md) |
| Strategy 231 | MNQ | Incubator | 41 | 26 | 34.6 % | 0.69 | −$2,322 | −$57 | −$3,794 | [none](../strategies/strategy-231.md) |
| Strategy 49 A | ZB | Observe | 111 | 8 | 12.5 % | 0.05 | −$2,438 | −$22 | −$2,438 | [open source](../strategies/strategy-49.md) |
| Strategy 120 A | NQ | Qualified | 112 | 31 | 64.5 % | 0.94 | −$2,625 | −$23 | −$26,490 | [needs license key + compiled build](../strategies/strategy-120.md) |
| Strategy 178 — 1 Min | NQ | Core | 33 | 123 | 35.8 % | 0.81 | −$2,855 | −$87 | −$5,940 | [none](../strategies/strategy-178.md) |
| Strategy 49 B | ZB | Qualified | 113 | 49 | 40.8 % | 0.74 | −$2,969 | −$26 | −$4,969 | [open source](../strategies/strategy-49.md) |
| Strategy 1 | GC | Qualified | 113 | 60 | 48.3 % | 0.96 | −$3,020 | −$27 | −$37,750 | [open source + needs license key](../strategies/strategy-1.md) |
| Strategy 174 | RTY | Core | 78 | 272 | 45.6 % | 0.94 | −$3,025 | −$39 | −$10,355 | [none](../strategies/strategy-174.md) |
| Strategy 208 | NQ | Incubator | 46 | 23 | 21.7 % | 0.51 | −$3,250 | −$71 | −$5,015 | [none](../strategies/strategy-208.md) |
| Strategy 180 | ZB | Incubator | 61 | 28 | 39.3 % | 0.61 | −$3,594 | −$59 | −$6,344 | [none](../strategies/strategy-180.md) |
| Strategy 180 — 5 Min | NQ | Core | 33 | 122 | 34.4 % | 0.77 | −$3,790 | −$115 | −$4,290 | [none](../strategies/strategy-180.md) |
| Strategy 224 | NQ | Observe | 40 | 5 | 40 % | 0.46 | −$3,945 | −$99 | −$7,260 | [none](../strategies/strategy-224.md) |
| Strategy 157 | NQ | Qualified | 111 | 40 | 25 % | 0.73 | −$4,085 | −$37 | −$8,960 | [none](../strategies/strategy-157.md) |
| Strategy 179 — 1 Min | NQ | Core | 33 | 122 | 33.6 % | 0.73 | −$4,145 | −$126 | −$6,680 | [none](../strategies/strategy-179.md) |
| Strategy 69 | NQ | Core | 50 | 152 | 28.9 % | 0.75 | −$4,845 | −$97 | −$6,065 | [open source](../strategies/strategy-69.md) |
| Strategy 201 — Reversed | Multi-asset | Core | 41 | 107 | 50.5 % | 0.96 | −$4,905 | −$120 | −$68,455 | [none](../strategies/strategy-201.md) |
| Strategy 61 | NQ | Observe | 40 | 9 | 33.3 % | 0.29 | −$4,910 | −$123 | −$6,350 | [open source](../strategies/strategy-61.md) |
| Strategy 47 C | NQ | Observe | 114 | 5 | 40 % | 0.15 | −$5,100 | −$45 | −$5,100 | [open source](../strategies/strategy-47.md) |
| Strategy 241 | MES | Incubator | 39 | 29 | 44.8 % | 0.56 | −$5,350 | −$137 | −$9,268 | [none](../strategies/strategy-241.md) |
| Strategy 164 | NQ | Core | 112 | 323 | 26.9 % | 0.62 | −$5,475 | −$49 | −$5,735 | [none](../strategies/strategy-164.md) |
| Strategy 144 | MNQ | Core | 112 | 3763 | 59.4 % | 0.92 | −$5,522 | −$49 | −$7,118 | [none](../strategies/strategy-144.md) |
| Strategy 97 | NQ | Core | 49 | 136 | 53.7 % | 0.95 | −$5,595 | −$114 | −$35,970 | [none](../strategies/strategy-97.md) |
| Strategy 121 C | NQ | Core | 113 | 136 | 14 % | 0.71 | −$5,885 | −$52 | −$6,810 | [needs license key](../strategies/strategy-121.md) |
| Strategy 173 | YM | Core | 78 | 245 | 44.1 % | 0.91 | −$6,075 | −$78 | −$19,265 | [none](../strategies/strategy-173.md) |
| Strategy 171 | NQ | Core | 79 | 966 | 89.1 % | 0.94 | −$6,115 | −$77 | −$22,150 | [none](../strategies/strategy-171.md) |
| Strategy 251 | NQ | Core | 46 | 93 | 66.7 % | 0.86 | −$6,455 | −$140 | −$18,585 | [open source](../strategies/strategy-251.md) |
| Strategy 229 A | NQ | Core | 39 | 91 | 35.2 % | 0.76 | −$6,510 | −$167 | −$9,455 | [none](../strategies/strategy-229.md) |
| Strategy 180 — 1 Min | NQ | Core | 33 | 124 | 29 % | 0.61 | −$7,000 | −$212 | −$8,225 | [none](../strategies/strategy-180.md) |
| Strategy 39 | ES | Incubator | 113 | 16 | 31.2 % | 0.58 | −$7,362 | −$65 | −$9,688 | [open source](../strategies/strategy-39.md) |
| Strategy 169 PL | PL | Core | 75 | 209 | 41.6 % | 0.87 | −$7,430 | −$99 | −$13,635 | [none](../strategies/strategy-169.md) |
| Strategy 0 A | GC | Core | 111 | 322 | 72 % | 0.86 | −$7,560 | −$68 | −$9,090 | [open source](../strategies/strategy-0.md) |
| Strategy 225 — Reversed | MHG | Core | 56 | 393 | 34.9 % | 0.65 | −$7,625 | −$136 | −$8,739 | [none](../strategies/strategy-225.md) |
| Strategy 121 B | NQ | Core | 113 | 218 | 15.6 % | 0.73 | −$7,645 | −$68 | −$9,895 | [needs license key](../strategies/strategy-121.md) |
| Strategy 26 | NQ | Observe | 4 | 6 | 33.3 % | 0.48 | −$8,780 | −$2,195 | −$9,470 | [open source](../strategies/strategy-26.md) |
| Strategy 54 A | NQ | Core | 113 | 107 | 21.5 % | 0.78 | −$9,255 | −$82 | −$15,240 | [open source](../strategies/strategy-54.md) |
| Strategy 190 | ES | Incubator | 64 | 16 | 18.8 % | 0.04 | −$9,538 | −$149 | −$9,912 | [none](../strategies/strategy-190.md) |
| Strategy 189 | ES | Incubator | 64 | 16 | 18.8 % | 0.04 | −$9,650 | −$151 | −$10,025 | [none](../strategies/strategy-189.md) |
| Strategy 197 | MHG | Core | 71 | 503 | 53.7 % | 0.8 | −$10,026 | −$141 | −$23,731 | [none](../strategies/strategy-197.md) |
| Strategy 57 | NQ | Incubator | 49 | 27 | 48.1 % | 0.51 | −$10,375 | −$212 | −$16,935 | [open source](../strategies/strategy-57.md) |
| Strategy 8 | NQ | Core | 49 | 167 | 58.7 % | 0.93 | −$10,840 | −$221 | −$62,550 | [open source](../strategies/strategy-8.md) |
| Strategy 3 B | ZN | Core | 114 | 320 | 28.8 % | 0.56 | −$10,844 | −$95 | −$11,281 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 6 B | NQ | Core | 114 | 442 | 13.6 % | 0.94 | −$11,035 | −$97 | −$38,485 | [open source](../strategies/strategy-6.md) |
| Strategy 112 | NQ | Core | 113 | 811 | 10.4 % | 0.92 | −$11,255 | −$100 | −$25,210 | [needs license key](../strategies/strategy-112.md) |
| Strategy 212 | NQ | Incubator | 40 | 18 | 16.7 % | 0.12 | −$11,570 | −$289 | −$12,980 | [none](../strategies/strategy-212.md) |
| Strategy 32 | NQ | Core | 49 | 347 | 34.3 % | 0.92 | −$11,770 | −$240 | −$20,535 | [open source](../strategies/strategy-32.md) |
| Strategy 176 | CL | Core | 78 | 271 | 42.4 % | 0.88 | −$12,130 | −$156 | −$17,220 | [none](../strategies/strategy-176.md) |
| Strategy 106 A | MGC | Core | 114 | 995 | 42.3 % | 0.85 | −$12,629 | −$111 | −$13,231 | [open source](../strategies/strategy-106.md) |
| Strategy 159 No Window | NQ | Observe | 32 | 5 | 0 % | 0 | −$13,755 | −$430 | −$13,755 | [needs license key](../strategies/strategy-159.md) |
| Strategy 149 — Original | YM | Core | 111 | 139 | 85.6 % | 0.48 | −$13,780 | −$124 | −$14,380 | [none](../strategies/strategy-149.md) |
| Strategy 191 | ES | Core | 71 | 252 | 63.1 % | 0.93 | −$14,650 | −$206 | −$67,262 | [none](../strategies/strategy-191.md) |
| Strategy 64 A | NQ | Qualified | 27 | 390 | 43.1 % | 0.9 | −$14,895 | −$552 | −$31,155 | [open source](../strategies/strategy-64.md) |
| Strategy 56 | NQ | Core | 49 | 155 | 47.7 % | 0.88 | −$15,310 | −$312 | −$43,260 | [open source](../strategies/strategy-56.md) |
| Strategy 141 | NQ | Core | 114 | 413 | 55.4 % | 0.88 | −$15,740 | −$138 | −$28,770 | [none](../strategies/strategy-141.md) |
| Strategy 79 — Reversed | NQ | Incubator | 5 | 192 | 56.2 % | 0.8 | −$15,795 | −$3,159 | −$18,875 | [open source](../strategies/strategy-79.md) |
| Strategy 146 ESFix | NQ | Core | 57 | 4693 | 92.9 % | 0.97 | −$15,940 | −$280 | −$40,340 | [none](../strategies/strategy-146.md) |
| Strategy 172 | ES | Core | 78 | 253 | 44.7 % | 0.84 | −$16,312 | −$209 | −$27,600 | [none](../strategies/strategy-172.md) |
| Strategy 155 | NQ | Observe | 103 | 4 | 25 % | 0.24 | −$16,640 | −$162 | −$21,965 | [none](../strategies/strategy-155.md) |
| Strategy 183 | NQ | Core | 62 | 81 | 38.3 % | 0.73 | −$17,580 | −$284 | −$30,080 | [none](../strategies/strategy-183.md) |
| Strategy 169 6B | 6B | Core | 75 | 207 | 40.1 % | 0.58 | −$18,006 | −$240 | −$19,000 | [none](../strategies/strategy-169.md) |
| Strategy 151 — YM | YM | Qualified | 110 | 63 | 50.8 % | 0.54 | −$18,255 | −$166 | −$21,980 | [none](../strategies/strategy-151.md) |
| Strategy 82 Long | NQ | Incubator | 109 | 16 | 43.8 % | 0.17 | −$18,900 | −$173 | −$18,900 | [open source](../strategies/strategy-82.md) |
| Strategy 130 — All Session | NQ | Core | 112 | 754 | 33.4 % | 0.87 | −$19,425 | −$173 | −$29,265 | [needs license key](../strategies/strategy-130.md) |
| Strategy 156 | NQ | Core | 112 | 1016 | 94.2 % | 0.83 | −$22,100 | −$197 | −$23,200 | [none](../strategies/strategy-156.md) |
| Strategy 24 | NQ | Observe | 5 | 5 | 20 % | 0.04 | −$22,855 | −$4,571 | −$22,855 | [open source](../strategies/strategy-24.md) |
| Strategy 94 | NQ | Core | 114 | 1648 | 90.1 % | 0.9 | −$22,995 | −$202 | −$38,255 | [open source](../strategies/strategy-94.md) |
| Strategy 169 6A | 6A | Core | 75 | 200 | 42 % | 0.52 | −$23,000 | −$307 | −$24,455 | [none](../strategies/strategy-169.md) |
| Strategy 221 | GC | Qualified | 63 | 38 | 36.8 % | 0.45 | −$23,140 | −$367 | −$24,860 | [none](../strategies/strategy-221.md) |
| Strategy 142 | NQ | Core | 114 | 555 | 56.8 % | 0.9 | −$23,860 | −$209 | −$46,635 | [none](../strategies/strategy-142.md) |
| Strategy 15 C | NQ | Observe | 114 | 9 | 22.2 % | 0.23 | −$24,695 | −$217 | −$31,660 | [open source](../strategies/strategy-15.md) |
| Strategy 44 | NQ | Qualified | 112 | 40 | 40 % | 0.66 | −$25,880 | −$231 | −$36,275 | [open source](../strategies/strategy-44.md) |
| Strategy 90 V3 | NQ | Core | 111 | 77 | 44.2 % | 0.76 | −$27,925 | −$252 | −$59,530 | [open source](../strategies/strategy-90.md) |
| Strategy 53 | NQ | Core | 50 | 907 | 31.2 % | 0.89 | −$29,555 | −$591 | −$49,475 | [open source](../strategies/strategy-53.md) |
| Strategy 104 | NQ | Core | 113 | 217 | 39.2 % | 0.69 | −$30,005 | −$266 | −$42,130 | [open source](../strategies/strategy-104.md) |
| Strategy 89 | GC | Core | 114 | 3732 | 61.5 % | 0.97 | −$30,770 | −$270 | −$80,280 | [open source](../strategies/strategy-89.md) |
| Strategy 31 | NQ | Core | 50 | 639 | 36.5 % | 0.87 | −$31,140 | −$623 | −$38,760 | [open source](../strategies/strategy-31.md) |
| Strategy 5 A | NQ | Core | 113 | 85 | 32.9 % | 0.76 | −$32,220 | −$285 | −$39,150 | [open source + needs license key](../strategies/strategy-5.md) |
| Strategy 54 B | NQ | Core | 50 | 576 | 27.3 % | 0.82 | −$32,655 | −$653 | −$39,615 | [open source](../strategies/strategy-54.md) |
| Strategy 132 All Session Reversed | NQ | Core | 33 | 1099 | 49.2 % | 0.92 | −$33,920 | −$1,028 | −$69,730 | [needs license key](../strategies/strategy-132.md) |
| Strategy 186 | NQ | Qualified | 63 | 50 | 40 % | 0.68 | −$34,205 | −$543 | −$46,395 | [none](../strategies/strategy-186.md) |
| Strategy 121 C — All Session | NQ | Core | 112 | 1277 | 13.9 % | 0.8 | −$36,610 | −$327 | −$37,175 | [needs license key](../strategies/strategy-121.md) |
| Strategy 121 B — All Session | NQ | Core | 112 | 1276 | 13.9 % | 0.77 | −$41,750 | −$373 | −$42,290 | [needs license key](../strategies/strategy-121.md) |
| Strategy 52 | NQ | Core | 50 | 520 | 27.9 % | 0.67 | −$42,175 | −$844 | −$42,955 | [open source](../strategies/strategy-52.md) |
| Strategy 6 A | NQ | Core | 114 | 315 | 9.8 % | 0.75 | −$42,905 | −$376 | −$48,820 | [open source](../strategies/strategy-6.md) |
| Auto Strategy 47 B | NQ | Incubator | 41 | 19 | 47.4 % | 0.29 | −$44,635 | −$1,089 | −$54,255 | AutoStrategy series (not an ATS number) |
| Strategy 132 | NQ | Core | 113 | 472 | 47.2 % | 0.74 | −$45,000 | −$398 | −$57,145 | [needs license key](../strategies/strategy-132.md) |
| Strategy 145 | NQ | Core | 112 | 3078 | 94.9 % | 0.86 | −$48,635 | −$434 | −$54,470 | [none](../strategies/strategy-145.md) |
| Strategy 121 A — All Session | NQ | Core | 112 | 2308 | 15.4 % | 0.85 | −$49,165 | −$439 | −$53,330 | [needs license key](../strategies/strategy-121.md) |
| Strategy 202 — Reversed | GC | Core | 40 | 171 | 42.7 % | 0.74 | −$51,170 | −$1,279 | −$83,170 | [none](../strategies/strategy-202.md) |
| Strategy 13 | NQ | Core | 49 | 993 | 35.2 % | 0.89 | −$52,065 | −$1,063 | −$72,580 | [open source](../strategies/strategy-13.md) |
| Strategy 67 | NQ | Core | 46 | 4484 | 89.9 % | 0.88 | −$55,140 | −$1,199 | −$61,320 | [open source](../strategies/strategy-67.md) |
| Strategy 227 — Reversed | ES | Core | 56 | 892 | 61.3 % | 0.92 | −$60,062 | −$1,073 | −$122,825 | [none](../strategies/strategy-227.md) |
| Strategy 199 | Multi-asset | Qualified | 71 | 40 | 27.5 % | 0.25 | −$60,790 | −$856 | −$70,880 | [none](../strategies/strategy-199.md) |
| Strategy 10 | NQ | Core | 50 | 1518 | 34.8 % | 0.79 | −$67,160 | −$1,343 | −$72,550 | [open source](../strategies/strategy-10.md) |
| Strategy 11 | NQ | Core | 49 | 797 | 34.6 % | 0.83 | −$72,110 | −$1,472 | −$82,755 | [open source](../strategies/strategy-11.md) |
| Strategy 171 ESFix | NQ | Core | 57 | 3499 | 93.5 % | 0.82 | −$72,245 | −$1,267 | −$72,860 | [none](../strategies/strategy-171.md) |
| Strategy 12 | NQ | Core | 50 | 1531 | 36.6 % | 0.86 | −$78,200 | −$1,564 | −$83,725 | [open source](../strategies/strategy-12.md) |
| Strategy 151 — NQ | NQ | Core | 112 | 439 | 58.1 % | 0.85 | −$79,060 | −$706 | −$133,755 | [none](../strategies/strategy-151.md) |
| Strategy 203 | NQ | Core | 70 | 94 | 31.9 % | 0.27 | −$95,620 | −$1,366 | −$123,130 | [none](../strategies/strategy-203.md) |
| Strategy 79 | NQ | Core | 50 | 2271 | 35 % | 0.85 | −$103,140 | −$2,063 | −$116,020 | [open source](../strategies/strategy-79.md) |
| Strategy 201 | Multi-asset | Core | 71 | 89 | 36 % | 0.37 | −$123,790 | −$1,744 | −$132,155 | [none](../strategies/strategy-201.md) |
| Strategy 75 | NQ | Core | 49 | 12455 | 70.1 % | 0.86 | −$149,335 | −$3,048 | −$153,030 | [open source](../strategies/strategy-75.md) |

Every column of every row: [book.csv](book.csv).

## Strategies with a page of their own

The site has a page only for the strategies on its front page. Best net result first; every measure of every page: [strategies.csv](strategies.csv).

| Strategy | Instrument | Stage | Days | Trades | Net | Profit factor | Win rate | Worst stretch | Last 15 days | Code in this archive |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Strategy 188](strategy/strategy-188.md) | NQ | Core | 71 | 743 | $353,380 | 1.44 | 43 % | −$149,340 | $116,285 | [none](../strategies/strategy-188.md) |
| [Strategy 195 IN TRADE](strategy/strategy-195.md) | Multi-asset | Core | 69 | 314 | $324,890 | 1.72 | 60 % | −$106,120 | $324,365 | [none](../strategies/strategy-195.md) |
| [Strategy 192 IN TRADE](strategy/strategy-192.md) | Multi-asset | Core | 69 | 253 | $259,785 | 1.79 | 59 % | −$126,315 | $234,345 | [none](../strategies/strategy-192.md) |
| [Strategy 3 C](strategy/strategy-3-c.md) | NQ | Core | 68 | 363 | $92,135 | 1.33 | 38 % | −$23,525 | $67,380 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 113 | 183 | $90,770 | 1.42 | 45 % | −$49,140 | $24,635 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 112 | 302 | $90,500 | 1.33 | 47 % | −$37,890 | $44,185 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 112 | 87 | $62,835 | 1.69 | 30 % | −$20,715 | $18,490 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 93](strategy/strategy-93.md) | NQ | Incubator | 44 | 25 | $58,240 | 2.36 | 56 % | −$14,675 | $50,540 | [open source](../strategies/strategy-93.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 114 | 102 | $56,720 | 1.37 | 47 % | −$38,510 | $58,810 | [open source](../strategies/strategy-9.md) |
| [Strategy 108 v2 A](strategy/strategy-108-v2-a.md) | NQ | Core | 113 | 799 | $41,080 | 1.39 | 3 % | −$32,915 | $19,445 | [open source](../strategies/strategy-108.md) |
| [Strategy 185](strategy/strategy-185.md) | NQ | Qualified | 63 | 69 | $36,840 | 1.39 | 49 % | −$25,060 | $865 | [none](../strategies/strategy-185.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Qualified | 113 | 73 | $36,588 | 1.78 | 53 % | −$8,725 | $18,862 | [open source](../strategies/strategy-14.md) |
| [Strategy 85](strategy/strategy-85.md) | NQ | Incubator | 44 | 22 | $34,845 | 2.13 | 68 % | −$23,180 | $38,250 | [open source](../strategies/strategy-85.md) |
| [Strategy 184 IN TRADE](strategy/strategy-184.md) | NQ | Core | 62 | 98 | $33,075 | 1.33 | 51 % | −$27,145 | $14,840 | [none](../strategies/strategy-184.md) |
| [Strategy 182 IN TRADE](strategy/strategy-182.md) | NQ | Core | 62 | 105 | $28,700 | 1.43 | 43 % | −$17,190 | $21,405 | [none](../strategies/strategy-182.md) |
| [Strategy 108 v2 B](strategy/strategy-108-v2-b.md) | NQ | Core | 113 | 830 | $28,455 | 1.32 | 3 % | −$28,365 | $35,790 | [open source](../strategies/strategy-108.md) |
| [Strategy 159](strategy/strategy-159.md) | NQ | Incubator | 109 | 13 | $26,240 | 10.17 | 85 % | −$2,420 | $26,240 | [needs license key](../strategies/strategy-159.md) |
| [Strategy 95](strategy/strategy-95.md) | NQ | Incubator | 49 | 27 | $19,330 | 1.26 | 59 % | −$32,555 | $27,545 | [open source](../strategies/strategy-95.md) |
| [Strategy 96](strategy/strategy-96.md) | NQ | Incubator | 12 | 34 | $18,690 | 1.88 | 41 % | −$11,005 | $18,690 | [open source](../strategies/strategy-96.md) |
| [Strategy 245 IN TRADE](strategy/strategy-245.md) | ES | Qualified | 56 | 73 | $18,650 | 1.36 | 58 % | −$22,250 | −$10,775 | [none](../strategies/strategy-245.md) |
| [Strategy 246 IN TRADE](strategy/strategy-246.md) | ES | Qualified | 56 | 72 | $18,588 | 1.35 | 57 % | −$22,362 | −$10,900 | [none](../strategies/strategy-246.md) |
| [Strategy 181](strategy/strategy-181.md) | NQ | Incubator | 63 | 18 | $18,045 | 1.64 | 67 % | −$9,600 | $20,935 | [none](../strategies/strategy-181.md) |
| [Strategy 210 C](strategy/strategy-210-c.md) | NQ | Core | 46 | 155 | $17,295 | 1.56 | 36 % | −$3,630 | $14,680 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 14 A](strategy/strategy-14-a.md) | GC | Qualified | 113 | 35 | $16,270 | 1.36 | 49 % | −$23,690 | $11,890 | [open source](../strategies/strategy-14.md) |
| [Strategy 48](strategy/strategy-48.md) | NQ | Incubator | 41 | 21 | $16,265 | 4.51 | 24 % | −$2,230 | $16,265 | [open source](../strategies/strategy-48.md) |
| [Strategy 214](strategy/strategy-214.md) | MNQ | Core | 71 | 291 | $13,678 | 1.33 | 41 % | −$9,484 | $1,905 | [none](../strategies/strategy-214.md) |
| [Strategy 4](strategy/strategy-4.md) | ES | Incubator | 105 | 13 | $13,062 | 2.38 | 31 % | −$4,550 | $13,062 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 160](strategy/strategy-160.md) | NQ | Observe | 61 | 4 | $11,940 | 4.9 | 75 % | −$3,060 | $11,940 | [none](../strategies/strategy-160.md) |
| [Strategy 134](strategy/strategy-134.md) | NQ | Incubator | 114 | 22 | $11,385 | 2.89 | 50 % | −$2,675 | $1,630 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 210 A](strategy/strategy-210-a.md) | NQ | Core | 46 | 155 | $11,080 | 1.35 | 35 % | −$7,655 | $13,615 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 98](strategy/strategy-98.md) | NQ | Incubator | 43 | 22 | $8,885 | 1.9 | 64 % | −$5,285 | $8,885 | [none](../strategies/strategy-98.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 113 | 123 | $8,590 | 1.56 | 39 % | −$2,240 | $2,650 | [open source + needs license key](../strategies/strategy-5.md) |
| [Strategy 210 B](strategy/strategy-210-b.md) | NQ | Core | 43 | 151 | $8,475 | 1.27 | 34 % | −$6,330 | $11,945 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 152 IN TRADE](strategy/strategy-152.md) | MNQ | Core | 112 | 1173 | $7,786 | 1.25 | 6 % | −$3,440 | $8,646 | [none](../strategies/strategy-152.md) |
| [Strategy 179](strategy/strategy-179.md) | CL | Qualified | 57 | 37 | $6,840 | 1.69 | 51 % | −$3,580 | $5,780 | [none](../strategies/strategy-179.md) |
| [Strategy 247 IN TRADE](strategy/strategy-247.md) | MNQ | Qualified | 56 | 65 | $5,985 | 1.56 | 62 % | −$5,038 | −$1,473 | [none](../strategies/strategy-247.md) |
| [Strategy 206](strategy/strategy-206.md) | NQ | Qualified | 56 | 37 | $5,965 | 1.8 | 49 % | −$2,715 | $3,370 | [none](../strategies/strategy-206.md) |
| [Strategy 244](strategy/strategy-244.md) | YM | Incubator | 36 | 23 | $5,535 | 2.33 | 44 % | −$2,315 | $3,880 | [none](../strategies/strategy-244.md) |
| [Strategy 243](strategy/strategy-243.md) | NQ | Incubator | 46 | 28 | $5,420 | 1.67 | 43 % | −$2,190 | $2,660 | [none](../strategies/strategy-243.md) |
| [Strategy 29](strategy/strategy-29.md) | NQ | Observe | 5 | 6 | $4,700 | 1.29 | 50 % | −$16,210 | $4,700 | [open source](../strategies/strategy-29.md) |
| [Strategy 130](strategy/strategy-130.md) | NQ | Core | 112 | 75 | $4,595 | 1.38 | 43 % | −$2,735 | $510 | [needs license key](../strategies/strategy-130.md) |
| [Strategy 99](strategy/strategy-99.md) | NQ | Incubator | 95 | 27 | $4,560 | 1.49 | 56 % | −$5,005 | $4,560 | [none](../strategies/strategy-99.md) |
| [Strategy 4 Enhanced](strategy/strategy-4-enhanced.md) | NQ | Incubator | 112 | 26 | $4,265 | 2.07 | 27 % | −$1,970 | −$1,735 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 178](strategy/strategy-178.md) | RTY | Qualified | 62 | 45 | $4,215 | 1.3 | 56 % | −$3,030 | $3,735 | [none](../strategies/strategy-178.md) |
| [Strategy 149](strategy/strategy-149.md) | YM | Qualified | 56 | 53 | $3,605 | 3.55 | 94 % | −$990 | $1,780 | [none](../strategies/strategy-149.md) |
| [Strategy 204](strategy/strategy-204.md) | 6E | Core | 64 | 181 | $3,500 | 1.29 | 45 % | −$2,438 | $1,012 | [none](../strategies/strategy-204.md) |
| [Strategy 47 A](strategy/strategy-47-a.md) | CL | Qualified | 113 | 37 | $3,470 |  | 95 % |  |  | [open source](../strategies/strategy-47.md) |
| [Strategy 223](strategy/strategy-223.md) | Multi-asset | Observe | 69 | 9 | $3,085 | 2.02 | 44 % | −$3,015 | $3,085 | [none](../strategies/strategy-223.md) |
| [Strategy 102](strategy/strategy-102.md) | NQ | Observe | 48 | 7 | $2,805 | 2.7 | 29 % | −$1,055 | $2,805 | [open source](../strategies/strategy-102.md) |
| [Strategy 158 — BTC](strategy/strategy-158-btc.md) | BTC | Observe | 111 | 7 | $2,475 | 1.72 | 57 % | −$2,075 | $2,475 | [none](../strategies/strategy-158.md) |
| [Strategy 81](strategy/strategy-81.md) | NQ | Incubator | 39 | 14 | $1,495 | 1.9 | 64 % | −$805 | $1,495 | [open source](../strategies/strategy-81.md) |
| [Strategy 228](strategy/strategy-228.md) | NQ | Observe | 39 | 4 | $1,445 | 15.45 | 75 % | −$100 | $1,445 | [none](../strategies/strategy-228.md) |
| [Strategy 240](strategy/strategy-240.md) | MNQ | Incubator | 39 | 25 | $1,124 | 1.39 | 52 % | −$1,811 | $1,602 | [none](../strategies/strategy-240.md) |
| [Strategy 242](strategy/strategy-242.md) | MYM | Incubator | 39 | 25 | $1,090 | 3.67 | 60 % | −$172 | $664 | [none](../strategies/strategy-242.md) |
| [Strategy 196 IN TRADE](strategy/strategy-196.md) | MHG | Qualified | 67 | 44 | $781 | 2.38 | 68 % | −$320 | $781 | [none](../strategies/strategy-196.md) |
| [Strategy 87](strategy/strategy-87.md) | NQ | Observe | 49 | 5 | $540 | 1.98 | 60 % | −$515 | $540 | [open source](../strategies/strategy-87.md) |

## Forward-tested strategies with no code in this archive

97 of the 182 strategy numbers in the forward test have no NinjaScript file in this archive: no archived post or comment links one. The site's [terms](terms.md) describe how the author supplies strategies outside the Substack (a lease: a protected build and a license key; or an outright purchase of the source).

- [Strategy 97](../strategies/strategy-97.md): 1 deployment; best Strategy 97 (NQ) −$5,595 over 49 days and 136 trades
- [Strategy 98](../strategies/strategy-98.md): 1 deployment; best Strategy 98 (NQ) $8,885 over 43 days and 22 trades
- [Strategy 99](../strategies/strategy-99.md): 1 deployment; best Strategy 99 (NQ) $4,560 over 95 days and 27 trades
- [Strategy 141](../strategies/strategy-141.md): 1 deployment; best Strategy 141 (NQ) −$15,740 over 114 days and 413 trades
- [Strategy 142](../strategies/strategy-142.md): 1 deployment; best Strategy 142 (NQ) −$23,860 over 114 days and 555 trades
- [Strategy 143](../strategies/strategy-143.md): 1 deployment; best Strategy 143 (NQ) −$1,375 over 114 days and 393 trades
- [Strategy 144](../strategies/strategy-144.md): 1 deployment; best Strategy 144 (MNQ) −$5,522 over 112 days and 3763 trades
- [Strategy 145](../strategies/strategy-145.md): 2 deployments; best Strategy 145 B (NQ) $36,980 over 57 days and 2550 trades
- [Strategy 146](../strategies/strategy-146.md): 1 deployment; best Strategy 146 ESFix (NQ) −$15,940 over 57 days and 4693 trades
- [Strategy 147](../strategies/strategy-147.md): 1 deployment; best Strategy 147 (MNQ) $7,062 over 112 days and 1164 trades
- [Strategy 148](../strategies/strategy-148.md): 1 deployment; best Strategy 148 (NQ) −$570 over 111 days and 35 trades
- [Strategy 149](../strategies/strategy-149.md): 2 deployments; best Strategy 149 (YM) $3,605 over 56 days and 53 trades
- [Strategy 150](../strategies/strategy-150.md): 1 deployment; best Strategy 150 (MNQ) $6,190 over 112 days and 1217 trades
- [Strategy 151](../strategies/strategy-151.md): 2 deployments; best Strategy 151 — YM (YM) −$18,255 over 110 days and 63 trades
- [Strategy 152](../strategies/strategy-152.md): 1 deployment; best Strategy 152 (MNQ) $7,786 over 112 days and 1173 trades
- [Strategy 155](../strategies/strategy-155.md): 1 deployment; best Strategy 155 (NQ) −$16,640 over 103 days and 4 trades
- [Strategy 156](../strategies/strategy-156.md): 2 deployments; best Strategy 156 ESFix (NQ) $3,240 over 57 days and 385 trades
- [Strategy 157](../strategies/strategy-157.md): 1 deployment; best Strategy 157 (NQ) −$4,085 over 111 days and 40 trades
- [Strategy 158](../strategies/strategy-158.md): 2 deployments; best Strategy 158 — BTC (BTC) $2,475 over 111 days and 7 trades
- [Strategy 160](../strategies/strategy-160.md): 1 deployment; best Strategy 160 (NQ) $11,940 over 61 days and 4 trades
- [Strategy 161](../strategies/strategy-161.md): 1 deployment; best Strategy 161 (MNQ) −$2,200 over 112 days and 6369 trades
- [Strategy 162](../strategies/strategy-162.md): 1 deployment; best Strategy 162 (NQ) $1,865 over 103 days and 17 trades
- [Strategy 163](../strategies/strategy-163.md): 1 deployment; best Strategy 163 (NQ) $45 over 110 days and 22 trades
- [Strategy 164](../strategies/strategy-164.md): 1 deployment; best Strategy 164 (NQ) −$5,475 over 112 days and 323 trades
- [Strategy 167](../strategies/strategy-167.md): 1 deployment; best Strategy 167 (NQ) $130 over 110 days and 26 trades
- [Strategy 169](../strategies/strategy-169.md): 7 deployments; best Strategy 169 NQ (NQ) $79,930 over 112 days and 456 trades
- [Strategy 170](../strategies/strategy-170.md): 1 deployment; best Strategy 170 (NQ) −$480 over 111 days and 14 trades
- [Strategy 171](../strategies/strategy-171.md): 2 deployments; best Strategy 171 (NQ) −$6,115 over 79 days and 966 trades
- [Strategy 172](../strategies/strategy-172.md): 1 deployment; best Strategy 172 (ES) −$16,312 over 78 days and 253 trades
- [Strategy 173](../strategies/strategy-173.md): 1 deployment; best Strategy 173 (YM) −$6,075 over 78 days and 245 trades
- [Strategy 174](../strategies/strategy-174.md): 1 deployment; best Strategy 174 (RTY) −$3,025 over 78 days and 272 trades
- [Strategy 175](../strategies/strategy-175.md): 1 deployment; best Strategy 175 (GC) $38,090 over 78 days and 251 trades
- [Strategy 176](../strategies/strategy-176.md): 1 deployment; best Strategy 176 (CL) −$12,130 over 78 days and 271 trades
- [Strategy 178](../strategies/strategy-178.md): 5 deployments; best Strategy 178 (RTY) $4,215 over 62 days and 45 trades
- [Strategy 179](../strategies/strategy-179.md): 5 deployments; best Strategy 179 (CL) $6,840 over 57 days and 37 trades
- [Strategy 180](../strategies/strategy-180.md): 5 deployments; best Strategy 180 — 1000 Tick (NQ) $775 over 33 days and 125 trades
- [Strategy 181](../strategies/strategy-181.md): 1 deployment; best Strategy 181 (NQ) $18,045 over 63 days and 18 trades
- [Strategy 182](../strategies/strategy-182.md): 1 deployment; best Strategy 182 (NQ) $28,700 over 62 days and 105 trades
- [Strategy 183](../strategies/strategy-183.md): 1 deployment; best Strategy 183 (NQ) −$17,580 over 62 days and 81 trades
- [Strategy 184](../strategies/strategy-184.md): 1 deployment; best Strategy 184 (NQ) $33,075 over 62 days and 98 trades
- [Strategy 185](../strategies/strategy-185.md): 1 deployment; best Strategy 185 (NQ) $36,840 over 63 days and 69 trades
- [Strategy 186](../strategies/strategy-186.md): 1 deployment; best Strategy 186 (NQ) −$34,205 over 63 days and 50 trades
- [Strategy 187](../strategies/strategy-187.md): 1 deployment; best Strategy 187 (NQ) −$715 over 63 days and 2 trades
- [Strategy 188](../strategies/strategy-188.md): 1 deployment; best Strategy 188 (NQ) $353,380 over 71 days and 743 trades
- [Strategy 189](../strategies/strategy-189.md): 1 deployment; best Strategy 189 (ES) −$9,650 over 64 days and 16 trades
- [Strategy 190](../strategies/strategy-190.md): 1 deployment; best Strategy 190 (ES) −$9,538 over 64 days and 16 trades
- [Strategy 191](../strategies/strategy-191.md): 1 deployment; best Strategy 191 (ES) −$14,650 over 71 days and 252 trades
- [Strategy 192](../strategies/strategy-192.md): 1 deployment; best Strategy 192 (Multi-asset) $259,785 over 69 days and 253 trades
- [Strategy 193](../strategies/strategy-193.md): 1 deployment; best Strategy 193 (NQ) $76,835 over 71 days and 480 trades
- [Strategy 194](../strategies/strategy-194.md): 1 deployment; best Strategy 194 (YM) $18,490 over 71 days and 236 trades
- [Strategy 195](../strategies/strategy-195.md): 1 deployment; best Strategy 195 (Multi-asset) $324,890 over 69 days and 314 trades
- [Strategy 196](../strategies/strategy-196.md): 1 deployment; best Strategy 196 (MHG) $781 over 67 days and 44 trades
- [Strategy 197](../strategies/strategy-197.md): 1 deployment; best Strategy 197 (MHG) −$10,026 over 71 days and 503 trades
- [Strategy 198](../strategies/strategy-198.md): 1 deployment; best Strategy 198 (Multi-asset) $18,540 over 70 days and 127 trades
- [Strategy 199](../strategies/strategy-199.md): 1 deployment; best Strategy 199 (Multi-asset) −$60,790 over 71 days and 40 trades
- [Strategy 200](../strategies/strategy-200.md): 1 deployment; best Strategy 200 (ZN) $4,641 over 71 days and 248 trades
- [Strategy 201](../strategies/strategy-201.md): 2 deployments; best Strategy 201 — Reversed (Multi-asset) −$4,905 over 41 days and 107 trades
- [Strategy 202](../strategies/strategy-202.md): 1 deployment; best Strategy 202 — Reversed (GC) −$51,170 over 40 days and 171 trades
- [Strategy 203](../strategies/strategy-203.md): 1 deployment; best Strategy 203 (NQ) −$95,620 over 70 days and 94 trades
- [Strategy 204](../strategies/strategy-204.md): 2 deployments; best Strategy 204 5x (6E) $7,512 over 56 days and 166 trades
- [Strategy 205](../strategies/strategy-205.md): 1 deployment; best Strategy 205 (NQ) −$1,520 over 78 days and 158 trades
- [Strategy 206](../strategies/strategy-206.md): 1 deployment; best Strategy 206 (NQ) $5,965 over 56 days and 37 trades
- [Strategy 207](../strategies/strategy-207.md): 1 deployment; best Strategy 207 (NQ) −$790 over 54 days and 86 trades
- [Strategy 208](../strategies/strategy-208.md): 1 deployment; best Strategy 208 (NQ) −$3,250 over 46 days and 23 trades
- [Strategy 211](../strategies/strategy-211.md): 1 deployment; best Strategy 211 (NQ) −$1,195 over 43 days and 28 trades
- [Strategy 212](../strategies/strategy-212.md): 1 deployment; best Strategy 212 (NQ) −$11,570 over 40 days and 18 trades
- [Strategy 213](../strategies/strategy-213.md): 1 deployment; best Strategy 213 — Reversed (GC) $5,640 over 41 days and 439 trades
- [Strategy 214](../strategies/strategy-214.md): 1 deployment; best Strategy 214 (MNQ) $13,678 over 71 days and 291 trades
- [Strategy 218](../strategies/strategy-218.md): 1 deployment; best Strategy 218 (MCL) −$929 over 65 days and 243 trades
- [Strategy 221](../strategies/strategy-221.md): 1 deployment; best Strategy 221 (GC) −$23,140 over 63 days and 38 trades
- [Strategy 223](../strategies/strategy-223.md): 1 deployment; best Strategy 223 (Multi-asset) $3,085 over 69 days and 9 trades
- [Strategy 224](../strategies/strategy-224.md): 1 deployment; best Strategy 224 (NQ) −$3,945 over 40 days and 5 trades
- [Strategy 225](../strategies/strategy-225.md): 1 deployment; best Strategy 225 — Reversed (MHG) −$7,625 over 56 days and 393 trades
- [Strategy 227](../strategies/strategy-227.md): 1 deployment; best Strategy 227 — Reversed (ES) −$60,062 over 56 days and 892 trades
- [Strategy 228](../strategies/strategy-228.md): 3 deployments; best Strategy 228 (NQ) $1,445 over 39 days and 4 trades
- [Strategy 229](../strategies/strategy-229.md): 4 deployments; best Strategy 229 C (NQ) $3,025 over 39 days and 89 trades
- [Strategy 230](../strategies/strategy-230.md): 1 deployment; best Strategy 230 (MNQ) −$998 over 41 days and 26 trades
- [Strategy 231](../strategies/strategy-231.md): 1 deployment; best Strategy 231 (MNQ) −$2,322 over 41 days and 26 trades
- [Strategy 232](../strategies/strategy-232.md): 1 deployment; best Strategy 232 (MES) −$255 over 41 days and 26 trades
- [Strategy 233](../strategies/strategy-233.md): 1 deployment; best Strategy 233 (M2K) −$28 over 41 days and 62 trades
- [Strategy 234](../strategies/strategy-234.md): 1 deployment; best Strategy 234 (MNQ) −$1,602 over 40 days and 26 trades
- [Strategy 235](../strategies/strategy-235.md): 1 deployment; best Strategy 235 (MES) −$510 over 40 days and 26 trades
- [Strategy 236](../strategies/strategy-236.md): 1 deployment; best Strategy 236 (MYM) −$210 over 40 days and 26 trades
- [Strategy 237](../strategies/strategy-237.md): 1 deployment; best Strategy 237 (MNQ) $1,438 over 40 days and 59 trades
- [Strategy 238](../strategies/strategy-238.md): 1 deployment; best Strategy 238 (MES) −$601 over 40 days and 26 trades
- [Strategy 239](../strategies/strategy-239.md): 1 deployment; best Strategy 239 (M2K) −$106 over 40 days and 26 trades
- [Strategy 240](../strategies/strategy-240.md): 1 deployment; best Strategy 240 (MNQ) $1,124 over 39 days and 25 trades
- [Strategy 241](../strategies/strategy-241.md): 1 deployment; best Strategy 241 (MES) −$5,350 over 39 days and 29 trades
- [Strategy 242](../strategies/strategy-242.md): 1 deployment; best Strategy 242 (MYM) $1,090 over 39 days and 25 trades
- [Strategy 243](../strategies/strategy-243.md): 1 deployment; best Strategy 243 (NQ) $5,420 over 46 days and 28 trades
- [Strategy 244](../strategies/strategy-244.md): 1 deployment; best Strategy 244 (YM) $5,535 over 36 days and 23 trades
- [Strategy 245](../strategies/strategy-245.md): 1 deployment; best Strategy 245 (ES) $18,650 over 56 days and 73 trades
- [Strategy 246](../strategies/strategy-246.md): 1 deployment; best Strategy 246 (ES) $18,588 over 56 days and 72 trades
- [Strategy 247](../strategies/strategy-247.md): 1 deployment; best Strategy 247 (MNQ) $5,985 over 56 days and 65 trades
- [Strategy 248](../strategies/strategy-248.md): 1 deployment; best Strategy 248 (NQ) −$770 over 56 days and 251 trades
- [Strategy 249](../strategies/strategy-249.md): 1 deployment; best Strategy 249 (NQ) $790 over 46 days and 23 trades
- [Strategy 250](../strategies/strategy-250.md): 1 deployment; best Strategy 250 (MNQ) −$332 over 46 days and 99 trades

## Selection models

| Model | Result |
|---|---|
| [A1](model/m-a1.md) | +$164,387 |
| [A2](model/m-a2.md) | +$169,920 |
| [A3](model/m-a3.md) | +$322,230 |
| [A4](model/m-a4.md) | +$202,290 |
| [A5](model/m-a5.md) | +$32,337 |
| [C1](model/m-c1.md) | +$41,354 |
| [D3](model/m-d3.md) | +$6,879 |
| [DF2](model/m-df2.md) | +$20,257 |
| [G1 Bayesian reliability (front page)](model/m-g1-fp.md) | +$9,179 |
| [G10 Adaptive consensus (front page)](model/m-g10-fp.md) | +$4,950 |
| [G2 Recent reliability (all strategies)](model/m-g2-all.md) | +$11,140 |
| [G2 Recent reliability (front page)](model/m-g2-fp.md) | +$849 |
| [G3 Conservative reliability (front page)](model/m-g3-fp.md) | +$5,262 |
| [G4 Conditional reliability (all strategies)](model/m-g4-all.md) | +$6,978 |
| [G4 Conditional reliability (front page)](model/m-g4-fp.md) | +$442 |
| [G5 Recovery specialist (front page)](model/m-g5-fp.md) | +$9,179 |
| [G6 Small-win reliability (all strategies)](model/m-g6-all.md) | +$803 |
| [G6 Small-win reliability (front page)](model/m-g6-fp.md) | +$8,071 |
| [G9 Equal consensus (front page)](model/m-g9-fp.md) | +$3,550 |
| [L1](model/m-l1.md) | +$17,834 |
| [M1](model/m-m1.md) | +$2,130 |
| [ND1 net-aware learner](model/m-nd1.md) | +$23,732 |
| [V2.1](model/m-v2-1.md) | +$9,412 |
| [V2.2](model/m-v2-2.md) | +$6,807 |
| [V2.3](model/m-v2-3.md) | +$7,284 |
| [V2.7](model/m-v2-7.md) | +$9,757 |
| [V2.8](model/m-v2-8.md) | +$4,473 |
| [V2.9](model/m-v2-9.md) | +$8,652 |
| [V3.6](model/m-v3-6.md) | +$39,484 |
| [V3.7](model/m-v3-7.md) | +$7,241 |
| [V3.8](model/m-v3-8.md) | +$16,691 |
| [V3.9](model/m-v3-9.md) | +$4,070 |
| [V4.1](model/m-v4-1.md) | +$28,788 |
| [V4.2](model/m-v4-2.md) | +$12,038 |
| [V4.3](model/m-v4-3.md) | +$4,262 |

## Other pages

- [NinjaTrader 8 strategies forward-tested on live data \| ATS Forward Test](index.md)
- [FAQ - ATS Forward Test](faq.md)
- [ATS Research Lab - Members](members.md)
- [Start Here - ATS Forward Test](start.md)
- [Terms of sale - ATS Forward Test](terms.md)
