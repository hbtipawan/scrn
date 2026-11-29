/* vpci31.js — "VPCI Investor v3.1 — Audited" (TradingView Pine v6 indicator), ported to JavaScript.
   Weekly system: 7 entry gates, quality filters, 5 switchable exits, ATR trail, the same dashboard values.
   Bar-for-bar the same logic as the Pine script, in the same order:
     ta.ema / ta.rma start from the simple average of the first n values (as Pine does), ta.atr = rma of the true range,
     ta.vwma = sma(src*volume)/sma(volume), ta.highest(high,n)[1] = highest of the n bars BEFORE this one,
     every comparison with a missing value is false (na in Pine, NaN here).
   Signals appear only on a CLOSED weekly bar (the running week never gets a BUY/EXIT), as with "Signals on closed bar only".
   Difference from TradingView: the site ships ~6 years of weekly bars, so the EMAs start at the first bar shipped and the
   first trade can differ on stocks with a longer history; after the first flat period the two agree.
   Grade A (Nov 2026 deep dive, 2,152 NSE stocks, 2021-26, tuned on 2021-23 and checked on 2024-26): a BUY whose week has
   weekly ATR% <= 6 AND closes in the top 10% of its high-low range. A-grade BUYs won 56% in 2024-26 vs 43-44% for the
   rest (PF 2.3 vs 1.3-1.5). The grade is a label only: it never adds, removes or changes a signal.
   Runs in the browser (window.VPCI31) and in node (module.exports). */
