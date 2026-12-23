"""PKC 15 (the momentum system with a market switch and gold). Writes docs/data/pkc15.json for the "PKC 15" tab.

Everything is worked out from the daily closes, exactly as it was tested on 2005-2026 NSE data with delisted companies
included (config/pkc15_evidence.json holds the result). Nothing here places an order.

THE RULES
  Universe   EQ series, 252 sessions of prices, close Rs 20 or more, median daily turnover (20 sessions) Rs 1 crore or more
  Score      0.5 z(6-month return / 1-year volatility) + 0.5 z(12-month return / 1-year volatility)
             - 0.3 z(log of the median turnover); each z is taken across the universe and limited to -3..+3.
             A stock is ranked only when its close is at least 75% of its highest close of the last 252 sessions.
  Buy        switch ON and an empty slot: the best-ranked stock of the top 40 that closed 0 to 5% BELOW its pivot (the
             highest high of the 50 sessions before today) and on or above its 100-day EMA. Buy at the next open.
  Sell       a close below the 100-day EMA. Sell at the next open. Nothing else sells a holding, except the switch.
  Switch     looked at on the last trading day of the week: equal-weight index of the 500 most-traded stocks against its
             own 125-day average. More than 2% above = ON, more than 2% below = OFF, in between = as it was.
             OFF: sell every share, hold gold (GOLDBEES). ON: sell gold as the 15 slots are filled.

calc() works on plain arrays, so the same code is used by the daily run and by the check against the backtest.
"""
import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CACHE, CFG = ROOT / "cache", ROOT / "config"
N_SLOTS, TOP, PIVOT_N, EMA_N, MA_N, BAND = 15, 40, 50, 100, 125, 0.02
MIN_TO, MIN_PX, MIN_BARS, NEAR_HIGH, BELOW_PIVOT = 1.0, 20.0, 252, 0.75, 0.05


# ------------------------------------------------------------------ building blocks (rows = sessions, columns = stocks)
def ffill(a, limit=10):
    return pd.DataFrame(a).ffill(limit=limit).to_numpy(float)


def ema(a, n):
    """EMA that starts at the first close and is shown after n closes; it starts again after a gap in the prices."""
    out, k = np.full(a.shape, np.nan), 2.0 / (n + 1)
    e, c = np.full(a.shape[1], np.nan), np.zeros(a.shape[1], int)
    for t in range(a.shape[0]):
        v = a[t]
        ok = np.isfinite(v)
        e = np.where(ok, np.where(c > 0, e + k * (v - e), v), np.nan)
        c = np.where(ok, c + 1, 0)
        out[t] = np.where(c >= n, e, np.nan)
    return out


def full(a, w, how):
    """rolling mean / std / max over the last w rows of the last row only; NaN when a value is missing"""
    x = a[-w:]
    if len(x) < w:
        return np.full(a.shape[1], np.nan)
    bad = ~np.isfinite(x).all(0)
    x = np.where(np.isfinite(x), x, 0.0)
    r = x.max(0) if how == "max" else x.std(0, ddof=1) if how == "std" else x.mean(0)
    return np.where(bad, np.nan, r)


def z(x, e):
    v = np.where(e, x, np.nan)
    ok = np.isfinite(v)
    if ok.sum() < 20:
        return np.full(len(x), np.nan)
    return np.clip((v - v[ok].mean()) / v[ok].std(), -3, 3)


def broad_index(C, TO):
    """equal-weight index of the 500 stocks with the highest 60-day median turnover (list of the day before)"""
    CF = ffill(C)
    with np.errstate(all="ignore"):
        r = np.vstack([np.full(C.shape[1], np.nan), CF[1:] / CF[:-1] - 1])
    r = np.clip(np.where(np.isfinite(C), r, np.nan), -0.5, 0.5)
    med = pd.DataFrame(np.nan_to_num(TO)).rolling(60, min_periods=60).median().to_numpy()
    out = np.zeros(len(C))
    for t in range(61, len(C)):
        m = np.where(np.isfinite(r[t]), med[t - 1], -1.0)
        k = min(500, int((m > 0).sum()))
        if k < 100:
            continue
        top = np.argpartition(-m, k - 1)[:k]
        out[t] = r[t][top].mean()
    ix = 1000 * np.cumprod(1 + out)
    ix[:61] = np.nan
    return ix


