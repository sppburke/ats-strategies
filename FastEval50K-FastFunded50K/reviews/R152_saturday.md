# Fact-check of `SATURDAY_1219.md`

**The checklist needs corrections before Saturday.** The product selection is correct. The most consequential omissions concern the funded agreement’s DLL language, payout eligibility, account eligibility, and safeguards against premature trading.

I checked all 191 lines, including 305 file-and-line references across 32 cited files. All references resolve, although several support only part of the associated claim. I also checked the referenced strategy implementations and drill instructions. I worked alone, offline and read-only. No files were changed.

## 1. Findings that affect money or rule compliance

| Checklist lines | Finding | Severity |
|---|---|---|
| 18, 24, 31 | Missing eligibility checks and a material US-location restriction relevant to the Chicago VPS | Critical |
| 25, 190 | Incomplete automation clause and overstated certainty about written consent | High |
| 26–28, 189 | Funded minimum-day conflict is incompletely explained | High |
| 28 | Missing $2,000 bot reserve, payout reconciliation and earlier discretionary live transition | Critical |
| 28, 32, 48 | Funded agreement explicitly specifies a DLL despite the customization page offering DLL OFF | Critical |
| 30–35 | Purchase and VPS prerequisites conflated. Several proposed stop conditions are presented as established requirements | High |
| 41, 123–125 | Earlier qualification requirements need explicit reconciliation with the owner's new purchase date | Critical |
| 52, 65 | Activation timing overstated and setup estimates incorrectly totaled | Medium |
| 59 | Unsupported credential-storage requirement and incomplete account-refusal diagnostic | Medium |
| 79–108 | Missing setup prerequisites and verification steps | High |
| 117–119 | Verifier capabilities and guarantees overstated | Medium |
| 124–125 | Missing protections against unintended ordinary entries and an unsafe first-trade exit assumption | Critical |
| 132, 152–155 | Q9 is operationally settled. Drill prerequisites and a runbook scheduling conflict are missing | High |
| 149–174 | Incomplete trading-time rules, unsupported holiday payout claims and missing daily checks | High |
| 182–191 | Several unknowns described as resolved before evidence exists | Medium |

## 2. Exact required text patches

Line numbers below refer to the original checklist. Replacement and insertion blocks are intended to be usable directly.

For brevity, the source references below use these abbreviations.

| Reference | Source |
|---|---|
| `G` | `NOTES/GOLIVE_1216.md` |
| `F` | `NOTES/FASTEVAL50K_STATE.md` |
| `P` | `NOTES/PLAN_1217_thursday.md` |
| `S` | `impl_livehost/SETUP_HOST.md` |
| `I` | `impl_livehost/INSTALL_LIVE.md` |
| `Q` | `impl_livehost/OPEN_QUESTIONS.md` |
| `V` | `impl_livehost/verify_live_install.ps1` |
| `R146` | `reports/R146_livehost.md` |
| `L` | `firm-rules/lucid-report.md` |
| `A` | `firm-rules/pages/lucid/notes/agreement.txt` |
| `T` | `firm-rules/pages/lucid/pages/terms-render.txt` |
| `FAQ` | `firm-rules/pages/lucid/notes/faq-official.html.txt` |
| Numeric article ID | Corresponding `.txt` file under `firm-rules/pages/lucid/notes/` |

### A. Before paying

#### Patch 1 — Lines 3–5. Timing and authority

The dates and December time conversions are correct. The schedule omits the prerequisite for Sunday's multi-micro start and the separate Monday restart consent. References to Eastern times also make “all times CT” imprecise.

**Replace line 3 with**

> **Date / time zone.** Saturday 19 Dec 2026. Operational times are US Central (CT). Quoted Lucid rules retain their published Eastern times, with CT conversions where applicable. (`F:11`, `S:10`)

**Replace line 5 with**

> **Sequence after Saturday.** The owner switches off the ordinary one-micro DEMO row after Friday's 14:35 check and before Sunday 17:00 CT. Sunday 20 Dec at 17:02 CT is the planned multi-micro DEMO start, conditional on a clean completed one-micro trade, reconciliation and successful checks. Monday 21 Dec, the owner switches off after the 14:35 check. D1 is planned for 18:30 and D2 around 20:00, with the owner present. D2 requires clean D1 completion, restored charts and explicit restart consent that evening. Tuesday 22 Dec is the earliest Stage 2 trade, one micro, only after successful qualification and the owner's explicit go. (`F:166-188`, `P:40-48`, `I:13,128`)

The ordinary DEMO prerequisite is explicit in `bot/ord_fe/RUNBOOK_ord_fe.md:70-74`.

#### Patch 2 — Lines 18, 20 and 35. Agreement hierarchy, refunds and document identity

The hierarchy is correctly quoted. The refund statement omits the legal exception and discretionary treatment of unused accounts. The checklist should also distinguish the empty evaluation capture from the unrelated Flex agreement.

**Replace line 18 with**

> Read the actual checkout terms and the applicable LucidPro funded agreement before proceeding. The captured evaluation agreement is empty, and the separate `rules/lucid_agreement.txt` is the LucidFlex agreement. The public storefront returned HTTP 403 on 15 Dec. Current authenticated terms remain unknown. The applicable product trading agreement controls conflicting Terms of Use, which control conflicting Help Center Program Rules. Review the incorporated privacy, risk, refund and chargeback policies. (`G:287,464`, `T:8,14`, `L:199,257`)

