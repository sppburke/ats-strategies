"""Synthetic live VPS state & log fixture builder for offline tests (zero real accounts)."""
from datetime import datetime, timedelta, timezone
import hashlib
from pathlib import Path
import re
from zoneinfo import ZoneInfo

CT = ZoneInfo("America/Chicago")
RID = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
MVID = "12345678-abcd-1234-1234-1234567890ab"
RAW_ACCOUNT = "SYNTH-LIVE-77Q"
STEM = "SYNTH_LIVE_77Q"
SYNTH_USER = "SyntheticOwner"
START_BALANCE = 50000.0


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_text(s: str) -> str:
    return sha256_bytes(s.encode("utf-8"))


def ct_to_utc(dt_ct: datetime) -> datetime:
    return dt_ct.replace(tzinfo=CT).astimezone(timezone.utc)


def fmt_utc7(dt_utc: datetime) -> str:
    return dt_utc.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f") + "0Z"


def safe_stem(acct: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in acct)


class LiveFixture:
    def __init__(
        self,
        bot: str = "FastEval50K",
        build: str = "",
        raw_account: str = RAW_ACCOUNT,
        day: str = "2026-12-21",
        start_ct: str = "2026-12-20T17:04:00",
        start_balance: float = START_BALANCE,
        verified_fee: float = 1.00,
        cost_per_micro: float = 2.0,
        max_micros: int = 40,
        startup_conn_pair: bool = False,
        opening_cash: float = None,
        opening_floor: float = -2000.0,
    ):
        self.bot = bot
        self.build = build or ("v44" if bot == "FastEval50K" else "v5")
        self.raw_account = raw_account
        self.stem = safe_stem(raw_account)
        self.start_balance = float(start_balance)
        self.verified_fee = verified_fee
        self.cost_per_micro = float(cost_per_micro)
        self.max_micros = int(max_micros)
        self.day = day
        self.cash = float(start_balance if opening_cash is None else opening_cash)
        self.floor = float(opening_floor)
        self.model = self.cash - self.start_balance
        self.daily = 0.0
        self.status = ""
        self.recovery_required = "0"
        self.pending_signal = ""
        self.pending_date = ""
        self.rid = RID
        self.mvid = MVID
        self.seq = 0
        self.trade_seq = 0
        self.log = []  # raw unmasked log lines (as written on VPS)
        self.nt_running = True
        self.nt_procs = 1
        self.manual_present = False
        self.gate_present = False
        self.hb_overrides = {}
        self.source_bytes = f"// synthetic {bot} {self.build}\n".encode("utf-8")
        self.dll_bytes = (
            f"{bot} {self.build}, module ".encode("utf-16-le")
            + (
                "NinjaTrader.NinjaScript.Strategies.FastEval"
                if bot == "FastEval50K"
                else "NinjaTrader.NinjaScript.Strategies.FastFunded"
            ).encode("utf-8")
        )

        self.start_dt = datetime.fromisoformat(start_ct)
        self._emit_startup(startup_conn_pair=startup_conn_pair)

    def _win_hb_path(self) -> str:
        return rf"C:\Users\{SYNTH_USER}\Documents\NinjaTrader 8\{self.bot}\{self.stem}.txt.heartbeat"

    def _win_manual_path(self) -> str:
        return rf"C:\Users\{SYNTH_USER}\Documents\NinjaTrader 8\{self.bot}\{self.stem}.manual"

    def note(self, dt_ct: datetime, text: str) -> None:
        self.log.append(dt_ct.strftime("%Y-%m-%d %H:%M:%S.000 ") + text)

    def _emit_startup(self, startup_conn_pair: bool) -> None:
        t = self.start_dt
        fee_txt = (
            "unknown, first fill requires reconciliation"
            if self.verified_fee < 0
            else f"{self.verified_fee:g}"
        )
        self.note(
            t,
            f"session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro={fee_txt}",
        )
        self.note(
            t,
            f"trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 25, MaxMicros {self.max_micros}, quantity Strategy, brackets PerEntryExecution",
        )
        self.note(t, f"{self.bot} {self.build}, module {self.mvid}, Calculate=OnBarClose")
        self.note(
            t,
            f"startup {self.raw_account} MNQ 03-27, run={self.rid}, stateOk=True, orders and prices connected=True, flat=True, recovery required=False ",
        )
        self.note(t, "signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree")
        self.emit_session(t, self.day, rollover=False)
        mode_txt = "evaluation" if self.bot == "FastEval50K" else "funded 11"
        stat_txt = self.status or "trading"
        self.note(
            t,
            f"live on MNQ 03-27, start {self.start_balance:.2f}, yardstick 225.50, active contract True, mode {mode_txt}, status {stat_txt}",
        )
        self.note(t, f"watchdog started, heartbeat {self._win_hb_path()}, run={self.rid}")
        if startup_conn_pair:
            self.note(
                t + timedelta(seconds=2),
                "connection update Status=Connecting, PriceStatus=Connecting, PreviousStatus=Connected, PreviousPriceStatus=Connected, live Status=Connected, live PriceStatus=Connected, deferred=True",
            )
            self.note(t + timedelta(seconds=5), "connection confirmed, deferred update cleared")

    def emit_session(self, dt_ct: datetime, day: str, rollover: bool = False) -> None:
        if rollover:
            self.note(dt_ct, f"prior confirmed close {self.day} profit {self.cash - self.start_balance:.2f}")
            self.floor = max(self.floor, min(self.cash - self.start_balance - 2000.0, 100.0))
            self.model = self.cash - self.start_balance
            self.daily = 0.0
            self.day = day
        room = min(self.model, self.cash - self.start_balance) - self.floor
        stat_txt = self.status or "trading"
        self.note(
            dt_ct,
            f"session {self.day}, confirmed cash {self.cash:.2f}, model {self.model:.2f}, floor {self.floor:.2f}, room {room:.2f}, daily {self.daily:.2f}, status {stat_txt}",
        )
        if self.bot == "FastFunded50K" and stat_txt == "trading":
            avail = min(self.model, self.cash - self.start_balance) - 4100.0
            if avail >= 500.0:
                self.note(
                    dt_ct,
                    f"funded: {avail:.2f} above buffer and reserve, verify cycle profit >= 500 and best day <= 40% before payout",
                )

    def trade(
        self,
        slot: str = "open",
        dt_ct: datetime = None,
        side: int = 1,
        qty: int = 2,
        entry_price: float = 25000.0,
        exit_price: float = 25010.0,
        retire: bool = True,
        leave_working_order: bool = False,
        leave_open_position: bool = False,
        fpx: bool = False,
    ) -> str:
        self.trade_seq += 1
        self.gate_present = True
        n = self.trade_seq
        if dt_ct is None:
            hm = {"night": "02:15", "open": "09:15", "midday": "12:00"}[slot]
            dt_ct = datetime.fromisoformat(f"{self.day}T{hm}:00")
        cutoff_hm = {"night": "08:00", "open": "10:30", "midday": "14:15"}[slot]
        flat_hm = {"night": "08:30", "open": "11:15", "midday": "14:30"}[slot]
        sig = ("FPL" if side == 1 else "FPS") + f"{n}_{n:032x}"
        oid_e = str(700000000100 + 10 * (n-1)) if fpx else f"TDV-ORD-E{n}"
        oid_sl = f"TDV-ORD-SL{n}"
        oid_tp = f"TDV-ORD-TP{n}"
        e_act = "Buy" if side == 1 else "SellShort"
        x_act = "Sell" if side == 1 else "BuyToCover"
        fee_side = (self.verified_fee / 2.0) if self.verified_fee >= 0 else 0.0

        self.emit_session(dt_ct, self.day, rollover=False)
        self.note(dt_ct, f"recovery marker installed for {sig}, entry cutoff CT {self.day}T{cutoff_hm}:00")
        room = min(self.model, self.cash - self.start_balance) - self.floor
        self.note(
            dt_ct,
            f"submitting {slot} entry {sig} side {side} qty {qty} stop 20 target 40 ticks, CT deadline {self.day}T{flat_hm}:00, cash {self.cash:.2f}, model {self.model:.2f}, room {room:.2f}",
        )
        self.note(dt_ct, f"entry return {sig} {oid_e}")
        self.note(
            dt_ct,
            f"order {oid_e} {sig} () {e_act} Filled qty {qty} filled {qty} stop 0 limit 0 error NoError  OCO  at {fmt_utc7(ct_to_utc(dt_ct))}",
        )
        self.note(
            dt_ct,
            f"execution {oid_e}_1 order {oid_e} {sig} {e_act} qty {qty} price {entry_price} signal  at {fmt_utc7(ct_to_utc(dt_ct))} commission {fee_side * qty:g}",
        )
        self.note(
            dt_ct,
            f"signed strategy {side * qty}, PositionAccount {side * qty}, account row {side * qty}, ledger {side * qty}, other exposure False: agree",
        )
        sl_price = entry_price - side * 5.0
        tp_price = entry_price + side * 10.0
        self.note(
            dt_ct,
            f"order {oid_sl} Stop loss ({sig}) {x_act} Working qty {qty} filled 0 stop {sl_price} limit 0 error NoError  OCO {oid_e}_1 at {fmt_utc7(ct_to_utc(dt_ct))}",
        )
        self.note(
            dt_ct,
            f"order {oid_tp} Profit target ({sig}) {x_act} Working qty {qty} filled 0 stop 0 limit {tp_price} error NoError  OCO {oid_e}_1 at {fmt_utc7(ct_to_utc(dt_ct))}",
        )
        pre_seq = self.seq
        self.seq += 1
        self.note(
            dt_ct + timedelta(seconds=1),
            f"USD CashValue #{self.seq} {self.cash - fee_side * qty:.2f} UTC {fmt_utc7(ct_to_utc(dt_ct + timedelta(seconds=1)))}",
        )

        if leave_open_position:
            self.recovery_required = "1"
            self.status = "RECOVERY"
            self.pending_signal = sig
            self.pending_date = self.day
            return sig

        end_ct = dt_ct + timedelta(minutes=5)
        closer, oid_x = "Profit target", oid_tp
        target_status = "Cancelled" if fpx else "Filled"
        self.note(
            end_ct,
            f"order {oid_tp} Profit target ({sig}) {x_act} {target_status} qty {qty} filled {0 if fpx else qty} stop 0 limit {tp_price} error NoError  OCO {oid_e}_1 at {fmt_utc7(ct_to_utc(end_ct))}",
        )
        if not leave_working_order:
            self.note(
                end_ct,
                f"order {oid_sl} Stop loss ({sig}) {x_act} Cancelled qty {qty} filled 0 stop {sl_price} limit 0 error NoError  OCO {oid_e}_1 at {fmt_utc7(ct_to_utc(end_ct))}",
            )
        if fpx:
            closer, oid_x = "FPX1_" + sig, str(int(oid_e) + 3)
            self.note(end_ct, f"{closer} returned order {oid_x}")
            self.note(end_ct, f"order {oid_x} {closer} ({sig}) {x_act} Filled qty {qty} filled {qty} "
                      f"stop 0 limit 0 error NoError  OCO  at {fmt_utc7(ct_to_utc(end_ct))}")
        self.note(
            end_ct,
            f"execution {oid_x}_1 order {oid_x} {closer} {x_act} qty {qty} price {exit_price} signal {sig} at {fmt_utc7(ct_to_utc(end_ct))} commission {fee_side * qty:g}",
        )
        self.note(end_ct, f"applied {oid_x}_1 on {self.day}, entry qty {qty}, closed {qty}, remaining 0")
        self.note(
            end_ct,
            "signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree",
        )
        gross = (exit_price - entry_price) * side * 2.0 * qty
        modeled_net = gross - qty * self.cost_per_micro
        fee_total = qty * (self.verified_fee if self.verified_fee >= 0 else 0.0)
        new_cash = self.cash + gross - fee_total
        self.model += modeled_net
        self.daily += modeled_net
        self.note(
            end_ct,
            f"cash expected {new_cash:.2f} from {self.cash:.2f}, gross {gross:.2f}, modeled net {modeled_net:.2f}, execution fees {fee_total:g}, execution sequence {self.seq}",
        )
        self.cash = new_cash
        self.note(
            end_ct,
            f"closed {'long' if side == 1 else 'short'} {qty} micros, {entry_price:g} -> {exit_price:g} ({closer}), model {self.model:.2f}, daily {self.daily:.2f} on {self.day}",
        )
        self.seq += 1
        self.note(
            end_ct + timedelta(seconds=1),
            f"USD CashValue #{self.seq} {self.cash:.2f} UTC {fmt_utc7(ct_to_utc(end_ct + timedelta(seconds=1)))}",
        )
        self.note(
            end_ct + timedelta(seconds=1),
            f"cash observed {self.cash:.2f}, update {self.cash:.2f} sequence {self.seq}, pre-trade sequence {pre_seq}",
        )
        rp = self.cash - self.start_balance
        self.note(
            end_ct + timedelta(seconds=1),
            f"cash confirmed {self.cash:.2f}, real profit {rp:.2f}, model {self.model:.2f}, sizing {min(rp, self.model):.2f}",
        )
        if retire:
            stat_txt = self.status or "trading"
            self.note(
                end_ct + timedelta(seconds=2),
                f"retired {sig}, flat and cleaned up, recovery marker cleared, status {stat_txt}",
            )
        else:
            self.recovery_required = "1"
            self.status = "RECOVERY"
            self.pending_signal = sig
            self.pending_date = self.day
        return sig

    def record_fields(self) -> dict:
        return {
            "format": "9",
            "account": self.raw_account,
            "mode": "evaluation" if self.bot == "FastEval50K" else "funded",
            "FundedVersion": "10" if self.bot == "FastEval50K" else "11",
            "start": f"{self.start_balance:g}",
            "floor": f"{self.floor:g}",
            "status": self.status,
            "lastEod": self.day,
            "confirmedProfit": f"{self.cash - self.start_balance:.2f}",
            "confirmedDate": self.day,
            "modelProfit": f"{self.model:.2f}",
            "modelDate": self.day,
            "dayPnl": f"{self.daily:.2f}",
            "dayPnlDate": self.day,
            "recoveryRequired": self.recovery_required,
            "pendingSignal": self.pending_signal,
            "pendingDate": self.pending_date,
        }

    def record_text(self) -> str:
        rec = self.record_fields()
        order = [
            "format", "account", "mode", "FundedVersion", "start", "floor", "status",
            "lastEod", "confirmedProfit", "confirmedDate", "modelProfit", "modelDate",
            "dayPnl", "dayPnlDate", "recoveryRequired", "pendingSignal", "pendingDate",
        ]
        return "".join(f"{k}={rec[k]}\n" for k in order)

    def heartbeat_fields(self, dispatch_utc: datetime, audit_utc: datetime) -> dict:
        base = {
            "dispatchUtc": fmt_utc7(dispatch_utc),
            "lastCompletedAuditUtc": fmt_utc7(audit_utc),
            "completed": "True",
            "held": "False",
            "run": self.rid,
            "manualHold": "False",
            "stateOk": "True",
            "validated": "True",
            "recoveryRequired": "True" if self.recovery_required == "1" else "False",
        }
        base.update(self.hb_overrides)
        return base

    def heartbeat_text(self, dispatch_utc: datetime, audit_utc: datetime) -> str:
        hb = self.heartbeat_fields(dispatch_utc, audit_utc)
        order = [
            "dispatchUtc", "lastCompletedAuditUtc", "completed", "held", "run",
            "manualHold", "stateOk", "validated", "recoveryRequired",
        ]
        return "".join(f"{k}={hb[k]}\n" for k in order)

    def write_disk(self, nt_dir: Path, hb_dispatch_utc: datetime, hb_audit_utc: datetime) -> Path:
        state_dir = nt_dir / self.bot
        state_dir.mkdir(parents=True, exist_ok=True)
        strat_dir = nt_dir / "bin" / "Custom" / "Strategies"
        strat_dir.mkdir(parents=True, exist_ok=True)
        (strat_dir / f"{self.bot}.cs").write_bytes(self.source_bytes)
        (nt_dir / "bin" / "Custom" / "NinjaTrader.Custom.dll").write_bytes(self.dll_bytes)

        (state_dir / f"{self.stem}.txt").write_text(self.record_text(), encoding="utf-8")
        (state_dir / f"{self.stem}.txt.heartbeat").write_text(
            self.heartbeat_text(hb_dispatch_utc, hb_audit_utc), encoding="utf-8"
        )
        # The reader verifies the actual path in the log, including the directory.
        disk_log = "\n".join(self.log) + ("\n" if self.log else "")
        disk_log = disk_log.replace(self._win_hb_path(), str(state_dir / f"{self.stem}.txt.heartbeat"))
        disk_log = disk_log.replace(self._win_manual_path(), str(state_dir / f"{self.stem}.manual"))
        (state_dir / f"{self.stem}.log").write_text(disk_log, encoding="utf-8")
        (state_dir / f"{self.stem}.lock").write_bytes(b"")
        if self.gate_present:
            (state_dir / f"{self.stem}.manual.gate").write_bytes(b"")
        if self.manual_present:
            (state_dir / f"{self.stem}.manual").write_bytes(b"")
        return state_dir

    def _mask(self, text: str) -> str:
        out = text
        out = out.replace(rf"C:\Users\{SYNTH_USER}\Documents\NinjaTrader 8\{self.bot}", "NT8_STATE")
        for tok in sorted({self.raw_account, self.stem}, key=len, reverse=True):
            out = re.sub(re.escape(tok), "LIVE", out, flags=re.IGNORECASE)
        out = re.sub(r"(?i)[A-Za-z]:\\Users\\[^\\,\s]+", lambda _: r"C:\Users\OWNER", out)
        return out

    def render_state_read(
        self,
        now_ct: datetime,
        since_line: int = 0,
        hb_age_sec: float = 4.0,
        stalled: bool = False,
        hb_missing: bool = False,
        rec_overrides: dict = None,
    ) -> str:
        now1 = ct_to_utc(now_ct)
        now2 = now1 + timedelta(seconds=7)
        d1 = now1 - timedelta(seconds=hb_age_sec + 0.5)
        c1 = now1 - timedelta(seconds=hb_age_sec)
        if stalled:
            d2, c2 = d1, c1
        else:
            d2 = now2 - timedelta(seconds=min(hb_age_sec, 4.0) + 0.5)
            c2 = now2 - timedelta(seconds=min(hb_age_sec, 4.0))

        rec = self.record_fields()
        if rec_overrides:
            rec.update(rec_overrides)
        rec_raw = self.record_text().encode("utf-8")
        log_raw = ("\n".join(self.log) + ("\n" if self.log else "")).encode("utf-8")
        all_lines_sha = sha256_text("\n".join(self.log))
        if since_line == 0:
            prefix_sha = "none"
            beyond = False
            sent_raw = self.log
        elif since_line > len(self.log):
            prefix_sha = "beyond_eof"
            beyond = True
            sent_raw = []
        else:
            prefix_sha = sha256_text("\n".join(self.log[:since_line]))
            beyond = False
            sent_raw = self.log[since_line:]

        su_tot = sum(1 for l in self.log if " startup " in l)
        ws_tot = sum(1 for l in self.log if " watchdog started, heartbeat " in l)
        mn_tot = sum(1 for l in self.log if " MANUAL " in l)
        dr_tot = sum(1 for l in self.log if " Simulation drills enabled on " in l)

        lines = [
            "protocol=live_state_read.v1",
            f"bot={self.bot}",
            f"nowUtc={fmt_utc7(now1)}",
            f"nowUtc2={fmt_utc7(now2)}",
            "clock.tzId=Central Standard Time",
            f"clock.localIso={now_ct.strftime('%Y-%m-%dT%H:%M:%S.000')}",
            f"nt.running={'True' if self.nt_running else 'False'}",
            f"nt.processCount={self.nt_procs if self.nt_running else 0}",
            f"source.sha256={sha256_bytes(self.source_bytes)}",
            f"dll.sha256={sha256_bytes(self.dll_bytes)}",
            "stems.count=1",
            "dirs.count=0",
            "records=1",
            "files.txt=1",
            f"files.txt.heartbeat={'0' if hb_missing else '1'}",
            "files.log=1",
            "files.lock=1",
            f"files.manual={'1' if self.manual_present else '0'}",
            f"files.manual.gate={'1' if self.gate_present else '0'}",
            "files.v8=0",
            "files.tmp=0",
            "files.other=0",
            "stem.txt=True",
            f"stem.txt.heartbeat={'False' if hb_missing else 'True'}",
            "stem.log=True",
            "stem.lock=True",
            f"stem.manual={'True' if self.manual_present else 'False'}",
            f"stem.manual.gate={'True' if self.gate_present else 'False'}",
            f"rec.sha256={sha256_bytes(rec_raw)}",
            "rec.changed=False",
            "recmeta.lines=17",
            "recmeta.badLines=0",
            "recmeta.accountLines=1",
            "recmeta.accountMatchesStem=True",
        ]
        for k, v in rec.items():
            lines.append(f"rec.{k}={'LIVE' if k == 'account' else self._mask(str(v))}")

        if hb_missing:
            lines.append("hb1.missing=True")
            lines.append("hb2.missing=True")
            lines.append("run.hb1=")
            lines.append("run.hb2=")
        else:
            hb1 = self.heartbeat_fields(d1, c1)
            hb2 = self.heartbeat_fields(d2, c2)
            lines.append(f"hb1.sha256={sha256_text(self.heartbeat_text(d1, c1))}")
            lines.append(f"hb1.ageSeconds={(now1 - c1).total_seconds():.2f}")
            for k, v in hb1.items():
                lines.append(f"hb1.{k}={v}")
            lines.append(f"hb2.sha256={sha256_text(self.heartbeat_text(d2, c2))}")
            lines.append(f"hb2.ageSeconds={(now2 - c2).total_seconds():.2f}")
            for k, v in hb2.items():
                lines.append(f"hb2.{k}={v}")
            lines.append(f"run.hb1={hb1['run']}")
            lines.append(f"run.hb2={hb2['run']}")

        lines.extend(
            [
                f"run.logLatestStartup={self.rid}",
                "log.missing=False",
                f"log.bytes={len(log_raw)}",
                f"log.sha256={sha256_bytes(log_raw)}",
                f"log.all_lines_sha256={all_lines_sha}",
                f"log.prefix_sha256={prefix_sha}",
                f"log.count={len(self.log)}",
                "log.terminated=True",
                f"log.since={since_line}",
                f"log.since_beyond_eof={'True' if beyond else 'False'}",
                "log.outputCapped=False",
                f"log.sent={len(sent_raw)}",
                f"id.startup={su_tot}/{su_tot}",
                f"id.watchdog={ws_tot}/{ws_tot}",
                f"id.manual={mn_tot}/{mn_tot}",
                f"id.drill={dr_tot}",
            ]
        )
        for ml in sent_raw:
            lines.append("log: " + self._mask(ml))
        return "\n".join(lines) + "\n"
