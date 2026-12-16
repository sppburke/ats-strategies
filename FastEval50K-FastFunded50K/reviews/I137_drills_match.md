Updated `verify_adapted/` only. All 130 cases now reach their assertions. The reviewed output matches the original failure report byte for byte.

**One fixed-kit failure remains.** `F6_duplicate_paper` requires zero UI actions. The kit inspected the indicator using Ctrl+I and Cancel, refused the duplicate, and closed neither chart. I preserved the assertion and marked it as exceeding R150 F6.

- [Interface adaptations](verify_adapted/MATCH.md)
- [Remaining failure assessment](verify_adapted/KIT_FIXES.md)
- [Fixed-kit results](verify_adapted/RESULTS_FIXED.txt)

Both runs used offline stubs and the masked box folder. Neither kit was modified.

fixed kit: 129 PASS, 1 FAIL, 0 ERROR  
reviewed copy: 0 PASS, 130 FAIL, 0 ERROR  
NOT COMPLETE