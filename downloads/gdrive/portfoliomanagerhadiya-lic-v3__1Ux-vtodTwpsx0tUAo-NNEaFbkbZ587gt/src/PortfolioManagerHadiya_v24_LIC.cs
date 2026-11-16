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
// PortfolioManager_Hadiya_v24 - Behavioral Loss Pattern Detection
//  - Hidden Markov Model based filtering on portfolio-level loss states
//  - Wildcard account monitoring: Use * suffix (e.g., SimAccount*, Sim10*)
//  - Multi-instrument support with contract roll handling
//  - Tuned for portfolio trading (20-30 strategies)
//
// HIDDEN STATES:
//  - State 0: Steady Stream (normal portfolio operation)
//  - State 1: Isolated Losses (rare, healthy gaps between losses)
//  - State 2: Clustering (losses bunching - warning but not critical)
//  - State 3: Loss Trap (self-reinforcing spiral - FILTER)
//
// NOTE: Instruments must be updated manually when contracts roll.
//       The root symbol matching handles execution-to-dataseries mapping,
//       but expired contracts need to be replaced in the Instruments field.
// -----------------------------------------------------------------------------
namespace NinjaTrader.NinjaScript.Strategies
{
    public class PortfolioManager_Hadiya_v24_LIC : Strategy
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

        // HMM State tracking (portfolio-level)
        private int currentLossState;  // 0=Steady, 1=Isolated, 2=Clustering, 3=Trap
        private Queue<LossEvent> recentLosses;
        private DateTime lastLossTime;
        private double avgLossMagnitude;
        private double avgTimeBetweenLosses;
        
        // Strategy-level tracking
        private Dictionary<string, StrategyLossProfile> strategyProfiles;
        
        // State persistence tracking
        private int[] stateEntryCount;
        private int[] stateTradesWhileIn;
        private double[] statePnLWhileIn;
        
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
        
        private DateTime trapExitTime = DateTime.MinValue;
        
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
            Print("[Hadiya_v24] " + DateTime.Now.ToString("yyyy-MM-ddTHH:mm:ss.fff") + ": " + msg);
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
        #endregion

        #region Properties - Accounts
        [NinjaScriptProperty]
        [Display(Name = "PM Account", GroupName = "1. Accounts", Order = 0)]
        public string PMAccountName { get; set; } = "SimHadiya24LIC";

        [NinjaScriptProperty]
        [Display(Name = "Source Account Patterns", Description = "Comma-separated patterns. Use * as wildcard suffix (e.g., SimAccount*,Sim10*)", GroupName = "1. Accounts", Order = 1)]
        public string SourceAccountPatterns { get; set; } = "SimAccount*,SimStrategy*";

        [NinjaScriptProperty]
        [Display(Name = "Exclude Accounts", Description = "Safety net: Always exclude these (comma-separated). Checked after pattern matching.", GroupName = "1. Accounts", Order = 2)]
        public string ExcludeAccountsCsv { get; set; } = "Backtest,Playback,Sim101";

        [NinjaScriptProperty]
        [Display(Name = "Instruments", GroupName = "1. Accounts", Order = 3)]
        public string InstrumentsToMonitor { get; set; } = "NQ 06-26,ES 06-26,MNQ 06-26,MES 06-26,RTY 06-26,M2K 06-26,YM 06-26,GC 06-26,SI 07-26,HG 07-26,CL 05-26,ZB 06-26,ZN 06-26,6E 06-26,6B 06-26";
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
        [Display(Name = "Clustering Threshold (hours)", Description = "Losses within this time = clustering", GroupName = "2. Behavior", Order = 2)]
        public double ClusteringThresholdHours { get; set; } = 0.5;

        [NinjaScriptProperty]
        [Range(2, 10)]
        [Display(Name = "Trap Consecutive Losses", GroupName = "2. Behavior", Order = 3)]
        public int TrapConsecutiveLosses { get; set; } = 4;

        [NinjaScriptProperty]
        [Range(1.5, 5.0)]
        [Display(Name = "Severe Loss Multiplier", GroupName = "2. Behavior", Order = 4)]
        public double SevereLossMultiplier { get; set; } = 2.5;

        [NinjaScriptProperty]
        [Display(Name = "Filter Trap State", GroupName = "2. Behavior", Order = 5)]
        public bool FilterTrapState { get; set; } = true;