**Append to line 20**

> The public dashboard's ordinary upgrade component links the November 28, 2025 LucidPro agreement. This establishes the captured document, without establishing the terms that will actually be presented at upgrade. Read, save and accept the applicable funded agreement again at upgrade. (`L:203`, `A:1-8`, `G:290,333`)

**Replace line 35 with**

> - [ ] **STOP 5 — Confirm the purchase deliberately.** Except where required by law, purchases are non-refundable once applied or traded. Lucid may consider a refund for an account never traded at its discretion. Individual technical problems carry no entitlement to compensation. Contact Lucid before initiating a payment dispute. (`firm-rules/pages/lucid/pages/refund-render.txt:14,20,24,28-30`, `T:111`)

#### Patch 3 — Insert after line 20. Eligibility and payment prerequisites

This is a significant omission. The Terms expressly state that someone providing documentation indicating non-US-person status represents that all account activities will be performed outside the United States. A Chicago VPS could conflict with that representation.

**Insert**

> - [ ] **A2. Confirm eligibility privately.** Confirm age 18 or older, legal capacity, unrestricted citizenship and residence, and compliance with the eligibility and background representations in the Terms and funded agreement. Check the current Restricted Countries list. Confirm the owner's actual circumstances meet the applicable requirements concerning convictions, regulatory discipline, outstanding financial obligations, payment fraud and chargebacks. (`T:16,175`, `A:86-90,233-238,431-440`, `11404636:8-11`)
> - [ ] **A3. Confirm geographic compatibility.** If documentation indicates that the owner is not a US person, the Terms require all account activities to be performed outside the United States. Resolve applicability to the Chicago VPS before provisioning or using that route. Never circumvent geographical or technical restrictions. (`T:18,77,175`, `A:137-138,217-225`)
> - [ ] **A4. Confirm account eligibility.** Maintain one user profile, accurate and complete information, and confidential login access. Confirm household limits of 10 combined evaluation and funded accounts, including no more than five funded accounts. If another household member is trading LucidLive, simulated trading by other members is prohibited. Check any applicable return-to-evaluation cooldown. (`T:30-32`, `11404617:9-18`, `16558826:71-74,89`)
> - [ ] **A5. Confirm payment ownership.** Use the owner's own payment method and accurate payment information. Verify the final charge and any separate recurring add-ons. Use a promotional code only under its applicable offer terms. (`T:107-113,149-171`)

#### Patch 4 — Line 24. VPS clearance

The absence of an express public VPS ban does not establish permission for unattended operation. The US's absence from the restricted-country list does not resolve the separate location representation.

**Replace the third cell of line 24 with**

> Provision only after the owner has checked both applicable agreements for remote-host restrictions, confirmed geographic eligibility and established that the proposed setup is compatible with the applicable terms. Public documents do not establish express unattended VPS permission. If either agreement is unavailable, the VPS condition remains unresolved. If a clause prohibits the setup, do not provision or run the account on that VPS. (`S:16-18,36-38`, `Q:108`, `L:195,205`, `T:18`)

The original prohibition quotation at `A:137-138` is accurate. Extend the §2(c) citation from `A:223` to `A:217-225`.

#### Patch 5 — Line 25. Automation and written consent

The agreement covers more than IP liability. It also expressly assigns software costs and other claims and expenses to the trader. The third-party prohibition concerns **Automated Trading Software**, rather than every kind of software.

The exact 14 December 17:49 response recorded in `G:267` is:

> “Yes, the previous answer applies to the LucidPro $50k account.”

The missing email copy is **unconfirmed**, rather than demonstrably omitted or never sent.

**Replace the second and third cells of line 25 with**

> Help Center and Terms permit compliant automation and assign responsibility for operation and errors to the trader. Funded §1(c) requires immediate written notice and prior written approval at Lucid's discretion. The trader bears software costs and indemnifies Lucid for third-party IP claims and claims, losses, damages, costs and fees arising from use. Lucid may require advance testing. Automated Trading Software owned **or developed** by any third party other than the trader is prohibited. (`11404728:24-27`, `T:76`, `A:55-67`)
>
> The owner decided “Existing reply is enough” on 16 Dec. Preserve the 14 Dec replies offline. The reply confirms LucidPro $50K generally. Explicit coverage of both bots, all self-built strategies, replacement or multiple accounts, unattended execution and the requested email copy remains unconfirmed. Check actual checkout and funded restrictions, including any testing requirement. A prohibition or incompatible new requirement requires resolution before proceeding. Do not disclose strategy details. (`F:156,232`, `G:267-270,466`, `S:22,217`, `L:195,205`)

**Insert immediately after the automation row**

> | **Prohibited conduct** | No disruptive trading, spoofing, microscalping, HFT, trading outside the best bid or offer, external or slow feeds, abusive automation, coordinated risk pooling, or trading for others. More than 50% of profits from trades held five seconds or less is the published microscalping review trigger. | Verify compliance before use. The near-pass target can become very small. The five-second criterion is a profit-share review trigger, not a universal minimum holding period. (`A:98-144`, `T:69-81`, `11404742:13-18`, `11404736:10-22`, `G:91`) |

#### Patch 6 — Lines 26–27. Minimum days and consistency

The quoted day and percentage figures are substantially correct. Four distinctions are missing.

