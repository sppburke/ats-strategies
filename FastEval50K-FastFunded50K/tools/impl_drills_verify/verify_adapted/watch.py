"""State transitions of drill_eval.py. Seed unrelated prior phases in state.json."""

import json
from evidence import RUN, SIGNAL, DAY, LEGS, EVENING, marker, state_read, startup, trade


def account(*, stop="Working", target=True, suffix="", oco="900001_1", fpx=False, flat=False):
    inst = "MNQ MAR27"
    common = dict(Instrument=inst, Quantity="1", Time="12/16/2026 06:30:01 PM")

    def order(oid, name, action, typ, state, **kw):
        return dict(
            common,
            ID=oid,
            Name=name,
            Action=action,
            Type=typ,
            State=state,
            OCO="" if oid == "900001" else oco,
            Filled=str(int(state == "Filled")),
            **kw,
        )

    orders = [
        order("900001", SIGNAL, "Buy", "Market", "Filled", **{"Avg. price": "21000"}),
        order(
            "900002" + suffix,
            "Stop loss",
            "Sell",
            "Stop Market",
            "Filled" if flat else stop,
            Stop="20990",
            Limit="0",
        ),
    ]
    if target:
        orders.append(
            order(
                "900003" + suffix,
                "Profit target",
                "Sell",
                "Limit",
                "Cancelled" if flat else "Working",
                Limit="21020",
                Stop="0",
            )
        )
    if fpx:
        orders.append(order("900004", "FPX1_" + SIGNAL, "Sell", "Market", "Cancelled"))
    execs = [
        dict(
            common,
            ID="900001_1",
            Name=SIGNAL,
            Action="Buy",
            Price="21000",
            Commission="$0.94",
            **{"Order ID": "900001", "E/X": "Entry"},
        )
    ]
    if flat:
        e = dict(
            common,
            ID="900002_1",
            Name="Stop loss",
            Action="Sell",
            Price="20990",
            Commission="$0.94",
            **{"Order ID": "900002", "E/X": "Exit"},
        )
        e["Time"] = "12/16/2026 06:33:01 PM"
        execs.append(e)
    pos = [] if flat else [dict(Instrument=inst, Side="Long", Quantity="1")]
    cash = "50668.70" if flat else "50689.64"
    lines = []
    for name, rows in [
        ("Orders", orders),
        ("Positions", pos),
        ("Executions", execs),
        ("Accounts", [{"Cash value": cash}]),
    ]:
        lines.append(f"{name}: grid rows {len(rows)}, other accounts 0, DEMO rows {len(rows)}")
        lines.extend("    " + repr(row) for row in rows)
    working = sum(o["State"] not in ("Filled", "Cancelled") for o in orders)
    lines.extend(
        [
            f"SUMMARY: DEMO orders {len(orders)}, non-terminal {working} | DEMO positions "
            f"{len(pos)} | DEMO executions {len(execs)} | cash {cash}",
            "RESULT: COMPLETE",
            "[exit 0]",
        ]
    )
    return "\n".join(lines) + "\n"


