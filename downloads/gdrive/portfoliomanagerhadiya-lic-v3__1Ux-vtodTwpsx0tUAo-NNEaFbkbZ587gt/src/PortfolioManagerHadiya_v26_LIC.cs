#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.IO;
using System.Linq;
using System.Net.Http;
using System.Security.Cryptography;
using System.Text;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
using NinjaTrader.NinjaScript.Strategies;
#endregion

// -----------------------------------------------------------------------------
// PortfolioManager_Hadiya_v26 - Auto-Calibrating HMM Thresholds
//  - Hidden Markov Model based filtering per instrument GROUP
//  - Auto-calibration: learns "normal" loss gap timing per group
//  - Wildcard account monitoring: Use * suffix (e.g., SimAccount*, Sim10*)
//  - Multi-instrument support with automatic contract roll handling
//  - Roll-proof: tracks exposure by root symbol, no manual intervention needed
//  - Tuned for portfolio trading (any size)
//
// HIDDEN STATES (per group):
//  - State 0: Steady Stream (normal operation)
//  - State 1: Isolated Losses (rare, healthy gaps between losses)
//  - State 2: Clustering (losses bunching - warning but not critical)
//  - State 3: Loss Trap (self-reinforcing spiral - FILTER)
//
// AUTO-CALIBRATION (v26):
//  Each group learns its own clustering threshold from observed loss gap
//  distribution. The Nth percentile (default P25) of historical gaps defines
//  "abnormally fast" = clustered. No manual tuning needed.
//
// INSTRUMENT GROUPS: Correlated instruments share a loss queue.
//  When EquityIndex enters Trap, only equity trades are filtered.
//  Metals, Energy, etc. trade independently on their own HMM state.
// -----------------------------------------------------------------------------
namespace NinjaTrader.NinjaScript.Strategies
{
    public class PortfolioManager_Hadiya_v26_LIC : Strategy
    {
        #region License System
        private const string LICENSE_SECRET   = "StrongerCoffee";
        private const string REVOCATION_URL   = "https://automatedtradingstrategies.substack.com/p/revoked-licenses";
        private static readonly HashSet<string> REVOKED_USERS = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { };
        private string licensedUser  = "";
        private bool   isLicensed    = false;
        private bool   licenseChecked = false;
        #endregion

        #region Private Variables
        private Account pmAccount;
        private readonly List<Account> watchedAccounts = new List<Account>();
        private readonly Dictionary<string, int> lastSignedPos = new Dictionary<string, int>();
        private readonly Dictionary<string, int> lastCombinedPos = new Dictionary<string, int>();
        private List<string> instrumentsList = new List<string>();
        private Dictionary<string, int> instrumentToBarsIndex = new Dictionary<string, int>();

        private readonly object stateLock = new object();

        // Gaps shorter than this are simultaneous multi-strategy fills on the same bar,
        // not meaningful loss clustering. Exclude from calibration (1 minute in hours).
        private const double MinCalibrationGapHours = 1.0 / 60.0;
        private readonly object posLock = new object();

        private static readonly string[] PMPrefixes = new[]
        {
            "Hadiya_", "Tabitha_", "Tomas_", "Grammar_", "Contrarian_", "Carver_",
            "Blaise_", "Silas_", "HMM_", "TPv6_", "TPLite_", "Tobacco_",
            "TomasV8_", "Teodoro_", "ML_", "PPB_", "DB_", "Guard_",
            "ECv2_", "UBv4_", "MFE_", "Bootstrap_", "Token_", "Trail_",
            "Oracle_", "Sequencer_", "CP3_", "BabyML_", "HYB_", "TR_",
            "V7_", "MaxLoss_", "Conformal_", "MFEMAE_", "G_", "Seq_"
        };

        // Group-based HMM state (replaces portfolio-level state)
        private Dictionary<string, InstrumentGroup> groups;
        private Dictionary<string, InstrumentGroup> rootToGroup;
        private InstrumentGroup otherGroup;

        // Strategy-level tracking
        private Dictionary<string, StrategyLossProfile> strategyProfiles;

        // Statistics
        private int totalSignals;
        private int copiedSignals;
        private int filteredSignals;
        private double copiedPnL;
        private double filteredPnL;

        // Logging
        private string logRoot;
        private string logFile;
        private string stateFile;

        // Track open positions
        private Dictionary<string, OpenPosition> openPositions;

        // Fix 1+2: Exposure cap and pre-close flatten
        private volatile bool flattenedToday;
        private int exposureBlockedCount;

        // Connection drop recovery: suppress orphan detection after reconnect
        private volatile bool connectionLost;
        private volatile int reconcileGeneration;
        private DateTime lastReconnectTime = DateTime.MinValue;
        private DateTime postCooldownSweepTime = DateTime.MaxValue;

        // IQFeed resilience: timer-based pre-close (independent of data feed)
        private System.Timers.Timer preCloseTimer;
        private bool isInitialized;
        private int dataSeriesFailures;

        // Session time: resolved from exchange, not hardcoded
        private DateTime cachedSessionEnd = DateTime.MinValue;
        private SessionIterator sessionIterator;

        /// <summary>
        /// Timestamped logging — all output goes through here
        /// </summary>
        private void Log(string msg)
        {
            Print("[Hadiya_v26] " + DateTime.Now.ToString("yyyy-MM-ddTHH:mm:ss.fff") + ": " + msg);
        }
        private void Log(string msg, NinjaTrader.Cbi.LogLevel level)
        {
            Log(msg);
        }
        #endregion

        #region Helper Classes
        private class LossEvent
        {
            public DateTime Time { get; set; }
            public double Magnitude { get; set; }
            public string StrategyKey { get; set; }
            public double HoursSincePrevLoss { get; set; }
        }

        private class StrategyLossProfile
        {
            public Queue<double> RecentResults { get; set; }
            public int ConsecutiveLosses { get; set; }
            public int MaxConsecutiveLosses { get; set; }
            public double AvgLoss { get; set; }
            public double AvgWin { get; set; }
            public int TotalTrades { get; set; }
            public int TotalLosses { get; set; }
            public DateTime LastLossTime { get; set; }
            public bool InPersonalTrap { get; set; }

            public StrategyLossProfile()
            {
                RecentResults = new Queue<double>();
                ConsecutiveLosses = 0;
                MaxConsecutiveLosses = 0;
                AvgLoss = 0;
                AvgWin = 0;
                TotalTrades = 0;
                TotalLosses = 0;
                LastLossTime = DateTime.MinValue;
                InPersonalTrap = false;
            }

            public double LossRate => TotalTrades > 0 ? (double)TotalLosses / TotalTrades : 0;
        }

        private class OpenPosition
        {
            public string StrategyKey { get; set; }
            public int SignedQty { get; set; }
            public int CopiedQty { get; set; }
            public double EntryPrice { get; set; }
            public DateTime EntryTime { get; set; }
            public string Instrument { get; set; }
            public bool WasCopied { get; set; }
            public int EntryLossState { get; set; }
        }

        private class InstrumentGroup
        {
            public string Name { get; set; }
            public List<string> RootSymbols { get; set; }
            public Queue<LossEvent> RecentLosses { get; set; }
            public int CurrentLossState { get; set; }
            public DateTime TrapExitTime { get; set; }
            public DateTime LastLossTime { get; set; }
            public double AvgLossMagnitude { get; set; }
            public double AvgTimeBetweenLosses { get; set; }
            public int[] StateEntryCount { get; set; }
            public int[] StateTradesWhileIn { get; set; }
            public double[] StatePnLWhileIn { get; set; }

            // v26: Auto-calibration state
            public List<double> AllObservedGaps { get; set; }
            public double CalibratedThreshold { get; set; }
            public int CalibrationLossCount { get; set; }

            public InstrumentGroup(string name)
            {
                Name = name;
                RootSymbols = new List<string>();
                RecentLosses = new Queue<LossEvent>();
                CurrentLossState = 0;
                TrapExitTime = DateTime.MinValue;
                LastLossTime = DateTime.MinValue;
                AvgLossMagnitude = 100;
                AvgTimeBetweenLosses = 24;
                StateEntryCount = new int[4];
                StateTradesWhileIn = new int[4];
                StatePnLWhileIn = new double[4];

                // v26: calibration
                AllObservedGaps = new List<double>();
                CalibratedThreshold = 0;
                CalibrationLossCount = 0;
            }
        }
        #endregion

        #region Properties - Accounts
        [NinjaScriptProperty]
        [Display(Name = "PM Account", GroupName = "1. Accounts", Order = 0)]
        public string PMAccountName { get; set; } = "SimHadiya26LIC";

        [NinjaScriptProperty]
        [Display(Name = "Source Account Patterns", Description = "Comma-separated patterns. Use * as wildcard suffix (e.g., SimAccount*,Sim10*)", GroupName = "1. Accounts", Order = 1)]
        public string SourceAccountPatterns { get; set; } = "SimAccount*,SimStrategy*";

        [NinjaScriptProperty]
        [Display(Name = "Exclude Accounts", Description = "Safety net: Always exclude these (comma-separated). Checked after pattern matching.", GroupName = "1. Accounts", Order = 2)]
        public string ExcludeAccountsCsv { get; set; } = "Backtest,Playback,Sim101";

        [NinjaScriptProperty]
        [Display(Name = "Instruments", GroupName = "1. Accounts", Order = 3)]
        public string InstrumentsToMonitor { get; set; } = "NQ 06-26,ES 06-26,MNQ 06-26,MES 06-26,RTY 06-26,M2K 06-26,YM 06-26,GC 06-26,SI 07-26,HG 07-26,CL 05-26,ZB 06-26,ZN 06-26,6E 06-26,6B 06-26";

        [NinjaScriptProperty]
        [Display(Name = "Instrument Groups", Description = "Semicolon-separated groups. Format: GroupName:SYM1,SYM2;GroupName2:SYM3,SYM4. Unknown instruments go to 'Other'.", GroupName = "1. Accounts", Order = 4)]
        public string InstrumentGroupConfig { get; set; } = "EquityIndex:NQ,MNQ,ES,MES,RTY,M2K,YM,MYM;Metals:GC,MGC,SI,SIL,HG,MHG,PA,PL;Energy:CL,MCL,QM,NG,QG,MNG,RB,HO;Rates:ZB,ZN,ZF,ZT;FX:6E,6B,6J,6A,6C,6S,6N,6M";
        #endregion

        #region Properties - Behavior
        [NinjaScriptProperty]
        [Display(Name = "Enable Copy Trading", GroupName = "2. Behavior", Order = 0)]
        public bool EnableCopyTrading { get; set; } = true;

        [NinjaScriptProperty]
        [Range(5, 50)]
        [Display(Name = "Loss History Window", GroupName = "2. Behavior", Order = 1)]
        public int LossHistoryWindow { get; set; } = 20;

        [NinjaScriptProperty]
        [Range(0.1, 5.0)]
        [Display(Name = "Clustering Threshold (hours)", Description = "Losses within this time = clustering. Used as fallback before auto-calibration completes.", GroupName = "2. Behavior", Order = 2)]
        public double ClusteringThresholdHours { get; set; } = 0.5;

        [NinjaScriptProperty]
        [Range(2, 10)]
        [Display(Name = "Trap Consecutive Losses", GroupName = "2. Behavior", Order = 3)]
        public int TrapConsecutiveLosses { get; set; } = 3;

        [NinjaScriptProperty]
        [Range(1.5, 5.0)]
        [Display(Name = "Severe Loss Multiplier", GroupName = "2. Behavior", Order = 4)]
        public double SevereLossMultiplier { get; set; } = 2.5;

        [NinjaScriptProperty]
        [Display(Name = "Filter Trap State", GroupName = "2. Behavior", Order = 5)]
        public bool FilterTrapState { get; set; } = true;

        [NinjaScriptProperty]
        [Display(Name = "Filter Clustering State", GroupName = "2. Behavior", Order = 6)]
        public bool FilterClusteringState { get; set; } = true;

        [NinjaScriptProperty]
        [Range(0.5, 8.0)]
        [Display(Name = "Cooldown After Trap (hours)", GroupName = "2. Behavior", Order = 7)]
        public double TrapCooldownHours { get; set; } = 2.0;

        [NinjaScriptProperty]
        [Range(5, 30)]
        [Display(Name = "Min Losses for State", GroupName = "2. Behavior", Order = 8)]
        public int MinLossesForState { get; set; } = 8;

        [NinjaScriptProperty]
        [Range(0.5, 0.9)]
        [Display(Name = "Trap Cluster Ratio", GroupName = "2. Behavior", Order = 9)]
        public double TrapClusterRatio { get; set; } = 0.7;

        [NinjaScriptProperty]
        [Range(0.3, 0.7)]
        [Display(Name = "Clustering Cluster Ratio", GroupName = "2. Behavior", Order = 10)]
        public double ClusteringClusterRatio { get; set; } = 0.5;

        [NinjaScriptProperty]
        [Display(Name = "Auto-Calibrate", Description = "Learn clustering threshold from portfolio behavior per group", GroupName = "2. Behavior", Order = 11)]
        public bool AutoCalibrate { get; set; } = true;

