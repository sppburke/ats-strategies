---
title: ATS forward test (atsforwardtest.com)
kind: forwardtest-overview
section: Forward test
url: https://atsforwardtest.com
fetched_at: '2026-12-10T16:04:00Z'
---

# ATS forward test

The author's simulated forward test of the ATS strategies on live market data, as published on [atsforwardtest.com](https://atsforwardtest.com) and saved on 2026-12-10: the members' table of every deployment (284 rows, 131 of them in profit, 192 strategy numbers), 81 strategy pages, 36 selection-model pages, and the members' research lab ([members.md](members.md)). The site rebuilds its numbers hourly; `ats forwardtest --har <file>` followed by `ats build` refreshes this copy.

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
| [Strategy 3 C](strategy/strategy-3-c.md) | NQ | Core | 92 | 508 | 39.4 % | 1.29 | $122,840 | −$28,350 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 136 | 361 | 46 % | 1.3 | $111,830 | −$37,890 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 137 | 225 | 45.3 % | 1.32 | $95,240 | −$49,140 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 138 | 120 | 46.7 % | 1.29 | $57,015 | −$38,510 | [open source](../strategies/strategy-9.md) |
| Strategy 43 | NQ | Core | 73 | 477 | 48.8 % | 1.15 | $53,700 | −$41,260 | [open source](../strategies/strategy-43.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 136 | 106 | 29.2 % | 1.42 | $51,925 | −$20,715 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 93](strategy/strategy-93.md) | NQ | Qualified | 68 | 37 | 51.4 % | 1.3 | $39,805 | −$74,080 | [open source](../strategies/strategy-93.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Core | 137 | 97 | 47.4 % | 1.49 | $35,200 | −$15,400 | [open source](../strategies/strategy-14.md) |
| [Strategy 115](strategy/strategy-115.md) | NQ | Core | 138 | 139 | 42.4 % | 1.3 | $33,705 | −$19,520 | [needs license key](../strategies/strategy-115.md) |
| Strategy 62 | NQ | Core | 74 | 811 | 49.9 % | 1.11 | $27,985 | −$15,025 | [open source](../strategies/strategy-62.md) |
| Strategy 132 — All Session | NQ | Core | 57 | 1066 | 51.9 % | 1.04 | $23,995 | −$71,280 | [needs license key](../strategies/strategy-132.md) |
| Strategy 3 E | NQ | Qualified | 18 | 161 | 42.9 % | 1.15 | $21,670 | −$26,580 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 42 A | NQ | Qualified | 136 | 43 | 67.4 % | 1.35 | $20,600 | −$18,550 | [open source](../strategies/strategy-42.md) |
| Strategy 13 | NQ | Core | 73 | 1634 | 36.5 % | 1.02 | $16,525 | −$72,580 | [open source](../strategies/strategy-13.md) |
| [Strategy 48](strategy/strategy-48.md) | NQ | Qualified | 65 | 31 | 19.4 % | 3.03 | $14,160 | −$3,120 | [open source](../strategies/strategy-48.md) |
| Strategy 251 | NQ | Core | 70 | 179 | 68.7 % | 1.19 | $14,105 | −$18,585 | [open source](../strategies/strategy-251.md) |
| Strategy 96 | NQ | Core | 36 | 131 | 38.2 % | 1.17 | $13,110 | −$18,540 | [open source](../strategies/strategy-96.md) |
| Strategy 40 | NQ | Core | 74 | 436 | 52.1 % | 1.04 | $12,835 | −$44,750 | [open source](../strategies/strategy-40.md) |
| Strategy 7 | NQ | Core | 74 | 294 | 38.1 % | 1.02 | $12,301 | −$108,369 | [open source](../strategies/strategy-7.md) |
| Strategy 105 | NQ | Core | 74 | 1309 | 64.4 % | 1.02 | $11,370 | −$47,655 | [open source](../strategies/strategy-105.md) |
| Strategy 210 A | NQ | Core | 70 | 223 | 33.2 % | 1.18 | $10,335 | −$13,695 | [needs license key](../strategies/strategy-210.md) |
| Strategy 210 C | NQ | Core | 70 | 212 | 33.5 % | 1.16 | $9,020 | −$18,635 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 134](strategy/strategy-134.md) | NQ | Qualified | 138 | 30 | 46.7 % | 1.49 | $8,455 | −$8,280 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 137 | 150 | 36.7 % | 1.37 | $7,210 | −$2,240 | [open source + needs license key](../strategies/strategy-5.md) |
| Strategy 26 | NQ | Qualified | 28 | 57 | 45.6 % | 1.07 | $6,385 | −$20,650 | [open source](../strategies/strategy-26.md) |

## Every strategy in the forward test

The members' table “Every Strategy in the Book”, best net result first. *Code in this archive* links each strategy number to its catalog page, which lists the files to install and says which of them need your license key.

