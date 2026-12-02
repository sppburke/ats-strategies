#region Using declarations
using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using System.Globalization;
using System.IO;
using System.Text;
using NinjaTrader.Cbi;
using NinjaTrader.Data;
using NinjaTrader.NinjaScript;
#endregion

// Research helper, places no orders: reads the Level 1 records of the downloaded Market Replay files of one instrument (NinjaTrader's own MarketReplay.DumpMarketData) and writes one line
// for every minute with a trade: the quotes (prices and sizes) just before the minute's first trade, and at fixed delays after it, and the minute's prices and volume. Runs once, at the first bar.
namespace NinjaTrader.NinjaScript.Strategies
{
	public class AtsReplayReduce : Strategy
	{
		private bool done;
		private static readonly long[] FromTrade = { 500000, 1000000, 2500000, 5000000, 10000000, 50000000 };      // 0.05, 0.1, 0.25, 0.5, 1 and 5 s after the trade, in 100 ns
		private static readonly long[] FromSecond = { 0, 1000000, 10000000, 50000000 };                           // the first whole second at or after the trade, and 0.1, 1 and 5 s later

		[NinjaScriptProperty]
		[Display(Name = "FirstDay", Description = "yyyyMMdd", GroupName = "Parameters", Order = 1)]
		public string FirstDay { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Days", GroupName = "Parameters", Order = 2)]
		public int Days { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "Folder", GroupName = "Parameters", Order = 3)]
		public string Folder { get; set; }

		[NinjaScriptProperty]
		[Display(Name = "DepthOnly", GroupName = "Parameters", Order = 4)]
		public bool DepthOnly { get; set; }

		protected override void OnStateChange()
		{
			if (State == State.SetDefaults)
			{
				Name = "AtsReplayReduce";
				Description = "Writes minute lines of the quotes of Market Replay files; places no orders.";
				Calculate = Calculate.OnBarClose;
				BarsRequiredToTrade = 0;
				FirstDay = "20261122";
				Days = 4;
				Folder = @"C:\ats\replayred";
				DepthOnly = false;
			}
		}