- The three-day storefront claim can follow mathematically from 40% consistency.
- The November agreement requires **five separate qualifying days**, reset after each payout.
- The historical April agreement also specifies **35%** consistency.
- The funded payout formula uses the **current payout cycle**.

**Replace the funded portion of line 26 with**

> **Funded minimum days remain unresolved.** The payout article lists no separate qualifying-day test. The storefront advertises three days to payout, which can also be the mathematical minimum under 40% consistency. November 28, 2025 Exhibit A requires at least five separate trading days earning at least $100 each on the $50K account, with the count reset after each payout. The historical April 15, 2025 agreement specifies five $200 days, ten trading days and 35% consistency. Check the applicable agreement and dashboard objectives at purchase and again at upgrade. Do not infer zero required days from the Help Center's silence. Verify every applicable day requirement before requesting a payout. (`12890092:16-36`, `A:488,522-529`, `firm-rules/pages/lucid/notes/historical-pro-official.txt:3,521-548`, `L:139`, `G:92,344`)

**Replace the consistency formula in line 27 with**

> Evaluation has no published consistency percentage. For a newly purchased December 2026 simulated funded Pro account, the published requirement is largest single-day profit divided by total profit during the current payout cycle ≤40%, resetting after each approved payout. The 40% change applies to purchases or resets on or after 28 Nov 2025 at 15:00 EST. Check the dashboard because the live bot does not persist the necessary cycle and best-day metrics. (`12890109:12-23`, `12890092:17,30-32`, `A:535-544`, `G:76,92,344`)

The original citation to consistency article line 12 alone is insufficient for the claim that evaluation is exempt. Lines 22–23 establish funded-only applicability.

#### Patch 7 — Line 28. Payouts and drawdown

The published payout amounts are correct. They are insufficient for the owner's actual payout procedure.

| Request | Published minimum balance | Balance preserving the plan's extra $2,000 reserve* |
|---|---:|---:|
| $500 minimum | $52,600 | $54,600 |
| $2,000 first maximum | $54,100 | $56,100 |
| $2,500 subsequent maximum | $54,600 | $56,600 |

\*Calculated from `G:344`, assuming the full requested amount is debited. `L:108` says the exact gross-versus-net ledger treatment is unverified.

**Replace the funded payout portion of line 28 with**

> **Funded payouts.** Published requirements include compliance with all applicable rules and agreements, $500 minimum cycle profit, 40% maximum best-day share, any qualifying-day requirement, and a protected $52,100 buffer. Minimum request $500 at $52,600. First maximum $2,000 at $54,100. Subsequent maximum $2,500 at $54,600. The funded overview says “No simulated payout caps,” conflicting with the detailed payout schedule. Verify actual agreement and dashboard objectives. DLL OFF uses regular EOD eligibility. Requests are final. Approved amounts are deducted within minutes and disbursed within two business days. Approval timing and payout fees are unknown. Complete required identity verification before payout and check the dashboard for fees. The split is 90% to the trader and 10% to Lucid. (`12890092:9-67`, `12890069:21`, `16226068:20-28`, `L:106-108,139`, `T:95`, `A:281-293`)

**Insert immediately after line 28**

> - [ ] **Payout operating rule.** Preserve the $52,100 buffer **plus the bot's $2,000 reserve** after any debit. Disable the funded bot after session close before submitting. Do not trade while the payout is pending or being deducted. Verify the actual debit independently and perform stopped-state reconciliation before restarting. (`G:75-82,344-346`)
> - [ ] **LucidLive transition.** Payout five is the maximum simulated payout level. The risk team may initiate review or transition earlier. At least one payout is required for an account to qualify. Review any transition notice promptly, including the 24-hour cashout election window. Stop the bot and review the separate live agreement, rules, fees, margins and scaling before any LucidLive trading. (`16558826:9-24`, `L:166-168`, `A:329-336`, `G:347`)
> - [ ] **Drawdown.** The $2,000 MLL trails the highest closing balance and locks at $50,100 after exceeding $52,100. Reaching the MLL can breach the account. Exact open-equity enforcement, sampling frequency and equality treatment remain unresolved. The bot's conservative intraday-touch sizing does not establish Lucid's enforcement method. (`12890136:10-22`, `A:76-77,507-517`, `L:80-84,256`, `G:89`)

The original “KYC if prompted” reflects the FAQ, but `T:95` expressly requires identity verification before payout or opening a live trading account.

#### Patch 8 — Lines 32, 47–48. DLL OFF and the contradictory agreement

**This is the most important checkout correction.**

The customization article explicitly says:

> “No Daily Loss Limit is applied during either the evaluation or funded phase” (`16226068:20`).

The captured funded agreement says:

> “There shall be a Daily Loss Limit” (`A:496`).

Its $50K column lists $1,200 static and 60% peak EOD profit scaling. It does not expressly describe the OFF configuration.

**Replace line 32 with**

> - [ ] **STOP 2 — Product configuration.** Do not pay if LucidPro $50K Evaluation, DLL OFF for **both evaluation and funded**, or TDV/NT (CQG) is unavailable. The public customization article permits DLL OFF, while the captured funded Exhibit A states that a DLL applies. Verify that the actual applicable terms recognize the purchased OFF configuration in both phases. Resolve contradictory binding wording before paying. (`16226068:14-22,35-43`, `A:488-505`, `T:14`, `G:88,289-290`, `S:25-27`)

**Replace line 48 with**