def week_ends(days, next_day=None):
    """True on the last trading day of each week. For the newest day this needs the date of the next session."""
    d = [date.fromisoformat(x) for x in days]
    wk = [x.isocalendar()[:2] for x in d]
    nxt = (date.fromisoformat(next_day).isocalendar()[:2]) if next_day else None
    return np.array([wk[i] != (wk[i + 1] if i + 1 < len(wk) else nxt) for i in range(len(wk))])


def switch(ix, review):
    """reading (distance from the 125-day average) and ON/OFF state for every session, and the changes"""
    s = pd.Series(ix)
    q = (s / s.rolling(MA_N).mean() - 1).to_numpy()
    state, on, flips = np.full(len(q), np.nan), None, []
    for t in range(len(q)):
        if review[t] and np.isfinite(q[t]):
            new = True if q[t] > BAND else False if q[t] < -BAND else on
            if new is not None and new != on:
                flips.append((t, new))
                on = new
        state[t] = np.nan if on is None else float(on)
    return q, state, flips


def calc(O, H, L, C, V, eq, RAW=None, TO=None):
    """today's ranking and exit lines. eq = True for EQ-series stocks. RAW / TO (Rs crore) default to C and C*V/1e7."""
    CF, HF = ffill(C), ffill(H)
    TO = C * V / 1e7 if TO is None else TO
    raw = (C if RAW is None else RAW)[-1]
    mto = np.median(np.nan_to_num(TO[-20:]), axis=0) if len(TO) >= 20 else np.zeros(C.shape[1])
    bars = np.isfinite(C).sum(0)
    with np.errstate(all="ignore"):
        e = np.isfinite(C[-1]) & (mto >= MIN_TO) & (raw >= MIN_PX) & (bars >= MIN_BARS) & eq
        rets = CF[1:] / CF[:-1] - 1
        vol = full(rets, 252, "std") * np.sqrt(252)
        c = CF[-1]
        r6 = c / CF[-127] - 1 if len(CF) > 126 else np.full(len(c), np.nan)
        r12 = c / CF[-253] - 1 if len(CF) > 252 else np.full(len(c), np.nan)
        sc = 0.5 * z(r6 / vol, e) + 0.5 * z(r12 / vol, e) - 0.3 * z(np.log(np.maximum(mto, 1e-3)), e)
        sc = np.where(c >= NEAR_HIGH * full(CF, 252, "max"), sc, np.nan)
        pv = full(HF[:-1], PIVOT_N, "max")
        E = ema(CF, EMA_N)
        dp = c / pv - 1
        below = CF < E
    rank = np.full(len(c), 0)
    ok = np.flatnonzero(np.isfinite(sc))
    rank[ok[np.argsort(-sc[ok], kind="stable")]] = np.arange(1, len(ok) + 1)
    why = np.where(below[-1] | ~np.isfinite(E[-1]), "ema", np.where(~(dp <= 0), "above", np.where(~(dp > -BELOW_PIVOT), "far", "ok")))
    return dict(c=c, score=sc, rank=rank, pivot=pv, dp=dp, ema=E[-1], below=below, why=why, r6=r6, r12=r12, vol=vol, mto=mto, elig=e)


# ------------------------------------------------------------------ calendar
def holidays():
    f = CFG / "nse" / "holidays.json"
    try:
        return {x["date"] for x in json.loads(f.read_text()).get("trading", [])}
    except (OSError, ValueError):
        return set()


def next_session(d, hol):
    x = date.fromisoformat(d) + timedelta(1)
    while x.weekday() > 4 or x.isoformat() in hol:
        x += timedelta(1)
    return x.isoformat()


def review_after(d, hol):
    """the next session after d that is the last trading day of its week"""
    x = next_session(d, hol)
    while date.fromisoformat(next_session(x, hol)).isocalendar()[:2] == date.fromisoformat(x).isocalendar()[:2]:
        x = next_session(x, hol)
    return x


# ------------------------------------------------------------------ gold
def gold(dates):
    """GOLDBEES closes on the site's dates (cache/gold.csv, written by fetch_prices.py), or None"""
    f = CACHE / "gold.csv"
    if not f.exists():
        return None
    g = pd.read_csv(f, dtype={"date": str}).dropna(subset=["close"]).drop_duplicates("date", keep="last").set_index("date").close.astype(float)
    g = g[g > 0].sort_index()
    g = g[g.index <= dates[-1]]
    if g.empty:
        return None
    s = g.reindex(sorted(set(g.index) | set(dates))).ffill().reindex(dates)
    return {"d": g.index[-1], "px": round(float(g.iloc[-1]), 2), "c": [None if v != v else round(float(v), 2) for v in s]}