| Strategy | Instrument | Stage | Days | Trades | Win | Profit factor | Net | $/day | Worst stretch | Code in this archive |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| Strategy 110 | NQ | Qualified | 22 | 284 | 49.3 % | 1.46 | $229,075 | $10,412 | −$108,760 | [none](../strategies/strategy-110.md) |
| Strategy 195 | Multi-asset | Core | 93 | 495 | 54.5 % | 1.22 | $192,605 | $2,071 | −$261,090 | [none](../strategies/strategy-195.md) |
| Strategy 188 | NQ | Core | 95 | 1067 | 41.7 % | 1.1 | $151,355 | $1,593 | −$235,785 | [none](../strategies/strategy-188.md) |
| [Strategy 3 C](strategy/strategy-3-c.md) | NQ | Core | 92 | 508 | 39.4 % | 1.29 | $122,840 | $1,335 | −$28,350 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 136 | 361 | 46 % | 1.3 | $111,830 | $822 | −$37,890 | [needs license key](../strategies/strategy-115.md) |
| Strategy 193 | NQ | Core | 95 | 672 | 61.3 % | 1.09 | $103,015 | $1,084 | −$209,745 | [none](../strategies/strategy-193.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 137 | 225 | 45.3 % | 1.32 | $95,240 | $695 | −$49,140 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 184](strategy/strategy-184.md) | NQ | Core | 86 | 134 | 53 % | 1.61 | $91,470 | $1,064 | −$27,145 | [none](../strategies/strategy-184.md) |
| Strategy 192 | Multi-asset | Core | 93 | 419 | 50.8 % | 1.1 | $77,340 | $832 | −$238,445 | [none](../strategies/strategy-192.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 138 | 120 | 46.7 % | 1.29 | $57,015 | $413 | −$38,510 | [open source](../strategies/strategy-9.md) |
| Strategy 43 | NQ | Core | 73 | 477 | 48.8 % | 1.15 | $53,700 | $736 | −$41,260 | [open source](../strategies/strategy-43.md) |
| Strategy 169 NQ | NQ | Core | 136 | 547 | 45.7 % | 1.1 | $52,785 | $388 | −$56,900 | [none](../strategies/strategy-169.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 136 | 106 | 29.2 % | 1.42 | $51,925 | $382 | −$20,715 | [needs license key](../strategies/strategy-134.md) |
| Strategy 198 | Multi-asset | Core | 94 | 165 | 52.1 % | 1.2 | $48,240 | $513 | −$88,220 | [none](../strategies/strategy-198.md) |
| [Strategy 182](strategy/strategy-182.md) | NQ | Core | 86 | 148 | 43.9 % | 1.44 | $48,020 | $558 | −$33,115 | [none](../strategies/strategy-182.md) |
| [Strategy 185](strategy/strategy-185.md) | NQ | Core | 87 | 87 | 49.4 % | 1.29 | $43,505 | $500 | −$33,850 | [none](../strategies/strategy-185.md) |
| [Strategy 93](strategy/strategy-93.md) | NQ | Qualified | 68 | 37 | 51.4 % | 1.3 | $39,805 | $585 | −$74,080 | [open source](../strategies/strategy-93.md) |
| [Strategy 16](strategy/strategy-16.md) | NQ | Qualified | 22 | 45 | 40 % | 1.69 | $36,285 | $1,649 | −$18,720 | [none](../strategies/strategy-16.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Core | 137 | 97 | 47.4 % | 1.49 | $35,200 | $257 | −$15,400 | [open source](../strategies/strategy-14.md) |
| [Strategy 115](strategy/strategy-115.md) | NQ | Core | 138 | 139 | 42.4 % | 1.3 | $33,705 | $244 | −$19,520 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 19](strategy/strategy-19.md) | NQ | Qualified | 22 | 75 | 45.3 % | 1.49 | $33,440 | $1,520 | −$13,630 | [none](../strategies/strategy-19.md) |
| Strategy 145 B | NQ | Core | 81 | 4061 | 96.1 % | 1.09 | $32,280 | $399 | −$19,915 | [none](../strategies/strategy-145.md) |
| Strategy 62 | NQ | Core | 74 | 811 | 49.9 % | 1.11 | $27,985 | $378 | −$15,025 | [open source](../strategies/strategy-62.md) |
| [Strategy 25](strategy/strategy-25.md) | NQ | Incubator | 28 | 16 | 43.8 % | 1.67 | $26,145 | $934 | −$18,495 | [open source](../strategies/strategy-25.md) |
| [Strategy 181](strategy/strategy-181.md) | NQ | Qualified | 87 | 30 | 53.3 % | 1.45 | $24,555 | $282 | −$20,950 | [none](../strategies/strategy-181.md) |
| [Strategy 159](strategy/strategy-159.md) | NQ | Incubator | 133 | 17 | 70.6 % | 4.28 | $24,225 | $182 | −$4,530 | [needs license key](../strategies/strategy-159.md) |
| Strategy 132 — All Session | NQ | Core | 57 | 1066 | 51.9 % | 1.04 | $23,995 | $421 | −$71,280 | [needs license key](../strategies/strategy-132.md) |
| [Strategy 245](strategy/strategy-245.md) | ES | Core | 80 | 94 | 56.4 % | 1.26 | $21,788 | $272 | −$22,250 | [none](../strategies/strategy-245.md) |
| Strategy 246 | ES | Core | 80 | 93 | 55.9 % | 1.26 | $21,713 | $271 | −$22,362 | [none](../strategies/strategy-246.md) |
| Strategy 3 E | NQ | Qualified | 18 | 161 | 42.9 % | 1.15 | $21,670 | $1,204 | −$26,580 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 42 A | NQ | Qualified | 136 | 43 | 67.4 % | 1.35 | $20,600 | $151 | −$18,550 | [open source](../strategies/strategy-42.md) |
| Strategy 175 | GC | Core | 102 | 333 | 44.1 % | 1.07 | $19,870 | $195 | −$37,030 | [none](../strategies/strategy-175.md) |
| [Strategy 279](strategy/strategy-279.md) | NQ | Core | 79 | 160 | 38.8 % | 1.94 | $18,040 | $228 | −$4,250 | [none](../strategies/strategy-279.md) |
| [Strategy 59](strategy/strategy-59.md) | NQ | Observe | 26 | 5 | 60 % | 11.98 | $17,670 | $680 | −$1,610 | [open source](../strategies/strategy-59.md) |
| Strategy 13 | NQ | Core | 73 | 1634 | 36.5 % | 1.02 | $16,525 | $226 | −$72,580 | [open source](../strategies/strategy-13.md) |
| [Strategy 48](strategy/strategy-48.md) | NQ | Qualified | 65 | 31 | 19.4 % | 3.03 | $14,160 | $218 | −$3,120 | [open source](../strategies/strategy-48.md) |
| Strategy 251 | NQ | Core | 70 | 179 | 68.7 % | 1.19 | $14,105 | $202 | −$18,585 | [open source](../strategies/strategy-251.md) |
| [Strategy 134 C](strategy/strategy-134-c.md) | NQ | Observe | 18 | 5 | 60 % | 4.89 | $13,550 | $753 | −$1,950 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 210 G](strategy/strategy-210-g.md) | NQ | Incubator | 9 | 33 | 48.5 % | 2.38 | $13,185 | $1,465 | −$4,785 | [needs license key](../strategies/strategy-210.md) |
| Strategy 96 | NQ | Core | 36 | 131 | 38.2 % | 1.17 | $13,110 | $364 | −$18,540 | [open source](../strategies/strategy-96.md) |
| [Strategy 244](strategy/strategy-244.md) | YM | Qualified | 60 | 43 | 51.2 % | 2.57 | $13,075 | $218 | −$2,315 | [none](../strategies/strategy-244.md) |
| Strategy 40 | NQ | Core | 74 | 436 | 52.1 % | 1.04 | $12,835 | $173 | −$44,750 | [open source](../strategies/strategy-40.md) |
| Strategy 7 | NQ | Core | 74 | 294 | 38.1 % | 1.02 | $12,301 | $166 | −$108,369 | [open source](../strategies/strategy-7.md) |
| [Strategy 4](strategy/strategy-4.md) | ES | Incubator | 129 | 15 | 33.3 % | 2.08 | $12,175 | $94 | −$4,550 | [needs license key](../strategies/strategy-4.md) |
| Auto Strategy 47 | NQ | Core | 136 | 96 | 53.1 % | 1.04 | $12,005 | $88 | −$82,255 | AutoStrategy series (not an ATS number) |
| Strategy 160 | NQ | Observe | 85 | 4 | 75 % | 4.9 | $11,940 | $140 | −$3,060 | [none](../strategies/strategy-160.md) |
| [Strategy 150](strategy/strategy-150.md) | MNQ | Core | 136 | 1411 | 5.6 % | 1.3 | $11,930 | $88 | −$4,219 | [none](../strategies/strategy-150.md) |
| Strategy 152 | MNQ | Core | 136 | 1388 | 5.7 % | 1.29 | $11,680 | $86 | −$3,440 | [none](../strategies/strategy-152.md) |
| Strategy 284 | GC | Core | 65 | 723 | 60.4 % | 1.02 | $11,380 | $175 | −$72,510 | [none](../strategies/strategy-284.md) |
| Strategy 105 | NQ | Core | 74 | 1309 | 64.4 % | 1.02 | $11,370 | $154 | −$47,655 | [open source](../strategies/strategy-105.md) |
| [Strategy 206](strategy/strategy-206.md) | NQ | Qualified | 80 | 55 | 50.9 % | 1.97 | $11,335 | $142 | −$2,715 | [none](../strategies/strategy-206.md) |
| [Strategy 98](strategy/strategy-98.md) | NQ | Qualified | 67 | 43 | 60.5 % | 1.39 | $10,920 | $163 | −$7,210 | [none](../strategies/strategy-98.md) |
| Strategy 147 | MNQ | Core | 136 | 1383 | 5.6 % | 1.27 | $10,792 | $79 | −$3,826 | [none](../strategies/strategy-147.md) |
| [Strategy 255](strategy/strategy-255.md) | NQ | Qualified | 21 | 41 | 56.1 % | 1.26 | $10,590 | $504 | −$13,730 | [none](../strategies/strategy-255.md) |
| [Strategy 247](strategy/strategy-247.md) | MNQ | Core | 80 | 89 | 64 % | 1.64 | $10,490 | $131 | −$5,038 | [none](../strategies/strategy-247.md) |
| Strategy 210 A | NQ | Core | 70 | 223 | 33.2 % | 1.18 | $10,335 | $148 | −$13,695 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 249](strategy/strategy-249.md) | NQ | Qualified | 70 | 32 | 28.1 % | 1.7 | $9,095 | $130 | −$5,865 | [none](../strategies/strategy-249.md) |
| Strategy 210 C | NQ | Core | 70 | 212 | 33.5 % | 1.16 | $9,020 | $129 | −$18,635 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 134](strategy/strategy-134.md) | NQ | Qualified | 138 | 30 | 46.7 % | 1.49 | $8,455 | $61 | −$8,280 | [needs license key](../strategies/strategy-134.md) |
| Strategy 194 | YM | Core | 95 | 313 | 60.1 % | 1.04 | $7,270 | $77 | −$35,500 | [none](../strategies/strategy-194.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 137 | 150 | 36.7 % | 1.37 | $7,210 | $53 | −$2,240 | [open source + needs license key](../strategies/strategy-5.md) |
| [Strategy 287](strategy/strategy-287.md) | CL | Qualified | 81 | 51 | 47.1 % | 1.53 | $7,040 | $87 | −$3,580 | [none](../strategies/strategy-287.md) |
| [Strategy 162](strategy/strategy-162.md) | NQ | Incubator | 127 | 18 | 66.7 % | 1.7 | $6,425 | $51 | −$8,430 | [none](../strategies/strategy-162.md) |
| Strategy 26 | NQ | Qualified | 28 | 57 | 45.6 % | 1.07 | $6,385 | $228 | −$20,650 | [open source](../strategies/strategy-26.md) |
| Strategy 204 5x | 6E | Core | 80 | 245 | 42.9 % | 1.08 | $6,200 | $78 | −$13,475 | [none](../strategies/strategy-204.md) |
| [Strategy 50](strategy/strategy-50.md) | NQ | Incubator | 24 | 28 | 67.9 % | 1.67 | $6,050 | $252 | −$3,745 | [open source](../strategies/strategy-50.md) |
| [Strategy 149](strategy/strategy-149.md) | YM | Qualified | 80 | 73 | 95.9 % | 4.97 | $5,615 | $70 | −$990 | [none](../strategies/strategy-149.md) |
| Strategy 229 | NQ | Core | 64 | 160 | 41.2 % | 1.1 | $5,410 | $85 | −$4,220 | [none](../strategies/strategy-229.md) |
| [Strategy 220](strategy/strategy-220.md) | Multi-asset | Incubator | 9 | 15 | 66.7 % | 3.15 | $5,380 | $598 | −$1,720 | [none](../strategies/strategy-220.md) |
| [Strategy 81](strategy/strategy-81.md) | NQ | Incubator | 63 | 21 | 71.4 % | 4.09 | $5,345 | $85 | −$805 | [open source](../strategies/strategy-81.md) |
| Strategy 178 C | NQ | Core | 57 | 223 | 43.9 % | 1.22 | $5,305 | $93 | −$1,710 | [none](../strategies/strategy-178.md) |
| [Strategy 210 F](strategy/strategy-210-f.md) | NQ | Incubator | 9 | 33 | 33.3 % | 1.35 | $4,560 | $507 | −$5,000 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 210 H](strategy/strategy-210-h.md) | NQ | Incubator | 9 | 26 | 38.5 % | 1.5 | $4,560 | $507 | −$4,185 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 99](strategy/strategy-99.md) | NQ | Incubator | 119 | 27 | 55.6 % | 1.49 | $4,560 | $38 | −$5,005 | [none](../strategies/strategy-99.md) |
| [Strategy 112 Stop Exit](strategy/strategy-112-stop-exit.md) | NQ | Incubator | 12 | 98 | 14.3 % | 1.26 | $4,360 | $363 | −$6,400 | [needs license key](../strategies/strategy-112.md) |
| Strategy 14 C | ES | Qualified | 18 | 68 | 42.6 % | 1.12 | $4,125 | $229 | −$10,988 | [open source](../strategies/strategy-14.md) |
| [Strategy 4 Enhanced](strategy/strategy-4-enhanced.md) | NQ | Incubator | 136 | 27 | 25.9 % | 1.97 | $4,055 | $30 | −$2,180 | [needs license key](../strategies/strategy-4.md) |
| Strategy 204 | 6E | Core | 88 | 250 | 43.6 % | 1.22 | $3,931 | $45 | −$2,438 | [none](../strategies/strategy-204.md) |
| Strategy 178 D | NQ | Core | 57 | 218 | 43.6 % | 1.16 | $3,870 | $68 | −$2,525 | [none](../strategies/strategy-178.md) |
| Strategy 85 | NQ | Qualified | 68 | 30 | 60 % | 1.04 | $3,525 | $52 | −$39,860 | [open source](../strategies/strategy-85.md) |
| Strategy 169 | 6E | Core | 99 | 272 | 43.4 % | 1.18 | $3,462 | $35 | −$2,506 | [none](../strategies/strategy-169.md) |
| Strategy 179 D | NQ | Core | 57 | 218 | 43.1 % | 1.14 | $3,455 | $61 | −$2,820 | [none](../strategies/strategy-179.md) |
| Strategy 29 | NQ | Qualified | 29 | 79 | 44.3 % | 1.03 | $3,455 | $119 | −$26,865 | [open source](../strategies/strategy-29.md) |
| Strategy 23 | NQ | Qualified | 72 | 51 | 41.2 % | 1.17 | $3,415 | $47 | −$5,115 | [open source](../strategies/strategy-23.md) |
| Strategy 39 | ES | Incubator | 137 | 25 | 32 % | 1.12 | $3,312 | $24 | −$9,688 | [open source](../strategies/strategy-39.md) |
| Strategy 256 | NQ | Observe | 9 | 4 | 50 % | 2.29 | $3,155 | $351 | −$2,445 | [none](../strategies/strategy-256.md) |
| Strategy 214 | MNQ | Core | 95 | 392 | 39.3 % | 1.05 | $3,153 | $33 | −$16,220 | [none](../strategies/strategy-214.md) |
| [Strategy 47 A](strategy/strategy-47-a.md) | CL | Qualified | 137 | 40 | 92.5 % | 4.04 | $3,040 | $22 | −$1,000 | [open source](../strategies/strategy-47.md) |
| Strategy 4455 | NQ | Core | 73 | 196 | 36.2 % | 1.12 | $3,020 | $41 | −$2,815 | [needs license key](../strategies/strategy-4455.md) |
| [Strategy 102](strategy/strategy-102.md) | NQ | Observe | 72 | 9 | 33.3 % | 2.09 | $2,690 | $37 | −$1,865 | [open source](../strategies/strategy-102.md) |
| Auto Strategy 47 Event Gate | NQ | Incubator | 22 | 21 | 52.4 % | 1.04 | $2,600 | $118 | −$26,890 | AutoStrategy series (not an ATS number) |
| [Strategy 158 — BTC](strategy/strategy-158-btc.md) | BTC | Observe | 135 | 7 | 57.1 % | 1.72 | $2,475 | $18 | −$2,075 | [none](../strategies/strategy-158.md) |
| Strategy 200 | ZN | Core | 95 | 315 | 59 % | 1.09 | $2,297 | $24 | −$7,047 | [none](../strategies/strategy-200.md) |
| [Strategy 16 v2](strategy/strategy-16-v2.md) | NQ | Incubator | 21 | 25 | 92 % | 4.83 | $1,895 | $90 | −$420 | [none](../strategies/strategy-16.md) |
| Strategy 183 | NQ | Core | 86 | 111 | 45 % | 1.02 | $1,805 | $21 | −$30,080 | [none](../strategies/strategy-183.md) |
| [Strategy 147 A](strategy/strategy-147-a.md) | MNQ | Qualified | 18 | 179 | 4.5 % | 1.35 | $1,780 | $99 | −$2,040 | [none](../strategies/strategy-147.md) |
| [Strategy 152 A](strategy/strategy-152-a.md) | MNQ | Qualified | 18 | 179 | 4.5 % | 1.35 | $1,777 | $99 | −$2,040 | [none](../strategies/strategy-152.md) |
| [Strategy 150 A](strategy/strategy-150-a.md) | MNQ | Qualified | 18 | 180 | 4.4 % | 1.34 | $1,749 | $97 | −$2,078 | [none](../strategies/strategy-150.md) |
| [Strategy 196](strategy/strategy-196.md) | MHG | Qualified | 91 | 55 | 69.1 % | 3.64 | $1,744 | $19 | −$416 | [none](../strategies/strategy-196.md) |
| Strategy 243 | NQ | Qualified | 70 | 43 | 34.9 % | 1.1 | $1,700 | $24 | −$5,270 | [none](../strategies/strategy-243.md) |
| Strategy 210 E | NQ | Qualified | 17 | 62 | 35.5 % | 1.09 | $1,680 | $99 | −$3,775 | [needs license key](../strategies/strategy-210.md) |
| Strategy 228 | NQ | Observe | 63 | 4 | 75 % | 15.45 | $1,445 | $23 | −$100 | [none](../strategies/strategy-228.md) |
| [Strategy 178 E](strategy/strategy-178-e.md) | NQ | Incubator | 9 | 40 | 47.5 % | 1.32 | $1,385 | $154 | −$945 | [none](../strategies/strategy-178.md) |
| Strategy 179 H | NQ | Observe | 4 | 21 | 52.4 % | 1.71 | $1,320 | $330 | −$860 | [none](../strategies/strategy-179.md) |
| Strategy 179 C | NQ | Core | 57 | 223 | 41.7 % | 1.05 | $1,135 | $20 | −$2,465 | [none](../strategies/strategy-179.md) |
| Strategy 180 H | NQ | Observe | 4 | 22 | 50 % | 1.46 | $1,045 | $261 | −$630 | [none](../strategies/strategy-180.md) |
| Strategy 271 | NQ | Observe | 3 | 1 | 100 % | 999 | $1,020 | $340 | $0 | [none](../strategies/strategy-271.md) |
| [Strategy 242](strategy/strategy-242.md) | MYM | Qualified | 63 | 42 | 59.5 % | 1.78 | $885 | $14 | −$442 | [none](../strategies/strategy-242.md) |
| Strategy 178 A | NQ | Core | 57 | 216 | 41.2 % | 1.03 | $780 | $14 | −$7,955 | [none](../strategies/strategy-178.md) |
| Strategy 65 | NQ | Qualified | 28 | 103 | 95.1 % | 1.08 | $750 | $27 | −$6,920 | [open source](../strategies/strategy-65.md) |
| Strategy 180 G | NQ | Observe | 4 | 23 | 43.5 % | 1.3 | $715 | $179 | −$1,235 | [none](../strategies/strategy-180.md) |
| Strategy 84 F | NQ | Observe | 15 | 3 | 33.3 % | 1.43 | $685 | $46 | −$1,610 | [open source](../strategies/strategy-84.md) |
| Strategy 179 F | NQ | Observe | 4 | 17 | 41.2 % | 1.42 | $635 | $159 | −$1,255 | [none](../strategies/strategy-179.md) |
| Strategy 276 | NQ | Incubator | 8 | 98 | 33.7 % | 1.02 | $520 | $65 | −$8,360 | [none](../strategies/strategy-276.md) |
| Strategy 130 | NQ | Core | 136 | 104 | 35.6 % | 1.03 | $515 | $4 | −$5,110 | [needs license key](../strategies/strategy-130.md) |
| Strategy 178 G | NQ | Observe | 4 | 12 | 41.7 % | 1.47 | $510 | $128 | −$615 | [none](../strategies/strategy-178.md) |
| [Strategy 228 A](strategy/strategy-228-a.md) | NQ | Incubator | 63 | 11 | 54.5 % | 1.5 | $510 | $8 | −$725 | [none](../strategies/strategy-228.md) |
| Strategy 237 | MNQ | Core | 64 | 97 | 46.4 % | 1.03 | $418 | $7 | −$6,815 | [none](../strategies/strategy-237.md) |
| Strategy 180 F | NQ | Observe | 4 | 13 | 30.8 % | 1.41 | $400 | $100 | −$625 | [none](../strategies/strategy-180.md) |
| Strategy 169 A | 6E | Observe | 9 | 4 | 75 % | 2.19 | $356 | $40 | −$300 | [none](../strategies/strategy-169.md) |
| Strategy 178 H | NQ | Observe | 4 | 23 | 43.5 % | 1.13 | $320 | $80 | −$985 | [none](../strategies/strategy-178.md) |
| [Strategy 253](strategy/strategy-253.md) | MNQ | Observe | 9 | 6 | 50 % | 1.49 | $318 | $35 | −$275 | [open source](../strategies/strategy-253.md) |
| Strategy 78 D | NQ | Incubator | 17 | 29 | 96.6 % | 1.23 | $165 | $10 | −$705 | [open source](../strategies/strategy-78.md) |
| Strategy 78 A | NQ | Core | 135 | 110 | 96.4 % | 1.06 | $160 | $1 | −$1,585 | [open source](../strategies/strategy-78.md) |
| Strategy 133 B | NQ | Incubator | 64 | 17 | 52.9 % | 1.08 | $135 | $2 | −$845 | [needs license key](../strategies/strategy-133.md) |
| Strategy 167 | NQ | Incubator | 134 | 26 | 96.2 % | 1.26 | $130 | $1 | −$505 | [none](../strategies/strategy-167.md) |
| Strategy 292 | NQ | Observe | 2 | 6 | 16.7 % | 1.07 | $95 | $48 | −$1,340 | [none](../strategies/strategy-292.md) |
| Strategy 179 G | NQ | Observe | 4 | 17 | 35.3 % | 1.04 | $70 | $18 | −$775 | [none](../strategies/strategy-179.md) |
| Strategy 163 Event Gate | NQ | Observe | 18 | 2 | 100 % | 999 | $50 | $3 | $0 | [none](../strategies/strategy-163.md) |
| Strategy 47 B Event Gate | RTY | Observe | 29 | 2 | 50 % | 10 | $45 | $2 | −$5 | [open source](../strategies/strategy-47.md) |
| Strategy 236 | MYM | Qualified | 64 | 40 | 47.5 % | 1.03 | $20 | $0 | −$243 | [none](../strategies/strategy-236.md) |
| Strategy 4 C | NQ | Observe | 17 | 9 | 33.3 % | 1 | −$5 | −$0 | −$420 | [needs license key](../strategies/strategy-4.md) |
| Strategy 5 B | NQ | Qualified | 17 | 45 | 33.3 % | 0.99 | −$35 | −$2 | −$1,410 | [open source + needs license key](../strategies/strategy-5.md) |
| Auto Strategy 114 | NQ | Qualified | 22 | 36 | 47.2 % | 1 | −$50 | −$2 | −$5,730 | AutoStrategy series (not an ATS number) |
| Strategy 239 | M2K | Qualified | 64 | 41 | 43.9 % | 0.87 | −$53 | −$1 | −$234 | [none](../strategies/strategy-239.md) |
| Strategy 241 | MES | Qualified | 63 | 51 | 51 % | 1 | −$55 | −$1 | −$10,516 | [none](../strategies/strategy-241.md) |
| Strategy 180 C | NQ | Core | 57 | 219 | 40.2 % | 1 | −$90 | −$2 | −$3,490 | [none](../strategies/strategy-180.md) |
| Strategy 78c Event Gate | NQ | Observe | 14 | 2 | 0 % | 0 | −$120 | −$9 | −$120 | [open source](../strategies/strategy-78.md) |
| Strategy 87 | NQ | Incubator | 73 | 16 | 50 % | 0.96 | −$125 | −$2 | −$1,085 | [open source](../strategies/strategy-87.md) |
| Strategy 228 C | NQ | Observe | 39 | 1 | 0 % | 0 | −$130 | −$3 | −$130 | [none](../strategies/strategy-228.md) |
| Strategy 179 E | NQ | Incubator | 9 | 40 | 40 % | 0.97 | −$140 | −$16 | −$1,080 | [none](../strategies/strategy-179.md) |
| Strategy 242 A | MYM | Incubator | 17 | 11 | 45.5 % | 0.58 | −$156 | −$9 | −$322 | [none](../strategies/strategy-242.md) |
| Strategy 233 A | M2K | Observe | 17 | 7 | 85.7 % | 0.86 | −$210 | −$12 | −$1,476 | [none](../strategies/strategy-233.md) |
| Strategy 109 | NQ | Observe | 3 | 2 | 0 % | 0 | −$220 | −$73 | −$220 | [none](../strategies/strategy-109.md) |
| Auto Strategy 111 | NQ | Incubator | 19 | 10 | 30 % | 0.94 | −$280 | −$15 | −$3,660 | AutoStrategy series (not an ATS number) |
| Strategy 156 ESFix | NQ | Core | 81 | 548 | 95.4 % | 0.99 | −$285 | −$4 | −$7,205 | [none](../strategies/strategy-156.md) |
| Strategy 238 | MES | Qualified | 64 | 41 | 36.6 % | 0.68 | −$412 | −$6 | −$768 | [none](../strategies/strategy-238.md) |
| Strategy 47 B | RTY | Incubator | 128 | 14 | 71.4 % | 0.55 | −$450 | −$4 | −$700 | [open source](../strategies/strategy-47.md) |
| Strategy 288 | RTY | Qualified | 86 | 66 | 56.1 % | 0.98 | −$460 | −$5 | −$7,850 | [none](../strategies/strategy-288.md) |
| Strategy 263 | NQ | Observe | 1 | 2 | 0 % | 0 | −$530 | −$530 | −$530 | [none](../strategies/strategy-263.md) |
| Strategy 235 | MES | Qualified | 64 | 40 | 37.5 % | 0.6 | −$582 | −$9 | −$582 | [none](../strategies/strategy-235.md) |
| Strategy 178 F | NQ | Observe | 4 | 19 | 31.6 % | 0.75 | −$600 | −$150 | −$1,600 | [none](../strategies/strategy-178.md) |
| Strategy 254 | MNQ | Incubator | 14 | 175 | 45.7 % | 0.86 | −$618 | −$44 | −$860 | [none](../strategies/strategy-254.md) |
| Strategy 252 | MNQ | Observe | 11 | 7 | 57.1 % | 0.41 | −$650 | −$59 | −$990 | [open source](../strategies/strategy-252.md) |
| Strategy 263 5x | NQ | Observe | 1 | 2 | 0 % | 0 | −$665 | −$665 | −$665 | [none](../strategies/strategy-263.md) |
| Strategy 61 | NQ | Incubator | 64 | 15 | 46.7 % | 0.93 | −$685 | −$11 | −$8,570 | [open source](../strategies/strategy-61.md) |
| Strategy 250 | MNQ | Core | 70 | 144 | 36.8 % | 0.88 | −$694 | −$10 | −$1,484 | [none](../strategies/strategy-250.md) |
| Strategy 233 | M2K | Core | 65 | 96 | 55.2 % | 0.93 | −$758 | −$12 | −$2,662 | [none](../strategies/strategy-233.md) |
| Strategy 234 | MNQ | Qualified | 64 | 40 | 47.5 % | 0.71 | −$805 | −$13 | −$1,744 | [none](../strategies/strategy-234.md) |
| Strategy 223 | Multi-asset | Incubator | 93 | 11 | 36.4 % | 0.88 | −$810 | −$9 | −$5,560 | [none](../strategies/strategy-223.md) |
| Strategy 232 | MES | Qualified | 65 | 39 | 43.6 % | 0.8 | −$872 | −$13 | −$1,666 | [none](../strategies/strategy-232.md) |
| Strategy 272 | MNQ | Observe | 4 | 1 | 0 % | 0 | −$899 | −$225 | −$899 | [none](../strategies/strategy-272.md) |
| Strategy 267 | NQ | Observe | 8 | 9 | 0 % | 0 | −$1,010 | −$126 | −$1,010 | [none](../strategies/strategy-267.md) |
| Strategy 290 A | NQ | Observe | 2 | 2 | 0 % | 0 | −$1,015 | −$508 | −$1,015 | [none](../strategies/strategy-290.md) |
| Strategy 179 A | NQ | Core | 57 | 213 | 39.4 % | 0.96 | −$1,020 | −$18 | −$7,645 | [none](../strategies/strategy-179.md) |
| Strategy 290 B | NQ | Observe | 2 | 2 | 0 % | 0 | −$1,040 | −$520 | −$1,040 | [none](../strategies/strategy-290.md) |
| Strategy 291 B | NQ | Observe | 2 | 1 | 0 % | 0 | −$1,110 | −$555 | −$1,110 | [none](../strategies/strategy-291.md) |
| Strategy 218 | MCL | Core | 89 | 355 | 40 % | 0.9 | −$1,160 | −$13 | −$2,008 | [none](../strategies/strategy-218.md) |
| Strategy 210 J | NQ | Observe | 4 | 20 | 30 % | 0.8 | −$1,295 | −$324 | −$2,765 | [needs license key](../strategies/strategy-210.md) |
| Strategy 180 E | NQ | Observe | 4 | 24 | 25 % | 0.58 | −$1,300 | −$325 | −$1,405 | [none](../strategies/strategy-180.md) |
| Strategy 210 I | NQ | Observe | 4 | 22 | 27.3 % | 0.82 | −$1,300 | −$325 | −$2,965 | [needs license key](../strategies/strategy-210.md) |
| Strategy 240 | MNQ | Qualified | 63 | 42 | 45.2 % | 0.79 | −$1,322 | −$21 | −$2,856 | [none](../strategies/strategy-240.md) |
| Strategy 290 C | NQ | Observe | 2 | 3 | 33.3 % | 0.39 | −$1,335 | −$668 | −$1,740 | [none](../strategies/strategy-290.md) |
| Strategy 100 | NQ | Qualified | 21 | 103 | 37.9 % | 0.93 | −$1,345 | −$64 | −$9,135 | [open source](../strategies/strategy-100.md) |
| Strategy 180 D | NQ | Core | 57 | 216 | 38.9 % | 0.95 | −$1,375 | −$24 | −$3,640 | [none](../strategies/strategy-180.md) |
| Strategy 14 D | MES | Incubator | 10 | 14 | 14.3 % | 0.16 | −$1,516 | −$152 | −$1,516 | [open source](../strategies/strategy-14.md) |
| Strategy 207 | NQ | Core | 78 | 127 | 15 % | 0.91 | −$1,595 | −$20 | −$3,670 | [none](../strategies/strategy-207.md) |
| Auto Strategy 88 | NQ | Observe | 21 | 3 | 66.7 % | 0.54 | −$1,620 | −$77 | −$3,485 | AutoStrategy series (not an ATS number) |
| Strategy 132 Profit Target | NQ | Core | 70 | 311 | 74.6 % | 0.97 | −$1,620 | −$23 | −$7,520 | [needs license key](../strategies/strategy-132.md) |
| Strategy 179 B | NQ | Core | 57 | 215 | 37.2 % | 0.94 | −$1,640 | −$29 | −$2,925 | [none](../strategies/strategy-179.md) |
| Strategy 232 A | MES | Incubator | 18 | 11 | 45.5 % | 0.26 | −$1,648 | −$92 | −$1,648 | [none](../strategies/strategy-232.md) |
| Strategy 230 | MNQ | Qualified | 65 | 39 | 38.5 % | 0.84 | −$1,794 | −$28 | −$3,122 | [none](../strategies/strategy-230.md) |
| Strategy 143 | NQ | Core | 138 | 499 | 58.1 % | 0.98 | −$1,880 | −$14 | −$14,460 | [none](../strategies/strategy-143.md) |
| Strategy 95 | NQ | Qualified | 73 | 41 | 56.1 % | 0.99 | −$1,955 | −$27 | −$56,565 | [open source](../strategies/strategy-95.md) |
| Strategy 91 | NQ | Observe | 4 | 19 | 0 % | 0 | −$1,980 | −$495 | −$1,980 | [open source](../strategies/strategy-91.md) |
| Strategy 257 | NQ | Observe | 8 | 7 | 42.9 % | 0.74 | −$2,115 | −$264 | −$8,255 | [none](../strategies/strategy-257.md) |
| Strategy 121 A | NQ | Core | 137 | 188 | 16.5 % | 0.91 | −$2,205 | −$16 | −$5,435 | [needs license key](../strategies/strategy-121.md) |
| Strategy 289 | ZB | Qualified | 85 | 36 | 50 % | 0.78 | −$2,219 | −$26 | −$6,344 | [none](../strategies/strategy-289.md) |
| Strategy 38 | NQ | Qualified | 28 | 33 | 6.1 % | 0.7 | −$2,420 | −$86 | −$5,405 | [open source](../strategies/strategy-38.md) |
| Strategy 130 Stop Exit | NQ | Incubator | 11 | 16 | 12.5 % | 0.22 | −$2,435 | −$221 | −$2,435 | [needs license key](../strategies/strategy-130.md) |
| Strategy 42 B | ES | Qualified | 137 | 69 | 52.2 % | 0.96 | −$2,475 | −$18 | −$18,125 | [open source](../strategies/strategy-42.md) |
| Strategy 278 | NQ | Core | 79 | 168 | 38.1 % | 0.88 | −$2,510 | −$32 | −$4,595 | [none](../strategies/strategy-278.md) |
| Strategy 106 B | MHG | Core | 138 | 913 | 37.9 % | 0.92 | −$2,560 | −$19 | −$3,594 | [open source](../strategies/strategy-106.md) |
| Strategy 269 | NQ | Incubator | 9 | 29 | 3.4 % | 0.23 | −$2,580 | −$287 | −$2,580 | [none](../strategies/strategy-269.md) |
| Strategy 37 | NQ | Qualified | 28 | 34 | 5.9 % | 0.67 | −$2,755 | −$98 | −$5,690 | [open source](../strategies/strategy-37.md) |
| Strategy 258 | ES | Incubator | 8 | 26 | 23.1 % | 0.42 | −$2,762 | −$345 | −$2,762 | [none](../strategies/strategy-258.md) |
| Strategy 208 | NQ | Qualified | 70 | 34 | 26.5 % | 0.71 | −$2,770 | −$40 | −$5,015 | [none](../strategies/strategy-208.md) |
| Strategy 178 B | NQ | Core | 57 | 211 | 36 % | 0.89 | −$2,925 | −$51 | −$4,480 | [none](../strategies/strategy-178.md) |
| Strategy 159 Event Gate | Multi-asset | Observe | 70 | 7 | 42.9 % | 0.57 | −$3,015 | −$43 | −$4,505 | [needs license key](../strategies/strategy-159.md) |
| Strategy 229 A | NQ | Core | 63 | 153 | 38.6 % | 0.93 | −$3,125 | −$50 | −$14,245 | [none](../strategies/strategy-229.md) |
| Strategy 14 A | GC | Qualified | 137 | 44 | 45.5 % | 0.95 | −$3,450 | −$25 | −$23,690 | [open source](../strategies/strategy-14.md) |
| Strategy 231 | MNQ | Qualified | 65 | 39 | 33.3 % | 0.71 | −$3,682 | −$57 | −$3,794 | [none](../strategies/strategy-231.md) |
| Strategy 210 D | NQ | Qualified | 17 | 55 | 29.1 % | 0.76 | −$3,820 | −$225 | −$6,345 | [needs license key](../strategies/strategy-210.md) |
| Strategy 224 | NQ | Observe | 64 | 5 | 40 % | 0.46 | −$3,945 | −$62 | −$7,260 | [none](../strategies/strategy-224.md) |
| Strategy 270 | NQ | Observe | 9 | 5 | 40 % | 0.53 | −$4,040 | −$449 | −$4,510 | [none](../strategies/strategy-270.md) |
| Strategy 82 Tp | NQ | Observe | 2 | 1 | 0 % | 0 | −$4,140 | −$2,070 | −$4,140 | [open source](../strategies/strategy-82.md) |
| Strategy 157 | NQ | Qualified | 135 | 47 | 23.4 % | 0.77 | −$4,235 | −$31 | −$8,960 | [none](../strategies/strategy-157.md) |
| Strategy 51 | NQ | Incubator | 21 | 13 | 30.8 % | 0.55 | −$4,315 | −$205 | −$7,250 | [open source](../strategies/strategy-51.md) |
| Strategy 180 A | NQ | Core | 57 | 219 | 35.6 % | 0.83 | −$4,795 | −$84 | −$8,225 | [none](../strategies/strategy-180.md) |
| Strategy 180 B | NQ | Core | 57 | 215 | 34.9 % | 0.82 | −$4,920 | −$86 | −$5,035 | [none](../strategies/strategy-180.md) |
| Strategy 161 | MNQ | Core | 136 | 8354 | 57.5 % | 0.97 | −$5,079 | −$37 | −$6,546 | [none](../strategies/strategy-161.md) |
| Strategy 170 | NQ | Incubator | 135 | 20 | 55 % | 0.51 | −$5,090 | −$38 | −$8,990 | [none](../strategies/strategy-170.md) |
| Strategy 0 B | NQ | Core | 137 | 922 | 73.4 % | 0.93 | −$5,365 | −$39 | −$6,690 | [open source](../strategies/strategy-0.md) |
| Strategy 36 | NQ | Incubator | 25 | 17 | 47.1 % | 0.87 | −$5,445 | −$218 | −$23,195 | [open source](../strategies/strategy-36.md) |
| Strategy 130 All Session Stop Exit | NQ | Incubator | 12 | 125 | 28 % | 0.73 | −$5,875 | −$490 | −$9,015 | [needs license key](../strategies/strategy-130.md) |
| Strategy 71 | NQ | Qualified | 25 | 376 | 91.8 % | 0.72 | −$5,955 | −$238 | −$7,150 | [open source](../strategies/strategy-71.md) |
| Strategy 229 C | NQ | Core | 63 | 148 | 37.8 % | 0.86 | −$6,310 | −$100 | −$14,080 | [none](../strategies/strategy-229.md) |
| Strategy 141 | NQ | Core | 138 | 496 | 56.2 % | 0.96 | −$6,455 | −$47 | −$31,945 | [none](../strategies/strategy-141.md) |
| Strategy 5 A | NQ | Core | 137 | 104 | 34.6 % | 0.96 | −$6,505 | −$47 | −$39,150 | [open source + needs license key](../strategies/strategy-5.md) |
| Strategy 210 B | NQ | Core | 67 | 202 | 30.7 % | 0.88 | −$6,585 | −$98 | −$19,670 | [needs license key](../strategies/strategy-210.md) |
| Auto Strategy 107 | NQ | Incubator | 21 | 26 | 26.9 % | 0.73 | −$6,750 | −$321 | −$16,000 | AutoStrategy series (not an ATS number) |
| Strategy 30 | NQ | Incubator | 28 | 21 | 38.1 % | 0.86 | −$6,885 | −$246 | −$32,555 | [open source](../strategies/strategy-30.md) |
| Strategy 211 | NQ | Qualified | 67 | 41 | 24.4 % | 0.88 | −$7,280 | −$109 | −$17,995 | [none](../strategies/strategy-211.md) |
| Strategy 2 Enhanced | NQ | Core | 112 | 2320 | 38.6 % | 0.99 | −$7,355 | −$66 | −$65,855 | [open source + needs license key](../strategies/strategy-2.md) |
| Strategy 4 B | ES | Observe | 49 | 7 | 57.1 % | 0.4 | −$7,612 | −$155 | −$10,788 | [needs license key](../strategies/strategy-4.md) |
| Strategy 28 | NQ | Qualified | 28 | 32 | 31.2 % | 0.78 | −$7,885 | −$282 | −$22,730 | [open source](../strategies/strategy-28.md) |
| Strategy 285 | MHG | Core | 80 | 487 | 33.9 % | 0.69 | −$8,686 | −$109 | −$10,958 | [none](../strategies/strategy-285.md) |
| Strategy 266 | NQ | Incubator | 9 | 28 | 35.7 % | 0.82 | −$8,770 | −$974 | −$28,855 | [none](../strategies/strategy-266.md) |
| Strategy 212 | NQ | Incubator | 64 | 28 | 32.1 % | 0.48 | −$8,940 | −$140 | −$12,980 | [none](../strategies/strategy-212.md) |
| Strategy 174 | RTY | Core | 102 | 353 | 44.2 % | 0.87 | −$9,065 | −$89 | −$11,175 | [none](../strategies/strategy-174.md) |
| Strategy 17 | NQ | Observe | 5 | 1 | 0 % | 0 | −$9,185 | −$1,837 | −$9,185 | [none](../strategies/strategy-17.md) |
| Strategy 144 | MNQ | Core | 136 | 5673 | 59.2 % | 0.92 | −$9,254 | −$68 | −$10,836 | [none](../strategies/strategy-144.md) |
| Strategy 9 A | NQ | Qualified | 18 | 63 | 38.1 % | 0.9 | −$9,275 | −$515 | −$44,835 | [open source](../strategies/strategy-9.md) |
| Strategy 151 | NQ | Qualified | 16 | 63 | 41.3 % | 0.88 | −$9,860 | −$616 | −$37,370 | [none](../strategies/strategy-151.md) |
| Strategy 1 | GC | Qualified | 137 | 70 | 50 % | 0.89 | −$10,180 | −$74 | −$41,310 | [open source + needs license key](../strategies/strategy-1.md) |
| Strategy 78 C2 | NQ | Observe | 123 | 8 | 50 % | 0.31 | −$10,400 | −$85 | −$12,900 | [open source](../strategies/strategy-78.md) |
| Strategy 108 v2 B | NQ | Core | 137 | 1251 | 3.1 % | 0.93 | −$10,975 | −$80 | −$39,870 | [open source](../strategies/strategy-108.md) |
| Strategy 64 A | NQ | Core | 51 | 834 | 43.2 % | 0.97 | −$11,060 | −$217 | −$31,155 | [open source](../strategies/strategy-64.md) |
| Strategy 275 | NQ | Incubator | 9 | 149 | 61.1 % | 0.88 | −$11,130 | −$1,237 | −$19,840 | [none](../strategies/strategy-275.md) |
| Strategy 260 | NQ | Incubator | 9 | 271 | 79.7 % | 0.67 | −$11,220 | −$1,247 | −$12,375 | [none](../strategies/strategy-260.md) |
| Strategy 82 Short | NQ | Qualified | 135 | 33 | 54.5 % | 0.83 | −$12,395 | −$92 | −$32,765 | [open source](../strategies/strategy-82.md) |
| Strategy 193 Event Gate | NQ | Qualified | 22 | 159 | 61 % | 0.96 | −$12,485 | −$568 | −$117,825 | [none](../strategies/strategy-193.md) |
| Strategy 3 A | NQ | Core | 138 | 473 | 37.2 % | 0.98 | −$13,125 | −$95 | −$62,340 | [open source + needs license key](../strategies/strategy-3.md) |
| Strategy 176 | CL | Core | 102 | 384 | 42.2 % | 0.89 | −$13,500 | −$132 | −$17,750 | [none](../strategies/strategy-176.md) |
| Strategy 108 v2 A Stop Exit | NQ | Incubator | 11 | 141 | 0.7 % | 0.02 | −$14,485 | −$1,317 | −$14,485 | [open source](../strategies/strategy-108.md) |
| Strategy 142 | NQ | Core | 138 | 710 | 56.8 % | 0.95 | −$16,050 | −$116 | −$48,220 | [none](../strategies/strategy-142.md) |
| Strategy 108 v2 A | NQ | Core | 137 | 1021 | 2.5 % | 0.91 | −$16,315 | −$119 | −$68,005 | [open source](../strategies/strategy-108.md) |
| Strategy 197 | MHG | Core | 95 | 664 | 53.9 % | 0.8 | −$16,496 | −$174 | −$26,058 | [none](../strategies/strategy-197.md) |
| Strategy 52 | NQ | Core | 74 | 829 | 28.5 % | 0.92 | −$16,590 | −$224 | −$48,445 | [open source](../strategies/strategy-52.md) |
| Strategy 191 | ES | Core | 95 | 349 | 62.2 % | 0.95 | −$16,738 | −$176 | −$91,212 | [none](../strategies/strategy-191.md) |
| Strategy 261 | NQ | Incubator | 9 | 406 | 71.7 % | 0.62 | −$17,410 | −$1,934 | −$23,240 | [none](../strategies/strategy-261.md) |
| Strategy 83 A | NQ | Qualified | 22 | 67 | 29.9 % | 0.46 | −$17,905 | −$814 | −$17,905 | [open source](../strategies/strategy-83.md) |
| Strategy 45 | NQ | Observe | 18 | 4 | 25 % | 0.15 | −$19,395 | −$1,078 | −$19,395 | [open source](../strategies/strategy-45.md) |
| Strategy 82 Long | NQ | Incubator | 133 | 20 | 40 % | 0.22 | −$20,685 | −$156 | −$20,685 | [open source](../strategies/strategy-82.md) |
| Strategy 44 | NQ | Qualified | 136 | 46 | 41.3 % | 0.74 | −$21,410 | −$157 | −$36,275 | [open source](../strategies/strategy-44.md) |
| Strategy 56 | NQ | Core | 73 | 279 | 45.2 % | 0.92 | −$21,710 | −$297 | −$43,260 | [open source](../strategies/strategy-56.md) |
| Strategy 229 B | NQ | Core | 63 | 121 | 33.1 % | 0.71 | −$21,785 | −$346 | −$24,140 | [none](../strategies/strategy-229.md) |
| Strategy 97 | NQ | Core | 73 | 232 | 48.7 % | 0.9 | −$23,515 | −$322 | −$50,095 | [none](../strategies/strategy-97.md) |
| Strategy 130 — All Session | NQ | Core | 136 | 1030 | 33 % | 0.88 | −$23,710 | −$174 | −$29,265 | [needs license key](../strategies/strategy-130.md) |
| Strategy 259 | NQ | Incubator | 9 | 1140 | 60.2 % | 0.74 | −$24,260 | −$2,696 | −$24,420 | [none](../strategies/strategy-259.md) |
| Strategy 31 | NQ | Core | 74 | 1044 | 35.5 % | 0.95 | −$24,765 | −$335 | −$59,450 | [open source](../strategies/strategy-31.md) |
| Strategy 108 v2 B Stop Exit | NQ | Incubator | 12 | 320 | 1.2 % | 0.21 | −$26,340 | −$2,195 | −$26,340 | [open source](../strategies/strategy-108.md) |
| Auto Strategy 76 | NQ | Qualified | 22 | 81 | 45.7 % | 0.82 | −$28,305 | −$1,287 | −$36,480 | AutoStrategy series (not an ATS number) |
| Strategy 57 | NQ | Qualified | 73 | 46 | 45.7 % | 0.45 | −$30,495 | −$418 | −$31,520 | [open source](../strategies/strategy-57.md) |
| Strategy 94 | NQ | Core | 138 | 2026 | 90.8 % | 0.89 | −$31,220 | −$226 | −$42,320 | [open source](../strategies/strategy-94.md) |
| Strategy 6 A | NQ | Core | 138 | 376 | 9.8 % | 0.84 | −$31,980 | −$232 | −$48,820 | [open source](../strategies/strategy-6.md) |
| Auto Strategy 113 | NQ | Qualified | 22 | 159 | 49.1 % | 0.8 | −$32,370 | −$1,471 | −$75,415 | AutoStrategy series (not an ATS number) |
| Strategy 169 SI | SI | Core | 99 | 362 | 44.5 % | 0.91 | −$33,875 | −$342 | −$75,150 | [none](../strategies/strategy-169.md) |
| Strategy 265 | NQ | Incubator | 9 | 14 | 28.6 % | 0.38 | −$36,235 | −$4,026 | −$43,385 | [none](../strategies/strategy-265.md) |
| Strategy 90 V3 | NQ | Core | 135 | 84 | 42.9 % | 0.68 | −$46,235 | −$342 | −$72,275 | [open source](../strategies/strategy-90.md) |
| Strategy 74 | NQ | Incubator | 28 | 21 | 47.6 % | 0.47 | −$47,070 | −$1,681 | −$76,860 | [open source](../strategies/strategy-74.md) |
| Strategy 281 | NQ | Core | 57 | 2007 | 49.3 % | 0.94 | −$47,370 | −$831 | −$107,085 | [none](../strategies/strategy-281.md) |
| Strategy 186 | NQ | Qualified | 87 | 67 | 37.3 % | 0.71 | −$48,690 | −$560 | −$50,245 | [none](../strategies/strategy-186.md) |
| Strategy 89 | GC | Core | 138 | 4487 | 61.4 % | 0.96 | −$48,850 | −$354 | −$80,280 | [open source](../strategies/strategy-89.md) |
| Strategy 53 | NQ | Core | 74 | 1481 | 29.8 % | 0.89 | −$50,475 | −$682 | −$51,850 | [open source](../strategies/strategy-53.md) |
| Strategy 6 B | NQ | Core | 138 | 571 | 11.7 % | 0.8 | −$51,475 | −$373 | −$69,705 | [open source](../strategies/strategy-6.md) |
| Strategy 24 | NQ | Incubator | 29 | 28 | 42.9 % | 0.46 | −$53,070 | −$1,830 | −$53,070 | [open source](../strategies/strategy-24.md) |
| Strategy 54 B | NQ | Core | 74 | 934 | 26.3 % | 0.83 | −$54,600 | −$738 | −$57,210 | [open source](../strategies/strategy-54.md) |
| Auto Strategy 47 B | NQ | Qualified | 65 | 33 | 45.5 % | 0.52 | −$54,680 | −$841 | −$92,970 | AutoStrategy series (not an ATS number) |
| Strategy 159 No Window | NQ | Incubator | 56 | 12 | 33.3 % | 0.14 | −$60,035 | −$1,072 | −$63,115 | [needs license key](../strategies/strategy-159.md) |
| Strategy 277 | NQ | Qualified | 29 | 1879 | 62.6 % | 0.91 | −$70,465 | −$2,430 | −$78,470 | [none](../strategies/strategy-277.md) |
| Strategy 8 | NQ | Core | 73 | 290 | 55.2 % | 0.78 | −$71,825 | −$984 | −$100,230 | [open source](../strategies/strategy-8.md) |
| Strategy 33 | NQ | Incubator | 28 | 19 | 36.8 % | 0.13 | −$74,360 | −$2,656 | −$77,830 | [open source](../strategies/strategy-33.md) |
| Strategy 146 ESFix | NQ | Core | 81 | 7485 | 93.1 % | 0.9 | −$75,670 | −$934 | −$99,690 | [none](../strategies/strategy-146.md) |

