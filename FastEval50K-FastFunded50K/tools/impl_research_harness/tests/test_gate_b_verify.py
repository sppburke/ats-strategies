"""Unit tests for Gate B NT8 Strategy Analyzer verification and manifest pinning."""

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from harness.gate_b_verify import (
    compare_payout_csvs,
    compare_trade_csvs,
    main,
    verify_bar_trade_linkage,
    verify_meta,
    verify_output,
    write_gate_b_manifest,
)

MVID = "11111111-2222-3333-4444-555555555555"
TRADE_COLS = "entry_time,exit_time,side,n,entry,exit,type,account,x_after,why,stop_ticks,target_ticks,floor,yardstick"
ALIAS_COLS = "entry_time,exit_time,side,n,entry,exit,typ,acc,x_after,why,stop_t,target_ticks,floor,yardstick"
FUNDED_COLS = "entry_time,exit_time,side,n,entry,exit,typ,acc,x_after,why,stop_t,floor"


def make_meta(inst="MNQ 12-26", grid_inst="MNQ DEC26", *, grid=None, base=None, **top):
    sa = {
        "textBox": grid_inst,
        "NinjaScriptBasePropertyGridEditorPDEX_From": "01/01/2026",
        "NinjaScriptBasePropertyGridEditorPDEX_To": "06/30/2026",
        "PART_editor": "Minute",
        "BarsPeriodPropertyGridEditorPDEX_PDEX_Value": 1,
        "BarsPeriodPropertyGridEditorPDEX_PDEX_MarketDataType": "Last",
        "StrategyAnalyzerTabPropertiesPropertyGridEditorBacktestType": "Backtest",
        "StrategyBasePropertyGridEditorPDEX_TradingHoursInstance": "<Use instrument settings>",
        "StrategyBasePropertyGridEditorPDEX_IsTickReplay": False,
        "StrategyBasePropertyGridEditorPDEX_OrderFillResolution": "Standard",
        "StrategyBasePropertyGridEditorPDEX_Slippage": 0,
        "StrategyBasePropertyGridEditorPDEX_IsFillLimitOnTouch": False,
        "FastEval50KPropertyGridEditorPDEX_BacktestChain": True,
        **(grid or {}),
    }
    return {
        "status": "ok",
        "error": None,
        "strategy_display": "FastEval50K",
        "param_class": ["FastEval50K"],
        "instrument_applied": inst,
        "from_applied": "01/01/2026",
        "to_applied": "06/30/2026",
        "bar_type_applied": "Minute",
        "bar_value_applied": 1,
        "trading_hours_applied": "<Use instrument settings>",
        "tick_replay_applied": False,
        "fill_resolution_applied": "Standard",
        "base_settings_applied": {"Slippage": 0, "IsFillLimitOnTouch": False, **(base or {})},
        "params_applied": {"BacktestChain": True},
        "params_missing": [],
        "param_mismatch": {},
        "settings_off": {},
        "notes": [],
        "ntlog_errors": [],
        "settings_actual": sa,
        **top,
    }