        [NinjaScriptProperty]
        [Range(20, 200)]
        [Display(Name = "Calibration Losses", Description = "Losses per group before threshold is calibrated", GroupName = "2. Behavior", Order = 12)]
        public int CalibrationLosses { get; set; } = 50;

        [NinjaScriptProperty]
        [Range(5, 50)]
        [Display(Name = "Clustering Percentile", Description = "Percentile of gap distribution that defines 'clustered' (lower = stricter)", GroupName = "2. Behavior", Order = 13)]
        public int ClusteringPercentile { get; set; } = 15;
        #endregion

        #region Properties - Risk
        [NinjaScriptProperty]
        [Range(1, 100)]
        [Display(Name = "Copy Size", GroupName = "3. Risk", Order = 0)]
        public int CopySize { get; set; } = 10;

        [NinjaScriptProperty]
        [Range(0, 20)]
        [Display(Name = "Max Gross Exposure", Order = 1, GroupName = "3. Risk",
            Description = "Max total contracts of any single instrument on PM account. 0 = unlimited. Prevents directional pileup from multiple child strategies.")]
        public int MaxGrossExposure { get; set; } = 3;

        [NinjaScriptProperty]
        [Range(0, 30)]
        [Display(Name = "Pre-Close Flatten (min)", Order = 2, GroupName = "3. Risk",
            Description = "Flatten all PM positions this many minutes before session close. 0 = disabled.")]
        public int PreCloseMinutes { get; set; } = 5;

