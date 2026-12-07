"""Portfolio analysis (update 30): the scores behind Watchlists -> Portfolio analysis. Writes docs/data/pfa.json.

For every stock that traded in the last 3 sessions (the rows of stocks.json) two scores, 0-100, worked out exactly as
they were tested (config/portfolio_evidence.json, README "Update 30"):

  Technical score T = 30% RS rating (IBD-style 3-12 months, the site's RS column, a percentile already)
                    + 30% closeness to the 52-week high (percentile of close / 52-week high among liquid stocks)
                    + 20% industry strength (median 6-month return of the industry's liquid stocks, percentile among
                          industries with 3+ of them; 50 when the stock has no industry)
                    + 20% trend: Stage 2 with close > EMA 21 > EMA 50 > EMA 200 = 1, other Stage 2 = 0.75,
                          Stage 1 or 3 above the 200-day EMA = 0.5, other Stage 1 or 3 = 0.35, Stage 4 = 0
        20 years of NSE prices (2007-2026, every 10th session, liquid stocks): T 80+ beat the average stock by +4.5%
        (2007-18) and +4.7% (2019-26) over the next 6 months; T under 20 trailed by -3.4% and -4.8%.

  Fundamental score F = 50% Fund rating (the site's, growth 70% + quality 30%)
                      + 30% revenue growth over the last 4 quarters (percentile; latest quarter's year-on-year when
                            4 quarters are not yet comparable)
                      + 20% operating-margin change on the year (percentile)
        missing parts are left out and the rest re-weighted; no score when less than half of it can be measured.
        Point-in-time test May 2025 - Aug 2026 (results used only after their filing date).

Percentiles are among the liquid universe; stocks outside it are placed where they would fall among them.
Also shipped per stock, for the engine's notes and levels: EMA 21/50/200 position, the 30-week average, the 50- and
200-day averages and their slope, 52-week high, 3-week gain, up days in the last 8, 1-year return, up/down volume
ratio over 50 sessions, a heavy-volume close below the 50-day in the last 5 sessions, ATR %.
"""
import numpy as np
import pandas as pd

W_T = {"rs": 30, "hi": 30, "ind": 20, "tr": 20}
W_F = {"fr": 50, "rg": 30, "mg": 20}


def ema_seeded(a, n):
    """the chart's EMA: the first value is the simple average of the first n closes (columns of a 2-D array)"""
    out = np.full(a.shape, np.nan)
    k = 2.0 / (n + 1)
    for j in range(a.shape[1]):
        x = a[:, j]
        ok = np.flatnonzero(np.isfinite(x))
        if len(ok) < n:
            continue
        s0 = ok[0]
        xs = pd.Series(x[s0:]).ffill().to_numpy()
        e = xs[:n].mean()
        out[s0 + n - 1, j] = e
        for i in range(n, len(xs)):
            e += k * (xs[i] - e)
            out[s0 + i, j] = e
    return out


def pct_vs(v, ref):
    """percentile (0-1) of each value in v among the reference values (ties share the middle)"""
    r = np.sort(np.asarray(ref, float)[np.isfinite(ref)])
    out = np.full(len(v), np.nan)
    if not len(r):
        return out
    v = np.asarray(v, float)
    ok = np.isfinite(v)
    lo, hi = np.searchsorted(r, v[ok], "left"), np.searchsorted(r, v[ok], "right")
    out[ok] = (lo + hi) / 2 / len(r)
    return out


def rd(x, nd=1):
    if x is None or not np.isfinite(x):
        return None
    return round(float(x), nd)


