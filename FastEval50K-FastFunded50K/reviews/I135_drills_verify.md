Implemented [verify/run.sh](verify/run.sh) with **130 independent acceptance cases** covering F1–F12 and all 16 additional R150 cases.

- Reviewed copy — **130 FAIL, 0 PASS, 0 errors**. A repeat run produced identical results.
- [EXPECTED_ON_REVIEWED.txt](verify/EXPECTED_ON_REVIEWED.txt) records every result.
- [README.md](verify/README.md) documents invocation, isolation, case coverage and interface dependencies.

I corrected three initially passing cases involving fee tolerance, invalid duration and missing READY. The existing missing-consent restart rejection remains a control.

Testing used the workspace’s existing network isolation, masked box paths and offline stubs. Nested `--unshare-net` was blocked by the workspace. I did not inspect or run the in-progress kit.

IMPLEMENTED