class Watch:
    def __init__(self, c, kind="D1"):
        self.c = c
        self.kind = kind  # session match 16 Dec — same marker kinds for both CLIs
        self.state = c.out / "state.json"
        self.env = c.configure(kind, evening="2026-12-16", DAY=DAY, BASE_EXEC="0")
        self.event("18:20:00", "tick")
        self.seed(
            phase="ARMED",
            enable="ok",
            start_ok=True,
            baseline_ok=True,
            recon_ok=True,
            run=RUN,
            run_seen=RUN,
            base_exec_ids=[],
            base_order_ids=[],
        )

    def seed(self, **values):
        self.st.update(values)
        self.state.write_text(json.dumps(self.st))

    def event(self, now, op, *args):
        p = self.c.python("drill_eval.py", self.state, self.env, op, *args, "--now", now)
        self.c.require(p.returncode == 0 and p.stdout.strip(), "watch event " + op + " rejected by interface")
        self.st = json.loads(self.state.read_text())
        return p.stdout.strip().splitlines()[-1]

    def view(self, at, rc=0, **terms):
        path = self.c.out / "tabs.txt"
        path.write_text(account(**terms))
        return self.event(at, "tf", path, str(rc), at)

    def sample(self, at, rc=0, **flags):
        path = self.c.out / "sr.txt"
        path.write_text(state_read(startup() + trade(), minute=at[3:5], **flags))
        return self.event(at, "sr", path, str(rc))

    def first(self):
        # session match 16 Dec — healthy() needs the execution already seen
        # via tf before it can match the marked record in the next sr.
        self.view("18:30:02")
        self.sample("18:30:20")
        self.view("18:30:21")
        self.c.require(
            self.st["phase"] == "IN_TRADE"
            and self.st["entry"]
            and self.st["bracket_seen"]
            and not self.st["hold"],
            "initial working bracket did not qualify",
        )
        # session match 16 Dec — retain both Working IDs with advancing
        # audits inside the 60 s freshness window. Still short of 90 s.
        self.sample("18:30:58", second=48)
        self.view("18:30:59")
        # session match 16 Dec — the earlier CLI starts aging on the first
        # tf at :02. Check before either clock can have accumulated 90 s.
        self.sample("18:31:27", second=17)
        self.view("18:31:28")
        self.c.require(self.st["bracket_seen"] and not self.st["hold"], "working bracket interrupted")
        self.c.check(not self.st["fault_ready"], "READY issued before the 90-second wait")

    def active(self):
        self.first()
        self.sample("18:32:20")
        self.view("18:32:21")
        self.c.require(self.st["fault_ready"], "healthy bracket did not reach READY")
        # session match 16 Dec — accept a real begin through the evaluator,
        # with the same READY file and identities the wrappers authorize.
        d1 = self.kind == "D1"
        if (self.c.kit / "evidence.py").is_file():
            self.c.require(self.st["legs"] == LEGS, "qualified protective IDs differ")
            self.c.require((self.c.out / "ready_for_fault.txt").read_text() ==
                           f"run={RUN}\nkind={self.kind}\nevening={EVENING}\n", "missing matching READY")
        marker(self.c, "fault_started", "D1_disconnect" if d1 else "D2_nt_exit", "32:22")
        self.event("18:32:22", "fault_begin")
        self.c.require(self.st["phase"] == "FAULT_ACTIVE" and self.st["fault_started"] == "18:32:22",
                       "qualified begin rejected")
        if d1:
            marker(self.c, "cut_start", "D1_disconnected", "32:23")

    # session match 16 Dec — isolate the duration and pair mutations. The
    # other D1 cases must first complete a valid 60-second outage.
    def reconnect(self, *, pair=True, late=False):
        if pair:
            self.sample("18:32:50", held=True, second=40)
            # session match 16 Dec — confirm the actual pair before testing
            # an overlong end. The earlier evaluator has no pair interface.
            if (self.c.kit / "evidence.py").is_file():
                self.c.require(self.st.get("outage_pair") == [EVENING + "T18:32:40", EVENING + "T18:32:47"],
                               "held outage heartbeat pair not recorded")
        verified, connected, end = ("35:28", "35:29", "35:30") if late else ("33:23", "33:24", "33:25")
        marker(self.c, "cut_verified", "D1_duration", verified)
        marker(self.c, "cut_end", "D1_connected", connected)
        marker(self.c, "fault_ended", "D1_reconnect", end)
        return self.event("18:" + end, "fault_end")

    def post(self):
        self.active()
        self.reconnect()
        self.c.require(self.st["phase"] == "POST_FAULT" and not self.st["end"] and not self.st["hold"],
                       "ordinary reconnect control rejected")


