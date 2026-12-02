using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Data;
using System.Windows.Controls.Primitives;
using System.Windows.Media;
using System.Windows.Threading;
using System.Xml.Linq;
using System.Xml.Serialization;
using NinjaTrader.Gui;
using NinjaTrader.Gui.Tools;
using NinjaTrader.NinjaScript;

namespace NinjaTrader.NinjaScript.AddOns.AtsWork
{
    public static class WorkerAccess
    {
        public static bool AllowOtherAccounts()
        {
            var path = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "AtsOrderWorker", "settings.txt");
            try { return File.ReadLines(path).Contains("allowOtherAccounts=true"); }
            catch (IOException) { return false; }
            catch (UnauthorizedAccessException) { return false; }
        }
    }

    public sealed class WorkerAccountChoice
    {
        public string Name;
        public bool IsSimulation;
        internal NinjaTrader.Cbi.Account Account;
        internal NinjaTrader.Cbi.Connection Connection;
    }

    public sealed class WorkerRouteRow : INotifyPropertyChanged
    {
        public string Id { get; set; }
        public string InstanceId { get; set; }
        public string SignalAccount { get; set; }
        public string StrategyClass { get; set; }
        public string SignalInstrument { get; set; }
        public string BarsPeriod { get; set; }
        public string TargetAccount { get; set; }
        public string TargetConnectionKey { get; set; }
        public string SignalConnectionKey { get; set; }
        private string targetInstrument;
        public string TargetInstrument
        {
            get { return targetInstrument; }
            set
            {
                string previous = Root(targetInstrument), next = Root(value);
                targetInstrument = value;
                if (next == previous || !BookSettings.Supports(next)) return;
                var old = BookSettings.Supports(previous) ? BookSettings.ForRoot(previous) : null;
                var preset = BookSettings.ForRoot(next);
                var schedule = Schedule.Copy();
                if (schedule.WorkedShare == 0 || schedule.WorkedShare == old?.WorkedShare) schedule.WorkedShare = preset.WorkedShare;
                if (schedule.InstantShare == 0 || schedule.InstantShare == old?.InstantShare) schedule.InstantShare = preset.InstantShare;
                Schedule = schedule; Notify(nameof(Schedule));
            }
        }
        private static string Root(string name) => (name ?? "").Trim().Split(' ')[0].ToUpperInvariant();
        public RouteSettings Schedule { get; set; } = new RouteSettings {
            Enabled = false, EntryMinutes = 5, ExitMinutes = 5, WorkedShare = 0, InstantShare = 0
        };
        public int ForeignPosition { get; set; }
        public double BookWorkedShare { get; set; }
        public double BookImmediateShare { get; set; }

        [XmlIgnore] public WorkerRouteStatus Status { get; private set; }
        public event PropertyChangedEventHandler PropertyChanged;
        private void Notify(string property) { PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(property)); }
        public void Update(WorkerRouteStatus s)
        {
            if (s.Equals(Status)) return;
            Status = s; Notify(nameof(Status));
        }
    }

    public struct WorkerRouteStatus
    {
        public string Id { get; set; }
        public string State { get; set; }
        public int Wanted { get; set; }
        public int Virtual { get; set; }
        public int Working { get; set; }
        public double Result { get; set; }
    }
    public sealed class WorkerView
    {
        public List<WorkerRouteStatus> Routes = new List<WorkerRouteStatus>();
        public List<string> Alarms = new List<string>();
        public bool Running, CanDetach, TargetOffline;
    }

    public class AtsOrderWorkerWindow : NTWindow, IWorkspacePersistence
    {
        private static AtsOrderWorkerWindow visible;
        private static WorkerRuntime runtime;
        private static volatile Dispatcher runtimeOwner;
        internal static volatile bool Unloading;
        private ObservableCollection<WorkerRouteRow> rows;
        private readonly DataGridComboBoxColumn targets = new DataGridComboBoxColumn { Header = "Target account",
            SelectedItemBinding = new Binding("TargetAccount") { Mode = BindingMode.TwoWay } };
        private BookSettings options;
        private readonly ComboBox signal = new ComboBox { MinWidth = 100 };
        private readonly DataGrid routes = GridControl(), limits = GridControl();
        private readonly ListBox alarms = new ListBox { MinHeight = 50, MaxHeight = 125 };
        private readonly TextBlock status = new TextBlock { Margin = new Thickness(6) };
        private readonly DispatcherTimer timer;
        private readonly WrapPanel setup = new WrapPanel(), actions = new WrapPanel();
        private Button start, finish;
        private bool running;
        private string selectedRoute;

        public WorkspaceOptions WorkspaceOptions { get; set; }

        public static void OpenOrActivate() { Open(() => new AtsOrderWorkerWindow()); }
        private static void Open(Func<AtsOrderWorkerWindow> create)
        {
            var owner = Application.Current?.Dispatcher;
            if (Unloading || owner == null || owner.HasShutdownStarted) return;
            if (!owner.CheckAccess()) { owner.BeginInvoke(new Action(() => Open(create))); return; }
            if (visible == null) { create().Show(); return; }
            if (visible.WindowState == WindowState.Minimized) visible.WindowState = WindowState.Normal;
            visible.Activate();
        }

        internal static void Shutdown()
        {
            Unloading = true;
            // WPF may have cleared Application.Current before Dispatcher.ShutdownStarted.
            var owner = runtimeOwner;
            if (owner == null) return;
            if (!owner.CheckAccess())
            {
                if (!owner.HasShutdownStarted) owner.BeginInvoke(DispatcherPriority.Send, new Action(Shutdown));
                return;
            }
            owner.ShutdownStarted -= OnOwnerShutdown;
            runtimeOwner = null;
            var r = runtime; runtime = null;
            try { r?.Dispose(); }
            finally { if (!owner.HasShutdownStarted) visible?.Close(); }
        }

        private static void OnOwnerShutdown(object sender, EventArgs args) { Shutdown(); }

        public AtsOrderWorkerWindow()
        {
            Caption = "Ats Order Worker"; Width = 1230; Height = 650; MinWidth = 680; MinHeight = 480;
            var layout = new DockPanel { Margin = new Thickness(8) };
            void Add(UIElement child, Dock side) { DockPanel.SetDock(child, side); layout.Children.Add(child); }
            Add(setup, Dock.Top);
            setup.Children.Add(LabelFor("Signal account")); setup.Children.Add(signal);
            ButtonFor(setup, "Refresh accounts", RefreshAccounts);
            ButtonFor(setup, "Add routes", Discover);
            ButtonFor(setup, "Remove selected", RemoveSelected);
            ButtonFor(setup, "Save settings", SaveDraft);
            Add(actions, Dock.Top);
            start = ButtonFor(actions, "Start", Start);
            ButtonFor(actions, "Adopt selected", Adopt);
            ButtonFor(actions, "Stop entries", () => runtime.StopEntries());
            ButtonFor(actions, "Flatten all and stop", () => runtime.Flatten(false), "Stop entries and flatten worker positions at the immediate share?");
            ButtonFor(actions, "Flatten now", () => runtime.Flatten(true), "Cancel competing orders, then flatten at market?");
            ButtonFor(actions, "Cancel all", () => runtime.CancelAll(), "Cancel every worker order, including protection, and suspend scheduling?");
            finish = ButtonFor(actions, "Finish flat run", () => { runtime.Finish(); LoadSettings(); });
            Add(status, Dock.Top);
            Add(alarms, Dock.Bottom);
            Add(LabelFor("Alarms and notices"), Dock.Bottom);
            var expander = new Expander { Header = "Book and account limits", Content = limits, Margin = new Thickness(0,4,0,4) };
            Add(expander, Dock.Bottom);
            layout.Children.Add(routes);
            Content = layout;
            setup.IsEnabled = false; actions.IsEnabled = false;
            Columns();
            routes.SelectedValuePath = nameof(WorkerRouteRow.Id);
            routes.CellEditEnding += SaveAfterEdit; limits.CellEditEnding += SaveAfterEdit;
            timer = new DispatcherTimer(DispatcherPriority.Background, Dispatcher) { Interval = TimeSpan.FromSeconds(1) };
            timer.Tick += (o, e) => Guard(RefreshView);
            Loaded += OnLoaded;
            Closed += OnClosed;
        }

        private static TextBlock LabelFor(string value) { return new TextBlock { Text = value, Margin = new Thickness(4), VerticalAlignment = VerticalAlignment.Center }; }
        private Button ButtonFor(Panel parent, string caption, Action click, string confirmation = null)
        {
            var b = new Button { Content = caption, Padding = new Thickness(7,3,7,3), Margin = new Thickness(2) };
            b.Click += (o,e) => Guard(() => { if (confirmation == null || Confirm(confirmation)) click(); RefreshView(); });
            parent.Children.Add(b); return b;
        }
        private static DataGrid GridControl()
        {
            return new DataGrid { AutoGenerateColumns = false, CanUserAddRows = false, CanUserDeleteRows = false,
                SelectionMode = DataGridSelectionMode.Single, HeadersVisibility = DataGridHeadersVisibility.Column,
                HorizontalScrollBarVisibility = ScrollBarVisibility.Auto, VerticalScrollBarVisibility = ScrollBarVisibility.Auto };
        }
        private static void Col(DataGrid grid, string label, string property, bool edit = true, bool check = false)
        {
            var bind = new Binding(property) { Mode = edit ? BindingMode.TwoWay : BindingMode.OneWay,
                ValidatesOnExceptions = true, UpdateSourceTrigger = UpdateSourceTrigger.LostFocus };
            DataGridBoundColumn column = check ? (DataGridBoundColumn)new DataGridCheckBoxColumn() : new DataGridTextColumn();
            column.Header = label; column.Binding = bind; column.IsReadOnly = !edit;
            grid.Columns.Add(column);
        }
        private void Columns()
        {
            Col(routes,"On","Schedule.Enabled",true,true); Col(routes,"Strategy","StrategyClass",false);
            Col(routes,"Instance","InstanceId",false); Col(routes,"Signal account","SignalAccount",false);
            Col(routes,"Signal contract","SignalInstrument",false); Col(routes,"Bars","BarsPeriod",false);
            foreach (var name in new[]{"State","Wanted","Virtual","Working"}) Col(routes,name,"Status." + name,false);
            Col(routes,"Realized $","Status.Result",false);
            routes.Columns.Add(targets);
            Col(routes,"Target contract","TargetInstrument"); Col(routes,"Multiplier","Schedule.Multiplier");
            Col(routes,"Entry min","Schedule.EntryMinutes"); Col(routes,"Exit min","Schedule.ExitMinutes");
            Col(routes,"Worked share","Schedule.WorkedShare"); Col(routes,"Immediate share","Schedule.InstantShare");
            Col(routes,"Book worked (0 = base)","BookWorkedShare"); Col(routes,"Book immediate (0 = base)","BookImmediateShare");
            Col(routes,"Mirror limits","Schedule.MirrorTargets",true,true); Col(routes,"Passive sec","Schedule.PassiveSeconds");
            Col(routes,"Exit lead min (0 = exit T)","Schedule.LeadMinutes"); Col(routes,"Route max","Schedule.MaxContracts");
            Col(routes,"Foreign signed qty","ForeignPosition"); Col(routes,"Exit if missing","Schedule.WorkOutIfMissing",true,true);
            Col(routes,"Log route ID","Id",false);
            Col(limits,"Slice sec","SliceSeconds"); Col(limits,"Book max","MaxPosition");
            Col(limits,"Order max","MaxOrder"); Col(limits,"Orders/min","MaxOrdersPerMinute");
            Col(limits,"Daily loss $","DailyLoss"); Col(limits,"Stale sec","FreshSeconds");
            Col(limits,"Spread ticks","WholeSpreadTicks"); Col(limits,"Entry cutoff min","NoEntryLastMinutes");
            Col(limits,"Retry sec","RetrySeconds"); Col(limits,"Exit retries","MaxRetries");
            Col(limits,"Ack sec","AckSeconds"); Col(limits,"Protect ticks","ProtectionTicks");
            Col(limits,"Fallback qty","FallbackContracts");
        }

        private void OnLoaded(object sender, RoutedEventArgs e)
        {
            if (Unloading) { Close(); return; }
            if (WorkspaceOptions == null) WorkspaceOptions = new WorkspaceOptions("AtsOrderWorker-" + Guid.NewGuid().ToString("N"), this);
            if (visible == this && runtime != null) return;
            if (!Application.Current.Dispatcher.CheckAccess())
            {
                // Workspace restoration can arrive on a chart dispatcher.
                double w = Width, h = Height, x = Left, y = Top;
                string route = selectedRoute;
                Open(() =>
                {
                    var restored = new AtsOrderWorkerWindow { Width = w, Height = h, selectedRoute = route };
                    if (!double.IsNaN(x) && !double.IsNaN(y)) { restored.Left = x; restored.Top = y; }
                    return restored;
                });
                Close(); return;
            }
            if (visible != null && visible != this) { OpenOrActivate(); Close(); return; }
            visible = this;
            Guard(() =>
            {
                ApplySkin();
                if (runtime == null)
                {
                    runtime = new WorkerRuntime(message => NinjaTrader.Code.Output.Process("AtsOrderWorker " + message, PrintTo.OutputTab1));
                    runtimeOwner = Dispatcher;
                    Dispatcher.ShutdownStarted += OnOwnerShutdown;
                    if (Unloading) { Shutdown(); return; }
                }
                LoadSettings(); Guard(RefreshAccounts); RefreshView(); timer.Start();
            });
        }
        private void ApplySkin()
        {
            var fg = TryFindResource("FontControlBrush") as Brush ?? Foreground ?? SystemColors.WindowTextBrush;
            var bg = TryFindResource("BackgroundMainWindow") as Brush ?? Background ?? SystemColors.WindowBrush;
            foreach (var grid in new[] { routes, limits })
            {
                grid.Background = grid.RowBackground = bg; grid.Foreground = fg;
                var key = typeof(DataGridColumnHeader);
                grid.ColumnHeaderStyle = new System.Windows.Style(key, grid.TryFindResource(key) as System.Windows.Style) {
                    Setters = { new Setter(ForegroundProperty, fg), new Setter(BackgroundProperty, bg) }
                };
            }
            alarms.Background = bg; alarms.Foreground = fg;
        }
        private void OnClosed(object sender, EventArgs e)
        {
            timer.Stop();
            if (visible != this) return;
            visible = null;
            if (runtime != null) Guard(() => { if (runtime.View().Running) runtime.StopEntries(); });
        }
        private void LoadSettings()
        {
            rows = new ObservableCollection<WorkerRouteRow>(runtime.SavedRoutes);
            routes.ItemsSource = rows;
            options = runtime.SavedOptions;
            limits.ItemsSource = new [] { options };
            routes.SelectedValue = selectedRoute;
        }
        private void RefreshAccounts()
        {
            string selected = signal.SelectedItem as string;
            var choices = runtime.Accounts(true);
            var simulations = choices.Where(x => x.IsSimulation).Select(x => x.Name).ToList();
            signal.ItemsSource = simulations;
            signal.SelectedItem = simulations.Contains(selected) ? selected : simulations.FirstOrDefault();
            targets.ItemsSource = choices.Select(c => c.Name).ToArray();
        }
        private void Discover()
        {
            string account = signal.SelectedItem as string ?? throw new InvalidOperationException("Select a connected signal simulator.");
            int before = rows.Count;
            foreach (var row in runtime.Discover(account))
            {
                if (rows.Any(r => r.SignalAccount == account && r.InstanceId == row.InstanceId &&
                    r.StrategyClass == row.StrategyClass && r.SignalInstrument == row.SignalInstrument && r.BarsPeriod == row.BarsPeriod)) continue;
                rows.Add(row);
            }
            SaveDraft(); Notice("Added " + (rows.Count - before) + " strategy instance(s). Select a target and enable each route.");
        }
        private void RemoveSelected()
        {
            if (routes.SelectedItem is WorkerRouteRow row) { rows.Remove(row); SaveDraft(); }
        }
        private void SaveAfterEdit(object sender, DataGridCellEditEndingEventArgs e)
        {
            if (e.EditAction == DataGridEditAction.Commit)
                Dispatcher.BeginInvoke(DispatcherPriority.Background, new Action(() => Guard(WriteSettings)));
        }
        private static void Commit(DataGrid g)
        {
            if (!g.CommitEdit(DataGridEditingUnit.Cell,true) || !g.CommitEdit(DataGridEditingUnit.Row,true))
                throw new InvalidOperationException("Correct the highlighted value.");
        }
        private void SaveDraft()
        {
            Commit(routes); Commit(limits); WriteSettings();
        }
        private void WriteSettings()
        {
            if (visible == this && runtime != null && !running && !runtime.HasSavedRun) runtime.SaveSettings(rows, options);
        }

        private void Start()
        {
            if (running) return;
            Commit(routes); Commit(limits);
            var accounts = runtime.Accounts(true);
            var live = new HashSet<WorkerAccountChoice>();
            foreach (var name in rows.Where(r => r.Schedule.Enabled).Select(r => r.TargetAccount).Distinct())
            {
                var choice = accounts.SingleOrDefault(a => a.Name == name);
                if (choice == null) throw new InvalidOperationException("Select a target for every enabled route.");
                if (choice.IsSimulation) continue;
                if (!Typed(name)) { Notice("Start cancelled. Confirm the target."); return; }
                live.Add(choice);
            }
            runtime.Start(rows, options, live, runtime.HasSavedRun);
        }

        private bool Typed(string account)
        {
            var dlg = new Window { Owner = this, Title = "Authorize target for this run", SizeToContent = SizeToContent.WidthAndHeight,
                WindowStartupLocation = WindowStartupLocation.CenterOwner, ResizeMode = ResizeMode.NoResize };
            var box = new TextBox { MinWidth = 240, Margin = new Thickness(3) };
            var ok = new Button { Content = "Authorize for this run", IsDefault = true, IsEnabled = false, Margin = new Thickness(3) };
            dlg.Content = new StackPanel { Margin = new Thickness(15), Children = {
                LabelFor("This target can trade real money. Type its exact account name to start."), LabelFor(account),
                box, ok, new Button { Content = "Cancel", IsCancel = true, Margin = new Thickness(3) } } };
            box.TextChanged += (s,e) => ok.IsEnabled = box.Text == account;
            ok.Click += (s,e) => dlg.DialogResult = true;
            dlg.Loaded += (s,e) => box.Focus(); return dlg.ShowDialog() == true && box.Text == account;
        }
        private bool Confirm(string message)
        {
            return MessageBox.Show(this, message, "Ats Order Worker", MessageBoxButton.YesNo, MessageBoxImage.Warning,
                MessageBoxResult.No) == MessageBoxResult.Yes;
        }
        private void Adopt()
        {
            var r = routes.SelectedItem as WorkerRouteRow;
            if (r == null || !r.Schedule.Enabled || r.Status.State != "Waiting for flat")
                throw new InvalidOperationException("Select an enabled route waiting for a flat signal.");
            if (Confirm("Start working the selected route's existing signal position?")) runtime.Adopt(r.Id);
        }
        private void RefreshView()
        {
            if (runtime == null) return;
            var view = runtime.View(); running = view.Running; actions.IsEnabled = true;
            routes.IsReadOnly = limits.IsReadOnly = running || runtime.HasSavedRun;
            setup.IsEnabled = !routes.IsReadOnly;
            foreach (Button b in actions.Children) b.IsEnabled = running;
            start.IsEnabled = !running; finish.IsEnabled = view.CanDetach;
            start.Content = runtime.HasSavedRun && !running ? "Continue saved run" : "Start";
            if (view.Routes.Any(r => r.State == "Blocked")) status.Text = "Blocked. Check broker positions and orders before flattening.";
            else if (view.TargetOffline) status.Text = "Disconnected. Verify orders and positions at the broker.";
            else if (view.Routes.Any(r => r.State == "Suspended")) status.Text = "Suspended. Verify cancellations and remaining positions.";
            else if (running) status.Text = "Running. Closing the window stops new entries.";
            else status.Text = runtime.HasSavedRun ? "Saved run. Continue checks broker positions and orders." : "Stopped. Edit routes and limits, then start.";
            var snapshots = view.Routes.ToDictionary(v => v.Id);
            foreach (var r in rows)
                if (r.Id != null && snapshots.TryGetValue(r.Id, out var snapshot)) r.Update(snapshot);
            var messages = view.Alarms.AsEnumerable().Reverse().Take(150).ToArray();
            if (!alarms.Items.Cast<string>().SequenceEqual(messages)) alarms.ItemsSource = messages;
        }
        private void Notice(string message)
        {
            if (String.IsNullOrWhiteSpace(message)) return;
            runtime?.Alarm(message, false);
            alarms.ItemsSource = new[] { message };
        }
        private void Guard(Action act)
        {
            try { act(); }
            catch (Exception ex)
            {
                // an unexpected exception names its place, so that it can be reported (2026-12-01: a bare "Object reference not set" at Start)
                bool expected = ex is InvalidOperationException || ex is ArgumentException;
                string where = String.Join(" < ", (ex.StackTrace ?? "").Split('\n').Select(l => l.Trim()).Where(l => l.Contains("AtsWork")).Take(3)
                    .Select(l => l.Substring(l.IndexOf("AtsWork", StringComparison.Ordinal))));
                Notice(expected ? ex.Message : ex.GetType().Name + ": " + ex.Message + (where.Length > 0 ? " at " + where : ""));
            }
        }

        private static double Dimension(XAttribute saved, double current, double minimum)
        {
            return Double.TryParse((string)saved, NumberStyles.Float, CultureInfo.InvariantCulture, out double value) &&
                value >= minimum && value <= 8000 ? value : current;
        }
        public void Restore(XDocument document, XElement element)
        {
            Width = Dimension(element.Attribute("workerWidth"), Width, MinWidth);
            Height = Dimension(element.Attribute("workerHeight"), Height, MinHeight);
            selectedRoute = (string)element.Attribute("workerRoute");
            routes.SelectedValue = selectedRoute;
        }
        public void Save(XDocument document, XElement element)
        {
            element.SetAttributeValue("workerWidth", ActualWidth);
            element.SetAttributeValue("workerHeight", ActualHeight);
            element.SetAttributeValue("workerRoute", routes.SelectedValue as string);
        }
    }
}