> - **Reason.** Neither bot enforces Lucid's DLL. Funded preset 11 has `fDayLossCap=0`. DLL ON is incompatible with this plan. The published ON schedule is $1,200 fixed in evaluation and initially funded, switching after a close above $52,100 to 60% of the highest end-of-day account **profit**, which does not decrease. The funded overview uses “Balance” wording, while the dedicated DLL formula and Exhibit A use profit. A DLL hit is a soft breach, restricting further trading provided the MLL has not been reached. Buying DLL ON does not itself lock or breach an account. The Help Center says restriction lasts until the next trading session. Exhibit A says until 18:00 EST the following day. DLL OFF costs more and uses regular EOD payouts. An active configuration cannot be changed. A different configuration requires a new purchase. (`12890122:9-33`, `12890069:11-18`, `16226068:14-22,28,43`, `A:493-505`, `G:88,289`)

The checklist correctly selects OFF. Its statement that buying ON “breaks/locks the account” incorrectly turns the go-live analysis's compatibility warning into a firm enforcement rule.

#### Patch 9 — Lines 30–34 and 41. Separate purchase and provisioning gates

`S:20` permits host preparation before purchase once the agreement check passes. It does not make the price cap or every proposed economic threshold a VPS prerequisite.

The sources also do not prescribe each of the checklist's new STOP thresholds as an owner decision. They are reasonable compatibility checks and should be identified accordingly.

**Replace line 30 with**

> ### Stop conditions for the applicable action

**Replace line 31 with**

> - [ ] **STOP 1 — VPS.** Do not provision or use the VPS if either agreement cannot be checked, the proposed remote-host arrangement is prohibited, or geographic compatibility remains unresolved. (`S:16-18,38`, `R146:111-113`, `T:18`)

**Replace lines 33–34 with**

> - [ ] **STOP 3 — Plan compatibility.** Before paying, compare the actual checkout and applicable agreement against the assumptions in Section A, including automation, minimum days, consistency, payout eligibility, buffer, caps, drawdown, contract size and news trading. Bring material differences back to the owner for reassessment. The listed thresholds describe the current plan assumptions. (`G:87-98,267-270,287-290`)
> - [ ] **STOP 4 — Budget and exclusivity.** Before paying, the owner must set a cumulative evaluation-fee cap and confirm one active MNQ/NQ/MES/ES prop route at a time. Do not proceed if the purchase would exceed that cap or violate this operating decision. Lucid prohibits opposing positions across accounts and firms, including correlated instruments. The single-route restriction is the owner's conservative compliance procedure. (`G:277-283`, `Q:65-70`, `11404734:13-17,30-37`, `L:183`)

**Replace line 41 with**

> The owner purchases by hand on Saturday 19 Dec. This dated decision supersedes the earlier purchase-after-drills sequence in `G:292`, `S:19-21` and `Q:13,111`. It does not authorize trading or certify that qualification has passed. Before payment, check the available calibration and review evidence, the agreement checks, automation decision, host decision, fee cap and route exclusivity. Preserve outstanding R1/R3/R5/R6 qualification, tool-review and live-approval requirements before live installation or trading. (`F:28,156,160-163,182-188`, `G:396-403,414-421,432-450`, `I:13-16`)

### B. Purchase and private records

#### Patch 10 — Lines 43, 49 and 51. Product, pricing and profit target

B1–B5 identify the right purchase. The public evidence does not establish every field or default in authenticated checkout.

**Replace line 43 with**

> ### Required product choices and final checkout verification

**Replace line 49 with**

> - **Later evaluation configuration.** Lucid's profit target is $3,000. The owner chose `ProfitTarget=3025`. Do not configure or enable a row on Saturday. The code's separate `FirmPassProfit=3000.0` comparison can mark `PASSED` at that threshold, subject to a `1e-6` tolerance. Confirm the actual pass on Lucid's dashboard after fees settle. The funded bot uses `ProfitTarget=3000` as an unused setting. (`G:87,173,333`, `I:140,177,243-246`, `R146:156`)

**Append to line 51**

> These are advertised calculations captured on 30 Nov, not verified authenticated checkout charges. Confirm the TDV/NT total and discount actually applied before paying. Evaluation resets are separately purchased, neither automatic nor free. Confirm any additional subscriptions or data charges separately. (`L:17,25,55,258`, `11404620:9-14`, `T:107-113`)

The original $223.00, $156.10 and $156.00 figures are correct.

#### Patch 11 — Lines 52 and 56–59. Activation and private storage

**Replace line 52 with**

> - [ ] **B7. Complete payment by hand and allow activation.** Most accounts become tradeable in 5–15 minutes. Allow 15–30 minutes in busy periods before opening a support ticket if the account remains unavailable. Longer or scheduled activation is possible. Saturday TDV/NT activation and support response times are unknown. The published Sunday activation notice concerns Rithmic. (`FAQ:48-51,161-165,199-200`, `firm-rules/pages/lucid/notes/contact-official.html.txt:27-28`)

**Append to line 56**

> Save the accepted checkout agreement privately at purchase. At funded upgrade, save the agreement actually presented and accepted, in addition to any earlier review copy. (`G:290,333`, `S:27,38,217`)

**Append to line 57**

> Retain the private receipt and dashboard order history. Timestamp, options and amount are owner recordkeeping fields for the fee-cap check. (`FAQ:150,165`, `G:278,334`)

**Replace line 59 with**