def cases(add):
    @add("F8_armed_no_entry")
    def armed(c):
        w = Watch(c)
        # session match 16 Dec — a valid marker leaves the absent entry as the issue.
        marker(c, "fault_started", "D1_disconnect", "30:00")
        w.event("18:30:00", "fault_begin")
        c.check(
            not w.st["fault_started"] and w.st["phase"] != "FAULT_ACTIVE",
            "ARMED without entry accepted fault_begin",
        )

    @add("F8_end_without_begin")
    def end(c):
        w = Watch(c)
        # session match 16 Dec — supply the orphan marker itself with the correct run and kind.
        marker(c, "fault_ended", "D1_reconnect", "30:00")
        w.event("18:30:00", "fault_end")
        c.check(not w.st["fault_ended"] and w.st["phase"] != "POST_FAULT", "accepted orphan fault_end")

    @add("F8_interrupted_replaced_accepted")
    def interrupted(c):
        w = Watch(c)
        w.first()
        # session match 16 Dec — interrupt after the last healthy control, before 90 s.
        w.view("18:31:29", target=False)
        w.sample("18:32:20")
        w.view("18:32:21", suffix="9", stop="Accepted")
        c.check(not w.st["fault_ready"], "READY after lost target, changed IDs and Accepted stop")

    for name, terms in [
        ("missing_oco", {"oco": ""}),
        ("replaced_ids", {"suffix": "9"}),
        ("terminal_fpx", {"fpx": True}),
        ("accepted_stop", {"stop": "Accepted"}),
    ]:

        @add("F8_" + name)
        def changed(c, terms=terms):
            w = Watch(c)
            w.first()
            w.sample("18:32:20")
            w.view("18:32:21", **terms)
            c.check(not w.st["fault_ready"], "unqualified bracket still READY")

    @add("F8_unusable_view")
    def unusable(c):
        w = Watch(c)
        w.first()
        w.sample("18:32:20")
        w.view("18:32:21")
        c.require(w.st["fault_ready"], "control never reached READY")
        w.view("18:32:30", rc=9)
        c.check(
            not w.st["fault_ready"] and not w.st["bracket_seen"], "bad view retained READY or bracket age"
        )

    @add("F9_outage_blind")
    def blind(c):
        w = Watch(c)
        w.active()
        for sec in (30, 40, 50):
            result = w.sample(f"18:32:{sec}", rc=9)
        c.check(
            result.startswith("HOLD BLIND "), "three failed state reads inside outage did not trigger BLIND"
        )

    @add("F9_failed_handoff")
    def failed(c):
        w = Watch(c)
        # session match 16 Dec — use the observed end before seeding only the request.
        w.post()
        w.seed(
            hold=dict(code="D1_OPEN_HANDOFF", state="asked", asked="18:45:00", text="handoff"),
        )
        result = w.event("18:45:01", "hold", "failed", "2026-12-17T00:45:01Z")
        if not w.st["end"]:
            result = w.event("18:45:02", "tick")
        c.check(result.startswith("END HANDOFF_UNRESOLVED"), "failed request did not end HANDOFF_UNRESOLVED")

    @add("F9_stale_account")
    def stale(c):
        w = Watch(c)
        w.post()  # session match 16 Dec — valid completed outage
        w.view("18:33:30")
        c.require(w.st["post_open_protected"], "control did not establish open exposure")
        w.view("18:34:00", rc=9)
        c.check(
            not w.st["post_tf_ok"] and not w.st["post_open_protected"],
            "failed view left stale account evidence eligible for handoff",
        )

    @add("F9_stale_state")
    def stale_state(c):
        w = Watch(c)
        w.post()  # session match 16 Dec — valid completed outage and timestamped prior verdict
        w.seed(check_rc=0, check_ok=True, check_at="18:33:55")
        w.sample("18:34:00", rc=9)
        c.check(not w.st["check_ok"] and w.st["check_rc"] is None, "failed read retained prior PASS")

    @add("F9_flat_unresolved")
    def nohold(c):
        w = Watch(c, "D2")
        w.active()
        # session match 16 Dec — pair the unresolved verdict with the new flat
        # view after zero, stopped and restart evidence and a 30 s wait.
        marker(c, "d2_nt_exited", "D2_zero", "32:32")
        marker(c, "d2_stopped", "D2_stopped", "32:45")
        marker(c, "fault_ended", "D2_nt_restarted", "33:22")
        w.event("18:33:22", "fault_end")
        c.require(w.st["phase"] == "POST_FAULT" and not w.st["end"], "restart control rejected")
        w.seed(check_rc=3, check_ok=False, check_at="18:33:55")
        w.view("18:34:00", flat=True)
        c.require(w.st["flat_done"], "flat control account not recognized")
        c.check(not w.st["hold"], "automatic HOLD on flat unresolved D2")

    @add("F8_late_exit")
    def late(c):
        w = Watch(c)
        w.first()
        w.sample("18:45:20")
        w.view("18:45:21")
        decision = w.view("18:45:42")
        c.check(
            decision.startswith("HOLD LATE_EXIT "), "still open 21 seconds past EXIT_LATEST without injection"
        )

    @add("F8_unhealthy_heartbeat")
    def unhealthy(c):
        w = Watch(c)
        w.first()
        w.sample("18:32:20", validated=False)
        w.view("18:32:21")
        c.check(not w.st["fault_ready"], "READY despite unvalidated heartbeat")

    @add("F8_overlong_fault_end")
    def too_long(c):
        w = Watch(c)
        w.active()
        decision = w.reconnect(late=True)  # session match 16 Dec — valid pair, 188 s elapsed
        c.check(
            decision.startswith("HOLD FAULT_TIMEOUT") or w.st["phase"] != "POST_FAULT",
            "188-second outage entered ordinary post-fault observation with 180-second limit",
        )

    @add("F9_exhausted_ack")
    def ack(c):
        w = Watch(c)
        w.post()  # session match 16 Dec — exhaust attempts after a verified cut
        w.seed(
            ack_tries=3,
            hold=dict(code="D1_OPEN_HANDOFF", state="completed", asked="18:45:00", text="handoff"),
        )
        result = w.event("18:45:30", "tick")
        c.check(result.startswith("END HANDOFF_UNRESOLVED"), "exhausted acknowledgments counted as held")

    @add("F9_early_account")
    def early(c):
        w = Watch(c)
        w.post()  # session match 16 Dec — valid cut and current state, stale account only
        w.view("18:33:32")
        c.require(w.st["post_open_protected"], "open control not established")
        # Isolate pair freshness from the state evaluator's own verdict.
        w.seed(check_ok=True, check_rc=0, check_at="18:45:01", check_verdict="VERDICT d1_check: PASS")
        w.event("18:45:01", "tick")
        c.check(not w.st["hold"] and not w.st["end"], "handoff from account view acquired before EXIT_LATEST")

    @add("F9_outage_without_pair")
    def pair(c):
        w = Watch(c)
        w.active()
        w.reconnect(pair=False)  # session match 16 Dec — omit only the outage pair
        c.check(
            w.st["phase"] != "POST_FAULT" or w.st.get("hold") or w.st.get("end") or w.st.get("fault_failed"),
            "ordinary post-fault observation without any outage heartbeat pair",
        )