Every column of every row: [book.csv](book.csv).

## Strategies with a page of their own

The site has a page only for the strategies on its front page. Best net result first; every measure of every page: [strategies.csv](strategies.csv).

| Strategy | Instrument | Stage | Days | Trades | Net | Profit factor | Win rate | Worst stretch | Last 15 days | Code in this archive |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| [Strategy 188](strategy/strategy-188.md) | NQ | Core | 71 | 743 | $353,380 | 1.44 | 43 % | −$149,340 | $116,285 | [none](../strategies/strategy-188.md) |
| [Strategy 195](strategy/strategy-195.md) | Multi-asset | Core | 69 | 314 | $324,890 | 1.72 | 60 % | −$106,120 | $324,365 | [none](../strategies/strategy-195.md) |
| [Strategy 192](strategy/strategy-192.md) | Multi-asset | Core | 69 | 253 | $259,785 | 1.79 | 59 % | −$126,315 | $234,345 | [none](../strategies/strategy-192.md) |
| [Strategy 115 B](strategy/strategy-115-b.md) | NQ | Core | 136 | 362 | $107,725 | 1.28 | 46 % | −$37,890 | $25,610 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 3 D](strategy/strategy-3-d.md) | NQ | Core | 137 | 225 | $95,240 | 1.32 | 45 % | −$49,140 | $11,610 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 3 C](strategy/strategy-3-c.md) (no longer on the site) | NQ | Core | 68 | 363 | $92,135 | 1.33 | 38 % | −$23,525 | $67,380 | [open source + needs license key](../strategies/strategy-3.md) |
| [Strategy 184](strategy/strategy-184.md) | NQ | Core | 86 | 134 | $91,470 | 1.61 | 53 % | −$27,145 | $58,395 | [none](../strategies/strategy-184.md) |
| [Strategy 9](strategy/strategy-9.md) | NQ | Core | 138 | 120 | $57,015 | 1.29 | 47 % | −$38,510 | $835 | [open source](../strategies/strategy-9.md) |
| [Strategy 182](strategy/strategy-182.md) | NQ | Core | 86 | 148 | $48,020 | 1.44 | 44 % | −$33,115 | $18,970 | [none](../strategies/strategy-182.md) |
| [Strategy 134 B](strategy/strategy-134-b.md) | NQ | Core | 136 | 107 | $45,115 | 1.34 | 29 % | −$27,295 | −$17,720 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 185](strategy/strategy-185.md) | NQ | Core | 87 | 87 | $43,505 | 1.29 | 49 % | −$33,850 | −$9,940 | [none](../strategies/strategy-185.md) |
| [Strategy 108 v2 A](strategy/strategy-108-v2-a.md) | NQ | Core | 113 | 799 | $41,080 | 1.39 | 3 % | −$32,915 | $19,445 | [open source](../strategies/strategy-108.md) |
| [Strategy 93](strategy/strategy-93.md) | NQ | Qualified | 68 | 37 | $39,805 | 1.3 | 51 % | −$74,080 | $13,150 | [open source](../strategies/strategy-93.md) |
| [Strategy 16](strategy/strategy-16.md) | NQ | Qualified | 22 | 45 | $36,285 | 1.69 | 40 % | −$18,720 | $36,285 | [none](../strategies/strategy-16.md) |
| [Strategy 14 B](strategy/strategy-14-b.md) | ES | Core | 137 | 97 | $35,200 | 1.49 | 47 % | −$15,400 | −$2,662 | [open source](../strategies/strategy-14.md) |
| [Strategy 85](strategy/strategy-85.md) | NQ | Incubator | 44 | 22 | $34,845 | 2.13 | 68 % | −$23,180 | $38,250 | [open source](../strategies/strategy-85.md) |
| [Strategy 115](strategy/strategy-115.md) | NQ | Core | 138 | 139 | $33,705 | 1.3 | 42 % | −$19,520 | $14,075 | [needs license key](../strategies/strategy-115.md) |
| [Strategy 19](strategy/strategy-19.md) | NQ | Qualified | 22 | 75 | $33,440 | 1.49 | 45 % | −$13,630 | $33,440 | [none](../strategies/strategy-19.md) |
| [Strategy 108 v2 B](strategy/strategy-108-v2-b.md) | NQ | Core | 113 | 830 | $28,455 | 1.32 | 3 % | −$28,365 | $35,790 | [open source](../strategies/strategy-108.md) |
| [Strategy 25](strategy/strategy-25.md) | NQ | Incubator | 28 | 16 | $26,145 | 1.67 | 44 % | −$18,495 | $26,145 | [open source](../strategies/strategy-25.md) |
| [Strategy 181](strategy/strategy-181.md) | NQ | Qualified | 87 | 30 | $24,555 | 1.45 | 53 % | −$20,950 | $11,595 | [none](../strategies/strategy-181.md) |
| [Strategy 159](strategy/strategy-159.md) | NQ | Incubator | 133 | 17 | $24,225 | 4.28 | 71 % | −$4,530 | $24,225 | [needs license key](../strategies/strategy-159.md) |
| [Strategy 245](strategy/strategy-245.md) | ES | Core | 80 | 94 | $21,788 | 1.26 | 56 % | −$22,250 | −$1,037 | [none](../strategies/strategy-245.md) |
| [Strategy 95](strategy/strategy-95.md) | NQ | Incubator | 49 | 27 | $19,330 | 1.26 | 59 % | −$32,555 | $27,545 | [open source](../strategies/strategy-95.md) |
| [Strategy 96](strategy/strategy-96.md) | NQ | Incubator | 12 | 34 | $18,690 | 1.88 | 41 % | −$11,005 | $18,690 | [open source](../strategies/strategy-96.md) |
| [Strategy 246](strategy/strategy-246.md) | ES | Qualified | 56 | 72 | $18,588 | 1.35 | 57 % | −$22,362 | −$10,900 | [none](../strategies/strategy-246.md) |
| [Strategy 279](strategy/strategy-279.md) | NQ | Core | 79 | 161 | $17,830 | 1.92 | 38 % | −$4,250 | $19,330 | [none](../strategies/strategy-279.md) |
| [Strategy 59](strategy/strategy-59.md) | NQ | Observe | 26 | 5 | $17,670 | 11.98 | 60 % | −$1,610 | $17,670 | [open source](../strategies/strategy-59.md) |
| [Strategy 210 C](strategy/strategy-210-c.md) | NQ | Core | 46 | 155 | $17,295 | 1.56 | 36 % | −$3,630 | $14,680 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 14 A](strategy/strategy-14-a.md) | GC | Qualified | 113 | 35 | $16,270 | 1.36 | 49 % | −$23,690 | $11,890 | [open source](../strategies/strategy-14.md) |
| [Strategy 48](strategy/strategy-48.md) | NQ | Qualified | 65 | 31 | $14,160 | 3.03 | 19 % | −$3,120 | $2,955 | [open source](../strategies/strategy-48.md) |
| [Strategy 214](strategy/strategy-214.md) | MNQ | Core | 71 | 291 | $13,678 | 1.33 | 41 % | −$9,484 | $1,905 | [none](../strategies/strategy-214.md) |
| [Strategy 134 C](strategy/strategy-134-c.md) | NQ | Observe | 18 | 5 | $13,550 | 4.89 | 60 % | −$1,950 | $13,550 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 244](strategy/strategy-244.md) | YM | Qualified | 60 | 43 | $13,075 | 2.57 | 51 % | −$2,315 | $8,425 | [none](../strategies/strategy-244.md) |
| [Strategy 4](strategy/strategy-4.md) | ES | Incubator | 129 | 15 | $12,175 | 2.08 | 33 % | −$4,550 | $12,175 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 160](strategy/strategy-160.md) | NQ | Observe | 61 | 4 | $11,940 | 4.9 | 75 % | −$3,060 | $11,940 | [none](../strategies/strategy-160.md) |
| [Strategy 150](strategy/strategy-150.md) | MNQ | Core | 136 | 1411 | $11,930 | 1.3 | 6 % | −$4,219 | $5,688 | [none](../strategies/strategy-150.md) |
| [Strategy 206](strategy/strategy-206.md) | NQ | Qualified | 80 | 55 | $11,335 | 1.97 | 51 % | −$2,715 | $5,505 | [none](../strategies/strategy-206.md) |
| [Strategy 210 A](strategy/strategy-210-a.md) | NQ | Core | 46 | 155 | $11,080 | 1.35 | 35 % | −$7,655 | $13,615 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 98](strategy/strategy-98.md) | NQ | Qualified | 67 | 43 | $10,920 | 1.39 | 60 % | −$7,210 | $10,795 | [none](../strategies/strategy-98.md) |
| [Strategy 255](strategy/strategy-255.md) | NQ | Qualified | 21 | 41 | $10,590 | 1.26 | 56 % | −$13,730 | $10,590 | [none](../strategies/strategy-255.md) |
| [Strategy 247](strategy/strategy-247.md) | MNQ | Core | 80 | 89 | $10,490 | 1.64 | 64 % | −$5,038 | $3,527 | [none](../strategies/strategy-247.md) |
| [Strategy 249](strategy/strategy-249.md) | NQ | Qualified | 70 | 32 | $9,095 | 1.7 | 28 % | −$5,865 | $9,095 | [none](../strategies/strategy-249.md) |
| [Strategy 210 G](strategy/strategy-210-g.md) | NQ | Incubator | 9 | 38 | $8,815 | 1.63 | 42 % | −$4,785 | $8,815 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 210 B](strategy/strategy-210-b.md) | NQ | Core | 43 | 151 | $8,475 | 1.27 | 34 % | −$6,330 | $11,945 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 134](strategy/strategy-134.md) | NQ | Qualified | 138 | 30 | $8,455 | 1.49 | 47 % | −$8,280 | −$3,660 | [needs license key](../strategies/strategy-134.md) |
| [Strategy 210 H](strategy/strategy-210-h.md) | NQ | Incubator | 9 | 31 | $7,815 | 1.6 | 36 % | −$4,185 | $7,815 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 152](strategy/strategy-152.md) | MNQ | Core | 112 | 1173 | $7,786 | 1.25 | 6 % | −$3,440 | $8,646 | [none](../strategies/strategy-152.md) |
| [Strategy 287](strategy/strategy-287.md) | CL | Qualified | 81 | 51 | $7,040 | 1.53 | 47 % | −$3,580 | $1,660 | [none](../strategies/strategy-287.md) |
| [Strategy 5 Enhanced](strategy/strategy-5-enhanced.md) | NQ | Core | 137 | 151 | $6,995 | 1.35 | 36 % | −$2,240 | −$810 | [open source + needs license key](../strategies/strategy-5.md) |
| [Strategy 179](strategy/strategy-179.md) | CL | Qualified | 57 | 37 | $6,840 | 1.69 | 51 % | −$3,580 | $5,780 | [none](../strategies/strategy-179.md) |
| [Strategy 162](strategy/strategy-162.md) | NQ | Incubator | 127 | 18 | $6,425 | 1.7 | 67 % | −$8,430 | $9,925 | [none](../strategies/strategy-162.md) |
| [Strategy 210 F](strategy/strategy-210-f.md) | NQ | Incubator | 9 | 38 | $6,050 | 1.37 | 32 % | −$5,000 | $6,050 | [needs license key](../strategies/strategy-210.md) |
| [Strategy 50](strategy/strategy-50.md) | NQ | Incubator | 24 | 28 | $6,050 | 1.67 | 68 % | −$3,745 | $6,050 | [open source](../strategies/strategy-50.md) |
| [Strategy 149](strategy/strategy-149.md) | YM | Qualified | 80 | 73 | $5,615 | 4.97 | 96 % | −$990 |  | [none](../strategies/strategy-149.md) |
| [Strategy 243](strategy/strategy-243.md) | NQ | Incubator | 46 | 28 | $5,420 | 1.67 | 43 % | −$2,190 | $2,660 | [none](../strategies/strategy-243.md) |
| [Strategy 220](strategy/strategy-220.md) | Multi-asset | Incubator | 9 | 15 | $5,380 | 3.15 | 67 % | −$1,720 | $5,380 | [none](../strategies/strategy-220.md) |
| [Strategy 81](strategy/strategy-81.md) | NQ | Incubator | 63 | 21 | $5,345 | 4.09 | 71 % | −$805 | $5,290 | [open source](../strategies/strategy-81.md) |
| [Strategy 29](strategy/strategy-29.md) | NQ | Observe | 5 | 6 | $4,700 | 1.29 | 50 % | −$16,210 | $4,700 | [open source](../strategies/strategy-29.md) |
| [Strategy 130](strategy/strategy-130.md) | NQ | Core | 112 | 75 | $4,595 | 1.38 | 43 % | −$2,735 | $510 | [needs license key](../strategies/strategy-130.md) |
| [Strategy 99](strategy/strategy-99.md) | NQ | Incubator | 119 | 27 | $4,560 | 1.49 | 56 % | −$5,005 | $4,560 | [none](../strategies/strategy-99.md) |
| [Strategy 112 Stop Exit](strategy/strategy-112-stop-exit.md) | NQ | Incubator | 12 | 98 | $4,360 | 1.26 | 14 % | −$6,400 | $4,360 | [needs license key](../strategies/strategy-112.md) |
| [Strategy 178](strategy/strategy-178.md) | RTY | Qualified | 62 | 45 | $4,215 | 1.3 | 56 % | −$3,030 | $3,735 | [none](../strategies/strategy-178.md) |
| [Strategy 4 Enhanced](strategy/strategy-4-enhanced.md) | NQ | Incubator | 136 | 27 | $4,055 | 1.97 | 26 % | −$2,180 | −$1,935 | [needs license key](../strategies/strategy-4.md) |
| [Strategy 204](strategy/strategy-204.md) | 6E | Core | 64 | 181 | $3,500 | 1.29 | 45 % | −$2,438 | $1,012 | [none](../strategies/strategy-204.md) |
| [Strategy 223](strategy/strategy-223.md) | Multi-asset | Observe | 69 | 9 | $3,085 | 2.02 | 44 % | −$3,015 | $3,085 | [none](../strategies/strategy-223.md) |
| [Strategy 47 A](strategy/strategy-47-a.md) | CL | Qualified | 137 | 40 | $3,040 | 4.04 | 92 % | −$1,000 | $940 | [open source](../strategies/strategy-47.md) |
| [Strategy 102](strategy/strategy-102.md) | NQ | Observe | 72 | 9 | $2,690 | 2.09 | 33 % | −$1,865 | $2,690 | [open source](../strategies/strategy-102.md) |
| [Strategy 158 BTC](strategy/strategy-158-btc.md) | BTC | Observe | 135 | 7 | $2,475 | 1.72 | 57 % | −$2,075 | $2,475 | [none](../strategies/strategy-158.md) |
| [Strategy 178 E](strategy/strategy-178-e.md) | NQ | Incubator | 9 | 42 | $1,985 | 1.45 | 50 % | −$945 | $1,985 | [none](../strategies/strategy-178.md) |
| [Strategy 16 v2](strategy/strategy-16-v2.md) | NQ | Incubator | 21 | 25 | $1,895 | 4.83 | 92 % | −$420 | $1,895 | [none](../strategies/strategy-16.md) |
| [Strategy 147 A](strategy/strategy-147-a.md) | MNQ | Qualified | 18 | 179 | $1,780 | 1.35 | 4 % | −$2,040 | $1,780 | [none](../strategies/strategy-147.md) |
| [Strategy 152 A](strategy/strategy-152-a.md) | MNQ | Qualified | 18 | 179 | $1,777 | 1.35 | 4 % | −$2,040 | $1,777 | [none](../strategies/strategy-152.md) |
| [Strategy 150 A](strategy/strategy-150-a.md) | MNQ | Qualified | 18 | 180 | $1,749 | 1.34 | 4 % | −$2,078 | $1,749 | [none](../strategies/strategy-150.md) |
| [Strategy 196](strategy/strategy-196.md) | MHG | Qualified | 91 | 55 | $1,744 | 3.64 | 69 % | −$416 | $1,744 | [none](../strategies/strategy-196.md) |
| [Strategy 228](strategy/strategy-228.md) | NQ | Observe | 39 | 4 | $1,445 | 15.45 | 75 % | −$100 | $1,445 | [none](../strategies/strategy-228.md) |
| [Strategy 240](strategy/strategy-240.md) | MNQ | Incubator | 39 | 25 | $1,124 | 1.39 | 52 % | −$1,811 | $1,602 | [none](../strategies/strategy-240.md) |
| [Strategy 242](strategy/strategy-242.md) | MYM | Qualified | 63 | 43 | $636 | 1.46 | 58 % | −$597 | −$347 | [none](../strategies/strategy-242.md) |
| [Strategy 87](strategy/strategy-87.md) | NQ | Observe | 49 | 5 | $540 | 1.98 | 60 % | −$515 | $540 | [open source](../strategies/strategy-87.md) |
| [Strategy 228 A](strategy/strategy-228-a.md) | NQ | Incubator | 63 | 11 | $510 | 1.5 | 54 % | −$725 | $510 | [none](../strategies/strategy-228.md) |
| [Strategy 253](strategy/strategy-253.md) | MNQ | Observe | 9 | 6 | $318 | 1.49 | 50 % | −$275 | $318 | [open source](../strategies/strategy-253.md) |