> - [ ] **Owner-only access.** The owner creates or uses the single Lucid profile, completes dashboard authentication personally and obtains issued Tradovate access through the private onboarding channel. Never place credentials in this checklist, shared files, repositories or agent communications. Privately verify the exact intended evaluation account, including that its name is not wholly numeric. The complete first-fault diagnostic is `HOLD: plain numeric account refused (no new entries until restart)`. An alphanumeric name still requires owner verification. (`T:30-32`, `firm-rules/pages/lucid/notes/chrome-setup.html.txt:51-53,59-62`, `S:6-9`, `R146:142`)

“Password manager only” is unsupported by the cited sources. They require confidentiality and owner-controlled entry.

### C. Windows VPS setup

#### Patch 12 — Lines 65–71. Timing, transfer arrangements and uptime

The eleven estimates add to **112–190 minutes**, or **1 hour 52 minutes–3 hours 10 minutes**. They exclude checkout, agreement review, activation wait and Sunday quote verification. The individual estimates are planning judgments without measured source durations.

**Replace line 65 with**

> Follow `SETUP_HOST.md` Steps 1–11. The individual durations are unsourced planning estimates. Their sum is approximately 1 h 52 min–3 h 10 min, excluding agreement review, purchasing, activation delays and deferred market-open checks. Actual completion time is unknown. After the agreement prerequisite passes, Steps 1–3 and 7–11 may be prepared before purchase, with account-dependent confirmations deferred. (`S:16-21,31-221`, `FAQ:49-51,165`)

**Insert after line 69**

> - [ ] The owner provides the Windows installation and a private transfer channel for the verifier and, later, approved pinned source. Verify the published Windows requirements before installation. Confirm Windows Update policy prevents unattended mid-session reboot and that disconnecting RDP preserves the running trading desktop. The live single-strategy RAM requirement remains unknown. (`Q:109`, `S:37-45`, `I:41-44`)

#### Patch 13 — Lines 76–79. Installation and cached data

The original settings are correct. The explicit remedy for bars loaded under the wrong time zone is missing.

**Insert after line 78**

> - [ ] If historical bars were loaded under another time zone, close NinjaTrader and move `Documents\NinjaTrader 8\db\{minute,tick,day,cache}` aside before reloading. Changing the time zone does not convert existing cached bars. Restart NinjaTrader after saving the corrected settings. (`S:73-78`)

**Append to line 79**

> Confirm applicable Desktop licensing and connection permissions. The exact additional license requirement is unknown. If another build is required, record its exact version and pause for compilation and behavior verification before live use. (`S:69-70,80`, `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:30-31,116-117`)

#### Patch 14 — Lines 82–88. Data charges, emergency routes and weekend checks

The $112 statement is correctly transcribed from the setup page. However, `L:217` explicitly qualifies its scope.

**Replace line 82 with**

> - Complete the CME subscriber agreements according to the owner's genuine classification. The captured setup guide quotes included non-professional Qualification Account exchange data and $112 per exchange per month for professionals. This wording follows a Rithmic statement. Verify the actual CQG entitlement and charges before accepting any paid service. CQG-specific funded and live pricing remains unknown. (`S:90-92`, `L:217,229`, `firm-rules/pages/lucid/notes/chrome-setup.html.txt:65`)

**Insert after line 87**

> - [ ] Verify the second emergency route in NinjaTrader Control Center, using Orders and Positions to locate manual Cancel and Close. Maintain the separate Tradovate web/mobile route. Both must be available before the first live trade. Do not place a test order. (`G:383-388`, `S:93-96`)

**Replace line 88 with**

> - [ ] **Deferred market-open check.** Saturday is outside normal trading hours. After the expected Sunday 20 Dec 17:00 CT reopen, the owner must reopen NinjaTrader if closed for backup, connect only the intended account, and verify live `MNQ 03-27` bid, ask and last updates. Keep zero strategy rows. Record the check as pending until verified. (`11404729:9-15`, `S:106-112,180,212`)

#### Patch 15 — Lines 91, 93–96 and 99. Setup confirmations

**Append to line 91**

> At Stage 1 require 120 valid cash sessions, at least 20 ranges, a positive finite yardstick and neither history warning. Resolve insufficient backfill before ordinary entries. A qualifying session ending exactly at 15:00 can be retained in history. (`S:135`, `I:192,196`, `R146:157`)

**Append to line 93**

> Confirm the actual upcoming early closes are listed correctly in the template. Merely finding a holiday entry is insufficient. If the applicable schedule cannot be verified, the holiday check remains pending. (`S:142-143`, `G:320`)

**Append to line 94**

> Later, verify both series resolve to the same ETH template, with `Trading hours=<Use instrument settings>`, `Break at EOD=True` and `Calculate=OnBarClose`. Confirm active contract, tick size and point value in the observation-start evidence. (`S:145-148`)

**Append to line 96**

> The popup also blocks disabling the row until dismissed. Strategy-generated orders do not require individual confirmation. Never enable a row merely to test this setting on Saturday. (`S:155-165`)

**Append to line 99**

> Exclude paper-test indicators and all competing strategies. Do not manually trade the dedicated account alongside the bot. After a later approved installation, confirm exactly one intended strategy row and the isolation flags required by Step 9. (`S:172-181`)

#### Patch 16 — Lines 101–108 and 117–119. Restricted verifier