        [NinjaScriptProperty]
        [Display(Name = "Filter Clustering State", GroupName = "2. Behavior", Order = 6)]
        public bool FilterClusteringState { get; set; } = false;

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
                Description = "Hadiya v2.4 LIC - Behavioral Loss Pattern HMM (ATOMIC EXPOSURE + PARTIAL CLOSE LOGGING + PNL FIX)";
                Name = "PortfolioManager_Hadiya_v24_LIC";
                Calculate = Calculate.OnEachTick;
                EntriesPerDirection = 100;
                EntryHandling = EntryHandling.AllEntries;
                IsExitOnSessionCloseStrategy = false;  // We handle pre-close flatten ourselves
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
                recentLosses = new Queue<LossEvent>();
                strategyProfiles = new Dictionary<string, StrategyLossProfile>();
                openPositions = new Dictionary<string, OpenPosition>();
                
                stateEntryCount = new int[4];
                stateTradesWhileIn = new int[4];
                statePnLWhileIn = new double[4];
                
                currentLossState = 0;
                lastLossTime = DateTime.MinValue;
                avgLossMagnitude = 100;
                avgTimeBetweenLosses = 24;
                
                totalSignals = 0;
                copiedSignals = 0;
                filteredSignals = 0;
                copiedPnL = 0;
                filteredPnL = 0;
                
                // Parse and add instruments
                // NOTE: AddDataSeries can fail if a secondary data provider (e.g., IQFeed)
                // is active and doesn't carry these instruments. The PM does NOT need price data —
                // it watches executions on other accounts. Data series are only used so OnBarUpdate
                // fires for the pre-close timer. If they fail, we fall back to a System.Timer.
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
                            // Swallow — we do NOT need price data. Pre-close timer is the fallback.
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
                File.WriteAllText(logFile, "Time,Strategy,Type,SignedQty,Price,Action,LossState,ConsecLosses,AvgGapHours,Reason\n");

                // HMM state persistence: reload loss history from previous session
                stateFile = Path.Combine(logRoot, "hadiya_hmm_state_" + Name + "_" + PMAccountName + ".dat");
                LoadHMMState();

                Print("");
                Log("════════════════════════════════════════════════");
                Log($"✓ PM Account: {pmAccount.Name}");
                Log($"✓ Watching: {watchedAccounts.Count} accounts");
                Log($"✓ Instruments: {instrumentsList.Count} ({dataSeriesFailures} data series failed — OK, PM uses execution events)");
                Log($"✓ Trap after {TrapConsecutiveLosses} consecutive, Clustering < {ClusteringThresholdHours}h");
                Log($"✓ FilterTrap={FilterTrapState}, FilterClustering={FilterClusteringState}");
                Log($"✓ MaxGrossExposure={MaxGrossExposure}, PreCloseMinutes={PreCloseMinutes}");
                if (EnableRiskModulator)
                    Log($"✓ 🎚️ MODULATOR ON: Clustering→Exp={ClusteringMaxExposure}/PreClose={ClusteringPreCloseMinutes}min | Trap→Exp={TrapMaxExposure}/PreClose={TrapPreCloseMinutes}min");
                Log("════════════════════════════════════════════════");
                Print("");
                
                // Start backup timer for pre-close flatten (fires every 30 sec)
                // This ensures pre-close works even if OnBarUpdate stops firing due to data feed issues
                StartPreCloseTimer();
                
                // Initialize session iterator for exchange-based close time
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
                