## Forward-tested strategies with no code in this archive

114 of the 192 strategy numbers in the forward test have no NinjaScript file in this archive: no archived post or comment links one. The site's [terms](terms.md) describe how the author supplies strategies outside the Substack (a lease: a protected build and a license key; or an outright purchase of the source).

- [Strategy 16](../strategies/strategy-16.md): 2 deployments; best Strategy 16 (NQ) $36,285 over 22 days and 45 trades
- [Strategy 17](../strategies/strategy-17.md): 1 deployment; best Strategy 17 (NQ) −$9,185 over 5 days and 1 trades
- [Strategy 19](../strategies/strategy-19.md): 1 deployment; best Strategy 19 (NQ) $33,440 over 22 days and 75 trades
- [Strategy 97](../strategies/strategy-97.md): 1 deployment; best Strategy 97 (NQ) −$23,515 over 73 days and 232 trades
- [Strategy 98](../strategies/strategy-98.md): 1 deployment; best Strategy 98 (NQ) $10,920 over 67 days and 43 trades
- [Strategy 99](../strategies/strategy-99.md): 1 deployment; best Strategy 99 (NQ) $4,560 over 119 days and 27 trades
- [Strategy 109](../strategies/strategy-109.md): 1 deployment; best Strategy 109 (NQ) −$220 over 3 days and 2 trades
- [Strategy 110](../strategies/strategy-110.md): 1 deployment; best Strategy 110 (NQ) $229,075 over 22 days and 284 trades
- [Strategy 141](../strategies/strategy-141.md): 1 deployment; best Strategy 141 (NQ) −$6,455 over 138 days and 496 trades
- [Strategy 142](../strategies/strategy-142.md): 1 deployment; best Strategy 142 (NQ) −$16,050 over 138 days and 710 trades
- [Strategy 143](../strategies/strategy-143.md): 1 deployment; best Strategy 143 (NQ) −$1,880 over 138 days and 499 trades
- [Strategy 144](../strategies/strategy-144.md): 1 deployment; best Strategy 144 (MNQ) −$9,254 over 136 days and 5673 trades
- [Strategy 145](../strategies/strategy-145.md): 1 deployment; best Strategy 145 B (NQ) $32,280 over 81 days and 4061 trades
- [Strategy 146](../strategies/strategy-146.md): 1 deployment; best Strategy 146 ESFix (NQ) −$75,670 over 81 days and 7485 trades
- [Strategy 147](../strategies/strategy-147.md): 2 deployments; best Strategy 147 (MNQ) $10,792 over 136 days and 1383 trades
- [Strategy 149](../strategies/strategy-149.md): 1 deployment; best Strategy 149 (YM) $5,615 over 80 days and 73 trades
- [Strategy 150](../strategies/strategy-150.md): 2 deployments; best Strategy 150 (MNQ) $11,930 over 136 days and 1411 trades
- [Strategy 151](../strategies/strategy-151.md): 1 deployment; best Strategy 151 (NQ) −$9,860 over 16 days and 63 trades
- [Strategy 152](../strategies/strategy-152.md): 2 deployments; best Strategy 152 (MNQ) $11,680 over 136 days and 1388 trades
- [Strategy 156](../strategies/strategy-156.md): 1 deployment; best Strategy 156 ESFix (NQ) −$285 over 81 days and 548 trades
- [Strategy 157](../strategies/strategy-157.md): 1 deployment; best Strategy 157 (NQ) −$4,235 over 135 days and 47 trades
- [Strategy 158](../strategies/strategy-158.md): 1 deployment; best Strategy 158 — BTC (BTC) $2,475 over 135 days and 7 trades
- [Strategy 160](../strategies/strategy-160.md): 1 deployment; best Strategy 160 (NQ) $11,940 over 85 days and 4 trades
- [Strategy 161](../strategies/strategy-161.md): 1 deployment; best Strategy 161 (MNQ) −$5,079 over 136 days and 8354 trades
- [Strategy 162](../strategies/strategy-162.md): 1 deployment; best Strategy 162 (NQ) $6,425 over 127 days and 18 trades
- [Strategy 163](../strategies/strategy-163.md): 1 deployment; best Strategy 163 Event Gate (NQ) $50 over 18 days and 2 trades
- [Strategy 167](../strategies/strategy-167.md): 1 deployment; best Strategy 167 (NQ) $130 over 134 days and 26 trades
- [Strategy 169](../strategies/strategy-169.md): 4 deployments; best Strategy 169 NQ (NQ) $52,785 over 136 days and 547 trades
- [Strategy 170](../strategies/strategy-170.md): 1 deployment; best Strategy 170 (NQ) −$5,090 over 135 days and 20 trades
- [Strategy 174](../strategies/strategy-174.md): 1 deployment; best Strategy 174 (RTY) −$9,065 over 102 days and 353 trades
- [Strategy 175](../strategies/strategy-175.md): 1 deployment; best Strategy 175 (GC) $19,870 over 102 days and 333 trades
- [Strategy 176](../strategies/strategy-176.md): 1 deployment; best Strategy 176 (CL) −$13,500 over 102 days and 384 trades
- [Strategy 178](../strategies/strategy-178.md): 8 deployments; best Strategy 178 C (NQ) $5,305 over 57 days and 223 trades
- [Strategy 179](../strategies/strategy-179.md): 8 deployments; best Strategy 179 D (NQ) $3,455 over 57 days and 218 trades
- [Strategy 180](../strategies/strategy-180.md): 8 deployments; best Strategy 180 H (NQ) $1,045 over 4 days and 22 trades
- [Strategy 181](../strategies/strategy-181.md): 1 deployment; best Strategy 181 (NQ) $24,555 over 87 days and 30 trades
- [Strategy 182](../strategies/strategy-182.md): 1 deployment; best Strategy 182 (NQ) $48,020 over 86 days and 148 trades
- [Strategy 183](../strategies/strategy-183.md): 1 deployment; best Strategy 183 (NQ) $1,805 over 86 days and 111 trades
- [Strategy 184](../strategies/strategy-184.md): 1 deployment; best Strategy 184 (NQ) $91,470 over 86 days and 134 trades
- [Strategy 185](../strategies/strategy-185.md): 1 deployment; best Strategy 185 (NQ) $43,505 over 87 days and 87 trades
- [Strategy 186](../strategies/strategy-186.md): 1 deployment; best Strategy 186 (NQ) −$48,690 over 87 days and 67 trades
- [Strategy 188](../strategies/strategy-188.md): 1 deployment; best Strategy 188 (NQ) $151,355 over 95 days and 1067 trades
- [Strategy 191](../strategies/strategy-191.md): 1 deployment; best Strategy 191 (ES) −$16,738 over 95 days and 349 trades
- [Strategy 192](../strategies/strategy-192.md): 1 deployment; best Strategy 192 (Multi-asset) $77,340 over 93 days and 419 trades
- [Strategy 193](../strategies/strategy-193.md): 2 deployments; best Strategy 193 (NQ) $103,015 over 95 days and 672 trades
- [Strategy 194](../strategies/strategy-194.md): 1 deployment; best Strategy 194 (YM) $7,270 over 95 days and 313 trades
- [Strategy 195](../strategies/strategy-195.md): 1 deployment; best Strategy 195 (Multi-asset) $192,605 over 93 days and 495 trades
- [Strategy 196](../strategies/strategy-196.md): 1 deployment; best Strategy 196 (MHG) $1,744 over 91 days and 55 trades
- [Strategy 197](../strategies/strategy-197.md): 1 deployment; best Strategy 197 (MHG) −$16,496 over 95 days and 664 trades
- [Strategy 198](../strategies/strategy-198.md): 1 deployment; best Strategy 198 (Multi-asset) $48,240 over 94 days and 165 trades
- [Strategy 200](../strategies/strategy-200.md): 1 deployment; best Strategy 200 (ZN) $2,297 over 95 days and 315 trades
- [Strategy 204](../strategies/strategy-204.md): 2 deployments; best Strategy 204 5x (6E) $6,200 over 80 days and 245 trades
- [Strategy 206](../strategies/strategy-206.md): 1 deployment; best Strategy 206 (NQ) $11,335 over 80 days and 55 trades
- [Strategy 207](../strategies/strategy-207.md): 1 deployment; best Strategy 207 (NQ) −$1,595 over 78 days and 127 trades
- [Strategy 208](../strategies/strategy-208.md): 1 deployment; best Strategy 208 (NQ) −$2,770 over 70 days and 34 trades
- [Strategy 211](../strategies/strategy-211.md): 1 deployment; best Strategy 211 (NQ) −$7,280 over 67 days and 41 trades
- [Strategy 212](../strategies/strategy-212.md): 1 deployment; best Strategy 212 (NQ) −$8,940 over 64 days and 28 trades
- [Strategy 214](../strategies/strategy-214.md): 1 deployment; best Strategy 214 (MNQ) $3,153 over 95 days and 392 trades
- [Strategy 218](../strategies/strategy-218.md): 1 deployment; best Strategy 218 (MCL) −$1,160 over 89 days and 355 trades
- [Strategy 220](../strategies/strategy-220.md): 1 deployment; best Strategy 220 (Multi-asset) $5,380 over 9 days and 15 trades
- [Strategy 223](../strategies/strategy-223.md): 1 deployment; best Strategy 223 (Multi-asset) −$810 over 93 days and 11 trades
- [Strategy 224](../strategies/strategy-224.md): 1 deployment; best Strategy 224 (NQ) −$3,945 over 64 days and 5 trades
- [Strategy 228](../strategies/strategy-228.md): 3 deployments; best Strategy 228 (NQ) $1,445 over 63 days and 4 trades
- [Strategy 229](../strategies/strategy-229.md): 4 deployments; best Strategy 229 (NQ) $5,410 over 64 days and 160 trades
- [Strategy 230](../strategies/strategy-230.md): 1 deployment; best Strategy 230 (MNQ) −$1,794 over 65 days and 39 trades
- [Strategy 231](../strategies/strategy-231.md): 1 deployment; best Strategy 231 (MNQ) −$3,682 over 65 days and 39 trades
- [Strategy 232](../strategies/strategy-232.md): 2 deployments; best Strategy 232 (MES) −$872 over 65 days and 39 trades
- [Strategy 233](../strategies/strategy-233.md): 2 deployments; best Strategy 233 A (M2K) −$210 over 17 days and 7 trades
- [Strategy 234](../strategies/strategy-234.md): 1 deployment; best Strategy 234 (MNQ) −$805 over 64 days and 40 trades
- [Strategy 235](../strategies/strategy-235.md): 1 deployment; best Strategy 235 (MES) −$582 over 64 days and 40 trades
- [Strategy 236](../strategies/strategy-236.md): 1 deployment; best Strategy 236 (MYM) $20 over 64 days and 40 trades
- [Strategy 237](../strategies/strategy-237.md): 1 deployment; best Strategy 237 (MNQ) $418 over 64 days and 97 trades
- [Strategy 238](../strategies/strategy-238.md): 1 deployment; best Strategy 238 (MES) −$412 over 64 days and 41 trades
- [Strategy 239](../strategies/strategy-239.md): 1 deployment; best Strategy 239 (M2K) −$53 over 64 days and 41 trades
- [Strategy 240](../strategies/strategy-240.md): 1 deployment; best Strategy 240 (MNQ) −$1,322 over 63 days and 42 trades
- [Strategy 241](../strategies/strategy-241.md): 1 deployment; best Strategy 241 (MES) −$55 over 63 days and 51 trades
- [Strategy 242](../strategies/strategy-242.md): 2 deployments; best Strategy 242 (MYM) $885 over 63 days and 42 trades
- [Strategy 243](../strategies/strategy-243.md): 1 deployment; best Strategy 243 (NQ) $1,700 over 70 days and 43 trades
- [Strategy 244](../strategies/strategy-244.md): 1 deployment; best Strategy 244 (YM) $13,075 over 60 days and 43 trades
- [Strategy 245](../strategies/strategy-245.md): 1 deployment; best Strategy 245 (ES) $21,788 over 80 days and 94 trades
- [Strategy 246](../strategies/strategy-246.md): 1 deployment; best Strategy 246 (ES) $21,713 over 80 days and 93 trades
- [Strategy 247](../strategies/strategy-247.md): 1 deployment; best Strategy 247 (MNQ) $10,490 over 80 days and 89 trades
- [Strategy 249](../strategies/strategy-249.md): 1 deployment; best Strategy 249 (NQ) $9,095 over 70 days and 32 trades
- [Strategy 250](../strategies/strategy-250.md): 1 deployment; best Strategy 250 (MNQ) −$694 over 70 days and 144 trades
- [Strategy 254](../strategies/strategy-254.md): 1 deployment; best Strategy 254 (MNQ) −$618 over 14 days and 175 trades
- [Strategy 255](../strategies/strategy-255.md): 1 deployment; best Strategy 255 (NQ) $10,590 over 21 days and 41 trades
- [Strategy 256](../strategies/strategy-256.md): 1 deployment; best Strategy 256 (NQ) $3,155 over 9 days and 4 trades
- [Strategy 257](../strategies/strategy-257.md): 1 deployment; best Strategy 257 (NQ) −$2,115 over 8 days and 7 trades
- [Strategy 258](../strategies/strategy-258.md): 1 deployment; best Strategy 258 (ES) −$2,762 over 8 days and 26 trades
- [Strategy 259](../strategies/strategy-259.md): 1 deployment; best Strategy 259 (NQ) −$24,260 over 9 days and 1140 trades
- [Strategy 260](../strategies/strategy-260.md): 1 deployment; best Strategy 260 (NQ) −$11,220 over 9 days and 271 trades
- [Strategy 261](../strategies/strategy-261.md): 1 deployment; best Strategy 261 (NQ) −$17,410 over 9 days and 406 trades
- [Strategy 263](../strategies/strategy-263.md): 2 deployments; best Strategy 263 (NQ) −$530 over 1 days and 2 trades
- [Strategy 265](../strategies/strategy-265.md): 1 deployment; best Strategy 265 (NQ) −$36,235 over 9 days and 14 trades
- [Strategy 266](../strategies/strategy-266.md): 1 deployment; best Strategy 266 (NQ) −$8,770 over 9 days and 28 trades
- [Strategy 267](../strategies/strategy-267.md): 1 deployment; best Strategy 267 (NQ) −$1,010 over 8 days and 9 trades
- [Strategy 269](../strategies/strategy-269.md): 1 deployment; best Strategy 269 (NQ) −$2,580 over 9 days and 29 trades
- [Strategy 270](../strategies/strategy-270.md): 1 deployment; best Strategy 270 (NQ) −$4,040 over 9 days and 5 trades
- [Strategy 271](../strategies/strategy-271.md): 1 deployment; best Strategy 271 (NQ) $1,020 over 3 days and 1 trades
- [Strategy 272](../strategies/strategy-272.md): 1 deployment; best Strategy 272 (MNQ) −$899 over 4 days and 1 trades
- [Strategy 275](../strategies/strategy-275.md): 1 deployment; best Strategy 275 (NQ) −$11,130 over 9 days and 149 trades
- [Strategy 276](../strategies/strategy-276.md): 1 deployment; best Strategy 276 (NQ) $520 over 8 days and 98 trades
- [Strategy 277](../strategies/strategy-277.md): 1 deployment; best Strategy 277 (NQ) −$70,465 over 29 days and 1879 trades
- [Strategy 278](../strategies/strategy-278.md): 1 deployment; best Strategy 278 (NQ) −$2,510 over 79 days and 168 trades
- [Strategy 279](../strategies/strategy-279.md): 1 deployment; best Strategy 279 (NQ) $18,040 over 79 days and 160 trades
- [Strategy 281](../strategies/strategy-281.md): 1 deployment; best Strategy 281 (NQ) −$47,370 over 57 days and 2007 trades
- [Strategy 284](../strategies/strategy-284.md): 1 deployment; best Strategy 284 (GC) $11,380 over 65 days and 723 trades
- [Strategy 285](../strategies/strategy-285.md): 1 deployment; best Strategy 285 (MHG) −$8,686 over 80 days and 487 trades
- [Strategy 287](../strategies/strategy-287.md): 1 deployment; best Strategy 287 (CL) $7,040 over 81 days and 51 trades
- [Strategy 288](../strategies/strategy-288.md): 1 deployment; best Strategy 288 (RTY) −$460 over 86 days and 66 trades
- [Strategy 289](../strategies/strategy-289.md): 1 deployment; best Strategy 289 (ZB) −$2,219 over 85 days and 36 trades
- [Strategy 290](../strategies/strategy-290.md): 3 deployments; best Strategy 290 A (NQ) −$1,015 over 2 days and 2 trades
- [Strategy 291](../strategies/strategy-291.md): 1 deployment; best Strategy 291 B (NQ) −$1,110 over 2 days and 1 trades
- [Strategy 292](../strategies/strategy-292.md): 1 deployment; best Strategy 292 (NQ) $95 over 2 days and 6 trades

