/* VPCI screener v2 — VPCI Investor v3.1 (docs/vpci31.js, the same engine as the chart indicator), signals on ANY day.

   Why a second screener: the chart indicator (and TradingView) only signals on a closed weekly bar. This screener
   checks the running week every day: on each session it builds that week's bar from Monday up to that session
   (open = Monday's open, high/low so far, close = that session's close, volume so far), puts it after the closed weeks
   and runs the engine with the last bar counted as final. A BUY that shows on Tuesday is reported on Tuesday, even if
   it would not survive to Friday's close.

   - The trade history (am I in a position?) always comes from closed weeks, exactly as on the chart.
   - Signal days are checked for the last REPLAY sessions (about 13 weeks). An older BUY is taken from the closed-week
     run and dated by the last session of its week.
   - Engine settings: the engine's defaults (vpci31.js DEF). Grade A as defined there (weekly ATR% <= 6, close in the
     top 10% of the week's range).

   Input : docs/data/sc/_common.json + docs/data/sc/<SYMBOL>.json (written by stock_charts.py in compute.py),
           docs/data/stocks.json (names, sector, industry, market cap)
   Output: docs/data/vpci2.json   — used ONLY by the "VPCI v2" view of the VPCI tab.

   Run:  node scripts/vpci2_scan.js            (about 1–3 minutes)
*/
"use strict";
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const SC = path.join(ROOT, "docs", "data", "sc");
const OUT = path.join(ROOT, "docs", "data", "vpci2.json");
const ENGINE = require(path.join(ROOT, "docs", "vpci31.js"));

const REPLAY = 65;            // sessions checked day by day (about 13 weeks)
const MIN_WEEKS = 60;         // the chart indicator needs about 60 weeks too
const fin = Number.isFinite;
const r2 = (v, d = 2) => (fin(v) ? Math.round(v * 10 ** d) / 10 ** d : null);

/* Monday of the week of an ISO date (a Sunday session, e.g. Diwali Muhurat, belongs to the week before — as stock_charts.py) */
function mondayOf(iso) {
  const t = Date.parse(iso + "T00:00:00Z"), dow = new Date(t).getUTCDay();
  return new Date(t - ((dow + 6) % 7) * 864e5).toISOString().slice(0, 10);
}

function weeklyRows(F, cal) {
  const W = F.w, out = [];
  for (let i = 0; i < W.t.length; i++) {
    const o = W.o[i], h = W.h[i], l = W.l[i], c = W.c[i];
    if ([o, h, l, c].every(fin)) out.push({ t: cal[W.t[i]], o, h, l, c, v: W.v[i] || 0 });
  }
  return out;
}
function dailyRows(F, cal) {
  const D = F.d, out = [];
  for (let i = 0; i < D.t.length; i++) {
    const o = D.o[i], h = D.h[i], l = D.l[i], c = D.c[i];
    if ([o, h, l, c].every(fin)) out.push({ t: cal[D.t[i]], o, h, l, c, v: D.v[i] || 0 });
  }
  return out;
}

/* the weekly bars as they stood at the close of session `day`: closed weeks before its week + that week so far */
function rowsAsOf(W, Dd, day) {
  const wk = mondayOf(day);
  const closed = [];
  for (const r of W) { if (mondayOf(r.t) < wk) closed.push(r); else break }
  const part = Dd.filter(r => mondayOf(r.t) === wk && r.t <= day);
  if (!part.length) return null;
  const bar = { t: part[part.length - 1].t, o: part[0].o, h: Math.max(...part.map(r => r.h)), l: Math.min(...part.map(r => r.l)),
    c: part[part.length - 1].c, v: part.reduce((s, r) => s + r.v, 0) };
  return closed.concat([bar]);
}

function statusOf(b, inTradeBefore) {
  const all7 = b.gc === 7;
  if (b.buy) return "🔥 FRESH BUY";
  if (all7 && b.q && b.isEx && !inTradeBefore) return "🔥 FRESH EXT";
  if (all7 && inTradeBefore) return "📌 CONTINUING (7/7)";
  if (all7 && !b.q) return "◇ 7/7, QUALITY FAIL";
  if (b.gc === 6 && b.t1) return "◉ WATCHLIST (6/7)";
  if (b.gc >= 5) return "▲ MOMENTUM (5+)";
  return "Other";
}