def write_file(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class VerifyMetaTests(unittest.TestCase):
    def test_clean_meta_passes_both_contract_aliases(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for i, (exp, app, grid) in enumerate((("MNQ 12-26", "MNQ 12-26", "MNQ DEC26"), ("MNQ DEC26", "MNQ DEC26", "MNQ 12-26"))):
                with self.subTest(expected=exp, applied=app, grid=grid):
                    p = write_file(root, f"m{i}.json", json.dumps(make_meta(app, grid)))
                    res = verify_meta(p, "FastEval50K", exp, "2026-01-01", "2026-06-30", {"BacktestChain": True})
                    self.assertEqual((res["status"], res["instrument"], res["failed_checks"]), ("PASS", "MNQ 12-26", []))

    def test_invalid_settings_and_ntlog_error_fail(self):
        cases = (
            ("slippage", {"base": {"Slippage": 1}, "grid": {"StrategyBasePropertyGridEditorPDEX_Slippage": 1}}, "slippage_zero"),
            ("fill_limit", {"base": {"IsFillLimitOnTouch": True}, "grid": {"StrategyBasePropertyGridEditorPDEX_IsFillLimitOnTouch": True}}, "fill_limit_on_touch_false"),
            ("tick_replay", {"tick_replay_applied": True, "grid": {"StrategyBasePropertyGridEditorPDEX_IsTickReplay": True}}, "tick_replay_off"),
            ("params_missing", {"params_missing": ["BacktestChain"]}, "runner_no_param_drift"),
            ("date_window", {"to_applied": "06/29/2026"}, "date_range_exact"),
            ("status", {"status": "error"}, "status_ok_no_error"),
            ("ntlog_txt_error", {"ntlog_errors": ["2026-01-05 09:31:00:000|3|4|Synthetic ntlog failure"]}, "ntlog_errors_zero"),
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, kwargs, expected_fail in cases:
                with self.subTest(case=name):
                    p = write_file(root, f"{name}.json", json.dumps(make_meta(**kwargs)))
                    res = verify_meta(p, "FastEval50K", "MNQ 12-26", "2026-01-01", "2026-06-30")
                    self.assertEqual(res["status"], "FAIL")
                    self.assertIn(expected_fail, res["failed_checks"])
                    self.assertNotIn("Synthetic ntlog failure", json.dumps(res))


class VerifyOutputTests(unittest.TestCase):
    def test_clean_eval_and_funded_outputs_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            eval_p = write_file(root, "eval.txt", f"FastEval50K v48, module {MVID}, Calculate=OnBarClose\nDone.\n")
            res_eval = verify_output(eval_p, "FastEval50K v48")
            self.assertEqual((res_eval["status"], res_eval["build_mvid_present"]), ("PASS", True))
            self.assertNotIn(MVID, json.dumps(res_eval))

            funded_p = write_file(
                root,
                "funded.txt",
                f"FastFunded50K v9, module {MVID}, Calculate=OnBarClose\n"
                "FastFunded50K: funded range COMPLETE, requested 2026-06-30, primary 2026-06-30, "
                "secondary 2026-06-30, historical data exceptions=False\n",
            )
            res_f = verify_output(funded_p, "FastFunded50K v9", require_funded_complete_date="2026-06-30", expected_exceptions=False)
            self.assertEqual((res_f["status"], res_f["funded_complete_verified"]), ("PASS", True))

    def test_forbidden_tokens_and_missing_funded_complete_fail(self):
        bad_lines = ("FAILED export", "Error on calling 'OnBarUpdate'", "NullReferenceException", "Unbound series", "Reused funded FPX", "fill unconfirmed")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            hdr = f"FastEval50K v48, module {MVID}, Calculate=OnBarClose\n"
            for i, line in enumerate(bad_lines):
                with self.subTest(token=line):
                    res = verify_output(write_file(root, f"bad_{i}.txt", hdr + line + "\n"), "FastEval50K v48")
                    self.assertEqual((res["status"], res["forbidden_hits_count"]), ("FAIL", 1))
                    self.assertIn("zero_forbidden_lines", res["failed_checks"])

            missing = write_file(root, "no_done.txt", f"FastFunded50K v9, module {MVID}, Calculate=OnBarClose\n")
            res_m = verify_output(missing, "FastFunded50K v9", require_funded_complete_date="2026-06-30")
            self.assertEqual(res_m["status"], "FAIL")
            self.assertIn("funded_range_complete_exact", res_m["failed_checks"])

    def test_expected_range_line_parity_stays_fail_closed(self):
        line = ("FastFunded50K: funded range FAILED, final settlement withheld, requested 2026-12-08, "
                "primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True")
        hdr = f"FastFunded50K v9, module {MVID}, Calculate=OnBarClose\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = write_file(root, "trunc.txt", hdr + line + "\n")
            self.assertEqual(verify_output(p, "FastFunded50K v9", require_funded_complete_date="2026-12-08")["status"], "FAIL")
            ok = verify_output(p, "FastFunded50K v9", require_funded_complete_date="2026-12-08",
                               expected_exceptions=True, expected_range_line=line)
            self.assertEqual((ok["status"], ok["funded_complete_verified"], ok["historical_data_exceptions"]), ("PASS", False, True))
            # Wrong date, wrong exception flag, forged forbidden text, or extra forbidden line must all fail closed.
            self.assertEqual(verify_output(p, "FastFunded50K v9", require_funded_complete_date="2026-12-07",
                                           expected_exceptions=True, expected_range_line=line)["status"], "FAIL")
            self.assertEqual(verify_output(p, "FastFunded50K v9", require_funded_complete_date="2026-12-08",
                                           expected_exceptions=False, expected_range_line=line)["status"], "FAIL")
            forged = write_file(root, "forged.txt", hdr + line + " callback exception\n")
            self.assertEqual(verify_output(forged, "FastFunded50K v9", require_funded_complete_date="2026-12-08",
                                           expected_exceptions=True, expected_range_line=line + " callback exception")["status"], "FAIL")
            extra = write_file(root, "extra.txt", hdr + line + "\nFAILED order\n")
            self.assertEqual(verify_output(extra, "FastFunded50K v9", require_funded_complete_date="2026-12-08",
                                           expected_exceptions=True, expected_range_line=line)["status"], "FAIL")


class BarTradeLinkageTests(unittest.TestCase):
    BARS = (
        "time,open,high,low,close\n"
        "2026-01-05 09:31:00.000,21000.00,21005.00,20998.00,21004.00\n"
        "2026-01-05 09:32:00.000,21004.00,21012.25,21002.00,21010.00\n"
    )

    def test_linkage_pass_and_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bars = write_file(root, "bars.csv", self.BARS)
            ok = write_file(root, "ok.csv", "entry_time,exit_time,entry,exit\n2026-01-05 09:31:00,2026-01-05 09:32:00,20998.00,21012.25\n")
            self.assertEqual(verify_bar_trade_linkage(bars, ok)["status"], "PASS")

            for name, row, reason in (
                ("entry_out", "2026-01-05 09:31:00,2026-01-05 09:32:00,20997.75,21010.00\n", "entry_outside_bar_range"),
                ("exit_out", "2026-01-05 09:31:00,2026-01-05 09:32:00,21000.00,21012.50\n", "exit_outside_bar_range"),
                ("missing_ts", "2026-01-05 09:31:00,2026-01-05 09:33:00,21000.00,21010.00\n", "missing_exit_bar"),
            ):
                with self.subTest(case=name):
                    res = verify_bar_trade_linkage(bars, write_file(root, f"{name}.csv", "entry_time,exit_time,entry,exit\n" + row))
                    self.assertEqual((res["status"], res["first_mismatch"]["reason"]), ("FAIL", reason))


class CsvComparisonTests(unittest.TestCase):
    def test_compare_trade_csvs(self):
        r1 = "2026-01-05 09:31:00.000,2026-01-05 09:32:00,1,2,21000.5,21010.25,1,1,50390.0,1,40,80,48000.00,120.5"
        r2 = "2026-01-05 09:31:00,2026-01-05 09:32:00,1,2,21000.50,21010.25,1,1,50390.00,1,40,80,48000,120.50"
        r_tick = "2026-01-05 09:31:00,2026-01-05 09:32:00,1,2,21000.75,21010.25,1,1,50390.00,1,40,80,48000,120.50"
        r_funded = "2026-01-05 09:31:00,2026-01-05 09:32:00,1,2,21000.50,21010.25,1,1,50390.00,1,40,48000.00"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nt8 = write_file(root, "nt8.csv", f"{TRADE_COLS}\n{r1}\n")
            self.assertEqual(compare_trade_csvs(nt8, write_file(root, "alias.csv", f"{ALIAS_COLS}\n{r2}\n"))["status"], "PASS")
            self.assertEqual(compare_trade_csvs(nt8, write_file(root, "funded.csv", f"{FUNDED_COLS}\n{r_funded}\n"), is_funded=True)["status"], "PASS")

            tick = compare_trade_csvs(nt8, write_file(root, "tick.csv", f"{TRADE_COLS}\n{r_tick}\n"))
            self.assertEqual((tick["status"], tick["first_mismatch"]["delta"]), ("FAIL", "-0.25"))
            rows = compare_trade_csvs(nt8, write_file(root, "rows.csv", f"{TRADE_COLS}\n{r2}\n{r2}\n"))
            self.assertEqual((rows["status"], rows["first_mismatch"]["reason"]), ("FAIL", "row_count_mismatch"))

    def test_compare_payout_csvs(self):
        mark = "# HISTORICAL DATA EXCEPTION 2026-02-03\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            nt8 = write_file(root, "p1.csv", f"{mark}date,account,amount,balance_after\n2026-02-10,1,1000.0,52000.00\n")
            drv = write_file(root, "p2.csv", f"{mark}date,acc,amount,balance_after\n2026-02-10,1,1000.00,52000\n")
            self.assertEqual(compare_payout_csvs(nt8, drv)["status"], "PASS")

            nomark = write_file(root, "p_nomark.csv", "date,account,amount,balance_after\n2026-02-10,1,1000.00,52000.00\n")
            self.assertEqual(compare_payout_csvs(nt8, nomark, compare_markers=True)["first_mismatch"]["reason"], "exception_markers_mismatch")
            self.assertEqual(compare_payout_csvs(nt8, nomark, compare_markers=False)["status"], "PASS")

            self.assertEqual(compare_payout_csvs(nt8, write_file(root, "p_diff.csv", f"{mark}date,account,amount,balance_after\n2026-02-10,1,1000.25,52000.00\n"))["status"], "FAIL")
            extra = write_file(root, "p_cnt.csv", f"{mark}date,account,amount,balance_after\n2026-02-10,1,1000.00,52000.00\n2026-02-17,1,500.00,52500.00\n")
            self.assertEqual(compare_payout_csvs(nt8, extra)["first_mismatch"]["reason"], "row_count_mismatch")


class ManifestAndCliTests(unittest.TestCase):
    def test_manifest_hashes_and_private_pattern_refusal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            art = write_file(root, "exports/trades.csv", f"{TRADE_COLS}\n")
            out = root / "gate_b_manifest.json"
            manifest = write_gate_b_manifest(out, {"trades": art}, "PASS", {"meta": {"status": "PASS", "passed": True}, "notes": ["clean"]})
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), manifest)
            self.assertEqual(manifest["artifacts"]["trades"]["sha256"], hashlib.sha256(art.read_bytes()).hexdigest())
            self.assertEqual(manifest["artifacts"]["trades"]["path"], "exports/trades.csv")

            for bad in ({}, [], {"meta": {"passed": 1}}, {"meta": {"passed": "true"}}, {"meta": {"status": "FAIL", "passed": False}}):
                with self.assertRaises(ValueError):
                    write_gate_b_manifest(root / "fail_closed.json", {"trades": art}, "PASS", bad)
                self.assertFalse((root / "fail_closed.json").exists())

            host_token = "ch" + "i1"
            for i, leak in enumerate(("/home/alice/leak.csv", "192.0.2.42", MVID, "DEMO1234", host_token)):
                for target, payload in (
                    ("notes", {"meta": {"status": "PASS", "passed": True}, "notes": [f"ref {leak}"]}),
                    ("checks", {"meta": {"status": "PASS", "passed": True, "detail": leak}}),
                ):
                    with self.subTest(leak=leak, target=target):
                        bad_out = root / f"leak_{target}_{i}.json"
                        with self.assertRaises(ValueError):
                            write_gate_b_manifest(bad_out, {"trades": art}, "PASS", payload)
                        self.assertFalse(bad_out.exists())

    def test_cli_main_exit_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ok = write_file(root, "ok.json", json.dumps(make_meta()))
            bad = write_file(root, "bad.json", json.dumps(make_meta(status="error")))
            with contextlib.redirect_stdout(io.StringIO()):
                rc_ok = main(["verify-meta", "--meta", str(ok), "--strategy", "FastEval50K", "--instrument", "MNQ 12-26", "--from", "2026-01-01", "--to", "2026-06-30"])
                rc_bad = main(["verify-meta", "--meta", str(bad), "--strategy", "FastEval50K", "--instrument", "MNQ 12-26", "--from", "2026-01-01", "--to", "2026-06-30"])
            self.assertEqual((rc_ok, rc_bad), (0, 1))


if __name__ == "__main__":
    unittest.main()