The R146 corrections are present in the current files. However, R146 was a static review. It did not execute the verifier or validate the VPS configuration.

**Insert after line 101**

> - [ ] The owner confirms the Windows-edition-specific OpenSSH, forced-command and firewall configuration against applicable documentation. Place the owner-controlled verifier outside `bin\Custom`. Confirm the planned read-only PowerShell test result before relying on the verifier. No strategy source installation is authorized for this Saturday check. (`S:190-193`, `I:42-44`, `P:32`, `R146:3,125-126`)

**Append to line 108**

> A sanitized failure is expected when the required strategy source or compiled bot is absent. Keep agent access disabled until the restrictions have been confirmed. Do not install a test-box bot or substitute an unapproved live pin to obtain PASS. (`V:121-132,208-211,297-302,446-458`, `I:13-16`)

**Replace lines 117–118 with**

> - The verifier reports sanitized bot and build identifiers, expected and observed hashes, build-text and namespace checks, masked inventory, flags, counts and failure reasons. It includes hidden source files. Its DLL freshness comparison accepts a timestamp equal to or newer than the source. The on-disk MVID can be `unknown` without independently failing the verdict. (`V:166-211,224-228,261-302,325-353,402-458`)
> - A PASS establishes only the implemented disk and inventory checks against the supplied arguments. It cannot establish live authorization, runtime module identity, actual account selection, flatness, or successful strategy startup. The owner separately verifies the loaded module and matching build lines. (`I:59,72-95`, `R146:125-132`)

**In line 119 replace**

> `or user home path`

**with**

> `and never outputs user paths. The verifier uses the owner-supplied NinjaTrader directory, or resolves the local Documents directory when that argument is absent (V:152-162).`

#### Patch 17 — Lines 123–126. Prevent premature trading

This is the principal operational safety correction. The ordinary defaults are `DrillOnly=False` and `MaxMicros=40`. Order Confirmation does not protect subsequent strategy-generated orders.

Both quoted test-box hash prefixes match the current local sources. R146 predates the final funded pin, so cite `F:55-56` and `I:13-16` for the current status.

**Replace lines 123–126 with**

> - **NO bot installation, compilation, activation, strategy row creation or order entry on Saturday.** Install NinjaTrader Desktop only. Both current strategy builds have test-only approval. Neither test-box pin authorizes real-money use. Live installation requires full applicable qualification, approved live source and pin, and explicit owner approval. (`F:55-56,182-187`, `I:13-16,34-37`, `reports/R144_fasteval_live40.md:243-253,269-281`)
> - **NO Stage 1 on Saturday under the current plan.** Stage 1 is a later owner-authorized observation during active market hours after qualification. Keep the row disabled while configuring and reading back all properties. Require `BacktestChain=False`, `DrillOnly=True`, empty `DrillTimes` and `DrillAccount`, `MaxMicros=1`, both fee settings `-1`, `AccountStartBalance=50000`, `FloorOverride=0` and evaluation `ProfitTarget=3025`. Complete every Stage 1 verification and a clean shutdown before proceeding. (`I:101,126-129,171-205`, `R146:143`)
> - **NO Stage 2 before Tuesday 22 Dec, successful drills and explicit owner go.** Before enabling, reopen the saved disabled row and verify the intended account and bot, `BacktestChain=False`, `DrillOnly=False`, empty drill fields, `MaxMicros=1`, and both fee settings `-1`. Enabling authorizes ordinary entries without further order confirmation. The owner must supervise continuously with both independent emergency routes available. Entry-side cash movement can prevent a strategy-requested exit before the expected reconciliation HOLD. Independently verify flatness and zero working orders. (`I:205-213`, `R146:89-103`)
> - **NO Stage 3 until reconciliation.** Confirm actual fees and cash posting, reconcile with NinjaTrader stopped, verify cleared recovery and pending fields, correct balances, dates and floor, and no terminal status. Only then may the owner authorize the change to `MaxMicros=40`. (`I:214-217`, `R146:105-107`)
> - **NO test orders on either trading interface during setup.** (`S:93-96`, `G:386`)

The existing “unless the owner explicitly decides otherwise” wording must not imply that an earlier observation decision independently waives qualification or live-installation approval.

### D. Owner decisions

#### Patch 18 — Lines 132 and 152–155. Q9 and Monday drills

R146 correctly recorded seven unresolved questions at the time of its review. The subsequent owner decisions establish the actual drill plan.

**Replace the final sentence of line 132 with**

> R146 recorded seven open questions. Following the later 16 Dec decisions, Q3, Q4, Q5, Q6, Q7 and Q11 remain open. Q9's operational scope is settled by the Monday drill plan. (`R146:149`, `F:166-188`, `P:40-48`)

**Replace lines 152–155 with**

> - [x] **Q9 — Operationally decided.** Complete ordinary DEMO qualification and both supervised failure drills. The earlier recommendation to rely solely on the offline harness for failure injection is superseded. Monday 21 Dec is planned for D1 at 18:30 and D2 around 20:00 CT. The owner is present approximately 18:15–21:30. D2 requires clean D1 completion, restored charts and fresh restart consent that evening. An unexercised drill requires a repeat. (`F:168-175,178-187`, `P:45-47`)
> - [ ] **Scheduling discrepancy.** The deployed drill runbook still specifies separate eligible evenings. Reconcile its timing and prerequisites with the owner's same-evening decision before execution. A planned Monday time does not establish drill completion. (`bot/drills/RUNBOOK_drills_fe.md:3,20-30`, `bot/drills/QUESTIONS_drills.md:7-8,16-18,22`)