        [NinjaScriptProperty]
        [Display(Name = "Enable Risk Modulator", Order = 1, GroupName = "3b. HMM Risk Modulator",
            Description = "When ON, HMM state dynamically tightens exposure and pre-close timing. Does NOT block trades.")]
        public bool EnableRiskModulator { get; set; } = true;

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "Clustering Max Exposure", Order = 2, GroupName = "3b. HMM Risk Modulator",
            Description = "MaxGrossExposure during Clustering state.")]
        public int ClusteringMaxExposure { get; set; } = 2;

        [NinjaScriptProperty]
        [Range(1, 20)]
        [Display(Name = "Trap Max Exposure", Order = 3, GroupName = "3b. HMM Risk Modulator",
            Description = "MaxGrossExposure during Trap state. Tightest setting.")]
        public int TrapMaxExposure { get; set; } = 1;

        [NinjaScriptProperty]
        [Range(0, 60)]
        [Display(Name = "Clustering Pre-Close (min)", Order = 4, GroupName = "3b. HMM Risk Modulator")]
        public int ClusteringPreCloseMinutes { get; set; } = 10;

        [NinjaScriptProperty]
        [Range(0, 60)]
        [Display(Name = "Trap Pre-Close (min)", Order = 5, GroupName = "3b. HMM Risk Modulator")]
        public int TrapPreCloseMinutes { get; set; } = 20;

        [NinjaScriptProperty]
        [Display(Name = "Debug Mode", GroupName = "4. Debug", Order = 0)]
        public bool DebugMode { get; set; } = true;

        [NinjaScriptProperty]
        [Range(0, 300)]
        [Display(Name = "Reconnect Cooldown (sec)", Description = "Seconds after reconnect to suppress orphan detection (0 = disabled)", GroupName = "4. Debug", Order = 1)]
        public int ReconnectCooldownSeconds { get; set; } = 60;
        #endregion

        #region Properties - License
        [NinjaScriptProperty]
        [Display(Name = "License Key", Description = "Enter your license key (format: USERNAME-HASH). Contact AutomatedTradingStrategies@protonmail.com for a valid key.", GroupName = "0. License", Order = 0)]
        public string LicenseKey { get; set; }
        #endregion

        #region State Management
        protected override void OnStateChange()
        {
            if (State == State.SetDefaults)
            {
                Description = "Hadiya v2.6 LIC - Auto-Calibrating HMM";
                Name = "PortfolioManager_Hadiya_v26_LIC";
                Calculate = Calculate.OnEachTick;
                EntriesPerDirection = 100;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = false;
                ExitOnSessionCloseSeconds = 30;
                RealtimeErrorHandling = RealtimeErrorHandling.IgnoreAllErrors;
                StartBehavior = StartBehavior.ImmediatelySubmit;
                TimeInForce = TimeInForce.Gtc;
                DisconnectDelaySeconds		= 300;		// 5 min — survive data feed blips without orphaning positions
				BarsRequiredToTrade = 1;
                LicenseKey = "";
                isLicensed    = false;
                licenseChecked = false;
            }
            else if (State == State.Configure)
            {
                isLicensed    = false;
                licenseChecked = false;
                // Initialize group-based HMM
                ParseInstrumentGroups();

                strategyProfiles = new Dictionary<string, StrategyLossProfile>();
                openPositions = new Dictionary<string, OpenPosition>();

                totalSignals = 0;
                copiedSignals = 0;
                filteredSignals = 0;
                copiedPnL = 0;
                filteredPnL = 0;

                // Parse and add instruments
                dataSeriesFailures = 0;
                if (!string.IsNullOrEmpty(InstrumentsToMonitor))
                {
                    instrumentsList = InstrumentsToMonitor.Split(',').Select(s => s.Trim()).Where(s => !string.IsNullOrEmpty(s)).ToList();
                    if (instrumentsList.Count > 0) instrumentToBarsIndex[instrumentsList[0]] = 0;
                    for (int i = 1; i < instrumentsList.Count; i++)
                    {
                        try
                        {
                            AddDataSeries(instrumentsList[i], BarsPeriodType.Minute, 1);
                            instrumentToBarsIndex[instrumentsList[i]] = i;
                        }
                        catch (Exception ex)
                        {
                            dataSeriesFailures++;
                        }
                    }
                }
            }
            else if (State == State.DataLoaded)
            {
                pmAccount = Account.All.FirstOrDefault(a => a != null &&
                    string.Equals(a.Name, PMAccountName, StringComparison.OrdinalIgnoreCase));

                if (pmAccount == null)
                {
                    Log("ERROR: PM account '" + PMAccountName + "' not found");
                    return;
                }

                var excludeList = ExcludeAccountsCsv?.Split(',').Select(s => s.Trim()).Where(s => s.Length > 0).ToList() ?? new List<string>();

                foreach (var acc in Account.All)
                {
                    if (acc == null) continue;
                    if (string.Equals(acc.Name, PMAccountName, StringComparison.OrdinalIgnoreCase)) continue;
                    if (excludeList.Any(ex => ex.EndsWith("*")
                        ? acc.Name.StartsWith(ex.TrimEnd('*'), StringComparison.OrdinalIgnoreCase)
                        : acc.Name.Equals(ex, StringComparison.OrdinalIgnoreCase))) continue;

                    if (MatchesPattern(acc.Name))
                    {
                        watchedAccounts.Add(acc);
                        acc.ExecutionUpdate += OnWatchedExecution;

                        if (DebugMode)
                            Log("Watching: " + acc.Name);
                    }
                }

                logRoot = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),
                    "NinjaTrader 8", "logs", "Hadiya");
                Directory.CreateDirectory(logRoot);
                string timestamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
                logFile = Path.Combine(logRoot, "losspattern_" + Name + "_" + timestamp + ".csv");
                File.WriteAllText(logFile, "Time,Strategy,Type,SignedQty,Price,Action,LossState,ConsecLosses,AvgGapHours,Group,Reason\n");

                // HMM state persistence: reload loss history from previous session
                stateFile = Path.Combine(logRoot, "hadiya_hmm_state_" + Name + "_" + PMAccountName + ".dat");
                LoadHMMState();

                Print("");
                Log("════════════════════════════════════════════════");
                Log($"✓ PM Account: {pmAccount.Name}");
                Log($"✓ Watching: {watchedAccounts.Count} accounts");
                Log($"✓ Instruments: {instrumentsList.Count} ({dataSeriesFailures} data series failed — OK, PM uses execution events)");
                Log($"✓ Instrument Groups: {groups.Count} configured + Other (catch-all)");
                foreach (var g in groups.Values)
                    Log($"    {g.Name}: {string.Join(", ", g.RootSymbols)}");
                Log($"    Other: (catch-all for unknown instruments)");
                Log($"✓ Trap after {TrapConsecutiveLosses} consecutive, Clustering < {ClusteringThresholdHours}h (fallback)");
                Log($"✓ FilterTrap={FilterTrapState}, FilterClustering={FilterClusteringState}");
                Log($"✓ MaxGrossExposure={MaxGrossExposure}, PreCloseMinutes={PreCloseMinutes}");
                if (EnableRiskModulator)
                    Log($"✓ MODULATOR ON: Clustering→Exp={ClusteringMaxExposure}/PreClose={ClusteringPreCloseMinutes}min | Trap→Exp={TrapMaxExposure}/PreClose={TrapPreCloseMinutes}min");

                // v26: Auto-calibration status
                if (AutoCalibrate)
                {
                    Log($"✓ Auto-Calibrate: ON (P{ClusteringPercentile} of {CalibrationLosses} losses, fallback={ClusteringThresholdHours}h)");
                    foreach (var g in groups.Values)
                        LogCalibrationStatus(g);
                    LogCalibrationStatus(otherGroup);
                }
                else
                {
                    Log($"✓ Auto-Calibrate: OFF (fixed threshold={ClusteringThresholdHours}h)");
                }

                Log($"✓ Roll-proof: exposure tracked by root symbol");
                Log("════════════════════════════════════════════════");
                Print("");

                StartPreCloseTimer();
                sessionIterator = new SessionIterator(Bars);

                // Bug #3 fix: Reconcile PM account positions on startup
                ReconcilePositionsOnStartup();
                ReconcileChildPositionsOnStartup();

                isInitialized = true;
            }
            else if (State == State.Realtime)
            {
                if (!ValidateLicense())
                {
                    Log($"[{Name}] ═══════════════════════════════════════════════════════");
                    Log($"[{Name}] LICENSE VALIDATION FAILED — STRATEGY DISABLED.");
                    Log($"[{Name}] Contact AutomatedTradingStrategies@protonmail.com for a key.");
                    Log($"[{Name}] ═══════════════════════════════════════════════════════");
                    Print($"[{Name}] *** LICENSE INVALID — PM DISABLED. No trades will be copied. ***");
                    CloseStrategy(Name + ": License invalid");
                }
                else
                {
                    Log($"[{Name}] ✓ Licensed to: {licensedUser}");
                }
            }
            else if (State == State.Terminated)
            {
                isInitialized = false;

                if (preCloseTimer != null)
                {
                    preCloseTimer.Stop();
                    preCloseTimer.Dispose();
                    preCloseTimer = null;
                }

                foreach (var acc in watchedAccounts)
                    if (acc != null)
                        acc.ExecutionUpdate -= OnWatchedExecution;
                SaveHMMState();
                PrintFinalStats();
            }
        }

        /// <summary>
        /// Log calibration status for a single group (startup banner helper)
        /// </summary>
        private void LogCalibrationStatus(InstrumentGroup group)
        {
            if (group.AllObservedGaps.Count >= CalibrationLosses)
                Log($"  [{group.Name}] Calibrated: {group.CalibratedThreshold:F2}h (from {group.AllObservedGaps.Count} losses)");
            else if (group.AllObservedGaps.Count > 0)
                Log($"  [{group.Name}] Calibrating: {group.AllObservedGaps.Count}/{CalibrationLosses} losses (using fallback {ClusteringThresholdHours}h)");
        }

        private bool MatchesPattern(string accountName)
        {
            if (string.IsNullOrWhiteSpace(SourceAccountPatterns)) return false;

            foreach (var pattern in SourceAccountPatterns.Split(','))
            {
                string p = pattern.Trim();
                if (string.IsNullOrEmpty(p)) continue;

                if (p.EndsWith("*"))
                {
                    string prefix = p.TrimEnd('*');
                    if (accountName.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                        return true;
                }
                else
                {
                    if (accountName.Equals(p, StringComparison.OrdinalIgnoreCase))
                        return true;
                }
            }
            return false;
        }

        protected override void OnBarUpdate()
        {
            if (!isLicensed) return;   // LICENSE GATE

            // Bug #2 fix: Reset daily flag AND re-reconcile tracking at session start
            // Only on primary series (BarsInProgress==0) to avoid repeated clears from multi-data-series
            if (BarsInProgress == 0 && Bars.IsFirstBarOfSession)
            {
                flattenedToday = false;
                lock (posLock)
                {
                    openPositions.Clear();
                    lastSignedPos.Clear();
                    lastCombinedPos.Clear();
                }
                ReconcilePositionsOnStartup();
                ReconcileChildPositionsOnStartup();
            }

            if (sessionIterator != null)
            {
                try
                {
                    if (CurrentBar == 0 || Bars.IsFirstBarOfSession)
                    {
                        sessionIterator.GetNextSession(Time[0], false);
                    }
                    cachedSessionEnd = sessionIterator.ActualSessionEnd;
                }
                catch { }
            }

            // F1: Post-cooldown orphan sweep — catch orphans from instruments that stopped trading during outage
            if (BarsInProgress == 0 && DateTime.Now >= postCooldownSweepTime)
            {
                postCooldownSweepTime = DateTime.MaxValue; // one-shot
                try
                {
                    Log("POST-COOLDOWN SWEEP: checking for orphans from outage");
                    if (pmAccount != null)
                    {
                        Position[] pmSnapshot;
                        try { pmSnapshot = pmAccount.Positions.ToArray(); } catch { pmSnapshot = new Position[0]; }
                        foreach (var pmPos in pmSnapshot)
                        {
                            if (pmPos == null || pmPos.Instrument == null || pmPos.MarketPosition == MarketPosition.Flat) continue;
                            string rootSym = GetRootSymbol(pmPos.Instrument.FullName);

                            bool anyChildHasPosition = false;
                            foreach (var acc in watchedAccounts)
                            {
                                if (acc == null) continue;
                                Position[] childSnap;
                                try { childSnap = acc.Positions.ToArray(); } catch { continue; }
                                foreach (var cp in childSnap)
                                {
                                    if (cp != null && cp.Instrument != null && cp.MarketPosition != MarketPosition.Flat
                                        && GetRootSymbol(cp.Instrument.FullName) == rootSym)
                                    { anyChildHasPosition = true; break; }
                                }
                                if (anyChildHasPosition) break;
                            }

                            if (!anyChildHasPosition)
                            {
                                Log("POST-COOLDOWN ORPHAN: PM has " + pmPos.MarketPosition + " " + pmPos.Quantity +
                                    " " + pmPos.Instrument.FullName + " but all children are flat — closing");
                                CloseOrphanedPMPositions(watchedAccounts.Count > 0 ? watchedAccounts[0].Name : PMAccountName,
                                    rootSym, pmPos.Instrument, DateTime.Now);
                            }
                        }
                    }
                }
                catch (Exception ex)
                {
                    Log("Post-cooldown sweep error: " + ex.Message);
                }
            }

            CheckPreCloseFlatten();
        }

        protected override void OnConnectionStatusUpdate(ConnectionStatusEventArgs connectionStatusUpdate)
        {
            if (connectionStatusUpdate == null) return;

            try
            {
                string providerName = connectionStatusUpdate.Connection?.Options?.Name ?? "Unknown";
                Log("CONNECTION: " + providerName + " → " + connectionStatusUpdate.Status +
                    " (Price=" + connectionStatusUpdate.PriceStatus + ")");

                if (connectionStatusUpdate.PriceStatus == ConnectionStatus.ConnectionLost ||
                    connectionStatusUpdate.PriceStatus == ConnectionStatus.Disconnected)
                {
                    connectionLost = true;
                    Log("PRICE CONNECTION LOST — pre-close backup timer still active, orphan cooldown armed");
                }
                else if (connectionLost && connectionStatusUpdate.PriceStatus == ConnectionStatus.Connected)
                {
                    // Connection restored after a drop — re-reconcile tracking from actual positions
                    connectionLost = false;
                    Log("CONNECTION RESTORED — initiating mid-session reconciliation (orphan cooldown " + ReconnectCooldownSeconds + "s)");

                    lock (posLock)
                    {
                        lastReconnectTime = DateTime.Now;
                        reconcileGeneration++;
                        openPositions.Clear();
                        lastSignedPos.Clear();
                        lastCombinedPos.Clear();
                    }
                    ReconcilePositionsOnStartup();
                    ReconcileChildPositionsOnStartup();
                    postCooldownSweepTime = DateTime.Now.AddSeconds(ReconnectCooldownSeconds + 5);
                }
            }
            catch (Exception ex)
            {
                Log("Connection status error: " + ex.Message);
            }
        }

        private void StartPreCloseTimer()
        {
            if (preCloseTimer != null) return;

            preCloseTimer = new System.Timers.Timer(30000);
            preCloseTimer.Elapsed += OnPreCloseTimerTick;
            preCloseTimer.AutoReset = true;
            preCloseTimer.Start();

            if (DebugMode)
                Log("Pre-close backup timer started (30s interval)");
        }

        private void OnPreCloseTimerTick(object sender, System.Timers.ElapsedEventArgs e)
        {
            if (!isInitialized) return;

            try
            {
                if (cachedSessionEnd != DateTime.MinValue && DateTime.Now > cachedSessionEnd.AddMinutes(30))
                    flattenedToday = false;

                CheckPreCloseFlatten();
            }
            catch (Exception ex)
            {
                try { Log("Timer error: " + ex.Message); } catch { }
            }
        }

        private void CheckPreCloseFlatten()
        {
            int effectivePreClose = GetEffectivePreCloseMinutes();
            if (effectivePreClose <= 0 || flattenedToday) return;
            if (cachedSessionEnd == DateTime.MinValue) return;

            try
            {
                DateTime now = DateTime.Now;
                DateTime flattenTime = cachedSessionEnd.AddMinutes(-effectivePreClose);

                if (now >= flattenTime && now < cachedSessionEnd)
                {
                    int worstState = GetWorstState();
                    int closed = FlattenAllPMPositions("PRE-CLOSE (WorstHMM=" + GetStateName(worstState) +
                        ", " + effectivePreClose + "min before " + cachedSessionEnd.ToString("HH:mm") + ")");
                    if (closed > 0) flattenedToday = true;
                }
            }
            catch (Exception ex)
            {
                Log("Pre-close error: " + ex.Message);
            }
        }
        #endregion

        #region Instrument Group Management

        /// <summary>
        /// Parse InstrumentGroupConfig into group dictionaries.
        /// Format: "EquityIndex:NQ,MNQ,ES;Metals:GC,SI,HG"
        /// </summary>
        private void ParseInstrumentGroups()
        {
            groups = new Dictionary<string, InstrumentGroup>(StringComparer.OrdinalIgnoreCase);
            rootToGroup = new Dictionary<string, InstrumentGroup>(StringComparer.OrdinalIgnoreCase);
            otherGroup = new InstrumentGroup("Other");

            if (string.IsNullOrWhiteSpace(InstrumentGroupConfig)) return;

            foreach (var groupDef in InstrumentGroupConfig.Split(';'))
            {
                var trimmed = groupDef.Trim();
                if (string.IsNullOrEmpty(trimmed)) continue;

                int colonIdx = trimmed.IndexOf(':');
                if (colonIdx <= 0) continue;

                string groupName = trimmed.Substring(0, colonIdx).Trim();
                string symbolsCsv = trimmed.Substring(colonIdx + 1);

                var group = new InstrumentGroup(groupName);

                foreach (var sym in symbolsCsv.Split(','))
                {
                    string s = sym.Trim().ToUpperInvariant();
                    if (string.IsNullOrEmpty(s)) continue;
                    group.RootSymbols.Add(s);
                    rootToGroup[s] = group;
                }

                groups[groupName] = group;
            }
        }

        /// <summary>
        /// Map a full instrument name (e.g., "NQ 06-26") to its InstrumentGroup.
        /// Returns otherGroup if no mapping exists.
        /// </summary>
        private InstrumentGroup GetGroupForInstrument(string fullName)
        {
            string root = GetRootSymbol(fullName).ToUpperInvariant();
            InstrumentGroup group;
            if (rootToGroup.TryGetValue(root, out group))
                return group;
            return otherGroup;
        }

        /// <summary>
        /// Map a root symbol (e.g., "NQ") to its InstrumentGroup.
        /// Returns otherGroup if no mapping exists.
        /// </summary>
        private InstrumentGroup GetGroupForRootSymbol(string root)
        {
            InstrumentGroup group;
            if (!string.IsNullOrEmpty(root) && rootToGroup.TryGetValue(root.ToUpperInvariant(), out group))
                return group;
            return otherGroup;
        }

        /// <summary>
        /// Returns the worst (highest) HMM state across all groups.
        /// Used for pre-close timing which is a session-level action.
        /// </summary>
        private int GetWorstState()
        {
            int worst = 0;
            foreach (var g in groups.Values)
                if (g.CurrentLossState > worst) worst = g.CurrentLossState;
            if (otherGroup.CurrentLossState > worst)
                worst = otherGroup.CurrentLossState;
            return worst;
        }

        #endregion

        #region Loss State Detection

        /// <summary>
        /// Returns the effective clustering threshold for a group.
        /// Uses auto-calibrated value if available, otherwise falls back to fixed parameter.
        /// </summary>
        private double GetEffectiveClusteringThreshold(InstrumentGroup group)
        {
            if (!AutoCalibrate) return ClusteringThresholdHours;
            if (group.AllObservedGaps.Count < CalibrationLosses) return ClusteringThresholdHours;
            return group.CalibratedThreshold;
        }

        /// <summary>
        /// Compute the Pth percentile of a sorted list using linear interpolation.
        /// </summary>
        private double ComputePercentile(List<double> sortedValues, int percentile)
        {
            if (sortedValues.Count == 0) return 0;
            if (sortedValues.Count == 1) return sortedValues[0];

            double rank = (percentile / 100.0) * (sortedValues.Count - 1);
            int lower = (int)Math.Floor(rank);
            int upper = (int)Math.Ceiling(rank);

            if (lower == upper) return sortedValues[lower];

            double weight = rank - lower;
            return sortedValues[lower] * (1.0 - weight) + sortedValues[upper] * weight;
        }

        /// <summary>
        /// Recalculate the auto-calibrated clustering threshold for a group.
        /// Called after each new loss gap is recorded.
        /// </summary>
        private void RecalculateCalibration(InstrumentGroup group)
        {
            if (!AutoCalibrate) return;

            // Thread-safe snapshot of calibration gaps
            List<double> sorted;
            lock (stateLock)
            {
                if (group.AllObservedGaps.Count < CalibrationLosses) return;
                sorted = new List<double>(group.AllObservedGaps.Where(g => g >= MinCalibrationGapHours));
            }
            if (sorted.Count < CalibrationLosses) return;
            sorted.Sort();

            double newThreshold = ComputePercentile(sorted, ClusteringPercentile);
            newThreshold = Math.Max(newThreshold, MinCalibrationGapHours); // floor at minimum gap

            double prevThreshold = group.CalibratedThreshold;
            group.CalibratedThreshold = newThreshold;

            // Log when calibration first kicks in
            if (prevThreshold == 0)
            {
                Log("[" + group.Name + "] AUTO-CALIBRATION ACTIVE: P" + ClusteringPercentile +
                    " threshold = " + newThreshold.ToString("F3") + "h (from " + sorted.Count +
                    "/" + group.AllObservedGaps.Count + " gaps ≥1min, replacing fallback " + ClusteringThresholdHours + "h)");
            }
            // Log on significant threshold changes (>20% shift)
            else if (prevThreshold > 0 && Math.Abs(newThreshold - prevThreshold) / prevThreshold > 0.20)
            {
                if (DebugMode)
                    Log("[" + group.Name + "] Calibration shift: " + prevThreshold.ToString("F3") +
                        "h → " + newThreshold.ToString("F3") + "h (" + group.AllObservedGaps.Count + " losses)");
            }
        }

        /// <summary>
        /// Persist HMM state to disk (v3 format: per-group with calibration).
        /// Called after every RecordLoss and on termination.
        /// </summary>
        private void SaveHMMState()
        {
            if (string.IsNullOrEmpty(stateFile)) return;
            try
            {
                var sb = new StringBuilder();
                sb.AppendLine("HADIYA_STATE\tv3");

                var allGroups = new List<InstrumentGroup>();
                foreach (var g in groups.Values)
                {
                    if (g.RecentLosses.Count > 0 || g.TrapExitTime != DateTime.MinValue || g.AllObservedGaps.Count > 0)
                        allGroups.Add(g);
                }
                if (otherGroup.RecentLosses.Count > 0 || otherGroup.TrapExitTime != DateTime.MinValue || otherGroup.AllObservedGaps.Count > 0)
                    allGroups.Add(otherGroup);

                foreach (var group in allGroups)
                {
                    List<LossEvent> lossList;
                    lock (stateLock)
                    {
                        lossList = group.RecentLosses.ToList();
                    }

                    sb.AppendLine("GROUP\t" + group.Name);
                    sb.AppendLine("META\t" + group.TrapExitTime.ToString("o") + "\t" + group.LastLossTime.ToString("o"));

                    foreach (var loss in lossList)
                    {
                        sb.AppendLine("LOSS\t" + loss.Time.ToString("o") + "\t" +
                            loss.Magnitude.ToString("R") + "\t" + loss.StrategyKey + "\t" +
                            loss.HoursSincePrevLoss.ToString("R"));
                    }

                    // v26: Save calibration data
                    if (group.AllObservedGaps.Count > 0)
                    {
                        string gapsCsv = string.Join(",", group.AllObservedGaps.Select(g2 => g2.ToString("R")));
                        sb.AppendLine("CALIBRATION\t" + group.CalibratedThreshold.ToString("R") +
                            "\t" + group.AllObservedGaps.Count + "\t" + gapsCsv);
                    }
                }

                File.WriteAllText(stateFile, sb.ToString());
            }
            catch (Exception ex)
            {
                if (DebugMode) Log("Save HMM state error: " + ex.Message);
            }
        }

        /// <summary>
        /// Reload HMM state from disk on startup.
        /// Supports v3 (calibration), v2 (group-based), and v1 (portfolio-level, auto-migrated).
        /// </summary>
        private void LoadHMMState()
        {
            if (string.IsNullOrEmpty(stateFile) || !File.Exists(stateFile)) return;
            try
            {
                var lines = File.ReadAllLines(stateFile);
                if (lines.Length < 1) return;

                if (lines[0].StartsWith("HADIYA_STATE\tv3"))
                    LoadHMMStateV3(lines);
                else if (lines[0].StartsWith("HADIYA_STATE\tv2"))
                    LoadHMMStateV2(lines);
                else if (lines[0].StartsWith("HADIYA_STATE\tv1"))
                    LoadHMMStateV1(lines);
            }
            catch (Exception ex)
            {
                Log("Load HMM state error (starting fresh): " + ex.Message);
            }
        }

        /// <summary>
        /// Load v3 state (groups + calibration data).
        /// </summary>
        private void LoadHMMStateV3(string[] lines)
        {
            InstrumentGroup currentGroup = null;
            int totalLoaded = 0;

            for (int i = 1; i < lines.Length; i++)
            {
                if (string.IsNullOrWhiteSpace(lines[i])) continue;

                if (lines[i].StartsWith("GROUP\t"))
                {
                    string groupName = lines[i].Substring(6).Trim();
                    if (groups.ContainsKey(groupName))
                        currentGroup = groups[groupName];
                    else if (string.Equals(groupName, "Other", StringComparison.OrdinalIgnoreCase))
                        currentGroup = otherGroup;
                    else
                        currentGroup = null;
                    continue;
                }

                if (currentGroup == null) continue;

                if (lines[i].StartsWith("META\t"))
                {
                    var parts = lines[i].Split('\t');
                    if (parts.Length >= 3)
                    {
                        currentGroup.TrapExitTime = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind);
                        currentGroup.LastLossTime = DateTime.Parse(parts[2], null, System.Globalization.DateTimeStyles.RoundtripKind);
                    }
                }
                else if (lines[i].StartsWith("LOSS\t"))
                {
                    var parts = lines[i].Split('\t');
                    if (parts.Length >= 5)
                    {
                        lock (stateLock)
                        {
                            currentGroup.RecentLosses.Enqueue(new LossEvent
                            {
                                Time = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind),
                                Magnitude = double.Parse(parts[2]),
                                StrategyKey = parts[3],
                                HoursSincePrevLoss = double.Parse(parts[4])
                            });
                            totalLoaded++;
                        }
                    }
                }
                else if (lines[i].StartsWith("CALIBRATION\t"))
                {
                    var parts = lines[i].Split('\t');
                    if (parts.Length >= 4)
                    {
                        currentGroup.CalibratedThreshold = double.Parse(parts[1]);
                        currentGroup.CalibrationLossCount = int.Parse(parts[2]);

                        currentGroup.AllObservedGaps.Clear();
                        foreach (var gapStr in parts[3].Split(','))
                        {
                            double gap;
                            if (double.TryParse(gapStr.Trim(), out gap) && gap >= MinCalibrationGapHours)
                                currentGroup.AllObservedGaps.Add(gap);
                        }
                    }
                }
            }

            foreach (var group in groups.Values)
                FinalizeGroupLoad(group);
            FinalizeGroupLoad(otherGroup);

            LogGroupLoadSummary(totalLoaded);
        }

        /// <summary>
        /// Load v2 state (groups, no calibration — migrate by rebuilding gaps from loss history).
        /// </summary>
        private void LoadHMMStateV2(string[] lines)
        {
            InstrumentGroup currentGroup = null;
            int totalLoaded = 0;

            for (int i = 1; i < lines.Length; i++)
            {
                if (string.IsNullOrWhiteSpace(lines[i])) continue;

                if (lines[i].StartsWith("GROUP\t"))
                {
                    string groupName = lines[i].Substring(6).Trim();
                    if (groups.ContainsKey(groupName))
                        currentGroup = groups[groupName];
                    else if (string.Equals(groupName, "Other", StringComparison.OrdinalIgnoreCase))
                        currentGroup = otherGroup;
                    else
                        currentGroup = null;
                    continue;
                }

                if (currentGroup == null) continue;

                if (lines[i].StartsWith("META\t"))
                {
                    var parts = lines[i].Split('\t');
                    if (parts.Length >= 3)
                    {
                        currentGroup.TrapExitTime = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind);
                        currentGroup.LastLossTime = DateTime.Parse(parts[2], null, System.Globalization.DateTimeStyles.RoundtripKind);
                    }
                }
                else if (lines[i].StartsWith("LOSS\t"))
                {
                    var parts = lines[i].Split('\t');
                    if (parts.Length >= 5)
                    {
                        double hoursSincePrev = double.Parse(parts[4]);
                        lock (stateLock)
                        {
                            currentGroup.RecentLosses.Enqueue(new LossEvent
                            {
                                Time = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind),
                                Magnitude = double.Parse(parts[2]),
                                StrategyKey = parts[3],
                                HoursSincePrevLoss = hoursSincePrev
                            });
                            totalLoaded++;
                        }
                        // Seed calibration gaps from loss history (skip sub-minute simultaneous fills)
                        if (hoursSincePrev >= MinCalibrationGapHours)
                            currentGroup.AllObservedGaps.Add(hoursSincePrev);
                    }
                }
            }

            // Recalculate calibration from seeded gaps
            foreach (var group in groups.Values)
            {
                RecalculateCalibration(group);
                FinalizeGroupLoad(group);
            }
            RecalculateCalibration(otherGroup);
            FinalizeGroupLoad(otherGroup);

            Log("Migrated v2 state to v3: seeded calibration from loss history");
            LogGroupLoadSummary(totalLoaded);
        }

        /// <summary>
        /// Migrate v1 (portfolio-level) state to v3 (group-based + calibration).
        /// Routes each loss to its group by extracting root symbol from stratKey.
        /// </summary>
        private void LoadHMMStateV1(string[] lines)
        {
            DateTime oldTrapExitTime = DateTime.MinValue;
            var allLosses = new List<LossEvent>();

            if (lines.Length >= 2 && lines[1].StartsWith("META\t"))
            {
                var parts = lines[1].Split('\t');
                if (parts.Length >= 3)
                {
                    oldTrapExitTime = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind);
                }
            }

            for (int i = 2; i < lines.Length; i++)
            {
                if (string.IsNullOrWhiteSpace(lines[i]) || !lines[i].StartsWith("LOSS\t")) continue;
                var parts = lines[i].Split('\t');
                if (parts.Length >= 5)
                {
                    allLosses.Add(new LossEvent
                    {
                        Time = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind),
                        Magnitude = double.Parse(parts[2]),
                        StrategyKey = parts[3],
                        HoursSincePrevLoss = double.Parse(parts[4])
                    });
                }
            }

            // Route each loss to its group by extracting root symbol from stratKey (3rd pipe segment)
            var groupLosses = new Dictionary<InstrumentGroup, List<LossEvent>>();
            foreach (var loss in allLosses)
            {
                string[] keyParts = loss.StrategyKey.Split('|');
                string rootSymbol = keyParts.Length >= 3 ? keyParts[2] : "";
                InstrumentGroup group = GetGroupForRootSymbol(rootSymbol);

                if (!groupLosses.ContainsKey(group))
                    groupLosses[group] = new List<LossEvent>();
                groupLosses[group].Add(loss);
            }

            // Recalculate per-group time gaps (v1 gaps were portfolio-global)
            lock (stateLock)
            {
                foreach (var kvp in groupLosses)
                {
                    var group = kvp.Key;
                    var losses = kvp.Value;
                    losses.Sort((a, b) => a.Time.CompareTo(b.Time));

                    DateTime prevTime = DateTime.MinValue;
                    foreach (var loss in losses)
                    {
                        loss.HoursSincePrevLoss = prevTime == DateTime.MinValue ? 24.0 : (loss.Time - prevTime).TotalHours;
                        prevTime = loss.Time;
                        group.RecentLosses.Enqueue(loss);

                        // Seed calibration gaps (skip sub-minute simultaneous fills)
                        if (loss.HoursSincePrevLoss >= MinCalibrationGapHours)
                            group.AllObservedGaps.Add(loss.HoursSincePrevLoss);
                    }

                    // Apply old trapExitTime to groups that had losses
                    group.TrapExitTime = oldTrapExitTime;
                }
            }

            foreach (var group in groups.Values)
            {
                RecalculateCalibration(group);
                FinalizeGroupLoad(group);
            }
            RecalculateCalibration(otherGroup);
            FinalizeGroupLoad(otherGroup);

            Log("Migrated v1 state to v3: " + allLosses.Count + " losses routed to " + groupLosses.Count + " groups");
            LogGroupLoadSummary(allLosses.Count);
        }

        private void FinalizeGroupLoad(InstrumentGroup group)
        {
            lock (stateLock)
            {
                if (group.RecentLosses.Count > 0)
                {
                    var lossList = group.RecentLosses.ToList();
                    if (group.LastLossTime == DateTime.MinValue)
                        group.LastLossTime = lossList.Last().Time;
                    group.AvgLossMagnitude = lossList.Average(l => l.Magnitude);
                    group.AvgTimeBetweenLosses = lossList.Average(l => l.HoursSincePrevLoss);
                }
            }
            ClassifyLossState(group);
        }

        private void LogGroupLoadSummary(int totalLoaded)
        {
            Log("Loaded HMM state: " + totalLoaded + " total losses");
            foreach (var group in groups.Values)
            {
                if (group.RecentLosses.Count > 0)
                {
                    string thresholdInfo = AutoCalibrate && group.AllObservedGaps.Count >= CalibrationLosses
                        ? "Calibrated=" + group.CalibratedThreshold.ToString("F3") + "h"
                        : "Fallback=" + ClusteringThresholdHours + "h";
                    Log("  [" + group.Name + "] " + group.RecentLosses.Count + " losses, State=" + GetStateName(group.CurrentLossState) +
                        ", " + thresholdInfo +
                        ", TrapExit=" + (group.TrapExitTime == DateTime.MinValue ? "never" : group.TrapExitTime.ToString("HH:mm:ss")));
                }
            }
            if (otherGroup.RecentLosses.Count > 0)
            {
                string thresholdInfo = AutoCalibrate && otherGroup.AllObservedGaps.Count >= CalibrationLosses
                    ? "Calibrated=" + otherGroup.CalibratedThreshold.ToString("F3") + "h"
                    : "Fallback=" + ClusteringThresholdHours + "h";
                Log("  [Other] " + otherGroup.RecentLosses.Count + " losses, State=" + GetStateName(otherGroup.CurrentLossState) +
                    ", " + thresholdInfo);
            }
        }

        private void RecordLoss(string stratKey, double magnitude, DateTime time, string instrumentFullName)
        {
            InstrumentGroup group = GetGroupForInstrument(instrumentFullName);

            double hoursSinceLast = group.LastLossTime == DateTime.MinValue
                ? 24.0
                : (time - group.LastLossTime).TotalHours;

            var lossEvent = new LossEvent
            {
                Time = time,
                Magnitude = Math.Abs(magnitude),
                StrategyKey = stratKey,
                HoursSincePrevLoss = hoursSinceLast
            };

            lock (stateLock)
            {
                group.RecentLosses.Enqueue(lossEvent);
                if (group.RecentLosses.Count > LossHistoryWindow)
                    group.RecentLosses.Dequeue();

                group.LastLossTime = time;

                if (group.RecentLosses.Count > 0)
                {
                    var lossList = group.RecentLosses.ToList();
                    group.AvgLossMagnitude = lossList.Average(l => l.Magnitude);
                    group.AvgTimeBetweenLosses = lossList.Average(l => l.HoursSincePrevLoss);
                }
            }

            // v26: Track gap for calibration and recalculate (skip sub-minute gaps from simultaneous fills)
            lock (stateLock)
            {
                if (hoursSinceLast >= MinCalibrationGapHours)
                    group.AllObservedGaps.Add(hoursSinceLast);
                group.CalibrationLossCount = group.AllObservedGaps.Count;
            }
            RecalculateCalibration(group);

            ClassifyLossState(group);
            SaveHMMState();
        }

        private void ClassifyLossState(InstrumentGroup group)
        {
            List<LossEvent> lossList;
            lock (stateLock)
            {
                if (group.RecentLosses.Count < MinLossesForState)
                {
                    group.CurrentLossState = 0;
                    return;
                }
                lossList = group.RecentLosses.ToList();
            }

            int recentCount = lossList.Count;

            // v26: Use auto-calibrated threshold instead of fixed value
            double effectiveThreshold = GetEffectiveClusteringThreshold(group);

            int clusteredCount = lossList.Count(l => l.HoursSincePrevLoss < effectiveThreshold);
            double clusterRatio = (double)clusteredCount / recentCount;

            int severeCount = lossList.Count(l => l.Magnitude > group.AvgLossMagnitude * SevereLossMultiplier);

            int last5Count = Math.Min(5, recentCount);
            var last5 = new List<LossEvent>();
            for (int i = recentCount - last5Count; i < recentCount; i++)
                last5.Add(lossList[i]);
            double recentAvgGap = last5.Average(l => l.HoursSincePrevLoss);

            int prevState = group.CurrentLossState;

            // State 3: Loss Trap
            if (clusterRatio > TrapClusterRatio && recentAvgGap < effectiveThreshold && severeCount >= 1)
            {
                group.CurrentLossState = 3;
            }
            // State 2: Clustering
            else if (clusterRatio > ClusteringClusterRatio || recentAvgGap < effectiveThreshold * 1.5)
            {
                group.CurrentLossState = 2;
            }
            // State 1: Isolated
            else if (group.AvgTimeBetweenLosses > effectiveThreshold * 4)
            {
                group.CurrentLossState = 1;
            }
            // State 0: Steady Stream
            else
            {
                group.CurrentLossState = 0;
            }

            if (group.CurrentLossState != prevState)
            {
                group.StateEntryCount[group.CurrentLossState]++;

                if (prevState == 3 && group.CurrentLossState != 3)
                    group.TrapExitTime = DateTime.Now;

                if (DebugMode)
                {
                    string thresholdSource = (AutoCalibrate && group.AllObservedGaps.Count >= CalibrationLosses)
                        ? "calibrated=" + effectiveThreshold.ToString("F3") + "h"
                        : "fallback=" + effectiveThreshold.ToString("F3") + "h";
                    Log("[" + group.Name + "] State: " + GetStateName(prevState) + " → " + GetStateName(group.CurrentLossState) +
                        " (ClusterRatio=" + clusterRatio.ToString("F2") + ", AvgGap=" + group.AvgTimeBetweenLosses.ToString("F1") +
                        "h, Threshold=" + thresholdSource + ")");

                    if (EnableRiskModulator)
                        Log("[" + group.Name + "] MODULATOR: MaxExposure=" + GetEffectiveMaxGrossExposure(group) +
                            " (normal=" + MaxGrossExposure + "), PreClose=" + GetEffectivePreCloseMinutes() +
                            "min (normal=" + PreCloseMinutes + ")");
                }
            }
        }

        private string GetStateName(int state)
        {
            switch (state)
            {
                case 0: return "Steady";
                case 1: return "Isolated";
                case 2: return "Clustering";
                case 3: return "Trap";
                default: return "Unknown";
            }
        }

        private bool ShouldFilter(InstrumentGroup group, out string reason)
        {
            reason = "";

            if (group.TrapExitTime != DateTime.MinValue)
            {
                double hoursSinceTrapExit = (DateTime.Now - group.TrapExitTime).TotalHours;
                if (hoursSinceTrapExit < TrapCooldownHours)
                {
                    reason = "[" + group.Name + "] Trap cooldown (" + (TrapCooldownHours - hoursSinceTrapExit).ToString("F1") + "h remaining)";
                    return true;
                }
            }

            if (FilterTrapState && group.CurrentLossState == 3)
            {
                reason = "[" + group.Name + "] In Loss Trap state";
                return true;
            }

            if (FilterClusteringState && group.CurrentLossState == 2)
            {
                reason = "[" + group.Name + "] In Clustering state";
                return true;
            }

            return false;
        }
        #endregion

        #region Utility Methods
        private string GetStrategyKey(string account, string tag, string instrument)
        {
            return account + "|" + tag + "|" + GetRootSymbol(instrument);
        }

        private string GetRootSymbol(string fullInstrument)
        {
            if (string.IsNullOrEmpty(fullInstrument)) return "";
            int spaceIdx = fullInstrument.IndexOf(' ');
            return spaceIdx > 0 ? fullInstrument.Substring(0, spaceIdx) : fullInstrument;
        }

        private string NormalizeTag(Order o)
        {
            if (o == null) return "MANUAL";
            string raw = o.Name ?? "";
            if (string.IsNullOrWhiteSpace(raw)) return "MANUAL";
            int atIdx = raw.IndexOf('@');
            return atIdx > 0 ? raw.Substring(0, atIdx).Trim() : raw.Trim();
        }

        /// <summary>
        /// Find the original entry tag for a cross-tag exit (e.g., stop loss closing a position
        /// entered under a different tag). Searches lastSignedPos for an existing position on the
        /// same account+instrument whose sign would be closed by the given delta.
        /// </summary>
        private string FindOriginalEntryTag(string accountName, string fullInstrName, int delta)
        {
            // delta > 0 → closing a short (look for negative position)
            // delta < 0 → closing a long (look for positive position)
            int targetSign = delta > 0 ? -1 : 1;
            string prefix = accountName + "|";
            string suffix = "|" + GetRootSymbol(fullInstrName);

            lock (posLock)
            {
                foreach (var kvp in lastSignedPos)
                {
                    if (kvp.Key.StartsWith(prefix) && kvp.Key.EndsWith(suffix)
                        && Math.Sign(kvp.Value) == targetSign)
                    {
                        // Extract tag: key format is "account|tag|instrument"
                        string withoutPrefix = kvp.Key.Substring(prefix.Length);
                        string entryTag = withoutPrefix.Substring(0, withoutPrefix.Length - suffix.Length);
                        return entryTag;
                    }
                }
            }
            return null;
        }

        private StrategyLossProfile GetOrCreateProfile(string stratKey)
        {
            lock (stateLock)
            {
                if (!strategyProfiles.ContainsKey(stratKey))
                    strategyProfiles[stratKey] = new StrategyLossProfile();
                return strategyProfiles[stratKey];
            }
        }

        /// <summary>
        /// Bug #3 fix: On startup, seed tracking dictionaries from PM account's actual positions.
        /// Prevents exit fills from being misinterpreted as new entries after restart.
        /// </summary>
        private void ReconcilePositionsOnStartup()
        {
            if (pmAccount == null) return;
            try
            {
                Position[] snapshot;
                try { snapshot = pmAccount.Positions.ToArray(); } catch { return; }

                int reconciledCount = 0;
                lock (posLock)
                {
                    foreach (var pos in snapshot)
                    {
                        if (pos == null || pos.Instrument == null || pos.MarketPosition == MarketPosition.Flat)
                            continue;

                        string rootSym = GetRootSymbol(pos.Instrument.FullName);
                        int signedQty = pos.MarketPosition == MarketPosition.Long
                            ? (int)pos.Quantity : -(int)pos.Quantity;

                        string combinedKey = PMAccountName + "|" + rootSym;
                        int existingCombined;
                        lastCombinedPos.TryGetValue(combinedKey, out existingCombined);
                        lastCombinedPos[combinedKey] = existingCombined + signedQty;

                        string syntheticTag = "RESTART_" + rootSym;
                        string key = PMAccountName + "|" + syntheticTag + "|" + rootSym;
                        lastSignedPos[key] = signedQty;

                        string stratKey = PMAccountName + "|" + syntheticTag + "|" + rootSym;
                        openPositions[stratKey] = new OpenPosition
                        {
                            StrategyKey = stratKey,
                            SignedQty = signedQty,
                            CopiedQty = (int)pos.Quantity,
                            EntryPrice = pos.AveragePrice,
                            EntryTime = DateTime.Now,
                            Instrument = pos.Instrument.FullName,
                            WasCopied = true,
                            EntryLossState = 0
                        };

                        reconciledCount++;
                        Log("RECONCILE: " + rootSym + " " + (signedQty > 0 ? "Long" : "Short") +
                            " " + pos.Quantity + " @ " + pos.AveragePrice.ToString("F2"));
                    }
                }

                if (reconciledCount > 0)
                    Log("STARTUP RECONCILIATION: seeded " + reconciledCount + " positions from PM account");
                else
                    Log("STARTUP RECONCILIATION: PM account is flat — no positions to reconcile");
            }
            catch (Exception ex)
            {
                Log("Reconciliation error: " + ex.Message);
            }
        }

        private void ReconcileChildPositionsOnStartup()
        {
            if (watchedAccounts == null || watchedAccounts.Count == 0) return;
            try
            {
                int reconciledCount = 0;
                foreach (var acc in watchedAccounts)
                {
                    if (acc == null) continue;
                    Position[] snapshot;
                    try { snapshot = acc.Positions.ToArray(); } catch { continue; }

                    foreach (var pos in snapshot)
                    {
                        if (pos == null || pos.Instrument == null || pos.MarketPosition == MarketPosition.Flat)
                            continue;

                        string rootSym = GetRootSymbol(pos.Instrument.FullName);
                        int signedQty = pos.MarketPosition == MarketPosition.Long
                            ? (int)pos.Quantity : -(int)pos.Quantity;

                        // Per-key tracker: use RESTART_CHILD tag so we know this came from child reconciliation
                        string perKey = acc.Name + "|RESTART_CHILD|" + rootSym;
                        // Combined tracker: tag-independent
                        string combinedKey = acc.Name + "|" + rootSym;

                        lock (posLock)
                        {
                            // Only seed if not already tracked (avoid double-counting)
                            int existingPerKey;
                            if (!lastSignedPos.TryGetValue(perKey, out existingPerKey) || existingPerKey == 0)
                                lastSignedPos[perKey] = signedQty;

                            int existingCombined;
                            if (!lastCombinedPos.TryGetValue(combinedKey, out existingCombined) || existingCombined == 0)
                                lastCombinedPos[combinedKey] = signedQty;
                        }

                        reconciledCount++;
                        if (DebugMode)
                            Log("CHILD RECONCILE: " + acc.Name + " " + rootSym + " " +
                                (signedQty > 0 ? "Long" : "Short") + " " + pos.Quantity);
                    }
                }

                if (reconciledCount > 0)
                    Log("CHILD RECONCILIATION: seeded " + reconciledCount + " child positions into tracking");
            }
            catch (Exception ex)
            {
                Log("Child reconciliation error: " + ex.Message);
            }
        }
        #endregion

        #region Fix Helpers — Exposure, Flatten, Partial Close, Modulator

        /// <summary>
        /// Roll-proof: Get PM account's REAL position size by ROOT SYMBOL.
        /// Aggregates across contract months (e.g., "NQ 06-26" + "NQ 06-26" both count).
        /// </summary>
        private int GetPMRealExposure(Instrument instr)
        {
            if (pmAccount == null || instr == null) return 0;
            try
            {
                string rootSymbol = GetRootSymbol(instr.FullName);
                int totalQty = 0;
                Position[] snapshot; try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }
                foreach (var pos in snapshot)
                {
                    if (pos != null && pos.Instrument != null && pos.MarketPosition != MarketPosition.Flat &&
                        GetRootSymbol(pos.Instrument.FullName) == rootSymbol)
                        totalQty += pos.Quantity;
                }
                return totalQty;
            }
            catch { }
            return 0;
        }

        /// <summary>
        /// Get PM account's SIGNED net position for a root symbol.
        /// Positive = Long, Negative = Short, 0 = Flat.
        /// </summary>
        private int GetPMSignedExposure(string rootSymbol)
        {
            if (pmAccount == null) return 0;
            try
            {
                int signed = 0;
                Position[] snapshot; try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }
                foreach (var pos in snapshot)
                {
                    if (pos != null && pos.Instrument != null && pos.MarketPosition != MarketPosition.Flat &&
                        GetRootSymbol(pos.Instrument.FullName) == rootSymbol)
                    {
                        signed += pos.MarketPosition == MarketPosition.Long
                            ? (int)pos.Quantity : -(int)pos.Quantity;
                    }
                }
                return signed;
            }
            catch { return 0; }
        }

        private int FlattenAllPMPositions(string reason)
        {
            if (pmAccount == null) return 0;

            int closedCount = 0;
            try
            {
                Position[] snapshot; try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }
                foreach (var pos in snapshot)
                {
                    if (pos == null || pos.MarketPosition == MarketPosition.Flat) continue;

                    OrderAction closeAction = pos.MarketPosition == MarketPosition.Long ? OrderAction.Sell : OrderAction.BuyToCover;
                    int qty = pos.Quantity;
                    string instrName = pos.Instrument?.FullName ?? "UNKNOWN";

                    var order = pmAccount.CreateOrder(pos.Instrument, closeAction, OrderType.Market,
                        OrderEntry.Automated, TimeInForce.Gtc, qty, 0, 0,
                        string.Empty, "Hadiya_FLATTEN_" + reason, Core.Globals.MaxDate, null);

                    if (order != null)
                    {
                        pmAccount.Submit(new[] { order });
                        closedCount++;
                    }
                    else
                    {
                        Log("FLATTEN FAILED (null order): " + instrName + " " + qty + " contracts");
                    }
                }
            }
            catch (Exception ex)
            {
                Log("Flatten error: " + ex.Message);
            }

            // Bug #7 fix: Do NOT clear tracking here. Flatten orders may not fill immediately.
            // The flattenedToday flag prevents new entries. When flatten orders fill, the normal
            // execution flow handles position updates. On session start, tracking is cleared and
            // reconciled anyway. This prevents the scenario where tracking is wiped but orders
            // haven't filled yet, leaving PM positions untracked.

            if (closedCount > 0)
                Log("FLATTEN (" + reason + "): submitted close for " + closedCount + " positions (tracking preserved until session reset)");

            return closedCount;
        }

        private void OnDetectedPartialClose(string stratKey, Instrument instr, int prevSignedQty, int reducedBy, double price, DateTime when)
        {
            InstrumentGroup group = GetGroupForInstrument(instr?.FullName ?? "UNKNOWN");

            // F5 fix: Gather data inside lock, then release lock before NT8 API calls
            double deferredPartialPnl = 0;
            bool deferredRecordLoss = false;
            string deferredLossInstrument = instr?.FullName ?? "UNKNOWN";

            bool wasCopied = false;
            int closeQty = 0;
            int openSignedQty = 0;
            int openCopiedQty = 0;
            OrderAction closeAction = OrderAction.Sell;
            string closeStr = "SELL";

            lock (posLock)
            {
                if (!openPositions.ContainsKey(stratKey)) return;

                var openPos = openPositions[stratKey];
                if (!openPos.WasCopied || openPos.CopiedQty <= 0)
                {
                    LogDecision(when, stratKey, "PARTIAL_CLOSE", reducedBy, price, "GHOST",
                        group.CurrentLossState, 0, group.AvgTimeBetweenLosses, group.Name,
                        "child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) + " (not copied)");
                    return;
                }

                wasCopied = true;
                openSignedQty = openPos.SignedQty;
                openCopiedQty = openPos.CopiedQty;

                double ratio = (double)reducedBy / Math.Abs(prevSignedQty);
                closeQty = Math.Max(1, (int)Math.Round(openPos.CopiedQty * ratio));
                closeQty = Math.Min(closeQty, openPos.CopiedQty);

                // Compute partial P&L and feed to HMM if it's a loss
                double pointValue = instr?.MasterInstrument?.PointValue ?? 20;
                double priceDiff = price - openPos.EntryPrice;
                if (openPos.SignedQty < 0) priceDiff = -priceDiff;
                double partialPnl = priceDiff * reducedBy * pointValue;
                if (partialPnl < 0)
                {
                    deferredRecordLoss = true;
                    deferredPartialPnl = partialPnl;
                }

                closeAction = openPos.SignedQty > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                closeStr = closeAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";
            }
            // Lock released — now safe to call NT8 API

            if (wasCopied && pmAccount != null && instr != null && closeQty > 0)
            {
                bool skipOrder = false;
                try
                {
                    int pmPos = GetPMSignedExposure(GetRootSymbol(instr.FullName));
                    if (pmPos == 0) { Log("PARTIAL CLOSE SKIP: no PM position for " + instr.FullName); skipOrder = true; }
                    if (!skipOrder && ((closeAction == OrderAction.Sell && pmPos < 0) || (closeAction == OrderAction.BuyToCover && pmPos > 0)))
                    { Log("PARTIAL CLOSE SKIP: direction mismatch " + instr.FullName); skipOrder = true; }
                    if (!skipOrder && closeQty > Math.Abs(pmPos)) { Log("PARTIAL CLOSE CAPPED: " + closeQty + " -> " + Math.Abs(pmPos)); closeQty = Math.Abs(pmPos); }

                    if (!skipOrder)
                    {
                        var order = pmAccount.CreateOrder(instr, closeAction, OrderType.Market,
                            OrderEntry.Automated, TimeInForce.Gtc, closeQty, 0, 0,
                            string.Empty, "Hadiya_PARTIAL_" + stratKey, Core.Globals.MaxDate, null);

                        if (order != null)
                        {
                            pmAccount.Submit(new[] { order });
                            // Re-acquire lock briefly to update tracking
                            lock (posLock)
                            {
                                OpenPosition openPos;
                                if (openPositions.TryGetValue(stratKey, out openPos))
                                    openPos.CopiedQty -= closeQty;
                            }
                            int newCopiedQty = openCopiedQty - closeQty;
                            Log("PARTIAL CLOSE: " + closeStr + " " + closeQty + " " + instr.FullName +
                                " (child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) +
                                ", PM " + openCopiedQty + "→" + newCopiedQty + ")");
                            LogDecision(when, stratKey, "PARTIAL_CLOSE", closeQty, price, "COPIED",
                                group.CurrentLossState, 0, group.AvgTimeBetweenLosses, group.Name,
                                "child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) +
                                ", PM " + openCopiedQty + "→" + newCopiedQty);
                        }
                        else
                        {
                            Log("PARTIAL CLOSE FAILED (null order): " + closeStr + " " + closeQty + " " + instr.FullName);
                        }
                    }
                }
                catch (Exception ex)
                {
                    Log("Partial close error: " + ex.Message);
                }
            }

            // RecordLoss called outside posLock to avoid deadlock
            if (deferredRecordLoss)
                RecordLoss(stratKey, deferredPartialPnl, when, deferredLossInstrument);
        }

        /// <summary>
        /// Close PM positions that are orphaned: child's combined position for this
        /// account+instrument has gone flat or reversed, but per-key tracking left
        /// stale openPositions entries with WasCopied=true (cross-key orphans).
        ///
        /// Includes overshoot prevention (caps close qty at PM's actual position)
        /// and drift auto-correction (closes untracked excess after all tracked orphans).
        /// </summary>
        private void CloseOrphanedPMPositions(string accountName, string rootSymbol, Instrument instr, DateTime when, string excludeStratKey = null, int pendingExitCloseQty = 0)
        {
            List<string> orphanKeys = new List<string>();

            lock (posLock)
            {
                foreach (var kvp in openPositions)
                {
                    if (kvp.Key == excludeStratKey) continue;
                    if (!kvp.Value.WasCopied || kvp.Value.CopiedQty <= 0) continue;
                    if (GetRootSymbol(kvp.Value.Instrument) != rootSymbol) continue;
                    if (!kvp.Key.StartsWith(accountName + "|")) continue;
                    orphanKeys.Add(kvp.Key);
                }
            }

            // Get PM's actual position for overshoot prevention
            int pmSigned = GetPMSignedExposure(rootSymbol);
            int pmDirection = Math.Sign(pmSigned);
            int pmActualQty = Math.Abs(pmSigned);

            // Available to close = PM actual minus what the exit order is already closing
            int availableToClose = Math.Max(0, pmActualQty - pendingExitCloseQty);

            int orphanCloseTotal = 0;
            foreach (string oKey in orphanKeys)
            {
                try
                {
                    OpenPosition orphan;
                    lock (posLock)
                    {
                        if (!openPositions.TryGetValue(oKey, out orphan)) continue;
                        if (!orphan.WasCopied || orphan.CopiedQty <= 0) continue;
                    }

                    int closeQty = orphan.CopiedQty;

                    // Overshoot prevention: direction check
                    int orphanDir = orphan.SignedQty > 0 ? 1 : -1;
                    if (pmDirection != 0 && orphanDir != pmDirection)
                    {
                        Log("ORPHAN SKIP (direction mismatch): " + oKey + " orphan=" +
                            (orphanDir > 0 ? "Long" : "Short") + " PM=" + (pmDirection > 0 ? "Long" : "Short"),
                            LogLevel.Warning);
                        lock (posLock) { openPositions.Remove(oKey); }
                        continue;
                    }

                    // Overshoot prevention: cap at remaining PM capacity
                    int remaining = availableToClose - orphanCloseTotal;
                    if (remaining <= 0)
                    {
                        Log("ORPHAN SKIP (PM capacity exhausted): " + oKey +
                            " pmActual=" + pmActualQty + " pendingExit=" + pendingExitCloseQty +
                            " orphansClosed=" + orphanCloseTotal, LogLevel.Warning);
                        lock (posLock) { openPositions.Remove(oKey); }
                        continue;
                    }
                    if (closeQty > remaining)
                    {
                        Log("ORPHAN CAPPED: " + oKey + " " + closeQty + " -> " + remaining +
                            " (pmActual=" + pmActualQty + " pending=" + (pendingExitCloseQty + orphanCloseTotal) + ")");
                        closeQty = remaining;
                    }

                    OrderAction closeAction = orphan.SignedQty > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                    string closeStr = closeAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";

                    var order = pmAccount.CreateOrder(instr, closeAction, OrderType.Market,
                        OrderEntry.Automated, TimeInForce.Gtc, closeQty, 0, 0,
                        string.Empty, "Hadiya_ORPHAN_" + oKey, Core.Globals.MaxDate, null);

                    if (order != null)
                    {
                        pmAccount.Submit(new[] { order });
                        orphanCloseTotal += closeQty;
                        Log("ORPHAN CLOSE: " + closeStr + " " + closeQty + " " + instr.FullName +
                            " (key=" + oKey + ", child combined flat/reversed)" +
                            (closeQty != orphan.CopiedQty ? " [CAPPED from " + orphan.CopiedQty + "]" : ""));
                    }

                    lock (posLock)
                    {
                        openPositions.Remove(oKey);
                    }
                }
                catch (Exception ex)
                {
                    Log("Orphan close error (" + oKey + "): " + ex.Message);
                }
            }

            // F7: RESTART_ entries use PMAccountName prefix, not child account name,
            // so the main orphan loop (which scans by child accountName) misses them.
            List<string> restartOrphanKeys = new List<string>();
            lock (posLock)
            {
                string restartPrefix = PMAccountName + "|RESTART_";
                foreach (var kvp in openPositions)
                {
                    if (!kvp.Key.StartsWith(restartPrefix)) continue;
                    if (!kvp.Value.WasCopied || kvp.Value.CopiedQty <= 0) continue;
                    if (GetRootSymbol(kvp.Value.Instrument) != rootSymbol) continue;
                    restartOrphanKeys.Add(kvp.Key);
                }
            }

            foreach (string rKey in restartOrphanKeys)
            {
                try
                {
                    OpenPosition restartOrphan;
                    lock (posLock)
                    {
                        if (!openPositions.TryGetValue(rKey, out restartOrphan)) continue;
                        if (!restartOrphan.WasCopied || restartOrphan.CopiedQty <= 0) continue;
                    }

                    int closeQty = restartOrphan.CopiedQty;

                    // Overshoot prevention: cap at remaining PM capacity
                    int remaining = availableToClose - orphanCloseTotal;
                    if (remaining <= 0)
                    {
                        Log("RESTART ORPHAN SKIP (PM capacity exhausted): " + rKey, LogLevel.Warning);
                        lock (posLock) { openPositions.Remove(rKey); }
                        continue;
                    }
                    if (closeQty > remaining)
                    {
                        Log("RESTART ORPHAN CAPPED: " + rKey + " " + closeQty + " -> " + remaining);
                        closeQty = remaining;
                    }

                    // Direction check
                    int orphanDir = restartOrphan.SignedQty > 0 ? 1 : -1;
                    if (pmDirection != 0 && orphanDir != pmDirection)
                    {
                        Log("RESTART ORPHAN SKIP (direction mismatch): " + rKey, LogLevel.Warning);
                        lock (posLock) { openPositions.Remove(rKey); }
                        continue;
                    }

                    OrderAction closeAction = restartOrphan.SignedQty > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                    string closeStr = closeAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";

                    var order = pmAccount.CreateOrder(instr, closeAction, OrderType.Market,
                        OrderEntry.Automated, TimeInForce.Gtc, closeQty, 0, 0,
                        string.Empty, "Hadiya_RESTART_ORPHAN_" + rKey, Core.Globals.MaxDate, null);

                    if (order != null)
                    {
                        pmAccount.Submit(new[] { order });
                        orphanCloseTotal += closeQty;
                        Log("RESTART ORPHAN CLOSE: " + closeStr + " " + closeQty + " " + instr.FullName +
                            " (key=" + rKey + ")");
                    }

                    lock (posLock)
                    {
                        openPositions.Remove(rKey);
                    }
                }
                catch (Exception ex)
                {
                    Log("Restart orphan close error (" + rKey + "): " + ex.Message);
                }
            }

            // DRIFT AUTO-CORRECTION: detect and close untracked excess position
            // Compare PM's actual position against what tracking says it should hold
            // after all pending close orders (exit + orphans) fill.
            try
            {
                // Expected PM position after fills = sum of all remaining tracked entries for this rootSymbol
                int trackedRemaining = 0;
                lock (posLock)
                {
                    foreach (var kvp in openPositions)
                    {
                        if (kvp.Value.WasCopied && kvp.Value.CopiedQty > 0 &&
                            GetRootSymbol(kvp.Value.Instrument) == rootSymbol)
                        {
                            trackedRemaining += kvp.Value.SignedQty > 0
                                ? kvp.Value.CopiedQty : -kvp.Value.CopiedQty;
                        }
                    }
                }

                // PM position after all pending fills complete
                int totalPendingClose = pendingExitCloseQty + orphanCloseTotal;
                int pmAfterFills = pmSigned > 0
                    ? pmSigned - totalPendingClose
                    : pmSigned + totalPendingClose;

                int drift = pmAfterFills - trackedRemaining;

                if (drift != 0)
                {
                    Log("POSITION DRIFT: " + rootSymbol + " pmActual=" + pmSigned +
                        " pendingCloses=" + totalPendingClose + " trackedRemaining=" + trackedRemaining +
                        " drift=" + drift, LogLevel.Warning);

                    // Auto-correct excess position (only close, never open new positions)
                    // Safety cap: max 5 contracts correction to prevent runaway
                    bool isExcess = (drift > 0 && pmSigned > 0) || (drift < 0 && pmSigned < 0);
                    if (isExcess && Math.Abs(drift) <= 5 && pmAccount != null && instr != null)
                    {
                        OrderAction corrAction = drift > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                        string corrStr = corrAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";
                        int corrQty = Math.Abs(drift);

                        var order = pmAccount.CreateOrder(instr, corrAction, OrderType.Market,
                            OrderEntry.Automated, TimeInForce.Gtc, corrQty, 0, 0,
                            string.Empty, "Hadiya_RECON_" + rootSymbol + "_" + when.ToString("HHmmss"),
                            Core.Globals.MaxDate, null);

                        if (order != null)
                        {
                            pmAccount.Submit(new[] { order });
                            Log("DRIFT CORRECTION: " + corrStr + " " + corrQty + " " + instr.FullName +
                                " (auto-reconciling untracked excess position)", LogLevel.Warning);
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Log("Reconciliation check error: " + ex.Message);
            }
        }

        /// <summary>
        /// Per-group effective MaxGrossExposure based on group's HMM state.
        /// </summary>
        private int GetEffectiveMaxGrossExposure(InstrumentGroup group)
        {
            if (!EnableRiskModulator || MaxGrossExposure <= 0) return MaxGrossExposure;
            switch (group.CurrentLossState)
            {
                case 3: return Math.Min(TrapMaxExposure, MaxGrossExposure);
                case 2: return Math.Min(ClusteringMaxExposure, MaxGrossExposure);
                default: return MaxGrossExposure;
            }
        }

        /// <summary>
        /// Pre-close uses worst-case across ALL groups (session-level action).
        /// </summary>
        private int GetEffectivePreCloseMinutes()
        {
            if (!EnableRiskModulator) return PreCloseMinutes;

            int worstState = GetWorstState();

            switch (worstState)
            {
                case 3: return Math.Max(TrapPreCloseMinutes, PreCloseMinutes);
                case 2: return Math.Max(ClusteringPreCloseMinutes, PreCloseMinutes);
                default: return PreCloseMinutes;
            }
        }

        #endregion

        #region License Validation
        private bool ValidateLicense()
        {
            if (licenseChecked) return isLicensed;
            licenseChecked = true;
            try
            {
                if (string.IsNullOrWhiteSpace(LicenseKey))
                {
                    Log($"[{Name}] No license key provided.");
                    return false;
                }
                var parts = LicenseKey.Trim().Split('-');
                if (parts.Length != 2)
                {
                    Log($"[{Name}] Invalid license format. Expected: USERNAME-HASH");
                    return false;
                }
                licensedUser = parts[0].ToUpper();
                string providedHash = parts[1].ToUpper();
                if (REVOKED_USERS.Contains(licensedUser))
                {
                    Log($"[{Name}] License REVOKED for user: {licensedUser}");
                    return false;
                }
                string expectedHash = ComputeHash(licensedUser);
                if (providedHash != expectedHash)
                {
                    Log($"[{Name}] License hash mismatch.");
                    return false;
                }
                if (CheckOnlineRevocation(LicenseKey))
                {
                    Log($"[{Name}] License REVOKED (online check): {LicenseKey}");
                    return false;
                }
                isLicensed = true;
                return true;
            }
            catch (Exception ex)
            {
                Log($"[{Name}] License validation error: {ex.Message}");
                return false;
            }
        }

        private string ComputeHash(string username)
        {
            using (var sha256 = SHA256.Create())
            {
                byte[] hashBytes = sha256.ComputeHash(Encoding.UTF8.GetBytes($"{username}|{LICENSE_SECRET}"));
                return $"{hashBytes[0]:X2}{hashBytes[1]:X2}{hashBytes[2]:X2}{hashBytes[3]:X2}";
            }
        }

        private bool CheckOnlineRevocation(string licenseKey)
        {
            try
            {
                using (var client = new HttpClient())
                {
                    client.Timeout = TimeSpan.FromSeconds(3);
                    string content = client.GetStringAsync(REVOCATION_URL).Result;
                    return content.ToUpper().Contains(licenseKey.ToUpper());
                }
            }
            catch { return false; }
        }
        #endregion

        #region Execution Handling
        private void OnWatchedExecution(object sender, ExecutionEventArgs e)
        {
            if (!isInitialized) return;
            if (!isLicensed) return;   // LICENSE GATE
            int myGeneration = reconcileGeneration;

            try
            {
                if (e == null || e.Execution == null) return;

                var exec = e.Execution;
                var account = sender as Account;
                if (account == null) return;

                var instrName = exec.Instrument?.FullName ?? "UNKNOWN";
                string tag = NormalizeTag(exec.Order);

                // ANTI-CASCADE: Ignore our own signals
                if (PMPrefixes.Any(p => tag.StartsWith(p, StringComparison.OrdinalIgnoreCase))) return;

                // Compute delta FIRST (needed for cross-tag exit detection)
                int delta = 0;
                var action = exec.Order.OrderAction;
                if (action == OrderAction.Buy || action == OrderAction.BuyToCover)
                    delta = exec.Quantity;
                else if (action == OrderAction.Sell || action == OrderAction.SellShort)
                    delta = -exec.Quantity;

                // CROSS-TAG EXIT DETECTION: Stop loss / profit target / named exits use a
                // different tag than the entry (e.g., entry="T2_Short", stop="Stop loss").
                // Without remapping, the per-key tracker sees the stop as a phantom entry on
                // a new key and suppresses it, leaving the original entry key permanently open.
                // Fix: if this tag has no existing position, but another tag on the same
                // account+instrument does, and this delta would move combined toward flat,
                // remap to the original entry's tag so the exit is properly tracked.
                if (delta != 0)
                {
                    string rootSym = GetRootSymbol(instrName);
                    string checkKey = account.Name + "|" + tag + "|" + rootSym;
                    int existingQtyOnTag;
                    int currentCombined;
                    lock (posLock)
                    {
                        lastSignedPos.TryGetValue(checkKey, out existingQtyOnTag);
                        lastCombinedPos.TryGetValue(account.Name + "|" + rootSym, out currentCombined);
                    }

                    // Tag has no position, combined has a position, and delta moves toward flat
                    if (existingQtyOnTag == 0 && currentCombined != 0
                        && Math.Abs(currentCombined + delta) < Math.Abs(currentCombined))
                    {
                        string originalTag = FindOriginalEntryTag(account.Name, instrName, delta);
                        if (originalTag != null)
                        {
                            Log("CROSS-TAG EXIT REMAP: " + tag + " -> " + originalTag
                                + " | " + account.Name + "|" + rootSym, LogLevel.Information);
                            tag = originalTag;
                        }
                    }
                }

                string key = account.Name + "|" + tag + "|" + GetRootSymbol(instrName);

                // F3: Abort if reconciliation happened mid-flight (tracking data is stale)
                if (myGeneration != reconcileGeneration)
                {
                    Log("STALE EXECUTION: generation changed during processing, aborting tracking update");
                    return;
                }

                int prevSignedQty = 0;
                int curSignedQty = 0;
                lock (posLock)
                {
                    lastSignedPos.TryGetValue(key, out prevSignedQty);
                    curSignedQty = prevSignedQty + delta;
                    lastSignedPos[key] = curSignedQty;
                }

                // Combined position tracking (tag-independent) — computed before per-key dispatch
                string combinedKey = account.Name + "|" + GetRootSymbol(instrName);
                int prevCombined = 0;
                int curCombined = 0;
                lock (posLock)
                {
                    lastCombinedPos.TryGetValue(combinedKey, out prevCombined);
                    curCombined = prevCombined + delta;
                    lastCombinedPos[combinedKey] = curCombined;
                }

                bool wasFlat = (prevSignedQty == 0);
                bool nowFlat = (curSignedQty == 0);
                bool dirChange = (Math.Sign(prevSignedQty) != 0 && Math.Sign(curSignedQty) != 0 &&
                    Math.Sign(prevSignedQty) != Math.Sign(curSignedQty));

                string stratKey = GetStrategyKey(account.Name, tag, instrName);

                // Capture exit close qty BEFORE OnDetectedExit removes the entry
                // (needed for drift reconciliation in CloseOrphanedPMPositions)
                int pendingExitCloseQty = 0;
                if ((!wasFlat && nowFlat) || dirChange)
                {
                    lock (posLock)
                    {
                        OpenPosition exitPos;
                        if (openPositions.TryGetValue(stratKey, out exitPos) && exitPos.WasCopied)
                            pendingExitCloseQty = exitPos.CopiedQty;
                    }
                }

                if (wasFlat && !nowFlat)
                {
                    if (curCombined != 0 && Math.Sign(curCombined) == Math.Sign(curSignedQty))
                        OnDetectedEntry(stratKey, exec.Instrument, curSignedQty, exec.Price, exec.Time);
                    else
                        Log("PHANTOM SUPPRESSED " + stratKey + " perKey=" + curSignedQty + " combined=" + curCombined, LogLevel.Warning);
                }
                else if (!wasFlat && nowFlat)
                    OnDetectedExit(stratKey, exec.Instrument, prevSignedQty, exec.Price, exec.Time);
                else if (dirChange)
                {
                    OnDetectedExit(stratKey, exec.Instrument, prevSignedQty, exec.Price, exec.Time);
                    // Bug #3 fix: If exit failed and was requeued, skip the reversal entry
                    bool exitStillOpen;
                    lock (posLock) { exitStillOpen = openPositions.ContainsKey(stratKey); }
                    if (exitStillOpen)
                    {
                        Log("REVERSAL ENTRY SKIPPED: exit for " + stratKey +
                            " failed/requeued — cannot enter reversal until exit confirms", LogLevel.Warning);
                    }
                    else
                    {
                        OnDetectedEntry(stratKey, exec.Instrument, curSignedQty, exec.Price, exec.Time, isReversal: true);
                    }
                }
                else if (!wasFlat && !nowFlat && Math.Sign(prevSignedQty) == Math.Sign(curSignedQty)
                    && Math.Abs(curSignedQty) < Math.Abs(prevSignedQty))
                {
                    int reducedBy = Math.Abs(prevSignedQty) - Math.Abs(curSignedQty);
                    OnDetectedPartialClose(stratKey, exec.Instrument, prevSignedQty, reducedBy, exec.Price, exec.Time);
                }

                bool combinedWentFlat = (prevCombined != 0 && curCombined == 0);
                bool combinedReversed = (Math.Sign(prevCombined) != 0 && Math.Sign(curCombined) != 0 &&
                    Math.Sign(prevCombined) != Math.Sign(curCombined));

                if (combinedWentFlat || combinedReversed)
                {
                    // Connection drop recovery: suppress orphan detection during cooldown period
                    DateTime reconnectSnapshot;
                    lock (posLock) { reconnectSnapshot = lastReconnectTime; }
                    if (ReconnectCooldownSeconds > 0 && reconnectSnapshot != DateTime.MinValue
                        && (DateTime.Now - reconnectSnapshot).TotalSeconds < ReconnectCooldownSeconds)
                    {
                        Log("ORPHAN SUPPRESSED (reconnect cooldown): " + account.Name + "|" + GetRootSymbol(instrName) +
                            " — " + (DateTime.Now - reconnectSnapshot).TotalSeconds.ToString("F0") + "s since reconnect, " +
                            ReconnectCooldownSeconds + "s cooldown");
                    }
                    else
                    {
                        CloseOrphanedPMPositions(account.Name, GetRootSymbol(instrName), exec.Instrument, exec.Time, stratKey, pendingExitCloseQty);
                    }
                }

                // Cross-key reversal: child used a new tag to enter after a different tag exited.
                // The per-key view sees wasFlat→entry (not a reversal), but the combined view
                // shows a reversal. Re-dispatch as reversal so the filter is bypassed.
                if (combinedReversed && wasFlat && !nowFlat)
                {
                    lock (posLock)
                    {
                        if (openPositions.ContainsKey(stratKey) && !openPositions[stratKey].WasCopied)
                        {
                            openPositions.Remove(stratKey);
                            OnDetectedEntry(stratKey, exec.Instrument, curSignedQty, exec.Price, exec.Time, isReversal: true);
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Log("Error: " + ex.Message);
            }
        }

        private void OnDetectedEntry(string stratKey, Instrument instr, int signedQty, double price, DateTime when, bool isReversal = false)
        {
            InstrumentGroup group = GetGroupForInstrument(instr?.FullName ?? "UNKNOWN");

            totalSignals++;
            group.StateTradesWhileIn[group.CurrentLossState]++;

            var profile = GetOrCreateProfile(stratKey);
            string action = "COPY";
            string reason = "";

            if (isReversal)
            {
                action = "COPY";
                reason = "[" + group.Name + "] Reversal bypass";
                copiedSignals++;
            }
            else if (ShouldFilter(group, out reason))
            {
                action = "FILTER";
                filteredSignals++;
            }
            else if (profile.InPersonalTrap)
            {
                action = "FILTER";
                reason = "Strategy in personal trap (" + profile.ConsecutiveLosses + " consecutive losses)";
                filteredSignals++;
            }
            else
            {
                action = "COPY";
                reason = "[" + group.Name + "] State: " + GetStateName(group.CurrentLossState);
                copiedSignals++;
            }

            int copyQty = 0;
            if (action == "COPY" && EnableCopyTrading)
            {
                copyQty = Math.Min(Math.Abs(signedQty), CopySize);
            }

            // Roll-proof exposure check: aggregates by root symbol
            int realExposure = (action == "COPY" && GetEffectiveMaxGrossExposure(group) > 0 && instr != null && copyQty > 0)
                ? GetPMRealExposure(instr) : 0;

            lock (posLock)
            {
                int effectiveExposure = GetEffectiveMaxGrossExposure(group);
                if (action == "COPY" && effectiveExposure > 0 && instr != null && copyQty > 0)
                {
                    // Roll-proof internal tracking: compare by root symbol
                    int internalExposure = 0;
                    string instrRoot = GetRootSymbol(instr.FullName);
                    foreach (var kvp in openPositions)
                    {
                        if (kvp.Value.WasCopied && kvp.Value.CopiedQty > 0 &&
                            GetRootSymbol(kvp.Value.Instrument) == instrRoot)
                            internalExposure += kvp.Value.CopiedQty;
                    }

                    int currentExposure = Math.Max(internalExposure, realExposure);
                    int headroom = Math.Max(0, effectiveExposure - currentExposure);

                    if (headroom <= 0)
                    {
                        action = "EXPOSURE_BLOCK";
                        reason = "MaxGrossExposure=" + effectiveExposure + " reached (" + currentExposure + " on " + instr.FullName +
                            ", [" + group.Name + "] HMM=" + GetStateName(group.CurrentLossState) + ")";
                        copyQty = 0;
                        exposureBlockedCount++;
                        filteredSignals++;
                        copiedSignals--;
                    }
                    else if (headroom < copyQty)
                    {
                        if (DebugMode) Log("EXPOSURE SCALE: " + copyQty + " → " + headroom + " (" + currentExposure + "/" + effectiveExposure + " " + instr.FullName + " [" + group.Name + "])");
                        copyQty = headroom;
                    }
                }

                openPositions[stratKey] = new OpenPosition
                {
                    StrategyKey = stratKey,
                    SignedQty = signedQty,
                    CopiedQty = copyQty,
                    EntryPrice = price,
                    EntryTime = when,
                    Instrument = instr?.FullName ?? "UNKNOWN",
                    WasCopied = (action == "COPY" && copyQty > 0),
                    EntryLossState = group.CurrentLossState
                };
            }

            if (DebugMode)
            {
                string status = action == "COPY" ? "✓" : "✗";
                Log(status + " " + action + " " + stratKey +
                    " | [" + group.Name + "] State=" + GetStateName(group.CurrentLossState) +
                    " | AvgGap=" + group.AvgTimeBetweenLosses.ToString("F1") + "h" +
                    " | " + reason);
            }

            if (action == "COPY" && EnableCopyTrading && pmAccount != null && instr != null && copyQty > 0)
            {
                bool orderSubmitted = false;
                try
                {
                    Order order = null;
                    string orderAction = signedQty > 0 ? "BUY" : "SELLSHORT";
                    OrderAction oa = signedQty > 0 ? OrderAction.Buy : OrderAction.SellShort;
                    string orderTag = "Hadiya_" + stratKey;

                    order = pmAccount.CreateOrder(instr, oa, OrderType.Market,
                        OrderEntry.Automated, TimeInForce.Gtc, copyQty, 0, 0,
                        string.Empty, orderTag, Core.Globals.MaxDate, null);

                    if (order != null)
                    {
                        pmAccount.Submit(new[] { order });
                        orderSubmitted = true;
                        Log("ENTRY: " + orderAction + " " + copyQty + " " + instr.FullName + " [" + group.Name + "]");
                    }
                    else
                    {
                        Log("ENTRY FAILED (null order): " + orderAction + " " + copyQty + " " + instr.FullName +
                            " — check account permissions and instrument config");
                    }
                }
                catch (Exception ex)
                {
                    Log("Order error: " + ex.Message);
                }

                // Bug #10 fix: rollback phantom tracking if order wasn't submitted
                if (!orderSubmitted)
                {
                    lock (posLock)
                    {
                        OpenPosition phantom;
                        if (openPositions.TryGetValue(stratKey, out phantom) && phantom.WasCopied)
                        {
                            phantom.WasCopied = false;
                            phantom.CopiedQty = 0;
                            Log("ROLLBACK: " + stratKey + " tracking cleared (order not submitted)");
                        }
                    }
                }
            }

            LogDecision(when, stratKey, "ENTRY", signedQty, price, action, group.CurrentLossState,
                profile.ConsecutiveLosses, group.AvgTimeBetweenLosses, group.Name, reason);
        }

        private void OnDetectedExit(string stratKey, Instrument instr, int prevSignedQty, double price, DateTime when)
        {
            var profile = GetOrCreateProfile(stratKey);

            double pnl = 0;
            double pmPnl = 0;
            bool wasCopied = false;
            int entryState = 0;
            int copiedQty = 0;
            int entrySignedQty = 0;
            string openInstrument = instr?.FullName ?? "UNKNOWN";

            lock (posLock)
            {
                if (openPositions.ContainsKey(stratKey))
                {
                    var openPos = openPositions[stratKey];
                    openInstrument = openPos.Instrument;
                    double pointValue = instr?.MasterInstrument?.PointValue ?? 20;

                    double priceDiff = price - openPos.EntryPrice;
                    if (openPos.SignedQty < 0) priceDiff = -priceDiff;
                    pnl = priceDiff * Math.Abs(openPos.SignedQty) * pointValue;
                    pmPnl = openPos.WasCopied ? priceDiff * openPos.CopiedQty * pointValue : 0;

                    wasCopied = openPos.WasCopied;
                    entryState = openPos.EntryLossState;
                    copiedQty = openPos.CopiedQty;
                    entrySignedQty = openPos.SignedQty;

                    openPositions.Remove(stratKey);
                }
            }

            InstrumentGroup group = GetGroupForInstrument(openInstrument);

            // Update profile
            profile.TotalTrades++;
            profile.RecentResults.Enqueue(pnl);
            if (profile.RecentResults.Count > 20)
                profile.RecentResults.Dequeue();

            if (pnl < 0)
            {
                profile.TotalLosses++;
                profile.ConsecutiveLosses++;
                if (profile.ConsecutiveLosses > profile.MaxConsecutiveLosses)
                    profile.MaxConsecutiveLosses = profile.ConsecutiveLosses;
                profile.LastLossTime = when;

                // Record loss to the correct group
                RecordLoss(stratKey, pnl, when, openInstrument);

                if (profile.ConsecutiveLosses >= TrapConsecutiveLosses)
                    profile.InPersonalTrap = true;
            }
            else
            {
                profile.ConsecutiveLosses = 0;
                profile.InPersonalTrap = false;
            }

            // Track P&L by state on the group
            group.StatePnLWhileIn[entryState] += pnl;
            if (wasCopied) copiedPnL += pmPnl;
            else filteredPnL += pnl;

            // Close copied position
            if (wasCopied && EnableCopyTrading && pmAccount != null && instr != null && copiedQty > 0)
            {
                bool exitConfirmed = false;
                try
                {
                    OrderAction closeAction = entrySignedQty > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                    string closeStr = closeAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";
                    string exitTag = "Hadiya_EXIT_" + stratKey;

                    int pmPos = GetPMSignedExposure(GetRootSymbol(instr.FullName));
                    if (pmPos == 0) { Log("EXIT SKIP: no PM position for " + instr.FullName); return; }
                    if ((closeAction == OrderAction.Sell && pmPos < 0) || (closeAction == OrderAction.BuyToCover && pmPos > 0))
                    { Log("EXIT SKIP: direction mismatch " + instr.FullName); return; }
                    if (copiedQty > Math.Abs(pmPos)) { Log("EXIT CAPPED: " + copiedQty + " -> " + Math.Abs(pmPos)); copiedQty = Math.Abs(pmPos); }

                    var order = pmAccount.CreateOrder(instr, closeAction, OrderType.Market,
                        OrderEntry.Automated, TimeInForce.Gtc, copiedQty, 0, 0,
                        string.Empty, exitTag, Core.Globals.MaxDate, null);

                    if (order != null)
                    {
                        pmAccount.Submit(new[] { order });
                        exitConfirmed = true;
                        Log("EXIT: " + closeStr + " " + copiedQty + " " + instr.FullName +
                            " P&L: $" + pmPnl.ToString("F2") + " [" + group.Name + "]");
                    }
                    else
                    {
                        Log("EXIT FAILED (null order): " + closeStr + " " + copiedQty + " " + instr.FullName +
                            " — position may remain open!");
                    }
                }
                catch (Exception ex)
                {
                    Log("Exit order error: " + ex.Message);
                }

                if (!exitConfirmed)
                {
                    lock (posLock)
                    {
                        if (!openPositions.ContainsKey(stratKey))
                        {
                            openPositions[stratKey] = new OpenPosition
                            {
                                StrategyKey = stratKey,
                                SignedQty = entrySignedQty,
                                CopiedQty = copiedQty,
                                EntryPrice = price,
                                EntryTime = when,
                                Instrument = instr?.FullName ?? "UNKNOWN",
                                WasCopied = true,
                                EntryLossState = entryState
                            };
                            Log("REQUEUED position: " + stratKey + " " + copiedQty + " " + instr.FullName +
                                " — will retry on next exit signal");
                        }
                    }
                }
            }

            double displayPnl = wasCopied ? pmPnl : pnl;
            string status = wasCopied ? "✓ COPIED" : "GHOST";
            if (DebugMode)
                Log(status + " EXIT " + stratKey + " P&L: $" + displayPnl.ToString("F2") +
                    " | EntryState=" + GetStateName(entryState) + " [" + group.Name + "]");

            LogDecision(when, stratKey, "EXIT", prevSignedQty, price, wasCopied ? "COPIED" : "GHOST",
                entryState, profile.ConsecutiveLosses, group.AvgTimeBetweenLosses, group.Name,
                "P&L: $" + displayPnl.ToString("F2"));
        }
        #endregion

        #region Logging
        private void LogDecision(DateTime time, string strategy, string type, int qty, double price,
            string action, int lossState, int consecLosses, double avgGap, string groupName, string reason)
        {
            try
            {
                string line = string.Format("{0:yyyy-MM-dd HH:mm:ss},{1},{2},{3},{4:F2},{5},{6},{7},{8:F2},{9},{10}\n",
                    time, strategy, type, qty, price, action, lossState, consecLosses, avgGap, groupName, reason);
                File.AppendAllText(logFile, line);
            }
            catch { }
        }

        private void PrintFinalStats()
        {
            Print("");
            Log("════════════════ FINAL STATISTICS ════════════════");
            Log($"Total Signals: {totalSignals}");
            Log($"Copied: {copiedSignals} ({(totalSignals > 0 ? (100.0 * copiedSignals / totalSignals).ToString("F1") : "0")}%)");
            Log($"Filtered: {filteredSignals} ({(totalSignals > 0 ? (100.0 * filteredSignals / totalSignals).ToString("F1") : "0")}%)");
            Log($"Exposure Blocked: {exposureBlockedCount}");
            Log($"Copied P&L: ${copiedPnL:F2}");
            Log($"Filtered P&L: ${filteredPnL:F2}");

            Log("────────── Per-Group Breakdown ──────────");
            var allGroupsList = new List<InstrumentGroup>(groups.Values);
            if (otherGroup.RecentLosses.Count > 0 || otherGroup.StateTradesWhileIn.Any(t => t > 0))
                allGroupsList.Add(otherGroup);

            foreach (var g in allGroupsList)
            {
                bool hasActivity = g.RecentLosses.Count > 0 || g.StateTradesWhileIn.Any(t => t > 0);
                if (!hasActivity) continue;

                double effectiveThreshold = GetEffectiveClusteringThreshold(g);
                string thresholdInfo = (AutoCalibrate && g.AllObservedGaps.Count >= CalibrationLosses)
                    ? "calibrated=" + effectiveThreshold.ToString("F3") + "h"
                    : "fallback=" + effectiveThreshold.ToString("F3") + "h";

                Log($"  [{g.Name}] Final State: {GetStateName(g.CurrentLossState)} | Losses: {g.RecentLosses.Count} | Threshold: {thresholdInfo}");
                if (AutoCalibrate)
                    Log($"    Calibration: {g.AllObservedGaps.Count} gaps observed" + (g.AllObservedGaps.Count >= CalibrationLosses ? $", P{ClusteringPercentile}={g.CalibratedThreshold:F3}h" : $", need {CalibrationLosses}"));
                Log($"    State Entries:  Steady={g.StateEntryCount[0]}, Isolated={g.StateEntryCount[1]}, Clustering={g.StateEntryCount[2]}, Trap={g.StateEntryCount[3]}");
                Log($"    Trades/State:  Steady={g.StateTradesWhileIn[0]}, Isolated={g.StateTradesWhileIn[1]}, Clustering={g.StateTradesWhileIn[2]}, Trap={g.StateTradesWhileIn[3]}");
                Log($"    P&L/State:     Steady=${g.StatePnLWhileIn[0]:F2}, Isolated=${g.StatePnLWhileIn[1]:F2}, Clustering=${g.StatePnLWhileIn[2]:F2}, Trap=${g.StatePnLWhileIn[3]:F2}");
            }

            Log("════════════════════════════════════════════════════");
            Print("");
        }
        #endregion
    }
}