# ------------------------------------------------------------------ the file for the website
def _r(v, n=2):
    return None if v is None or not np.isfinite(v) else round(float(v), n)


def build(P, u, rows, last):
    """P: full price history (symbol, date, open, high, low, close, volume); u: universe; rows: the site's stock rows"""
    stocks = u[u.kind == "stock"].drop_duplicates("symbol").set_index("symbol")
    p = P[P.symbol.isin(stocks.index)]
    W = {f: p.pivot_table(index="date", columns="symbol", values=f, aggfunc="last") for f in ("open", "high", "low", "close", "volume")}
    days, syms = list(W["close"].index), list(W["close"].columns)
    if days[-1] != last:
        raise ValueError(f"prices end on {days[-1]}, site shows {last}")
    A = {k: v.to_numpy(float) for k, v in W.items()}
    eq = stocks.series.reindex(syms).eq("EQ").to_numpy()
    R = calc(A["open"], A["high"], A["low"], A["close"], A["volume"], eq)
    hol = holidays()
    nxt = next_session(last, hol)
    rev = week_ends(days, nxt)
    ix = broad_index(A["close"], A["close"] * A["volume"] / 1e7)
    q, state, flips = switch(ix, rev)
    if not np.isfinite(state[-1]):
        raise ValueError("the switch has no reading yet")
    lastrev = int(np.flatnonzero(rev)[-1])
    ma = pd.Series(ix).rolling(MA_N).mean().to_numpy()
    k = 520
    name = {r["s"]: r.get("n") for r in rows}
    order = np.argsort(np.where(R["rank"] > 0, R["rank"], 10 ** 9), kind="stable")
    pool = []
    for i in order[:TOP + 20]:
        if R["rank"][i] <= 0:
            break
        pool.append({"s": syms[i], "n": name.get(syms[i]) or stocks.name.get(syms[i]) or "", "rk": int(R["rank"][i]), "px": _r(R["c"][i]),
                     "pv": _r(R["pivot"][i]), "dp": _r(R["dp"][i] * 100, 1), "em": _r(R["ema"][i]), "de": _r((R["c"][i] / R["ema"][i] - 1) * 100, 1),
                     "r6": _r(R["r6"][i] * 100, 0), "r12": _r(R["r12"][i] * 100, 0), "to": _r(R["mto"][i], 1), "w": str(R["why"][i])})
    # exit lines for every stock that still trades: [close, 100-day EMA, last session it closed below the line]
    lines, on_site = {}, {r["s"] for r in rows}
    B = R["below"] & np.isfinite(A["close"])
    for i, s in enumerate(syms):
        if s not in on_site or not np.isfinite(R["ema"][i]) or not np.isfinite(R["c"][i]):
            continue
        b = np.flatnonzero(B[-260:, i])
        lines[s] = [_r(R["c"][i]), _r(R["ema"][i]), days[-min(260, len(days)):][b[-1]] if len(b) else 0]
    fl = [{"d": days[t], "on": bool(v), "q": _r(q[t] * 100, 1)} for t, v in flips]
    out = {"v": 1, "asof": last, "next": nxt, "slots": N_SLOTS, "top": TOP,
           "sw": {"on": bool(state[-1]), "since": fl[-1]["d"], "since_q": fl[-1]["q"], "q": _r(q[-1] * 100, 1), "today": bool(rev[-1]),
                  "rd": days[lastrev], "rq": _r(q[lastrev] * 100, 1), "nr": review_after(last, hol), "changed": bool(rev[-1] and flips[-1][0] == len(days) - 1),
                  "d": days[-k:], "qs": [_r(v * 100, 1) for v in q[-k:]], "on_s": "".join("1" if v == 1 else "0" for v in state[-k:]), "flips": fl[-12:]},
           "nr": int((R["rank"] > 0).sum()), "ne": int(R["elig"].sum()), "pool": pool, "ln": lines, "gold": gold(days[-260:]), "gd": days[-260:]}
    ev = CFG / "pkc15_evidence.json"
    out["ev"] = json.loads(ev.read_text()) if ev.exists() else None
    json.dumps(out, allow_nan=False)
    print(f"PKC 15: switch {'ON' if out['sw']['on'] else 'OFF'} since {out['sw']['since']} (now {out['sw']['q']:+.1f}%), "
          f"{sum(1 for x in pool if x['rk'] <= TOP and x['w'] == 'ok')} of the top {TOP} are ready to buy, gold {'ok' if out['gold'] else 'missing'}")
    return out