This runbook discrepancy is real. It should be resolved without reopening the owner's decision.

#### Patch 19 — Lines 135, 144 and 148. Budget and monitoring qualifications

The four- and six-attempt budget examples reproduce Q7 correctly. The approximate cost of 2.4 attempts is rounded rather generously.

**Replace the parenthetical figures in line 135 with**

> `(at the captured $156.10 price, four purchases cost $624.40, six cost $936.60, and the historical 2.4-account average corresponds to $374.64. Recalculate using actual charges. These historical averages do not guarantee a pass.)`

Sources are `Q:67-70`, `G:278`, and `2026-12-14-fast-pass/README.md:39-40`.

**Append to line 144**

> A current `verify`-only authorization does not authorize monitoring state or log contents. The future watcher requires separate owner approval and delta review. Independent exposure evidence is required for reliable flatness alerts. Deploy the chosen monitoring arrangements before unattended operation. (`S:193,197`, `G:366-368`, `R146:155`)

**Replace line 148 with**

> 2. Keep the exact pre-tested `RECOVERY.md` §2 and §6 PowerShell snippets saved locally for the owner, with the owner entering the required paths privately. Existing DEMO helpers cannot be reused unchanged for the live account. (`G:372-377`, `Q:45-49`)

### E. Trading hours and holidays

#### Patch 20 — Lines 149–151. Shortened-session policy

“Zero risk” is copied from the recommended option in `Q:99`, but it is unsafe as an operational assurance. Disabling alone does not reliably flatten existing exposure.

**Replace lines 149–151 with**

> - [ ] **Q11. Decide before the shortened session begins, including the preceding evening's trading window.**
>   1. **Recommended.** Keep the strategy disabled throughout every shortened holiday session. Independently confirm flatness and zero working orders before and after normal switch-off. Disabling alone does not reliably remove exposure.
>   2. Keep enabled only after verifying the applicable early close in the ETH template and arranging active owner supervision from at least 15 minutes before exchange close. Close all exposure before the applicable earlier deadline. (`Q:95-100`, `G:318-320,332`, `I:226-237`)

#### Patch 21 — Line 162. Published trading deadlines

The Help Center and funded agreement use different wording. The checklist should preserve the stricter funded requirement.

**Replace line 162 with**

> - **Trading hours.** Normal Pro trading resumes at 17:00 CT Sunday–Thursday. The Help Center requires positions closed by 15:45 CT Monday–Friday, describes automatic closure at that time and says holding past that normal cutoff does not itself fail the account. The funded agreement requires all trading closed **prior to 16:45 ET or prior to market close, whichever is sooner**, and describes automatic flattening shortly before session end. Follow the earlier deadline and do not rely on automatic closure. On altered-hours holidays, be flat before the market closes. Follow CME holiday protocol and verify Lucid's notices. The FAQ also says overnight holding is prohibited on simulated accounts due to the daily maintenance window. Confirm how that wording applies to the planned evening-to-morning trading slot and never carry exposure across the daily close. (`11404729:9-15`, `A:69-72,155-163,559-562`, `FAQ:88-93`)

The original conversion from 16:45 EST to 15:45 CT is correct for these December dates.

#### Patch 22 — Line 163. Actual bot timing logic

The go-live summary simplifies the underlying implementation. The current strategy takes the earlier of the slot cutoff and the session-based cutoff.

**Replace the parenthetical timing formula in line 163 with**

> Ordinary entry cutoff is the earlier of the slot's last-fill time and `sessionEnd − 30 minutes`. The ordinary exit deadline is the earlier of the slot's flat time and the saved session end minus one minute. The configured platform session-close exit is 30 seconds. VORB suppresses entries on qualifying shortened sessions. The evaluation night slot and midday strategy depend on accurate session-template timing. Funded preset 11 disables the night slot. (`bot/impl_v43/FastEval50K.cs:35-44,2610-2614,2869-2874,4251-4263`, `bot/impl_ff4/FastFunded50K.cs:2463-2470,2705-2708,2965-2969`, `I:117,150`, `R146:157`)

#### Patch 23 — Lines 169–172. Holiday calendar evidence

The dates and weekdays are correct. The captured material identifies December 24 as shortened but does not establish the exact holiday close, the Christmas or New Year exchange timetable, or the corresponding bank settlement dates.

`L:238` describes a **November 11** bank-holiday notice. It does not establish December 25 or January 1 settlement behavior.

**Replace lines 169–172 with**

> | Sat 19–Sun 20 Dec | Normal published weekend schedule. Sunday 17:00 CT is the expected reopen. | Complete the deferred live quote check after reopening. No VPS strategy activation. (`11404729:13-14`, `S:112,180`) |
> | Thu 24 Dec — Christmas Eve | Shortened session identified in the project plan. Exact exchange close and applicable Lucid deadline remain unknown until verified. | Check CME hours, Lucid notices and the ETH template before the session beginning Wednesday evening. Apply Q11. (`G:90,98,320`, `P:48`, `S:142`, `A:69-72,156-157`) |
> | Fri 25 Dec — Christmas Day | Exact exchange closure and reopening timetable unknown in the cited sources. | Verify the relevant trading sessions and reopening before enabling. No specific payout settlement date is established. (`A:69-72,156-157`, `12890092:62-67`) |
> | Thu 31 Dec–Fri 1 Jan — New Year period | Exact exchange and Lucid holiday hours unknown in the cited sources. | Verify the schedule, notices and ETH template before the affected sessions. Apply Q11 wherever hours are shortened. No specific bank settlement delay is established. (`G:320`, `A:69-72,156-157`, `12890092:62-67`) |