function main() {
  const t0 = Date.now();
  const C = JSON.parse(fs.readFileSync(path.join(SC, "_common.json"), "utf8"));
  const cal = C.d, asof = C.asof || cal[cal.length - 1];
  const calPos = Object.fromEntries(cal.map((d, i) => [d, i]));
  const stocks = JSON.parse(fs.readFileSync(path.join(ROOT, "docs", "data", "stocks.json"), "utf8"));
  const by = Object.fromEntries(stocks.map(x => [x.s, x]));
  const opt = Object.assign({}, ENGINE.DEF);
  const files = fs.readdirSync(SC).filter(f => f.endsWith(".json") && f !== "_common.json");

  const rows = [], skipped = { young: 0, stale: 0, bad: 0 }, checks = { full_vs_replay: 0, mismatch: [] };
  // last session of every week (to tell whether a signal week has finished and was still a BUY at its close)
  const weekLast = {};
  for (const d of cal) weekLast[mondayOf(d)] = d;
  const curWeek = mondayOf(cal[cal.length - 1]);
  const hold = { weeks: 0, at_close: 0, early: 0, early_kept: 0, faded: 0, first_dow: [0, 0, 0, 0, 0, 0, 0] };
  for (const f of files) {
    let F;
    try { F = JSON.parse(fs.readFileSync(path.join(SC, f), "utf8")) } catch (e) { skipped.bad++; continue }
    const sym = F.s || f.replace(/\.json$/, ""), x = by[sym] || {};
    const W = weeklyRows(F, cal);
    if (W.length < MIN_WEEKS) { skipped.young++; continue }
    const Dd = dailyRows(F, cal);
    if (!Dd.length || Dd[Dd.length - 1].t !== W[W.length - 1].t || Dd[Dd.length - 1].t !== cal[cal.length - 1]) { skipped.stale++; continue }

    // 1) the full history with the running week counted as final (today's read)
    const res = ENGINE.run(W, opt, true), B = res.bars, N = B.length, b = B[N - 1];
    const inBefore = b.inT;                 // in a position before today's bar
    // 2) signal days: replay the last REPLAY sessions
    const days = Dd.slice(-REPLAY).map(r => r.t), sig = [];
    for (const day of days) {
      const R = rowsAsOf(W, Dd, day);
      if (!R || R.length < MIN_WEEKS) continue;
      const rr = ENGINE.run(R, opt, true), lb = rr.bars[rr.bars.length - 1];
      if (lb.buy) sig.push({ d: day, a: !!lb.gA, wk: mondayOf(day), px: lb.cl });
      if (day === Dd[Dd.length - 1].t) {   // the replay of today must equal the full run
        checks.full_vs_replay++;
        if (lb.buy !== b.buy || Math.abs(lb.cl - b.cl) > 1e-9 || lb.gc !== b.gc) checks.mismatch.push(sym);
      }
    }
    // how mid-week signals held up, for every finished signal week in the window
    const byWk = {};
    for (const s of sig) (byWk[s.wk] = byWk[s.wk] || []).push(s.d);
    for (const [wk, ds] of Object.entries(byWk)) {
      hold.first_dow[new Date(ds[0] + "T00:00:00Z").getUTCDay()]++;
      if (wk === curWeek) continue;
      const lastSess = weekLast[wk], kept = ds.includes(lastSess), early = ds[0] < lastSess;
      hold.weeks++; if (kept) hold.at_close++; if (early) { hold.early++; if (kept) hold.early_kept++; else hold.faded++ }
    }
    // latest signal: the most recent signal week inside the replay window; its first day and its latest day
    let last = null;
    if (sig.length) {
      const wk = sig[sig.length - 1].wk, inWk = sig.filter(s => s.wk === wk), first = inWk[0], lastDay = inWk[inWk.length - 1];
      last = { first: first.d, latest: lastDay.d, a: lastDay.a, a_first: first.a, px: first.px, days: inWk.length, src: "day" };
    } else {
      const ev = res.events.filter(e => e.type === "buy");
      if (ev.length) { const e = ev[ev.length - 1]; last = { first: e.t, latest: e.t, a: !!e.gradeA, a_first: !!e.gradeA, px: e.price, days: 1, src: "week" } }
    }
    const today = Dd[Dd.length - 1].t;
    const sess = d => (fin(calPos[d]) && fin(calPos[today]) ? calPos[today] - calPos[d] : null);
    const weeksAgo = d => { const a = mondayOf(d), z = mondayOf(today); return Math.round((Date.parse(z) - Date.parse(a)) / (7 * 864e5)) };

    const atr = b.atr, close = b.cl;
    const trail = b.inTradeAfter ? b.trailAfter : close - opt.trailMult * atr;
    const isl = b.inTradeAfter ? b.refAfter : close - opt.atrSLm * atr;
    const lastTrade = res.trades.length ? res.trades[res.trades.length - 1] : null;
    const op = res.open;
    const posState = b.inTradeAfter
      ? (b.buy ? "🔥 Entered on this bar" : `📌 In position since ${op ? op.t0 : "?"} (${op && fin(op.pnl) ? (op.pnl >= 0 ? "+" : "") + op.pnl.toFixed(1) + "%" : "–"})`)
      : (lastTrade ? `Flat — last exit ${lastTrade.t1} (${lastTrade.pnl >= 0 ? "+" : ""}${lastTrade.pnl.toFixed(1)}%)` : "Flat — never signalled");
    // an early (mid-week) signal that no longer holds: say so, instead of "never signalled"
    const faded = !!(last && last.src === "day" && last.latest !== today && !b.inTradeAfter);
    const chg = last && fin(last.px) && last.px > 0 ? (close / last.px - 1) * 100 : null;
    const stateText = faded ? `✖ Signal of ${last.first} at ₹${r2(last.px)} faded (${chg >= 0 ? "+" : ""}${chg.toFixed(1)}% since) — not a position` : posState;
    const gN = ["EMA13>26", "Cl>EMA13", "EMA rising", "13w breakout", "VPCI", "13w return", ">40w SMA"];
    const mc = x.mc;
    rows.push({
      symbol: sym, "Company Name": x.n || "", "Market Cap": fin(mc) ? Math.round(mc) : null, close: r2(close),
      status: statusOf(b, inBefore),
      a_grade: last ? !!last.a : null,
      signal_date: last ? last.first : null,
      days_since_buy: last ? sess(last.first) : null,
      weeks_since_buy: last ? weeksAgo(last.first) : null,
      signal_today: !!(last && last.latest === today),
      signal_type: last ? (last.a ? "A" : "Normal") : null,
      signal_source: last ? (last.src === "day" ? "daily check" : "weekly close") : null,
      signal_days: last ? last.days : null,
      signal_price: last ? r2(last.px) : null,
      gate_count: b.gc, g1: b.g[0], g2: b.g[1], g3: b.g[2], g4: b.g[3], g5: b.g[4], g6: b.g[5], g7: b.g[6],
      tier1_pass: b.t1, quality_pass: b.q, not_extended: b.ext, is_extended: b.isEx,
      missed_gates: gN.filter((_, i) => !b.g[i]).join(", "),
      vpci: r2(b.vpci, 4), vpci_signal: r2(b.vcis, 4), rs_return: r2(b.ret * 100, 1), pct_from_52w: r2(b.p52, 1),
      ema_fast: r2(b.ef), ema_slow: r2(b.es), sma40: r2(b.s40), atr: r2(atr), atr_pct: r2(b.atrp, 2), pos_52w: r2(b.pos, 1),
      close_in_range: r2(b.cls * 100, 0), a_grade_today: !!b.gA,
      trail_stop: r2(trail), init_sl: r2(isl), risk_pct: r2((close - isl) / close * 100, 1),
      vol_ratio: r2(b.vx, 2), limit_entry: r2(b.lim), candle_type: b.cLb, scenario: b.scn,
      in_open_position: !!b.inTradeAfter, position_state: stateText, since_signal_pct: r2(chg, 1),
      entry_date: op ? op.t0 : null, entry_price: op ? r2(op.entry) : null, open_pnl_pct: op ? r2(op.pnl, 1) : null,
      last_exit_date: lastTrade ? lastTrade.t1 : null,
      closed_trades: res.trades.length,
      week_ending: b.t, asof: today,
      Sector: x.sec || "", Industry: x.ind || ""
    });
  }
  const cols = rows.length ? Object.keys(rows[0]) : [];
  const out = {
    engine: "VPCI Investor v3.1 — Audited (docs/vpci31.js)", opt, asof, replay_sessions: REPLAY,
    scan_time: new Date(Date.now() + 5.5 * 36e5).toISOString().slice(0, 16).replace("T", " ") + " IST",
    seconds: Math.round((Date.now() - t0) / 1000), total: rows.length, skipped, hold,
    check: { replay_vs_full: checks.full_vs_replay, mismatch: checks.mismatch.length },
    results: { columns: cols, rows: rows.map(r => cols.map(c => r[c])) }
  };
  fs.writeFileSync(OUT, JSON.stringify(out));
  const n = k => rows.filter(k).length;
  console.log(`vpci2: ${rows.length} stocks (skipped: ${skipped.young} under ${MIN_WEEKS} weeks, ${skipped.stale} no bar on the last day), ` +
    `signal today ${n(r => r.signal_today)} (A ${n(r => r.signal_today && r.a_grade)}), signal in the last 5 sessions ` +
    `${n(r => r.days_since_buy != null && r.days_since_buy <= 4)}, today's replay = full run for ${checks.full_vs_replay - checks.mismatch.length}/` +
    `${checks.full_vs_replay}; finished signal weeks ${hold.weeks}, still a BUY at the weekly close ${hold.at_close}, ` +
    `seen early ${hold.early} (kept ${hold.early_kept}, faded ${hold.faded}), ${out.seconds}s`);
  if (checks.mismatch.length) { console.error("vpci2: replay mismatch for " + checks.mismatch.slice(0, 20).join(", ")); process.exitCode = 1 }
}

main();
