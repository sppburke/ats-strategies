using System;

internal static class Program
{
    private static int failures;

    private static void Run(string name, Action test)
    {
        try
        {
            test();
            Console.WriteLine("PASS  " + name);
        }
        catch (Exception ex)
        {
            failures++;
            Console.Error.WriteLine("FAIL  " + name + Environment.NewLine + ex);
        }
    }

    public static int Main()
    {
        Run("child quantities from worked_replay._simulate", ReplayTests.Run);
        Run("20-session forecast, five-minute throttle and fast flags", ReplayTests.Volume);
        Run("opposite demands, average price and realized P&L", EngineTests.InternalCross);
        Run("deadline, mandatory remainder and delayed callbacks", EngineTests.Deadlines);
        Run("book and order caps, allocation priorities", EngineTests.CapsAndPriorities);
        Run("participation during the minute and rolling order limit", EngineTests.Participation);
        Run("entry gates, session-close lead, strategy lifecycle", EngineTests.EntryGates);
        Run("mirror reservation, partial fill during cancel, reversal", EngineTests.MirrorRace);
        Run("early mirror exits, partial signal trims and later additions", EngineTests.MirroredReductions);
        Run("same-side mirror cannot starve another route's stop", EngineTests.MirrorCannotStarveExit);
        Run("equal demands share a one-contract minute", EngineTests.EqualDemandsAlternate);
        Run("near-side timeout, exchange protection and flatten controls", EngineTests.RestingAndControls);
        Run("reject, timeout, reconciliation and restart", EngineTests.Recovery);
        Run("contradictory broker report after terminal", EngineTests.ContradictoryBroker);
        Run("account daily loss, restart latch and trading-day rollover", EngineTests.DailyLoss);
        Run("seeded event sequences and deterministic repeat", EngineTests.RandomSequences);
        Run("session close skipped during sleep", EngineTests.MissedSession);
        Run("missing strategy returns during liquidation", EngineTests.MissingExitResumes);
        Run("late slice and frozen clock", EngineTests.LateSlice);
        Run("mandatory passive exit past deadline", EngineTests.ExpiredPassiveExit);
        Run("capped pyramid and partial trim", EngineTests.CappedPyramid);
        Run("intra-slice flip and shared one-lot limit", EngineTests.IntraSliceFlipAndSharedLot);
        Run("audit quote freshness and resting decision time", EngineTests.AuditBenchmarks);
        Run("checkpoint integrity and allocation identity", EngineTests.PersistenceReview);
        Run("first opening execution before timer", EngineTests.FirstOpeningExecution);
        Run("unknown and contradictory cumulative reports", EngineTests.UncertainOrderReports);
        Run("unsolicited broker cancellations", EngineTests.UnsolicitedCancellation);
        Run("protection while work is unreleaseable", EngineTests.ProtectionWithNoOrderRoom);
        Run("mandatory exits waiting for midpoint or net room", EngineTests.MandatoryExitWarnings);
        Run("restored route and physical position limits", EngineTests.RecoveryPositionLimits);
        Run("cancel while signal scheduling is fenced", EngineTests.CancelWithTargetOnly);
        Run("locked re-entry cannot retire stop exit", EngineTests.LockedReentryCannotCancelStop);
        Run("cancel all during protective execution", EngineTests.CancelDuringStopExecution);
        Run("repeated flatten preserves working order", EngineTests.RepeatedFlatten);
        Run("worked flatten after urgent suspension", EngineTests.ReArmWorkedFlatten);
        Run("late fill after parent closure", EngineTests.LateFillAfterParentClosure);
        Run("backwards clock after order receipt", EngineTests.RewindAfterReport);
        Run("internal cross at the venue submission limit", EngineTests.CrossAtVenueRateLimit);
        Run("rolling rate across dispatch delay and finish", EngineTests.DispatchRate);
        Console.WriteLine(failures == 0 ? "All suites passed." : failures + " suite(s) failed.");
        return failures == 0 ? 0 : 1;
    }
}