#### Patch 24 — Line 174. Daily checks and inactivity

The original daily checklist omits the pre-session and rollover checks. It also incorrectly implies the qualifying P&L must be positive.

The inactivity policy expressly says **“at least a net profit or loss of 1$ within 30 calendar days.”**

**Replace line 174 with**

> - **Pre-session.** Before 17:00 CT for evaluation or 08:30 CT for funded, verify green connection, flat positions, zero working orders, active contract, advancing heartbeat and no HOLD or terminal status.
> - **After slot flats.** Check positions and orders at 08:35, 11:20, 14:35 and 15:35 CT. Funded has no 08:35 check. Apply earlier holiday deadlines whenever applicable.
> - **Rollover.** Roll on NinjaTrader's rollover date while flat.
> - **Inactivity.** Ensure trading results in at least $1 net profit **or loss** within every 30-calendar-day period. Dormant accounts are permanently deleted. Breached evaluations are deleted after 30 days without reset. A holiday pause does not reset or extend either deadline. (`G:318-324`, `I:218`, `11404632:9-15`, `A:309-322`)

### F. Unknowns register

#### Patch 25 — Lines 182–191. Replace premature conclusions

**Replace the status cells of the following rows**

| Line | Exact replacement status |
|---|---|
| 182 — U1 | Published simulated commission is $0.50 per side, implying $1.00 round turn. Actual all-in debit remains unknown until Stage 2 trade 1 and manual statement/cash reconciliation. (`11508978:9,13`, `L:219`, `G:458`) |
| 183 — U2 | Establish from Stage 2 executions, cash postings and reconciliation. Do not infer the posting model from DEMO. (`G:35,39,459`, `I:213`) |
| 184 — U3 | Check DEMO startup diagnostics and repeat on Lucid during Stage 1. A deferred Connecting/Connecting event requires stopping before Stage 2 until C4 is resolved, even if the observation later clears. (`G:54-61,460`, `I:198`) |
| 185 — U4 | Host choice decided. Record Windows edition/build at Step 1. Required Windows version, actual single-bot RAM requirement and applicable connection-mode requirements remain subject to verification. (`F:160`, `S:37,42,44,77`) |
| 186 — U5 | Test at Step 5 when activation and connection are available. Acceptance remains unknown until successful login or confirmation. Record and verify any required alternative build. (`S:70,80,109`, `G:462`) |
| 187 — U6 | Observe through Stages 1–3, including trade-1 identifiers, subsequent restart and the first observed 17:00 CT rollover. Keep unresolved until evidence confirms behavior. (`G:109-116,463`, `R146:154`) |
| 188 — U7 | Check actual price, promotion and applicable agreements on Saturday. Preserve any unresolved items and verify the funded agreement actually presented at upgrade. (`G:287-290,464`, `S:27,38`) |
| 189 — U8 | Check Saturday's agreements and later dashboard objectives. Minimum days, open-equity enforcement and exact breach timing remain unknown wherever the documents do not resolve them. Verify again at upgrade and before payout. (`G:89,92,344,465`, `L:82,139,256`) |
| 190 — U9 | Owner accepts the existing reply. Explicit coverage of both bots and all intended account arrangements, and the requested email copy, remain unconfirmed. Preserve the original replies privately. (`F:156`, `G:267,466`, `S:22,217`) |
| 191 — U10 | Both DEMO drills are required under the corrected operational schedule. Planned for Monday 21 Dec, with separate restart consent and successful completion required before Stage 2. (`F:172-188`, `P:45-47`) |

## 3. Checks that passed

The following important claims are supported without substantive correction.

- **Purchase:** one LucidPro $50K evaluation, DLL OFF, TDV/NT through CQG. No Rithmic selection.
- **Pricing:** advertised $223 list, $156.10 discounted and $156 reset. Actual checkout price and discount validity remain unknown.
- **Evaluation:** $3,000 firm target, $3,025 owner configuration, one-trading-day pass possible, no published evaluation consistency requirement.
- **Risk:** $2,000 EOD trailing MLL, $52,100 initial trail and $50,100 locked floor.
- **Capacity:** four minis or 40 micros in the evaluation and simulated funded account. This is the firm maximum, and the first authorized trade remains one micro.
- **Platform:** NinjaTrader 8.1.9.1, Central time, `MergeBackAdjusted`, `Recalculate`, `MNQ 03-27`, minimum 300 calendar days of one-minute history, 120 valid cash sessions and 20 steady-state sizing ranges.
- **Host:** the eleven setup steps are in the correct order. The restricted SSH controls and stopped-platform backup requirements reflect the applied R146 corrections.
- **Authorization:** neither current strategy build is approved for real-money operation.
- **Privacy:** no actual account identifiers, personal names, email addresses, credentials or VPS provider names were found in the checklist.

The corrected checklist can serve as the Saturday purchase and setup procedure. The actual agreements, eligibility, checkout configuration and host checks must still be verified by the owner. This review grants no trading authorization.

RESULT: CHECKLIST READY AFTER FIXES