## Selection models

| Model | Result |
|---|---|
| [A1](model/m-a1.md) | +$164,387 |
| [A2](model/m-a2.md) | $97,675 |
| [A3](model/m-a3.md) | $236,485 |
| [A4](model/m-a4.md) | +$202,290 |
| [A5](model/m-a5.md) | +$32,337 |
| [C1](model/m-c1.md) | +$41,354 |
| [D3](model/m-d3.md) | $16,342 |
| [DF2](model/m-df2.md) | $29,719 |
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
| [ND1 net-aware learner](model/m-nd1.md) | $34,507 |
| [S1 front-page winning-days rule](model/m-s1.md) | $540 |
| [V2.1](model/m-v2-1.md) | $11,206 |
| [V2.2](model/m-v2-2.md) | $6,228 |
| [V2.3](model/m-v2-3.md) | $6,284 |
| [V2.7](model/m-v2-7.md) | +$9,757 |
| [V2.8](model/m-v2-8.md) | +$4,473 |
| [V2.9](model/m-v2-9.md) | $8,816 |
| [V3.6](model/m-v3-6.md) | +$39,484 |
| [V3.7](model/m-v3-7.md) | $6,440 |
| [V3.8](model/m-v3-8.md) | +$16,691 |
| [V3.9](model/m-v3-9.md) | +$4,070 |
| [V4.1](model/m-v4-1.md) | $89,305 |
| [V4.2](model/m-v4-2.md) | $11,463 |
| [V4.3](model/m-v4-3.md) | +$4,262 |

## Other pages

- [NinjaTrader 8 strategies forward-tested on live data \| ATS Forward Test](index.md)
- [For AI Assistants and Developers - ATS Forward Test](agents.md)
- [ATS Forward Test](calls.md)
- [FAQ - ATS Forward Test](faq.md)
- [ATS Research Lab - Members](members.md)
- [Privacy Policy - ATS Forward Test](privacy.md)
- [Start Here - ATS Forward Test](start.md)
- [Terms of sale - ATS Forward Test](terms.md)
- [/forward-test.json](../data/raw/forwardtest/forward-test.json)
- [/llms.txt](../data/raw/forwardtest/llms.txt)