def build(PFULL, rows, last):
    syms = [r["s"] for r in rows]
    liq = np.array([r.get("lq") != 0 for r in rows])
    P = PFULL[PFULL.symbol.isin(set(syms)) & (PFULL.date <= last)]
    cal = sorted(P.date.unique())[-760:]
    P = P[P.date.isin(set(cal))]
    piv = {f: P.pivot_table(index="date", columns="symbol", values=f, aggfunc="last").reindex(index=cal, columns=syms)
           for f in ("high", "low", "close", "volume")}
    C = piv["close"].ffill(limit=25)
    H, L, V = piv["high"], piv["low"], piv["volume"].fillna(0)
    c = C.to_numpy(float)
    e21, e50, e200 = (ema_seeded(c, n)[-1] for n in (21, 50, 200))
    s50 = C.rolling(50, min_periods=50).mean().to_numpy()
    s200 = C.rolling(200, min_periods=200).mean().to_numpy()
    wk = pd.to_datetime(pd.Series(cal))
    wkey = (wk - pd.to_timedelta(wk.dt.weekday, unit="D")).dt.strftime("%Y-%m-%d").to_numpy()
    wc = C.groupby(wkey).last()                                       # weekly closes (this week so far is the last)
    ma30w = wc.rolling(30, min_periods=30).mean().iloc[-1].to_numpy()
    hi52 = H.rolling(252, min_periods=60).max().iloc[-1].to_numpy()
    prevc = C.shift(1)
    tr = np.maximum(H - L, np.maximum((H - prevc).abs(), (L - prevc).abs()))
    atr = tr.rolling(14, min_periods=10).mean().iloc[-1].to_numpy()
    ch = C.diff().to_numpy()
    vv = V.to_numpy(float)
    upv = np.nansum(np.where(ch[-50:] > 0, vv[-50:], 0), axis=0)
    dnv = np.nansum(np.where(ch[-50:] < 0, vv[-50:], 0), axis=0)
    up8 = np.nansum(ch[-8:] > 0, axis=0)
    va50 = V.rolling(50, min_periods=40).mean().to_numpy()
    vbrk = np.zeros(len(syms), bool)
    for k in range(5):
        t = len(cal) - 1 - k
        vbrk |= (c[t] < s50[t]) & (c[t - 1] >= s50[t - 1]) & (vv[t] >= 1.5 * va50[t])
    ret = lambda n: c[-1] / c[-1 - n] - 1 if len(c) > n else np.full(len(syms), np.nan)
    r15, r126, r252 = ret(15) * 100, ret(126) * 100, ret(252) * 100
    s200up = s200[-1] > s200[-21]
    close = c[-1]

    # technical score parts
    h52r = close / hi52
    p_hi = pct_vs(h52r, h52r[liq])
    ind = np.array([r.get("ind") or "" for r in rows])
    df = pd.DataFrame({"ind": ind[liq], "r": r126[liq]})
    g = df[(df.ind != "") & df.r.notna()].groupby("ind").r.agg(["median", "size"])
    g = g[g["size"] >= 3]
    gp = dict(zip(g.index, pct_vs(g["median"].to_numpy(), g["median"].to_numpy())))
    p_ind = np.array([gp.get(x, 0.5) for x in ind])
    st = np.array([r.get("st") or 0 for r in rows])
    ea = (close > e21) & (e21 > e50) & (e50 > e200)
    a200 = close > e200
    trd = np.select([(st == 2) & ea, st == 2, np.isin(st, [1, 3]) & a200, np.isin(st, [1, 3]), st == 4], [1, .75, .5, .35, 0], np.nan)
    rs = np.array([r.get("rs") if r.get("rs") is not None else np.nan for r in rows], float) / 100
    parts_t = {"rs": rs, "hi": p_hi, "ind": p_ind, "tr": trd}
    num, den = 0, 0
    for k, w in W_T.items():
        v = parts_t[k]
        num = num + np.where(np.isfinite(v), v, 0) * w
        den = den + np.isfinite(v) * w
    T = np.where(den >= 70, num / np.where(den > 0, den, 1) * 100, np.nan)

    # fundamental score parts
    def col(k):
        return np.array([r.get(k) if r.get(k) is not None else np.nan for r in rows], float)
    fr = col("fr") / 100
    rg = col("rev_ttm_g")
    rg = np.where(np.isfinite(rg), rg, np.nan)
    rgy = col("rev_yoy")
    p_rg = pct_vs(rg, rg[liq])
    p_rgy = pct_vs(rgy, rgy[liq])
    p_rg = np.where(np.isfinite(p_rg), p_rg, p_rgy)
    om = col("opm_chg")
    p_mg = pct_vs(om, om[liq])
    parts_f = {"fr": fr, "rg": p_rg, "mg": p_mg}
    num, den = 0, 0
    for k, w in W_F.items():
        v = parts_f[k]
        num = num + np.where(np.isfinite(v), v, 0) * w
        den = den + np.isfinite(v) * w
    Fs = np.where(den >= 50, num / np.where(den > 0, den, 1) * 100, np.nan)

    out = {}
    for j, s in enumerate(syms):
        if not np.isfinite(close[j]):
            continue
        out[s] = {
            "t": rd(T[j], 0), "f": rd(Fs[j], 0),
            "tp": [rd(parts_t[k][j] * 100, 0) if np.isfinite(parts_t[k][j]) else None for k in W_T],
            "fp": [rd(parts_f[k][j] * 100, 0) if np.isfinite(parts_f[k][j]) else None for k in W_F],
            "ea": int(bool(ea[j])), "e21": rd(e21[j], 2), "e50": rd(e50[j], 2), "e200": rd(e200[j], 2),
            "s50": rd(s50[-1, j], 2), "s200": rd(s200[-1, j], 2), "s200up": int(bool(s200up[j])) if np.isfinite(s200[-21, j]) else None,
            "w30": rd(ma30w[j], 2), "hi52": rd(hi52[j], 2), "atr": rd(atr[j] / close[j] * 100, 1),
            "r15": rd(r15[j]), "up8": int(up8[j]), "r252": rd(r252[j]), "ud": rd(upv[j] / dnv[j], 2) if dnv[j] > 0 else None,
            "vb": int(bool(vbrk[j])), "ip": rd(p_ind[j] * 100, 0) if ind[j] in gp else None}
    print(f"portfolio scores: {len(out)} stocks, T for {int(np.isfinite(T).sum())}, F for {int(np.isfinite(Fs).sum())}")
    return {"asof": last, "w_t": W_T, "w_f": W_F, "s": out}