(function (root) {
  "use strict";

  const DEF = {
    emaFast: 13, emaSlow: 26, smaLong: 40, slopeW: 3, brkW: 13, rsW: 13,
    useRelax: false,
    useQ: true, qAtr: 8.0, qPos: 90.0, qVol: 5.0, confirmOnly: true,
    vpciS: 5, vpciL: 20,
    atrLen: 14, trailMult: 3.0, atrSLm: 1.5, extFilt: 3.0, exitEW: 3, vpciNW: 3, minHoldW: 3, swingLB: 8,
    useTrail: true, useVpciEx: true, useEmaEx: false, useSwEx: false, use40wEx: false,
    gradeAtr: 6.0, gradeCls: 0.9
  };

  /* "VPCI Investor v3 — Ultimate" (the version before the audit): no quality filters, signals also on the running week,
     all five exits on (trail, Cl<EMA26 3 wks, VPCI<0 3 wks, swing low 8 wks, Cl<40w SMA - only the last one can be switched off) */
  const V3 = { useQ: false, confirmOnly: false, useTrail: true, useVpciEx: true, useEmaEx: true, useSwEx: true, use40wEx: true };
  const fin = Number.isFinite;
  const nz = v => (fin(v) ? v : NaN);

  function sma(a, n) {
    const o = new Array(a.length).fill(NaN);
    for (let i = n - 1; i < a.length; i++) {
      let s = 0, ok = true;
      for (let j = i - n + 1; j <= i; j++) { if (!fin(a[j])) { ok = false; break } s += a[j] }
      if (ok) o[i] = s / n;
    }
    return o;
  }
  // Pine ta.ema / ta.rma: first value = sma of the first n values, then recursive (na values are skipped until the start)
  function smoothed(a, n, alpha) {
    const o = new Array(a.length).fill(NaN);
    let prev = NaN;
    for (let i = 0; i < a.length; i++) {
      if (!fin(prev)) {
        if (i >= n - 1) { const s = sma(a.slice(i - n + 1, i + 1), n)[n - 1]; if (fin(s)) prev = s }
        o[i] = prev;
      } else {
        const v = a[i];
        prev = fin(v) ? alpha * v + (1 - alpha) * prev : prev;
        o[i] = fin(v) ? prev : NaN;
      }
    }
    return o;
  }
  const ema = (a, n) => smoothed(a, n, 2 / (n + 1));
  const rma = (a, n) => smoothed(a, n, 1 / n);
  function highest(a, n) {
    const o = new Array(a.length).fill(NaN);
    for (let i = n - 1; i < a.length; i++) { let m = -Infinity; for (let j = i - n + 1; j <= i; j++) { if (!fin(a[j])) { m = NaN; break } if (a[j] > m) m = a[j] } o[i] = m }
    return o;
  }
  function lowest(a, n) {
    const o = new Array(a.length).fill(NaN);
    for (let i = n - 1; i < a.length; i++) { let m = Infinity; for (let j = i - n + 1; j <= i; j++) { if (!fin(a[j])) { m = NaN; break } if (a[j] < m) m = a[j] } o[i] = m }
    return o;
  }
  const lag = (a, k) => a.map((_, i) => (i - k >= 0 ? a[i - k] : NaN));
  const vwma = (src, vol, n) => { const sv = sma(src.map((x, i) => x * vol[i]), n), v = sma(vol, n); return sv.map((x, i) => x / v[i]) };

  /* rows: [{t,o,h,l,c,v}] weekly bars, oldest first. lastClosed: is the last bar a finished week?
     returns {bars:[snapshot per bar], events:[...], trades:[...], open:{...}|null, opt} */
  function run(rows, optIn, lastClosed) {
    const p = Object.assign({}, DEF, optIn || {});
    const N = rows.length;
    const C = rows.map(r => nz(r.c)), H = rows.map(r => nz(r.h)), L = rows.map(r => nz(r.l)), O = rows.map(r => nz(r.o)), V = rows.map(r => (fin(r.v) ? r.v : 0));

    const ef = ema(C, p.emaFast), es = ema(C, p.emaSlow), s40 = sma(C, p.smaLong);
    const hiN = lag(highest(H, p.brkW), 1);
    const ret = C.map((c, i) => (i >= p.rsW ? (c - C[i - p.rsW]) / C[i - p.rsW] : NaN));
    const tr = C.map((_, i) => (i === 0 ? H[i] - L[i] : Math.max(H[i] - L[i], Math.abs(H[i] - C[i - 1]), Math.abs(L[i] - C[i - 1]))));
    const atr = rma(tr, p.atrLen);

    const vwL = vwma(C, V, p.vpciL), smL = sma(C, p.vpciL), vwS = vwma(C, V, p.vpciS), smS = sma(C, p.vpciS);
    const vS = sma(V, p.vpciS), vL = sma(V, p.vpciL);
    const vpci = C.map((_, i) => (vwL[i] - smL[i]) * (vwS[i] / smS[i]) * (vS[i] / vL[i]));
    const vcis = vwma(vpci, V, p.vpciS);

    const hi52 = highest(H, 52), lo52 = lowest(L, 52), swingLow = lowest(L, p.swingLB), aVolPrev = lag(vL, 1);

    let bCnt = 0, nCnt = 0;
    let inT = false, held = 0, eP = 0, initSL = 0, trailStop = 0, highWM = 0, isRelaxed = false, tradeA = false;
    const bars = [], events = [], trades = [];
    let cur = null;

    for (let i = 0; i < N; i++) {
      const close = C[i], cr = H[i] - L[i];
      const pctFrom52w = (hi52[i] - close) / hi52[i] * 100;
      const pos52 = hi52[i] > lo52[i] ? (close - lo52[i]) / (hi52[i] - lo52[i]) * 100 : NaN;
      const atrPct = atr[i] / close * 100;
      const volX = V[i] / aVolPrev[i];
      const qA = p.qAtr === 0 || atrPct <= p.qAtr;
      const qP = p.qPos === 0 || pos52 >= p.qPos;
      const qV = p.qVol === 0 || volX <= p.qVol;
      const qPass = !p.useQ || (qA && qP && qV);
      const conf = !p.confirmOnly || i < N - 1 || !!lastClosed;
      const clsPos = cr > 0 ? (close - L[i]) / cr : 1;
      const gA = atrPct <= p.gradeAtr && clsPos >= p.gradeCls;

      const g1 = ef[i] > es[i];
      const g2 = close > ef[i];
      const g3 = i >= p.slopeW && ef[i] > ef[i - p.slopeW];
      const g4 = close > hiN[i];
      const g5 = vpci[i] > 0 && vpci[i] > vcis[i] && i >= 1 && vpci[i] > vpci[i - 1];
      const g6 = ret[i] > 0;
      const g7 = close > s40[i] && ef[i] > s40[i];

      const notExtended = p.extFilt === 0 ? true : cr <= p.extFilt * atr[i];
      const limitEntry = (i >= 1 ? C[i - 1] : NaN) + 0.5 * atr[i];
      const isExtended = !notExtended && p.extFilt > 0;
      const gateCount = [g1, g2, g3, g4, g5, g6, g7].filter(Boolean).length;
      const tier1Pass = g4 && g5 && g7;
      const all7 = g1 && g2 && g3 && g4 && g5 && g6 && g7;
      const fullEntry = all7 && notExtended && qPass;
      const relaxEntry = p.useRelax && gateCount >= 6 && tier1Pass && notExtended && qPass && !fullEntry;
      const ent = fullEntry || relaxEntry;

      bCnt = close < es[i] ? bCnt + 1 : 0;
      nCnt = vpci[i] < 0 ? nCnt + 1 : 0;
      const emaEx = p.useEmaEx && bCnt >= p.exitEW;
      const vpciEx = p.useVpciEx && nCnt >= p.vpciNW && vpci[i] < vcis[i];
      const sma40Ex = p.use40wEx && close < s40[i];
      const swingEx = p.useSwEx && i >= 1 && close < swingLow[i - 1];
      const structEx = emaEx || vpciEx || sma40Ex || swingEx;

      if (inT) {
        held += 1;
        if (close > highWM) highWM = close;
        const nT = highWM - p.trailMult * atr[i];
        if (nT > trailStop) trailStop = nT;
      }
      const trailHit = p.useTrail && inT && close < trailStop && held >= p.minHoldW;
      const stHit = inT && structEx && held >= p.minHoldW;
      const fEntry = ent && !inT && conf;
      const fExit = (trailHit || stHit) && conf;
      const isTrailExit = trailHit && !stHit;
      const gatesExt = all7 && qPass && isExtended && !inT && conf;

      const exitPnl = fExit && eP > 0 ? (close - eP) / eP * 100 : 0;
      const exitHeld = fExit ? held : 0;
      const exitEP = eP;
      const tradeAPrev = tradeA;
      const snap = { inT, held, pnl: inT ? (close - eP) / eP * 100 : 0, tr: trailStop, isl: initSL, hwm: highWM, rlx: isRelaxed };

      if (fEntry) {
        inT = true; held = 0; eP = close;
        initSL = close - p.atrSLm * atr[i];
        trailStop = close - p.trailMult * atr[i];
        highWM = close;
        isRelaxed = relaxEntry && !fullEntry;
        Object.assign(snap, { inT: true, held: 0, pnl: 0, tr: trailStop, isl: initSL, hwm: highWM, rlx: isRelaxed });
        events.push({ i, t: rows[i].t, type: "buy", price: close, trail: trailStop, ref: initSL, relaxed: isRelaxed, gates: gateCount, gradeA: gA });
        cur = { i0: i, t0: rows[i].t, entry: close, relaxed: isRelaxed, gradeA: gA };
        tradeA = gA;
      }
      if (fExit) {
        const why = [];
        if (trailHit) why.push("Trail");
        if (vpciEx) why.push("VPCI<0");
        if (emaEx) why.push("Cl<EMA26");
        if (sma40Ex) why.push("Cl<40w");
        if (swingEx) why.push("Swing low");
        // v3 (Ultimate) names one cause, in this order
        const why3 = isTrailExit ? "Trail Stop" : emaEx ? "Cl<EMA26" : vpciEx ? "VPCI<0" : sma40Ex ? "Cl<40wSMA" : swingEx ? "Swing Low" : "Struct";
        events.push({ i, t: rows[i].t, type: "exit", price: close, pnl: exitPnl, held: exitHeld, why, why3, trailExit: isTrailExit, entry: exitEP });
        if (cur) trades.push(Object.assign(cur, { i1: i, t1: rows[i].t, exit: close, pnl: exitPnl, held: exitHeld, why }));
        cur = null;
        inT = false; held = 0; eP = 0; initSL = 0; trailStop = 0; highWM = 0; isRelaxed = false; tradeA = false;
      }
      if (gatesExt) events.push({ i, t: rows[i].t, type: "ext", price: close, limit: limitEntry });

      const hVol = V[i] > vL[i], upB = close > O[i];
      const pU = i >= 1 && close > C[i - 1], vU = i >= 1 && vpci[i] > vpci[i - 1];
      bars.push({
        t: rows[i].t, cl: close, ef: ef[i], es: es[i], s40: s40[i], vpci: vpci[i], vcis: vcis[i], ret: ret[i], hiN: hiN[i], atr: atr[i], cr,
        p52: pctFrom52w, sw: i >= 1 ? swingLow[i - 1] : NaN, swNow: swingLow[i], lim: limitEntry,
        g: [g1, g2, g3, g4, g5, g6, g7], ext: notExtended, isEx: isExtended, gc: gateCount, t1: tier1Pass,
        qA, qP, qV, q: qPass, cls: clsPos, gA, tA: snap.inT && (fEntry ? gA : tradeAPrev), atrp: atrPct, pos: pos52, vx: volX,
        scn: pU && vU ? "Bull Confirm" : pU && !vU ? "Bear Contradict" : !pU && vU ? "Bull Contradict" : "Bear Confirm",
        scnK: pU && vU ? "up" : !pU && vU ? "warn" : "down",
        cLb: hVol && upB ? "Strong Demand" : hVol && !upB ? "Strong Supply" : !hVol && upB ? "Waning Demand" : "Drying Supply",
        vh: [0, 1, 2, 3, 4].map(k => (i - k >= 0 ? vpci[i - k] : NaN)),
        inT: snap.inT, held: snap.held, pnl: snap.pnl, tr: snap.tr, isl: snap.isl, hwm: snap.hwm, rlx: snap.rlx,
        inTradeAfter: inT, trailAfter: inT ? trailStop : NaN, refAfter: inT ? initSL : NaN,
        conf, buy: fEntry, exit: fExit
      });
    }
    const open = cur ? Object.assign(cur, { last: C[N - 1], pnl: (C[N - 1] - cur.entry) / cur.entry * 100, held }) : null;
    return { bars, events, trades, open, opt: p };
  }

  /* the dashboard's VPCI 5-week read-out (same rules as the Pine table) */
  function vpciTrend(vh) {
    const [v0, v1, v2, v3, v4] = vh;
    const up = (v0 > v1) + (v1 > v2) + (v2 > v3) + (v3 > v4);
    const arr = (v4 < v3 ? "↑" : "↓") + (v3 < v2 ? "↑" : "↓") + (v2 < v1 ? "↑" : "↓") + (v1 < v0 ? "↑" : "↓");
    const s1 = v0 - v1, s2 = v1 - v2, aU = s1 > 0 && s2 > 0 && s1 > s2, aD = s1 < 0 && s2 < 0 && s1 < s2;
    return { up, arr, label: up >= 3 ? "▲▲ Rising" : up === 2 ? "▲ Mixed Up" : up === 1 ? "▼ Mixed Dn" : "▼▼ Falling", k: up >= 3 ? "up" : up === 2 ? "warn" : up === 1 ? "orange" : "down", acc: aU ? "⚡ Accel ↑" : aD ? "⚡ Accel ↓" : "" };
  }

  function stats(res, onlyA) {
    const T = onlyA === undefined ? res.trades : res.trades.filter(t => !!t.gradeA === onlyA), n = T.length;
    if (!n) return { n: 0 };
    const w = T.filter(t => t.pnl > 0).length, avg = T.reduce((s, t) => s + t.pnl, 0) / n;
    const gp = T.filter(t => t.pnl > 0).reduce((s, t) => s + t.pnl, 0), gl = -T.filter(t => t.pnl <= 0).reduce((s, t) => s + t.pnl, 0);
    return { n, win: w / n * 100, avg, pf: gl > 0 ? gp / gl : Infinity, held: T.reduce((s, t) => s + t.held, 0) / n };
  }

  const API = { DEF, V3, run, vpciTrend, stats, _: { sma, ema, rma, highest, lowest, vwma } };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  else root.VPCI31 = API;
})(typeof window !== "undefined" ? window : this);
