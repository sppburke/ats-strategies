// Reads NinjaTrader 8 Market Replay files (.nrd) and writes the minute lines of AtsReplayReduce (port of nrd.py, which equals NinjaTrader's own dumps record by record).
//   NrdReduce.exe <replay folder> <out folder> "<instrument folder>" ...
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;

public static class NrdReduce
{
	const long Epoch = 621355968000000000L;
	static readonly long[] FromTrade = { 500000, 1000000, 2500000, 5000000, 10000000, 50000000 };
	static readonly long[] FromSecond = { 0, 1000000, 10000000, 50000000 };
	static readonly TimeZoneInfo Ct = TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time");

	sealed class Row { public long Minute, First, V; public long Px, Vol, O, H, L, C; public long[] Snap; public int Left; }
	struct Want { public long T; public Row R; public int At; }

	static long Be(byte[] b, int q, int n) { long v = 0; for (int i = 0; i < n; i++) v = v << 8 | b[q + i]; return v; }

	public static int Main(string[] a)
	{
		string rep = a[0], outDir = a[1];
		Directory.CreateDirectory(outDir);
		for (int i = 2; i < a.Length; i++)
		{
			string root = a[i].Split(' ')[0], mon = a[i].Split(' ')[1];
			string m = mon.StartsWith("12") ? "DEC" : mon.StartsWith("09") ? "SEP" : mon.StartsWith("06") ? "JUN" : "MAR";
			string[] files = Directory.GetFiles(Path.Combine(rep, a[i]), "*.nrd");
			Array.Sort(files, StringComparer.Ordinal);
			foreach (string f in files)
			{
				string day = Path.GetFileNameWithoutExtension(f);
				string o = Path.Combine(outDir, root + "_" + m + mon.Substring(3) + "_" + day + ".csv");
				if (File.Exists(o)) continue;
				DateTime t = DateTime.Now;
				string note;
				try { note = Reduce(f, o + ".part", day); if (note.StartsWith("ok")) File.Move(o + ".part", o); }
				catch (Exception e) { note = e.GetType().Name + " " + e.Message; }
				Console.WriteLine(DateTime.Now.ToString("HH:mm:ss") + " " + a[i] + " " + day + " " + note + " " + (DateTime.Now - t).TotalSeconds.ToString("F1", CultureInfo.InvariantCulture) + " s");
			}
		}
		return 0;
	}