		protected override void OnBarUpdate()
		{
			if (done)
				return;
			done = true;
			Directory.CreateDirectory(Folder);
			DateTime d0 = DateTime.ParseExact(FirstDay, "yyyyMMdd", CultureInfo.InvariantCulture);
			string inst = Instrument.FullName.Replace(' ', '_');
			for (int i = 0; i < Days; i++)
			{
				DateTime d = d0.AddDays(i);
				string day = d.ToString("yyyyMMdd", CultureInfo.InvariantCulture);
				string outFile = Path.Combine(Folder, inst + "_" + day + ".csv"), tmp = Path.Combine(Folder, "tmp_" + inst + "_" + day + ".txt");
				if (File.Exists(outFile))
					continue;
				string nrd = Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "db", "replay", Instrument.MasterInstrument.Name + " " + Instrument.Expiry.ToString("MM-yy", CultureInfo.InvariantCulture), day + ".nrd");
				if (!File.Exists(nrd))
					continue;
				string note;
				try
				{
					DateTime t = DateTime.Now;
					long n = 0;
					string how = "L1";
					if (!DepthOnly)
					{
						MarketReplay.DumpMarketData(Instrument, d, d, tmp);
						if (File.Exists(tmp) && new FileInfo(tmp).Length > 0)
							n = Reduce(tmp, outFile + ".part", TickSize, d.AddHours(-1), d.AddHours(23));
					}
					double s1 = (DateTime.Now - t).TotalSeconds;
					if (n == 0)                  // some days' files give nothing here; their Level 1 records come with the depth dump
					{
						how = "L1+L2";
						try { if (File.Exists(tmp)) File.Delete(tmp); } catch (Exception) { }
						MarketReplay.DumpMarketDepth(Instrument, d, d, tmp);
						double mb = File.Exists(tmp) ? new FileInfo(tmp).Length / 1048576.0 : -1;
						how += " " + mb.ToString("F0", CultureInfo.InvariantCulture) + " MB";
						if (mb > 0)
							n = Reduce(tmp, outFile + ".part", TickSize, d.AddHours(-1), d.AddHours(23));
					}
					if (n > 0)
						File.Move(outFile + ".part", outFile);
					note = how + ": " + n + " records, dump " + s1.ToString("F0", CultureInfo.InvariantCulture) + " s, all " + (DateTime.Now - t).TotalSeconds.ToString("F0", CultureInfo.InvariantCulture) + " s";
				}
				catch (Exception e)
				{
					note = e.GetType().Name + ": " + e.Message;
				}
				try { if (File.Exists(tmp)) File.Delete(tmp); } catch (Exception) { }
				try { File.AppendAllText(Path.Combine(Folder, "reduce_log.txt"), DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture) + " " + inst + " " + day + " " + note + Environment.NewLine); } catch (Exception) { }
			}
		}

		private sealed class Row
		{
			public long Minute, First;
			public int Px, Vol, O, H, L, C;
			public long V;
			public int[] Snap;                 // 4 numbers each: bid, bid size, ask, ask size
			public int Left;
		}

		private struct Want
		{
			public long T;
			public Row R;
			public int At;
		}

		private static long Reduce(string file, string outFile, double tick, DateTime from, DateTime to)
		{
			long n = 0, dayBase = 0, lastDate = -1, lastMinute = -1;
			int bid = int.MinValue, bs = 0, ask = int.MinValue, az = 0;
			int nSnap = 1 + FromTrade.Length + FromSecond.Length;
			List<Want> want = new List<Want>();
			Row cur = null;
			Queue<Row> rows = new Queue<Row>();
			byte[] buf = new byte[1 << 20];
			long[] f = new long[4];
			using (FileStream fs = new FileStream(file, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
			using (StreamWriter w = new StreamWriter(outFile, false, Encoding.ASCII, 1 << 16))
			{
				int len, pos = 0, col = 0;
				bool start = true, skip = false;
				int lead = 0;
				long t0 = from.Ticks, t1 = to.Ticks;
				long val = 0; double price = 0; long frac = 0, scale = 0; bool neg = false, dot = false;
				while ((len = fs.Read(buf, 0, buf.Length)) > 0)
				{
					for (pos = 0; pos < len; pos++)
					{
						byte c = buf[pos];
						if (start)                       // "L1;" or "L2;" in front of a depth dump's lines
						{
							if (lead == 0 && c == (byte)'L') { lead = 1; continue; }
							if (lead == 1) { skip = c != (byte)'1'; lead = 2; continue; }
							if (lead == 2) { lead = 0; start = false; continue; }
							start = false;
						}
						if (skip)
						{
							if (c == (byte)'\n') { skip = false; start = true; lead = 0; }
							continue;
						}
						if (c >= (byte)'0' && c <= (byte)'9')
						{
							if (dot) { frac = frac * 10 + (c - 48); scale = scale == 0 ? 10 : scale * 10; }
							else val = val * 10 + (c - 48);
						}
						else if (c == (byte)'.') dot = true;
						else if (c == (byte)'-') neg = true;
						else if (c == (byte)';' || c == (byte)'\n')
						{
							if (col == 3)
								price = (val + (scale > 0 ? (double)frac / scale : 0)) * (neg ? -1 : 1);
							else if (col < 3)
								f[col] = val;
							long last = val;
							val = 0; frac = 0; scale = 0; dot = false; neg = false;
							col++;
							if (c == (byte)'\n')
							{
								if (col >= 5)
								{
									int k = (int)f[0];
									long date = f[1] / 1000000, hms = f[1] % 1000000;
									if (date != lastDate)
									{
										dayBase = new DateTime((int)(date / 10000), (int)(date / 100 % 100), (int)(date % 100)).Ticks;
										lastDate = date;
									}
									long t = dayBase + ((hms / 10000) * 3600 + (hms / 100 % 100) * 60 + hms % 100) * 10000000L + f[2];
									if (t < t0 || t >= t1)
									{
										col = 0; start = true; lead = 0;
										continue;
									}
									n++;
									if (want.Count > 0)
									{
										int keep = 0;
										for (int q = 0; q < want.Count; q++)
										{
											if (want[q].T < t)
											{
												int[] z = want[q].R.Snap; int a0 = want[q].At;
												z[a0] = bid; z[a0 + 1] = bs; z[a0 + 2] = ask; z[a0 + 3] = az;
												want[q].R.Left--;
											}
											else
												want[keep++] = want[q];
										}
										want.RemoveRange(keep, want.Count - keep);
										while (rows.Count > 0 && rows.Peek().Left == 0 && rows.Peek() != cur)
											Write(w, rows.Dequeue(), nSnap);
									}
									int p = (int)Math.Round(price / tick);
									if (k == 0) { ask = p; az = (int)Math.Min(int.MaxValue, last); }
									else if (k == 1) { bid = p; bs = (int)Math.Min(int.MaxValue, last); }
									else if (k == 2)
									{
										long m = t / 600000000L;
										if (m != lastMinute)
										{
											lastMinute = m;
											cur = new Row { Minute = m, First = t, Px = p, Vol = (int)Math.Min(int.MaxValue, last), O = p, H = p, L = p, C = p, V = 0, Snap = new int[4 * nSnap], Left = nSnap - 1 };
											cur.Snap[0] = bid; cur.Snap[1] = bs; cur.Snap[2] = ask; cur.Snap[3] = az;
											for (int q = 0; q < FromTrade.Length; q++)
												want.Add(new Want { T = t + FromTrade[q], R = cur, At = 4 * (1 + q) });
											long sec = (t + 9999999L) / 10000000L * 10000000L;
											for (int q = 0; q < FromSecond.Length; q++)
												want.Add(new Want { T = sec + FromSecond[q], R = cur, At = 4 * (1 + FromTrade.Length + q) });
											rows.Enqueue(cur);
										}
										cur.H = Math.Max(cur.H, p); cur.L = Math.Min(cur.L, p); cur.C = p; cur.V += last;
									}
								}
								col = 0; start = true; lead = 0;
							}
						}
					}
				}
				foreach (Want x in want)
				{
					x.R.Snap[x.At] = bid; x.R.Snap[x.At + 1] = bs; x.R.Snap[x.At + 2] = ask; x.R.Snap[x.At + 3] = az;
				}
				while (rows.Count > 0)
					Write(w, rows.Dequeue(), nSnap);
			}
			return n;
		}

		private static void Write(StreamWriter w, Row r, int nSnap)
		{
			StringBuilder s = new StringBuilder(400);
			s.Append(new DateTime(r.Minute * 600000000L).ToString("yyyyMMddHHmm", CultureInfo.InvariantCulture)).Append(';').Append(r.First - r.Minute * 600000000L);
			s.Append(';').Append(r.Px).Append(';').Append(r.Vol).Append(';').Append(r.O).Append(';').Append(r.H).Append(';').Append(r.L).Append(';').Append(r.C).Append(';').Append(r.V);
			for (int i = 0; i < 4 * nSnap; i++)
				s.Append(';').Append(r.Snap[i]);
			w.WriteLine(s.ToString());
		}
	}
}
