# Sources for the futures execution model

All sources below were accessed on **2026-11-28, America/Chicago**. Prices are in index points unless specified. Published spreads here are full bid–ask widths. A contract count measures different exposure in a mini and a micro. The source IDs are used in the model and parameter file.

### S1. CME Group, Micro E-mini equity index futures FAQ

The exchange’s FAQ has an undated revision and a comparison table dated February 1, 2023. It specifies “multipliers 1/10 the size of their E-mini counterparts”. Questions 3 and 5 give an outright tick of 0.25 for each of the four futures. The dollars per index point are ES 50, MES 5, NQ 20 and MNQ 2. Multiplying by 0.25 gives $12.50, $1.25, $5 and $0.50 per tick. Questions 6, 9, 10 and 15 describe the micro product codes, daily settlement derived from the corresponding mini’s trades, common final Special Opening Quotation and clearing offsets. These link the two prices economically. An executable quote belongs to a particular listed product and expiry. [CME product FAQ](https://www.cmegroup.com/articles/faqs/micro-e-mini-equity-index-futures-frequently-asked-questions.html)

### S2. CME Group, Micro E-mini launch FAQ, 2019

“Micro E-mini futures will use FIFO (First in, first out) algorithm, identical to their E-mini counterparts.” The description concerns the May 2019 launch, about 7½ years before access. It motivates allocating trades at a price to earlier orders first. Neither the quantity ahead of a hypothetical order nor subsequent cancellations are visible in OHLCV. Use S1 for contract and settlement details. [CME launch FAQ](https://www.cmegroup.com/articles/faqs/frequently-asked-questions-micro-e-mini-equity-index-futures.html)

### S3. Boyarchenko, Larsen and Whelan, *The Overnight Drift*

Published in *The Review of Financial Studies*, September 2023 issue. Appendix A.4.2 describes the ES spread as “very close to the minimum tick size (0.25 index points)” and notes widening around economic releases. Figure A.14 estimates per-side depth at five-minute intervals, January 2009–December 2020. The authors report roughly 100 contracts at the best bid or offer before 02:00 ET on average, rising depth as Europe opens and greater depth during the US cash session. Observations end almost six years before access. These historical averages describe ES and can hide large day-to-day differences. [Accepted paper with appendix and figures](https://research-api.cbs.dk/ws/portalfiles/portal/101311522/nina_boyarchenko_et_al_the_overnight_drift_acceptedversion.pdf)

### S4. FIA, Q3 2025 exchange-traded derivatives volume trends

Slide 33, column “Jan-Sep 2025 Volume”, gives these contract counts over nine months ending about 14 months before access. ES 300,151,789, MES 227,941,910, NQ 110,252,352 and MNQ 300,411,005. Dividing micro lots by ten gives MES volume of 7.59% of ES volume and MNQ volume of 27.25% of NQ volume in mini-equivalents. The micros’ shares of their respective **combined** pair volumes are 7.06% and 21.41%. Product-wide turnover cannot establish how many contracts will be offered at one price when a signal fires. [FIA Q3 2025, slide 33](https://www.fia.org/sites/default/files/2025-10/Q3%202025%20ETD%20Volume%20Trends_0.pdf#page=33)

### S5. Tóth et al., *Anomalous Price Impact and the Critical Nature of Liquidity in Financial Markets*, 2011

Equation 1 reports square-root scaling with order size relative to daily volume, times daily volatility. “The numerical constant Y is of order unity.” Figure 1 measures average execution shortfall for proprietary futures metaorders, June 2007–December 2010, with nearly 500,000 trades. Its fitted exponents are 0.5 for small-tick and 0.6 for large-tick futures, after removal of a small intercept. The authors distinguish an individual aggressive order from a parent executed in pieces. The study supports a concave average cost curve. A minute-normalized one-shot sweep, per-symbol coefficient and stress multiplier require separate assumptions. The sample ended about 16 years before access. [Authors’ paper, equation 1 and figure 1](https://www.cfm.com/wp-content/uploads/2022/12/76-2011-anomalous-price-impact-and-the-critical-nature-of-liquidity-in-financial-markets.pdf)

### S6. Robert Almgren, Quantitative Brokers, *Transaction Cost Analysis for Futures Trading*, January 2020

Slide 33 labels the fit “Fit with exponent 0.5” and measures “Slippage to midpoint as fraction of daily volatility”. ES executions span September 3, 2018–December 31, 2019, ending nearly seven years before access. At 0.01% and 0.1% of daily volume the fitted costs are 0.0122 and 0.0374 daily volatility. **Derived slope** using fractional volume share is (0.0374 − 0.0122) / (√0.001 − √0.0001) ≈ **1.165**. These are fitted points from agency executions. Arrival-midpoint shortfall can contain spread, timing and signal effects. Adding the entire fitted shortfall to a separate half-spread would count some costs twice. [University of Oxford seminar slides, p. 33](https://www.maths.ox.ac.uk/system/files/media/Slides%20Oxford-Jan2020.pdf#page=33)

### S7. CME Group, *Reassessing Liquidity: Beyond Order Book Depth*, 2025

Figures 2–9 cover ES in March–April 2025, about 19–20 months before access. In the 10:00–10:15 ET window, top-three-level depth fell about 68% in the week of April 7 relative to the prior week. April 7 volume exceeded the Q1 daily mean by over 99%. In the 09:30–09:45 ET opening window, the article compares 4.1 distinct traded price levels at a rate of 140 contracts/second in the week of March 17 with 10.8 levels at 235 contracts/second in the week of April 7 (90th percentile of trading rate). These are price-dispersion statistics across **all** prints in a second. An individual order’s signed slippage cannot be recovered from them.

For equation 1, “The factor was held constant at one”. CME used daily implied volatility, a five-day average of daily volume and the average full quoted spread. Figure 9 compares predicted and observed costs of 3.8 and 4.8 bp for the week of April 7. Across the six weeks they averaged 2.3 and 2.4 bp. The coefficient is an imposed rule of thumb. S6 gives an independently fitted estimate with a different benchmark. These studies support stress testing the execution cost even when volume increases. [CME study, figures 2–9](https://www.cmegroup.com/articles/2025/reassessing-liquidity-beyond-order-book-depth.html)

### S8. CME Rulebook, definitions of Globex order types

The exchange’s posted definitions were consulted as of the access date. The cited pages have no printed revision date. The stop-with-protection definition specifies “Such orders are filled only within a range of prices predefined by the Exchange”. Pages 9–10 explain that a native protected stop triggers on a trade at the stop, then operates at the trigger plus or minus the protected range. For both market-with-protection and stop-with-protection, a balance can rest at the protection limit. A limit order can execute at its specified price or better. The model needs the order route and historical protection settings to reproduce a particular broker or exchange outcome. [CME Rulebook definitions, pp. 9–10](https://www.cmegroup.com/rulebook/files/CME_Definitions.pdf#page=9)

### S9. Lalor and Swishchuk, *Market Simulation under Adverse Selection*

Submitted September 19, 2024, revised June 2, 2026, just under six months before access. The authors report that “fill probabilities and adverse fills can significantly affect performance” in a market-making simulation tested on ES, NQ, CL and ZN. Table 1 reports that on April 9, 2024 the median trade was one contract in both ES and NQ, with means of 3.47 for ES and 1.54 for NQ. These single-day print sizes offer a tape sanity check. Inferring executable depth from them would require knowing how orders were split and matched. The fill study supports conditioning limit outcomes on price movement and queue depletion. Its fill rates apply to the execution policy it tested. [Authors’ preprint, version 3, abstract and table 1](https://arxiv.org/html/2409.12721v3)

### S10. CME Group, spring 2016 customer forum, *Around-the-Clock Liquidity*

Slide 40 uses the headings “Width (Ticks)” and “Size (contracts)”. Its figures are reproduced below. The size definition does not specify side, number of book levels, averaging or quantiles. The time windows overlap and the precise observation dates for this table are unstated. The slide predates the micros and is more than ten years old. [CME spring 2016, slide 40](https://www.cmegroup.com/globex/resources/files/product-updates-hk-2016.pdf#page=40)

| Window in Chicago time | ES width (ticks) | ES size (contracts) | NQ width (ticks) | NQ size (contracts) |
|---|---:|---:|---:|---:|
| 08:00–15:00 | 1.7 | 180 | 2.1 | 15 |
| 18:00–00:00 | 1 | 20 | 6 | 5 |
| 01:00–12:00 | 1 | 35 | 2 | 4 |

The US-hours ES width of 1.7 ticks is wider than the near-one-tick ES spread reported in S3. Different dates, windows and weighting can explain some of the difference. Local quote measurements should be stratified by time and volatility, with wider widths retained for stress tests. The 2016 sizes alone cannot support modern sweep or queue parameters.

### S11. CME Group, monthly exchange average daily volume

The rolling PDF retrieved on the access date is headed “October 2026 Page 1 of 9”. Page 1 gives the product-wide futures ADV below. The September comparison comes from the same table. The last observation is about one month old. Product-wide daily volume includes expiries beyond the active contract and cannot be substituted for minute-level liquidity. The URL changes contents as new months are published. [CME Exchange ADV Report, p. 1](https://www.cmegroup.com/daily_bulletin/monthly_volume/Web_ADV_Report_CME.pdf#page=1)

| Product | October 2026 ADV (contracts/day) | September 2026 ADV (contracts/day) |
|---|---:|---:|
| ES | 1,727,721 | 1,839,326.38 |
| MES | 1,147,382 | 1,069,218.14 |
| NQ | 666,932 | 603,753 |
| MNQ | 2,909,000 | 2,356,348.38 |

### S12. FIA, Q3 2026 exchange-traded derivatives volume trends

Slide 11, October 28, 2026, column “Jan-Sep 2026 Volume”. Contract counts are ES 308,351,148, MES 245,859,934, NQ 111,809,242 and MNQ 444,182,047. Using the same conversion as S4 gives MES/ES 7.97% and MNQ/NQ 39.73% in mini-equivalent units. The micro share of the combined pair is 7.38% for the S&P 500 and 28.43% for the Nasdaq-100. Nasdaq micro turnover changed substantially between the two nine-month samples, which illustrates the value of estimating each symbol’s volume profile for the deployment period. [FIA Q3 2026, slide 11](https://www.fia.org/sites/default/files/2026-10/Q3%202026%20ETD%20Webinar.pdf#page=11)

### S13. Taiwan Futures Exchange, global exchange liquidity indicators using the CME Liquidity Tool

張雅青 and 鄭嘉玄, *國際交易所流動性資訊揭示介紹—以 CME Liquidity Tool 為例*, TAIFEX Bimonthly, February 2025, pp. 22–25. The authors report CME tool measurements weighted by the time that quotes were in force. Figure 2 and the accompanying text give **12.79 ticks** for the NQ best-quote spread in the Singapore trading window (08:00–20:00 local) on August 5, 2024. Figure 3 and the surrounding text report NQ best-bid and best-ask quantities of **1.1 and 1.2 contracts**, respectively, for the September 11, 2024 Chicago window (07:00–16:00 local), a CPI release day near the quarterly roll. These are selected stress sessions over two years before access. Trade-sampled spreads in a one-year feed weight observations differently. A regime with little depth and a multi-tick spread can require a larger allowance than a typical session fallback. [TAIFEX article, figures 1–3](https://www.taifex.com.tw/file/taifex/CHINESE/10/moth_all/202502_all.pdf#page=24)