	static string Reduce(string file, string outFile, string day)
	{
		byte[] b = File.ReadAllBytes(file);
		long[] price = new long[16]; long t = long.MaxValue, expect = 0, expectDepth = 0;
		for (int k = 0; k < 12; k++)
		{
			int e = k * 0x50, n = BitConverter.ToInt32(b, e + 8);
			if (n <= 0) continue;
			if (k < 9) expect += n; else expectDepth += n;
			double tick = BitConverter.ToDouble(b, e + 0x2c), first = BitConverter.ToDouble(b, e + 0x1c);
			long t0 = BitConverter.ToInt64(b, e + 0x38);
			if (t0 < t) t = t0;
			if (k < 9 && k != 5 && k != 8) price[k] = (long)Math.Round(first / tick);
		}
		DateTime d = DateTime.ParseExact(day, "yyyyMMdd", CultureInfo.InvariantCulture);
		long w0 = d.AddHours(-1).Ticks, w1 = d.AddHours(23).Ticks;
		int pos = 0xdc0; long recs = 0, depth = 0, used = 0;
		long curHour = -1, off = 0;
		long bid = int.MinValue, bs = 0, ask = int.MinValue, az = 0, lastMinute = -1;
		int nSnap = 1 + FromTrade.Length + FromSecond.Length;
		List<Want> want = new List<Want>(); Row cur = null; Queue<Row> rows = new Queue<Row>();
		int minutes = 0;
		using (StreamWriter w = new StreamWriter(outFile, false, Encoding.ASCII, 1 << 16))
		{
			while (pos + 3 <= b.Length)
			{
				int f1 = b[pos], f2 = b[pos + 1], f3 = b[pos + 2], q = pos + 3;
				int tc = f1 & 7, pc = (f1 >> 3) & 3, vc = f1 >> 5, typ = f2 >> 5, low = f2 & 31;
				bool dep = f3 < 0xc0;
				if (dep) { if ((f2 & 0x7f) != 0) return "code 13 at " + pos; }
				else if (f3 != 0xc0) return "code 10 at " + pos;
				else if (pc == 0 && low == 31) typ = 8;
				else if (pc == 0 && low != 0) return "code 11 at " + pos;
				long dt;
				if (tc == 0) dt = 0;
				else if (tc == 1) { dt = b[q]; q++; }
				else if (tc == 2) { dt = Be(b, q, 2); q += 2; }
				else if (tc == 3) { dt = Be(b, q, 4); q += 4; }
				else if (tc == 4) { dt = Be(b, q, 8); q += 8; }
				else if (tc == 5) { dt = b[q] * 10000000L; q++; }
				else return "time code " + tc + " at " + pos;
				t += dt;
				long dp = 0;
				if (dep) q += pc == 1 ? 1 : pc == 2 ? 2 : pc == 3 ? 4 : 0;
				else if (pc == 1) dp = low < 15 ? low - 15 : low - 14;
				else if (pc == 2) { dp = b[q] - 128; q++; }
				else if (pc == 3) { dp = Be(b, q, 4) - 2147483648L; q += 4; }
				if (pc >= 2 && low != 0) return "code 12 at " + pos;
				long v;
				if (vc == 0) v = 0;
				else if (vc == 1) { v = b[q]; q++; }
				else if (vc == 2) { v = 100L * b[q]; q++; }
				else if (vc == 3) { v = 500L * b[q]; q++; }
				else if (vc == 4) { v = 1000L * b[q]; q++; }
				else if (vc == 5) { v = Be(b, q, 2); q += 2; }
				else if (vc == 6) { v = Be(b, q, 4); q += 4; }
				else return "volume code " + vc + " at " + pos;
				pos = q;
				if (dep) { depth++; continue; }
				price[typ] += dp; recs++;
				long hour = t / 36000000000L;
				if (hour != curHour) { curHour = hour; off = Ct.GetUtcOffset(new DateTime(hour * 36000000000L, DateTimeKind.Utc)).Ticks; }
				long x = t + off;
				if (x < w0 || x >= w1) continue;
				used++;
				if (want.Count > 0)
				{
					int keep = 0;
					for (int z = 0; z < want.Count; z++)
					{
						if (want[z].T < x)
						{
							long[] s = want[z].R.Snap; int a0 = want[z].At;
							s[a0] = bid; s[a0 + 1] = bs; s[a0 + 2] = ask; s[a0 + 3] = az; want[z].R.Left--;
						}
						else want[keep++] = want[z];
					}
					want.RemoveRange(keep, want.Count - keep);
					while (rows.Count > 0 && rows.Peek().Left == 0 && rows.Peek() != cur) { Write(w, rows.Dequeue()); minutes++; }
				}
				long p = price[typ];
				if (typ == 0) { ask = p; az = v; }
				else if (typ == 1) { bid = p; bs = v; }
				else if (typ == 2)
				{
					long m = x / 600000000L;
					if (m != lastMinute)
					{
						lastMinute = m;
						cur = new Row { Minute = m, First = x, Px = p, Vol = v, O = p, H = p, L = p, C = p, V = 0, Snap = new long[4 * nSnap], Left = nSnap - 1 };
						cur.Snap[0] = bid; cur.Snap[1] = bs; cur.Snap[2] = ask; cur.Snap[3] = az;
						for (int z = 0; z < FromTrade.Length; z++) want.Add(new Want { T = x + FromTrade[z], R = cur, At = 4 * (1 + z) });
						long sec = (x + 9999999L) / 10000000L * 10000000L;
						for (int z = 0; z < FromSecond.Length; z++) want.Add(new Want { T = sec + FromSecond[z], R = cur, At = 4 * (1 + FromTrade.Length + z) });
						rows.Enqueue(cur);
					}
					cur.H = Math.Max(cur.H, p); cur.L = Math.Min(cur.L, p); cur.C = p; cur.V += v;
				}
			}
			foreach (Want z in want) { z.R.Snap[z.At] = bid; z.R.Snap[z.At + 1] = bs; z.R.Snap[z.At + 2] = ask; z.R.Snap[z.At + 3] = az; }
			while (rows.Count > 0) { Write(w, rows.Dequeue()); minutes++; }
		}
		if (pos != b.Length || recs != expect || depth != expectDepth) return "incomplete: " + recs + " of " + expect + ", depth " + depth + " of " + expectDepth + ", position " + pos + " of " + b.Length;
		return "ok " + recs + " records, depth " + depth + ", in the window " + used + ", " + minutes + " minutes";
	}

	static void Write(StreamWriter w, Row r)
	{
		StringBuilder s = new StringBuilder(400);
		s.Append(new DateTime(r.Minute * 600000000L).ToString("yyyyMMddHHmm", CultureInfo.InvariantCulture)).Append(';').Append(r.First - r.Minute * 600000000L);
		s.Append(';').Append(r.Px).Append(';').Append(r.Vol).Append(';').Append(r.O).Append(';').Append(r.H).Append(';').Append(r.L).Append(';').Append(r.C).Append(';').Append(r.V);
		for (int i = 0; i < r.Snap.Length; i++) s.Append(';').Append(r.Snap[i]);
		w.Write(s.ToString()); w.Write("\r\n");
	}
}
