**Scope — PASS.** Both supplied diffs match their files exactly. The script adds only the v41 selector and usage updates. It correctly selects `review_live38` and `impl_v41`. The pin file also intentionally activates V40.

**Pin validation — PASS.** Empty and malformed V41 values are refused with exit 2. The selector requires exactly 64 lowercase hexadecimal characters. Read-only tests confirmed this behavior.

**Hash enforcement — unchanged.** Review-pack, implementation and retained-copy mismatches all abort staging. One inherited limitation remains at `stage_fe.sh.proposed` lines 30–31. A final destination hash mismatch suppresses the success message but does not prevent installer step 13 from running. A simulated mismatch confirmed this. Absolute protection against a changed destination therefore cannot be claimed.

**Regression — PASS.** The v40 and v39 branches and all shared staging logic are byte-identical to the approved version. Filling V40 intentionally enables the fallback build.

**Required fixes — none.** The final destination check limitation predates this change and falls outside the requested delta review.

RESULT: DELTA READY