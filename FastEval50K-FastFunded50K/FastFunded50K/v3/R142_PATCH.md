# FastFunded50K v3 as installed: R142's one required patch applied (16 Dec 10:42 CT)

R142 (reports/R142_ff3_toolsff.md, "Required code fix - Incorrect intermediate averages on order objects") gave the exact patch
(insert before line 1543 inside FundedFillView()) and the SHA-256 of the patched source it tested:
d26e1c52fb624b498a9b3279fdf1fb7c89be3f6d6b54401ea02151c6cd08716c. The session applied the patch; the result has exactly that hash, so
it is the reviewer's tested source (no re-review: owner, 16 Dec, "Make sure to avoid review churn"). Offline compile against the
installed NinjaTrader 8.1.9.1 assemblies: clean (compile_receipt_patched.txt, compile_SHA256SUMS_patched; tag fastfunded_1216d).
The copy R142 read is kept as FastFunded50K_v3_as_reviewed.cs (489aca7f...).