                // Clean up timer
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
            }
            
            // Resolve actual session close time from exchange (not hardcoded)
            // SessionIterator gives us the real close time in LOCAL clock terms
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

        /// <summary>
        /// IQFeed resilience: When any data connection changes (connect/disconnect/reconnect),
        /// NT8 fires this event. The default behavior can terminate strategies.
        /// We absorb the event and keep running — Hadiya only needs execution events, not price data.
        /// </summary>
        protected override void OnConnectionStatusUpdate(ConnectionStatusEventArgs connectionStatusUpdate)
        {
            if (connectionStatusUpdate == null) return;

            // Log the event but DO NOT let it kill the strategy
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
                    postCooldownSweepTime = DateTime.Now.AddSeconds(ReconnectCooldownSeconds + 5);
                }
            }
            catch (Exception ex)
            {
                Log("Connection status error: " + ex.Message);
            }

            // CRITICAL: Do NOT call base.OnConnectionStatusUpdate() — that's what kills the strategy
            // The base implementation can trigger state transitions that terminate the strategy
            // when a secondary data provider (like IQFeed) connects or disconnects.
        }
        
        /// <summary>
        /// Start a background timer that checks for pre-close flatten every 30 seconds.
        /// This is the safety net: if OnBarUpdate stops firing (data feed issue, IQFeed swap, etc.),
        /// the timer still ensures positions get flattened before session close.
        /// </summary>
        private void StartPreCloseTimer()
        {
            if (preCloseTimer != null) return;
            
            preCloseTimer = new System.Timers.Timer(30000);  // 30 seconds
            preCloseTimer.Elapsed += OnPreCloseTimerTick;
            preCloseTimer.AutoReset = true;
            preCloseTimer.Start();
            
            if (DebugMode)
                Log("⏱️ Pre-close backup timer started (30s interval)");
        }
        
        private void OnPreCloseTimerTick(object sender, System.Timers.ElapsedEventArgs e)
        {
            if (!isInitialized) return;
            
            try
            {
                // Reset flattenedToday if we are past session end (new session starting)
                // Uses cached session end from OnBarUpdate — no hardcoded times
                if (cachedSessionEnd != DateTime.MinValue && DateTime.Now > cachedSessionEnd.AddMinutes(30))
                    flattenedToday = false;
                
                CheckPreCloseFlatten();
            }
            catch (Exception ex)
            {
                try { Log("⚠️ Timer error: " + ex.Message); } catch { }
            }
        }
        
        /// <summary>
        /// Shared pre-close flatten check — called by both OnBarUpdate and backup timer.
        /// Uses exchange session end time resolved from SessionIterator (no hardcoded times).
        /// </summary>
        private void CheckPreCloseFlatten()
        {
            int effectivePreClose = GetEffectivePreCloseMinutes();
            if (effectivePreClose <= 0 || flattenedToday) return;
            if (cachedSessionEnd == DateTime.MinValue) return;  // Not yet resolved
            
            try
            {
                DateTime now = DateTime.Now;
                DateTime flattenTime = cachedSessionEnd.AddMinutes(-effectivePreClose);
                
                if (now >= flattenTime && now < cachedSessionEnd)
                {
                    int closed = FlattenAllPMPositions("PRE-CLOSE (HMM=" + GetStateName(currentLossState) +
                        ", " + effectivePreClose + "min before " + cachedSessionEnd.ToString("HH:mm") + ")");
                    if (closed > 0) flattenedToday = true;
                }
            }
            catch (Exception ex)
            {
                Log("⚠️ Pre-close error: " + ex.Message);
            }
        }
        #endregion

        #region Loss State Detection

        /// <summary>
        /// Persist HMM state to disk so it survives restarts.
        /// Saves: loss queue, trapExitTime, lastLossTime.
        /// Called after every RecordLoss and on termination.
        /// </summary>
        private void SaveHMMState()
        {
            if (string.IsNullOrEmpty(stateFile)) return;
            try
            {
                var sb = new StringBuilder();
                sb.AppendLine("HADIYA_STATE\tv1");
                sb.AppendLine("META\t" + trapExitTime.ToString("o") + "\t" + lastLossTime.ToString("o"));

                List<LossEvent> lossList;
                lock (stateLock)
                {
                    lossList = recentLosses.ToList();
                }

                foreach (var loss in lossList)
                {
                    sb.AppendLine("LOSS\t" + loss.Time.ToString("o") + "\t" +
                        loss.Magnitude.ToString("R") + "\t" + loss.StrategyKey + "\t" +
                        loss.HoursSincePrevLoss.ToString("R"));
                }

                File.WriteAllText(stateFile, sb.ToString());
            }
            catch (Exception ex)
            {
                if (DebugMode) Log("⚠️ Save HMM state error: " + ex.Message);
            }
        }

        /// <summary>
        /// Reload HMM state from disk on startup.
        /// Restores the loss queue and reclassifies the current state.
        /// </summary>
        private void LoadHMMState()
        {
            if (string.IsNullOrEmpty(stateFile) || !File.Exists(stateFile)) return;
            try
            {
                var lines = File.ReadAllLines(stateFile);
                if (lines.Length < 1 || !lines[0].StartsWith("HADIYA_STATE\tv1"))
                    return;

                if (lines.Length >= 2 && lines[1].StartsWith("META\t"))
                {
                    var parts = lines[1].Split('\t');
                    if (parts.Length >= 3)
                    {
                        trapExitTime = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind);
                        lastLossTime = DateTime.Parse(parts[2], null, System.Globalization.DateTimeStyles.RoundtripKind);
                    }
                }

                int loadedCount = 0;
                lock (stateLock)
                {
                    recentLosses.Clear();
                    for (int i = 2; i < lines.Length; i++)
                    {
                        if (string.IsNullOrWhiteSpace(lines[i]) || !lines[i].StartsWith("LOSS\t")) continue;
                        var parts = lines[i].Split('\t');
                        if (parts.Length >= 5)
                        {
                            recentLosses.Enqueue(new LossEvent
                            {
                                Time = DateTime.Parse(parts[1], null, System.Globalization.DateTimeStyles.RoundtripKind),
                                Magnitude = double.Parse(parts[2]),
                                StrategyKey = parts[3],
                                HoursSincePrevLoss = double.Parse(parts[4])
                            });
                            loadedCount++;
                        }
                    }

                    if (recentLosses.Count > 0)
                    {
                        var lossList = recentLosses.ToList();
                        avgLossMagnitude = lossList.Average(l => l.Magnitude);
                        avgTimeBetweenLosses = lossList.Average(l => l.HoursSincePrevLoss);
                    }
                }

                // Reclassify based on loaded data
                ClassifyLossState();

                Log("✓ Loaded HMM state: " + loadedCount + " losses, State=" + GetStateName(currentLossState) +
                    ", TrapExit=" + (trapExitTime == DateTime.MinValue ? "never" : trapExitTime.ToString("HH:mm:ss")) +
                    ", LastLoss=" + (lastLossTime == DateTime.MinValue ? "never" : lastLossTime.ToString("HH:mm:ss")));
            }
            catch (Exception ex)
            {
                Log("⚠️ Load HMM state error (starting fresh): " + ex.Message);
            }
        }

        private void RecordLoss(string stratKey, double magnitude, DateTime time)
        {
            double hoursSinceLast = lastLossTime == DateTime.MinValue 
                ? 24.0 
                : (time - lastLossTime).TotalHours;
            
            var lossEvent = new LossEvent
            {
                Time = time,
                Magnitude = Math.Abs(magnitude),
                StrategyKey = stratKey,
                HoursSincePrevLoss = hoursSinceLast
            };
            
            lock (stateLock)
            {
                recentLosses.Enqueue(lossEvent);
                if (recentLosses.Count > LossHistoryWindow)
                    recentLosses.Dequeue();
                
                lastLossTime = time;
                
                if (recentLosses.Count > 0)
                {
                    var lossList = recentLosses.ToList();
                    avgLossMagnitude = lossList.Average(l => l.Magnitude);
                    avgTimeBetweenLosses = lossList.Average(l => l.HoursSincePrevLoss);
                }
            }
            
            ClassifyLossState();
            SaveHMMState();
        }

        private void ClassifyLossState()
        {
            List<LossEvent> lossList;
            lock (stateLock)
            {
                if (recentLosses.Count < MinLossesForState)
                {
                    currentLossState = 0;
                    return;
                }
                lossList = recentLosses.ToList();
            }
            
            int recentCount = lossList.Count;
            
            int clusteredCount = lossList.Count(l => l.HoursSincePrevLoss < ClusteringThresholdHours);
            double clusterRatio = (double)clusteredCount / recentCount;
            
            int severeCount = lossList.Count(l => l.Magnitude > avgLossMagnitude * SevereLossMultiplier);
            
            int last5Count = Math.Min(5, recentCount);
            var last5 = new List<LossEvent>();
            for (int i = recentCount - last5Count; i < recentCount; i++)
                last5.Add(lossList[i]);
            double recentAvgGap = last5.Average(l => l.HoursSincePrevLoss);
            
            int prevState = currentLossState;
            
            // State 3: Loss Trap
            if (clusterRatio > TrapClusterRatio && recentAvgGap < ClusteringThresholdHours && severeCount >= 1)
            {
                currentLossState = 3;
            }
            // State 2: Clustering
            else if (clusterRatio > ClusteringClusterRatio || recentAvgGap < ClusteringThresholdHours * 1.5)
            {
                currentLossState = 2;
            }
            // State 1: Isolated
            else if (avgTimeBetweenLosses > ClusteringThresholdHours * 4)
            {
                currentLossState = 1;
            }
            // State 0: Steady Stream
            else
            {
                currentLossState = 0;
            }
            
            if (currentLossState != prevState)
            {
                stateEntryCount[currentLossState]++;
                
                if (prevState == 3 && currentLossState != 3)
                    trapExitTime = DateTime.Now;
                
                if (DebugMode)
                {
                    Log("State: " + GetStateName(prevState) + " → " + GetStateName(currentLossState) +
                        " (ClusterRatio=" + clusterRatio.ToString("F2") + ", AvgGap=" + avgTimeBetweenLosses.ToString("F1") + "h)");
                    
                    if (EnableRiskModulator)
                        Log("🎚️ MODULATOR: MaxExposure=" + GetEffectiveMaxGrossExposure() +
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
        
        private bool ShouldFilter(out string reason)
        {
            reason = "";
            
            if (trapExitTime != DateTime.MinValue)
            {
                double hoursSinceTrapExit = (DateTime.Now - trapExitTime).TotalHours;
                if (hoursSinceTrapExit < TrapCooldownHours)
                {
                    reason = "Trap cooldown (" + (TrapCooldownHours - hoursSinceTrapExit).ToString("F1") + "h remaining)";
                    return true;
                }
            }
            
            if (FilterTrapState && currentLossState == 3)
            {
                reason = "In Loss Trap state";
                return true;
            }
            
            if (FilterClusteringState && currentLossState == 2)
            {
                reason = "In Clustering state";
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

        private string FindOriginalEntryTag(string accountName, string fullInstrName, int delta)
        {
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

                        // Seed combined position (tag-independent)
                        string combinedKey = PMAccountName + "|" + rootSym;
                        int existingCombined;
                        lastCombinedPos.TryGetValue(combinedKey, out existingCombined);
                        lastCombinedPos[combinedKey] = existingCombined + signedQty;

                        // Seed per-key position with synthetic RESTART tag
                        string syntheticTag = "RESTART_" + rootSym;
                        string key = PMAccountName + "|" + syntheticTag + "|" + rootSym;
                        lastSignedPos[key] = signedQty;

                        // Seed openPositions so exits are properly tracked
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

        /// <summary>
        /// Bug 2 fix: Seed lastSignedPos/lastCombinedPos from watched (child) account positions on startup.
        /// Without this, if a child exits after session boundary, the per-key tracker starts at 0
        /// and misidentifies the exit as a new entry (phantom entry).
        /// Uses RESTART_CHILD synthetic tag since we don't know the original strategy tag.
        /// </summary>
        private void ReconcileChildPositionsOnStartup()
        {
            if (watchedAccounts == null || watchedAccounts.Count == 0) return;
            try
            {
                int reconciledCount = 0;
                lock (posLock)
                {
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

                            // Seed per-key position with synthetic RESTART_CHILD tag
                            string perKey = acc.Name + "|RESTART_CHILD|" + rootSym;
                            int existingPerKey;
                            lastSignedPos.TryGetValue(perKey, out existingPerKey);
                            lastSignedPos[perKey] = existingPerKey + signedQty;

                            // Seed combined position (tag-independent)
                            string combinedKey = acc.Name + "|" + rootSym;
                            int existingCombined;
                            lastCombinedPos.TryGetValue(combinedKey, out existingCombined);
                            lastCombinedPos[combinedKey] = existingCombined + signedQty;

                            reconciledCount++;
                            Log("CHILD RECONCILE: " + acc.Name + " " + rootSym + " " +
                                (signedQty > 0 ? "Long" : "Short") + " " + pos.Quantity);
                        }
                    }
                }

                if (reconciledCount > 0)
                    Log("CHILD STARTUP RECONCILIATION: seeded " + reconciledCount + " child positions from " + watchedAccounts.Count + " accounts");
            }
            catch (Exception ex)
            {
                Log("Child reconciliation error: " + ex.Message);
            }
        }
        #endregion

        #region Fix Helpers — Exposure, Flatten, Partial Close, Modulator
        
        /// <summary>
        /// Get the PM account's REAL position size for a given instrument.
        /// Note: This may lag behind submitted orders due to async fills.
        /// Used in combination with internal tracking (openPositions) for accurate exposure.
        /// </summary>
        private int GetPMRealExposure(Instrument instr)
        {
            if (pmAccount == null || instr == null) return 0;
            try
            {
                Position[] snapshot;
                try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }

                string rootSymbol = GetRootSymbol(instr.FullName);
                int totalQty = 0;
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
                Position[] snapshot;
                try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }

                int signed = 0;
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
        
        /// <summary>
        /// FIX 2: Flatten all PM account positions. Used by pre-close and emergency flatten.
        /// </summary>
        private int FlattenAllPMPositions(string reason)
        {
            if (pmAccount == null) return 0;

            int closedCount = 0;
            try
            {
                Position[] snapshot;
                try { snapshot = pmAccount.Positions.ToArray(); } catch { return 0; }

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
        
        /// <summary>
        /// FIX 3: Handle child strategy partial close (scale-down without going flat).
        /// </summary>
        private void OnDetectedPartialClose(string stratKey, Instrument instr, int prevSignedQty, int reducedBy, double price, DateTime when)
        {
            // F5 fix: Gather data inside lock, then release lock before NT8 API calls
            double partialPnl = 0;
            bool shouldRecordLoss = false;
            bool wasCopied = false;
            int closeQty = 0;
            int openSignedQty = 0;
            int openCopiedQty = 0;
            string rootSymbol = null;
            OrderAction closeAction = OrderAction.Sell;
            string closeStr = "";

            lock (posLock)
            {
                if (!openPositions.ContainsKey(stratKey)) return;

                var openPos = openPositions[stratKey];
                if (!openPos.WasCopied || openPos.CopiedQty <= 0)
                {
                    LogDecision(when, stratKey, "PARTIAL_CLOSE", reducedBy, price, "GHOST",
                        currentLossState, 0, avgTimeBetweenLosses,
                        "child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) + " (not copied)");
                    return;
                }

                wasCopied = true;
                openSignedQty = openPos.SignedQty;
                openCopiedQty = openPos.CopiedQty;

                // Scale proportionally: if child went -3→-1 (reduced by 2/3), close 2/3 of PM position
                double ratio = (double)reducedBy / Math.Abs(prevSignedQty);
                closeQty = Math.Max(1, (int)Math.Round(openPos.CopiedQty * ratio));
                closeQty = Math.Min(closeQty, openPos.CopiedQty);

                // Compute partial P&L and feed to HMM if it's a loss
                double pointValue = instr?.MasterInstrument?.PointValue ?? 20;
                double priceDiff = price - openPos.EntryPrice;
                if (openPos.SignedQty < 0) priceDiff = -priceDiff;
                partialPnl = priceDiff * reducedBy * pointValue;
                shouldRecordLoss = partialPnl < 0;

                closeAction = openPos.SignedQty > 0 ? OrderAction.Sell : OrderAction.BuyToCover;
                closeStr = closeAction == OrderAction.Sell ? "SELL" : "BUYTOCOVER";
                rootSymbol = instr != null ? GetRootSymbol(instr.FullName) : null;
            }
            // Lock released — now safe to call NT8 API

            if (wasCopied && pmAccount != null && instr != null && closeQty > 0)
            {
                try
                {
                    bool skipOrder = false;
                    int pmPos = GetPMSignedExposure(rootSymbol);
                    if (pmPos == 0)
                    {
                        Log("PARTIAL CLOSE SKIP: no PM position for " + instr.FullName);
                        skipOrder = true;
                    }
                    if (!skipOrder && ((closeAction == OrderAction.Sell && pmPos < 0) || (closeAction == OrderAction.BuyToCover && pmPos > 0)))
                    {
                        Log("PARTIAL CLOSE SKIP: direction mismatch " + instr.FullName);
                        skipOrder = true;
                    }
                    if (!skipOrder && closeQty > Math.Abs(pmPos))
                    {
                        Log("PARTIAL CLOSE CAPPED: " + closeQty + " -> " + Math.Abs(pmPos));
                        closeQty = Math.Abs(pmPos);
                    }

                    if (!skipOrder)
                    {
                        var order = pmAccount.CreateOrder(instr, closeAction, OrderType.Market,
                            OrderEntry.Automated, TimeInForce.Gtc, closeQty, 0, 0,
                            string.Empty, "Hadiya_PARTIAL_" + stratKey, Core.Globals.MaxDate, null);

                        if (order != null)
                        {
                            pmAccount.Submit(new[] { order });
                            // Re-acquire lock briefly to update CopiedQty
                            lock (posLock)
                            {
                                OpenPosition openPos;
                                if (openPositions.TryGetValue(stratKey, out openPos))
                                {
                                    openPos.CopiedQty -= closeQty;
                                    Log("PARTIAL CLOSE: " + closeStr + " " + closeQty + " " + instr.FullName +
                                        " P&L: $" + partialPnl.ToString("F2") +
                                        " (child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) +
                                        ", PM " + (closeQty + openPos.CopiedQty) + "→" + openPos.CopiedQty + ")");
                                    LogDecision(when, stratKey, "PARTIAL_CLOSE", closeQty, price, "COPIED",
                                        currentLossState, 0, avgTimeBetweenLosses,
                                        "child " + Math.Abs(prevSignedQty) + "→" + (Math.Abs(prevSignedQty) - reducedBy) +
                                        ", PM " + (closeQty + openPos.CopiedQty) + "→" + openPos.CopiedQty);
                                }
                            }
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
            if (shouldRecordLoss)
                RecordLoss(stratKey, partialPnl, when);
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
            try
            {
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
        /// FIX 5: Returns effective MaxGrossExposure based on HMM state.
        /// </summary>
        private int GetEffectiveMaxGrossExposure()
        {
            if (!EnableRiskModulator || MaxGrossExposure <= 0) return MaxGrossExposure;
            switch (currentLossState)
            {
                case 3: return Math.Min(TrapMaxExposure, MaxGrossExposure);
                case 2: return Math.Min(ClusteringMaxExposure, MaxGrossExposure);
                default: return MaxGrossExposure;
            }
        }
        
        /// <summary>
        /// FIX 5: Returns effective PreCloseMinutes based on HMM state.
        /// </summary>
        private int GetEffectivePreCloseMinutes()
        {
            if (!EnableRiskModulator) return PreCloseMinutes;
            switch (currentLossState)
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
                // different tag than the entry. Remap to original entry tag so the per-key
                // tracker correctly closes the position instead of phantom-suppressing.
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

                    // Bug 3 fix: If exit failed and position was requeued, skip the reversal entry.
                    // Entering the new direction while the old position is still open would create
                    // conflicting positions on the PM account.
                    bool exitStillOpen = false;
                    lock (posLock)
                    {
                        exitStillOpen = openPositions.ContainsKey(stratKey);
                    }
                    if (exitStillOpen)
                    {
                        Log("REVERSAL ENTRY SKIPPED: exit for " + stratKey +
                            " was requeued (still in openPositions). Will retry exit on next signal.");
                    }
                    else
                    {
                        OnDetectedEntry(stratKey, exec.Instrument, curSignedQty, exec.Price, exec.Time, isReversal: true);
                    }
                }
                // FIX 3: Detect partial close (child scales down without going flat)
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
            totalSignals++;
            stateTradesWhileIn[currentLossState]++;

            var profile = GetOrCreateProfile(stratKey);
            string action = "COPY";
            string reason = "";

            if (isReversal)
            {
                action = "COPY";
                reason = "Reversal bypass";
                copiedSignals++;
            }
            else if (ShouldFilter(out reason))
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
                reason = "State: " + GetStateName(currentLossState);
                copiedSignals++;
            }
            
            int copyQty = 0;
            if (action == "COPY" && EnableCopyTrading)
            {
                copyQty = Math.Min(Math.Abs(signedQty), CopySize);
            }
            
            // ═══════════════════════════════════════════════════════
            // FIX 1+5+6: MaxGrossExposure — cap modulated by HMM state
            // FIX 6: Atomic check+reserve under posLock prevents same-second race.
            // Without this, two signals in the same millisecond both read 0
            // from pmAccount.Positions (async fill delay) and both copy,
            // exceeding MaxGrossExposure.
            // ═══════════════════════════════════════════════════════
            int realExposure = (action == "COPY" && GetEffectiveMaxGrossExposure() > 0 && instr != null && copyQty > 0)
                ? GetPMRealExposure(instr) : 0;

            lock (posLock)
            {
                int effectiveExposure = GetEffectiveMaxGrossExposure();
                if (action == "COPY" && effectiveExposure > 0 && instr != null && copyQty > 0)
                {
                    // Internal tracking: immune to async fill delays, roll-proof via root symbol
                    int internalExposure = 0;
                    string instrRoot = GetRootSymbol(instr.FullName);
                    foreach (var kvp in openPositions)
                    {
                        if (kvp.Value.WasCopied && kvp.Value.CopiedQty > 0 &&
                            GetRootSymbol(kvp.Value.Instrument) == instrRoot)
                            internalExposure += kvp.Value.CopiedQty;
                    }

                    // Use higher of internal vs real — internal catches pending fills,
                    // real catches manual/external trades
                    int currentExposure = Math.Max(internalExposure, realExposure);
                    int headroom = Math.Max(0, effectiveExposure - currentExposure);

                    if (headroom <= 0)
                    {
                        action = "EXPOSURE_BLOCK";
                        reason = "MaxGrossExposure=" + effectiveExposure + " reached (" + currentExposure + " on " + instr.FullName +
                            ", HMM=" + GetStateName(currentLossState) + ")";
                        copyQty = 0;
                        exposureBlockedCount++;
                        filteredSignals++;
                        copiedSignals--;
                    }
                    else if (headroom < copyQty)
                    {
                        if (DebugMode) Log("🚧 EXPOSURE SCALE: " + copyQty + " → " + headroom + " (" + currentExposure + "/" + effectiveExposure + " " + instr.FullName + ")");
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
                    EntryLossState = currentLossState
                };
            }
            
            if (DebugMode)
            {
                string status = action == "COPY" ? "✓" : "✗";
                Log(status + " " + action + " " + stratKey +
                    " | State=" + GetStateName(currentLossState) +
                    " | AvgGap=" + avgTimeBetweenLosses.ToString("F1") + "h" +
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
                        Log("📤 ENTRY: " + orderAction + " " + copyQty + " " + instr.FullName);
                    }
                    else
                    {
                        Log("❌ ENTRY FAILED (null order): " + orderAction + " " + copyQty + " " + instr.FullName +
                            " — check account permissions and instrument config");
                    }
                }
                catch (Exception ex)
                {
                    Log("⚠️ Order error: " + ex.Message);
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
            
            LogDecision(when, stratKey, "ENTRY", signedQty, price, action, currentLossState, 
                profile.ConsecutiveLosses, avgTimeBetweenLosses, reason);
        }
        
        private void OnDetectedExit(string stratKey, Instrument instr, int prevSignedQty, double price, DateTime when)
        {
            var profile = GetOrCreateProfile(stratKey);
            
            double pnl = 0;       // Child's P&L (for loss detection, HMM, profile tracking)
            double pmPnl = 0;     // PM's actual P&L (based on copy size, for reporting)
            bool wasCopied = false;
            int entryState = 0;
            int copiedQty = 0;
            int entrySignedQty = 0;
            
            lock (posLock)
            {
                if (openPositions.ContainsKey(stratKey))
                {
                    var openPos = openPositions[stratKey];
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
                
                // Record portfolio-level loss
                RecordLoss(stratKey, pnl, when);
                
                // Check for personal trap
                if (profile.ConsecutiveLosses >= TrapConsecutiveLosses)
                    profile.InPersonalTrap = true;
            }
            else
            {
                profile.ConsecutiveLosses = 0;
                profile.InPersonalTrap = false;
            }
            
            // Track P&L by state
            statePnLWhileIn[entryState] += pnl;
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
                        Log("📤 EXIT: " + closeStr + " " + copiedQty + " " + instr.FullName +
                            " P&L: $" + pmPnl.ToString("F2"));
                    }
                    else
                    {
                        Log("❌ EXIT FAILED (null order): " + closeStr + " " + copiedQty + " " + instr.FullName + 
                            " — position may remain open!");
                    }
                }
                catch (Exception ex)
                {
                    Log("⚠️ Exit order error: " + ex.Message);
                }
                
                // If exit order failed, put position back in tracking so we can retry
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
                            Log("🔄 REQUEUED position: " + stratKey + " " + copiedQty + " " + instr.FullName + 
                                " — will retry on next exit signal");
                        }
                    }
                }
            }
            
            double displayPnl = wasCopied ? pmPnl : pnl;
            string status = wasCopied ? "✓ COPIED" : "👻 GHOST";
            if (DebugMode)
                Log(status + " EXIT " + stratKey + " P&L: $" + displayPnl.ToString("F2") +
                    " | EntryState=" + GetStateName(entryState));

            LogDecision(when, stratKey, "EXIT", prevSignedQty, price, wasCopied ? "COPIED" : "GHOST",
                entryState, profile.ConsecutiveLosses, avgTimeBetweenLosses, "P&L: $" + displayPnl.ToString("F2"));
        }
        #endregion

        #region Logging
        private void LogDecision(DateTime time, string strategy, string type, int qty, double price, 
            string action, int lossState, int consecLosses, double avgGap, string reason)
        {
            try
            {
                string line = string.Format("{0:yyyy-MM-dd HH:mm:ss},{1},{2},{3},{4:F2},{5},{6},{7},{8:F2},{9}\n",
                    time, strategy, type, qty, price, action, lossState, consecLosses, avgGap, reason);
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
            Log("════════════════════════════════════════════════════");
            Print("");
        }
        #endregion
    }
}