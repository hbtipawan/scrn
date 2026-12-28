"""EMA cross data for the Scanners tab's "EMA cross" ready-made list (update 24). Writes docs/data/emax.json.

For every liquid stock and every pair of EMA lengths below (fast < slow), the most recent session on which the fast EMA
crossed the slow one, and the direction:

  cross up   on session i:  fast > slow on i, and fast <= slow on the session before
  cross down on session i:  fast <= slow on i, and fast > slow on the session before

Sessions are the stock's own daily bars. The EMAs are worked out over the whole price download (since 2020, or since
listing) with the same definition as the site's charts (stock_charts.py): the first value is the simple average of the
first n closes, then e = e_prev + 2/(n+1) * (close - e_prev). So the EMA here equals the EMA on the stock's chart.

emax.json:
  n      the EMA lengths
  pairs  [[fast, slow], ...]
  s      {symbol: [v, ...]} one value per pair: (sessions ago + 1), positive for a cross up, negative for a cross down,
         null when the two EMAs have never crossed (or the stock is too new for the slow EMA)
  e      {symbol: [ema, ...]} today's value of each EMA (null when the stock is too new for it)
  c      {symbol: close}
"""
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

LENS = (5, 8, 9, 10, 13, 20, 21, 26, 34, 50, 100, 150, 200)
PAIRS = [(a, b) for a, b in combinations(LENS, 2)]


def ema_full(c, n):
    """EMA of the closes c (numpy array, oldest first); NaN until n closes exist"""
    out = np.full(len(c), np.nan)
    if len(c) < n:
        return out
    seed = float(np.mean(c[:n]))
    tail = pd.Series(np.concatenate([[seed], c[n:]]))
    out[n - 1:] = tail.ewm(alpha=2.0 / (n + 1), adjust=False).mean().to_numpy()
    return out


def last_cross(f, s):
    """(sessions ago, +1 up / -1 down) of the last cross of f over s, or None"""
    ok = np.isfinite(f) & np.isfinite(s)
    above = f > s
    both = ok[1:] & ok[:-1]
    up = both & above[1:] & ~above[:-1]
    dn = both & ~above[1:] & above[:-1]
    idx = np.nonzero(up | dn)[0]
    if not len(idx):
        return None
    i = int(idx[-1]) + 1                     # the session on which it crossed
    return len(f) - 1 - i, (1 if up[i - 1] else -1)


def rd(v):
    if v is None or not np.isfinite(v):
        return None
    return round(float(v), 1 if v >= 100 else 2)


def build(PFULL, symbols, last, out_file):
    want = set(symbols)
    P = PFULL[PFULL.symbol.isin(want)][["symbol", "date", "open", "high", "low", "close"]]
    P = P[P.date <= last].sort_values(["symbol", "date"])
    S, E, R, Cl = {}, {}, {}, {}
    for sym, g in P.groupby("symbol", sort=True):
        # the same bars as the stock's chart (stock_charts.py)
        d = g.dropna(subset=["open", "high", "low", "close"])
        d = d[(d.close > 0) & (d.low > 0) & (d.high >= d.low)].drop_duplicates("date")
        if len(d) < 2:
            continue
        c = d.close.to_numpy(dtype=float)
        em = {n: ema_full(c, n) for n in LENS}
        row = []
        for a, b in PAIRS:
            x = last_cross(em[a], em[b])
            row.append(None if x is None else (x[0] + 1) * x[1])
        S[sym] = row
        E[sym] = [rd(em[n][-1]) for n in LENS]
        # update 52: one bit per length - did that EMA rise today? The Screener's stack filters need it, and a
        # 13-bit number per stock is far cheaper than sending yesterday's values as well.
        R[sym] = sum(1 << i for i, n in enumerate(LENS)
                     if len(em[n]) > 1 and np.isfinite(em[n][-1]) and np.isfinite(em[n][-2]) and em[n][-1] > em[n][-2])
        Cl[sym] = rd(c[-1])
    out = {"asof": last, "n": list(LENS), "pairs": [list(p) for p in PAIRS], "s": S, "e": E, "r": R, "c": Cl}
    Path(out_file).write_text(json.dumps(out, separators=(",", ":")))
    # self-check on about 25 stocks: a plain loop must give the same last cross (a tie to the last decimal could differ)
    bad = checked = 0
    for sym in list(S)[:: max(1, len(S) // 25)]:
        g = P[P.symbol == sym].dropna(subset=["open", "high", "low", "close"])
        g = g[(g.close > 0) & (g.low > 0) & (g.high >= g.low)].drop_duplicates("date")
        c = g.close.to_numpy(dtype=float)
        le = {n: loop_ema(c, n) for n in LENS}
        for k, (a, b) in enumerate(PAIRS):
            ea, eb = le[a], le[b]
            want_v = None
            for i in range(len(c) - 1, 0, -1):
                if None in (ea[i], eb[i], ea[i - 1], eb[i - 1]):
                    break
                if (ea[i] > eb[i]) != (ea[i - 1] > eb[i - 1]):
                    want_v = (len(c) - 1 - i + 1) * (1 if ea[i] > eb[i] else -1)
                    break
            checked += 1
            if want_v != S[sym][k]:
                bad += 1
                print(f"ema cross check: {sym} EMA {a}/{b} loop {want_v} vs {S[sym][k]}")
    print(f"ema cross: {len(S)} stocks, {len(PAIRS)} pairs, self-check {checked - bad}/{checked} match")
    return {"n": len(S), "lens": list(LENS), "check": [checked - bad, checked]}


def loop_ema(c, n):
    out, e = [None] * len(c), 0.0
    for i, x in enumerate(c):
        if i < n - 1:
            e += x
        elif i == n - 1:
            e = (e + x) / n
            out[i] = e
        else:
            e += 2.0 / (n + 1) * (x - e)
            out[i] = e
    return out
