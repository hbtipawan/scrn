"""Mentors TC setup (update 35): the Scanners tab's ready-made list built from the mentor's own written method
(Chartitude Chronicles, Dec 2024 - Jun 2026, method letter of 11 Apr 2025). Writes the scan and docs/data/mtc.json.

His entry is a TIGHT CONSOLIDATION (TC): the high-to-low range of the last 4 to 7 sessions under 10% of the price
(the longest such window is used; 6% or less = "super tight"), in a stock already in an uptrend and near its highs, on one of these bases:

  long     Long base / one-line setup: a base of 40+ sessions under a top that was reached at least twice (swing highs
           within 3% of it), no deeper than 35%, price now within 8% below the line or up to 3% above it.
  flag     Short base after a sharp move: a rise of 40%+ inside 15 sessions that ended 3-15 sessions ago, the price since
           then held within 15% of the top of the move.
  ftb      Follow-through base: a long-base breakout 10-40 sessions ago, the price still above the old line and now in a
           small base (within 10% of its high since the breakout).
  ipo      IPO base: listed 15-250 sessions ago, no more than 25% below the highest price since listing.
  gap      Gap setup: an unfilled gap-up of 3%+ in the last 40 sessions (the low after the gap never fell back into it).
  shake    21-EMA shakeout: a close below the 21-day EMA in the last 5 sessions, today back above it on volume above
           its 50-day average.

Uptrend gate (all but IPOs): close > EMA 50 > EMA 200, EMA 200 rising over 20 sessions, RS 70+, within 15% of the
52-week high. Liquid universe only (the site's liquidity filter).

The line (TBP, "technical buy point"): the base top for long bases, the high since the breakout for follow-through
bases, the top of the move for flags, the highest price since listing for IPOs, and otherwise the TC high.
Status:  Trigger today = close above the line today (yesterday at or below it) on volume 1.5x its 50-day average;
         Near the line = within 3% below it; Setting up = 3-8% below it; Above the line = closed above it on an earlier day
         and still within 3% above it.
Stop = the TC low (the mentor's exit if the setup fails); Risk % = line to stop.  Results due within 7 days is shown,
because he does not build a position just before results.

Listed: every stock with a base type, the uptrend gate, a TC (tightest 4-7 day range under 10%) and a status.
Ordered by status, then tightness, then RS.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

TYPES = {"long": "Long base (one-line)", "flag": "Flag after a sharp move", "ftb": "Follow-through base",
         "ipo": "IPO base", "gap": "Unfilled gap-up", "shake": "21-EMA shakeout"}
STATUS = ["Trigger today", "Near the line", "Above the line", "Setting up"]


def ema(x, n):
    out = np.full(len(x), np.nan)
    ok = np.flatnonzero(np.isfinite(x))
    if len(ok) < n:
        return out
    s0 = ok[0]
    xs = pd.Series(x[s0:]).ffill().to_numpy()
    e = xs[:n].mean()
    out[s0 + n - 1] = e
    k = 2.0 / (n + 1)
    for i in range(n, len(xs)):
        e += k * (xs[i] - e)
        out[s0 + i] = e
    return out


def swing_highs(h, a, b, w=5):
    """indices i in [a, b) where h[i] is the highest of h[i-w .. i+w] (window clipped to [a, b))"""
    out = []
    for i in range(a, b):
        lo, hi = max(a, i - w), min(b, i + w + 1)
        if h[i] >= h[lo:hi].max():
            out.append(i)
    return out


def detect(o, h, l, c, v, e21, e50, e200, t, rs, young_ok=False, n_listed=None):
    """the setup on session t (arrays oldest first, t = index of the day looked at); None when there is none"""
    if t < 20 or not np.isfinite(c[t]):
        return None
    va50 = np.nanmean(v[max(0, t - 50):t]) if t >= 10 else np.nan
    n_hist = t + 1 if n_listed is None else n_listed
    is_ipo = young_ok and 15 <= n_hist < 250
    types = []
    line = None
    # tight consolidation: the tightest 4-7 day window ending today
    # the longest window of 7, 6, 5 or 4 sessions whose range is under 10% (his "past 4-7 days")
    tcs = [((h[t - k + 1:t + 1].max() - l[t - k + 1:t + 1].min()) / c[t] * 100, k) for k in (7, 6, 5, 4) if t - k + 1 >= 0]
    tc, tck = next((x for x in tcs if x[0] < 10), tcs[-1])
    tc_low = l[t - tck + 1:t + 1].min()
    tc_high = h[t - tck + 1:t].max()                      # the line never includes today's own high
    if is_ipo:
        top = np.nanmax(h[t - n_hist + 1:t + 1])
        if c[t] >= 0.75 * top:
            types.append("ipo")
            line = np.nanmax(h[t - n_hist + 1:t])
    else:
        if not (np.isfinite(e200[t]) and np.isfinite(e200[t - 20]) and c[t] > e50[t] > e200[t] and e200[t] > e200[t - 20]):
            return None
        if not (rs is not None and np.isfinite(rs) and rs >= 70):
            return None
        hi52 = np.nanmax(h[max(0, t - 251):t + 1])
        if c[t] < 0.85 * hi52:
            return None
        # long base / one-line: top of sessions t-250 .. t-5
        a = max(0, t - 250)
        if t - 5 - a >= 40:
            seg = h[a:t - 4]
            j = int(np.nanargmax(seg)) + a
            top = h[j]
            blen = t - j
            depth = 1 - np.nanmin(l[j:t + 1]) / top
            sw = [i for i in swing_highs(h, max(a, j - 120), t - 4) if h[i] >= 0.97 * top]
            if blen >= 40 and depth <= 0.35 and len(sw) >= 2 and 0.92 * top <= c[t] <= 1.03 * top:
                types.append("long")
                line = top
        # follow-through base: a close above a 40+ session top 10-40 sessions ago, still above it, small base now
        if "long" not in types:
            for bo in range(t - 40, t - 9):
                if bo < 60:
                    continue
                prev_top = np.nanmax(h[max(0, bo - 250):bo - 4]) if bo - 4 > max(0, bo - 250) else np.nan
                jj = int(np.nanargmax(h[max(0, bo - 250):bo - 4])) + max(0, bo - 250) if np.isfinite(prev_top) else None
                if jj is None or bo - jj < 40:
                    continue
                if c[bo] > prev_top >= c[bo - 1]:
                    hs = np.nanmax(h[bo:t + 1])
                    if c[t] > prev_top and c[t] >= 0.90 * hs:
                        types.append("ftb")
                        line = np.nanmax(h[bo:t])
                    break
        # flag: a rise of 40%+ within 15 sessions ending 3-15 sessions ago
        for e in range(t - 15, t - 2):
            if e - 15 < 0:
                continue
            base_lo = np.nanmin(l[e - 15:e + 1])
            if base_lo > 0 and h[e] / base_lo - 1 >= 0.40:
                ptop = np.nanmax(h[e:t + 1])
                if np.nanmin(l[e:t + 1]) >= 0.85 * ptop and c[t] >= 0.85 * ptop:
                    types.append("flag")
                    line = line or np.nanmax(h[e:t])
                break
        # unfilled gap-up of 3%+ in the last 40 sessions
        for i in range(max(1, t - 39), t + 1):
            if l[i] > h[i - 1] * 1.03 and np.nanmin(l[i:t + 1]) > h[i - 1]:
                types.append("gap")
                break
        # 21-EMA shakeout
        if np.isfinite(e21[t]) and c[t] > e21[t] and any(c[k] < e21[k] for k in range(t - 5, t)) and np.isfinite(va50) and v[t] > va50:
            types.append("shake")
    if not types:
        return None
    if line is None:
        line = tc_high
    if tc >= 10:
        return None
    dist = (c[t] / line - 1) * 100
    above_prev = c[t - 1] > line
    if c[t] > line and not above_prev and np.isfinite(va50) and v[t] >= 1.5 * va50:
        status = 0
    elif -3 <= dist <= 0 or (c[t] > line and not above_prev):
        status = 1
    elif 0 < dist <= 3:
        status = 2
    elif -8 <= dist < -3:
        status = 3
    else:
        return None
    return {"types": types, "line": float(line), "dist": float(dist), "tc": float(tc), "tck": int(tck),
            "stop": float(tc_low), "risk": float((max(line, c[t]) / tc_low - 1) * 100), "status": status,
            "vol": float(v[t] / va50) if np.isfinite(va50) and va50 > 0 else None}


def build(PFULL, rows, last, out_file):
    R = {r["s"]: r for r in rows}
    want = {s for s, r in R.items() if r.get("lq") != 0}
    P = PFULL[PFULL.symbol.isin(want) & (PFULL.date <= last)]
    lstart = PFULL.date.min()
    hits, metric, det = [], {}, {}
    for s, g in P.groupby("symbol", sort=True):
        g = g.dropna(subset=["open", "high", "low", "close"]).sort_values("date").drop_duplicates("date")
        g = g[(g.close > 0) & (g.low > 0) & (g.high >= g.low)]
        if len(g) < 20 or g.date.iat[-1] != last:
            continue
        o, h, l, c, v = (g[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        v = np.nan_to_num(v)
        listed_late = g.date.iat[0] > lstart and len(g) < 250
        x = detect(o, h, l, c, v, ema(c, 21), ema(c, 50), ema(c, 200), len(c) - 1, R[s].get("rs"),
                   young_ok=listed_late, n_listed=len(g) if listed_late else None)
        if not x:
            continue
        hits.append(s)
        nr = R[s].get("next_results")
        due = None
        if nr:
            dd = (pd.Timestamp(nr) - pd.Timestamp(last)).days
            due = dd if 0 <= dd <= 7 else None
        det[s] = {"t": x["types"], "st": x["status"], "ln": round(x["line"], 2), "d": round(x["dist"], 1),
                  "tc": round(x["tc"], 1), "k": x["tck"], "sl": round(x["stop"], 2), "rk": round(x["risk"], 1),
                  "v": None if x["vol"] is None else round(x["vol"], 1), "due": due}
        metric[s] = round(x["tc"], 1)
    hits.sort(key=lambda s: (det[s]["st"], det[s]["tc"], -(R[s].get("rs") or 0)))
    Path(out_file).write_text(json.dumps({"asof": last, "types": TYPES, "status": STATUS, "s": det}, separators=(",", ":")))
    meta = {"id": "mentor_tc", "name": "Mentors TC setup", "cat": "Ready-made lists",
            "desc": "Tight consolidation (4-7 day range under 10%) in an uptrend near the highs, on a long base (one-line), "
                    "flag, follow-through base, IPO base, unfilled gap-up or 21-EMA shakeout — the mentor's written method. "
                    "Line, stop and risk in the table; the line is drawn on the chart.",
            "metric": "TC range %", "fmt": "num", "sort": "list"}
    from collections import Counter
    cnt = Counter(STATUS[d["st"]] for d in det.values())
    print(f"mentors TC setup: {len(hits)} stocks ({dict(cnt)}); types "
          f"{dict(Counter(t for d in det.values() for t in d['t']))}")
    return meta, hits, metric
