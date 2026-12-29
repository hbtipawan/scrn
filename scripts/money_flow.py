"""Money flow estimate per stock, for the Rotation tab's flow view.

There is no public feed of who bought what, so this is an ESTIMATE built from traded value and the direction of
the day: for each session, the value traded in a stock counts as money in when the stock closed up and money out
when it closed down. Over a period the two are added up, and the difference is the net. It is the classic
on-balance traded value, in rupees crore:

    value(day)  = close x volume / 1e7                     (Rs crore traded)
    in(period)  = sum of value on up days
    out(period) = sum of value on down days
    net         = in - out

What it does NOT say: who was on each side. A day's volume has a buyer and a seller for every share, so this is
about the direction price took while that money changed hands, not about institutions accumulating. For the real
thing the site already carries quarterly FII/DII/MF holdings per stock; this is the daily-scale companion to it.

Only per-stock numbers are shipped (about 200 KB). The browser adds them up per theme, sector or industry using
the same group lists the rest of the site uses, so a flow total always matches the group the user is looking at.
"""
import numpy as np
import pandas as pd

PERIODS = [("1D", 1), ("1W", 5), ("1M", 21), ("3M", 63)]


def build(PFULL, symbols, last, max_bars=70):
    keep = set(symbols)
    P = PFULL[PFULL.symbol.isin(keep)]
    if P.empty:
        return None
    cal = sorted(P["date"].unique())[-max_bars:]
    P = P[P["date"].isin(cal)]
    cl = P.pivot_table(index="date", columns="symbol", values="close", aggfunc="last").sort_index()
    vo = P.pivot_table(index="date", columns="symbol", values="volume", aggfunc="last").sort_index()
    cl, vo = cl.reindex(cal), vo.reindex(cal)
    val = (cl * vo / 1e7).where(np.isfinite(cl * vo))          # Rs crore traded each day
    chg = cl.diff()
    up = val.where(chg > 0, 0.0)
    dn = val.where(chg < 0, 0.0)
    flat = val.where(chg == 0, 0.0)                            # unchanged days count as neither

    r1 = lambda x: None if x is None or not np.isfinite(x) else (round(float(x), 1) if abs(x) < 1000 else round(float(x)))
    V, T, out_rows = {}, {}, 0
    nets, vals = {}, {}
    for name, n in PERIODS:
        w = slice(-n, None)
        nets[name] = (up.iloc[w].sum(min_count=1) - dn.iloc[w].sum(min_count=1))
        vals[name] = val.iloc[w].sum(min_count=1)
    for s in cl.columns:
        nv = [r1(nets[p][s]) for p, _ in PERIODS]
        tv = [r1(vals[p][s]) for p, _ in PERIODS]
        if all(x is None for x in nv):
            continue
        V[s], T[s] = nv, tv
        out_rows += 1
    mkt = {}
    for i, (name, n) in enumerate(PERIODS):
        w = slice(-n, None)
        mkt[name] = {"in": r1(up.iloc[w].sum().sum()), "out": r1(dn.iloc[w].sum().sum()),
                     "flat": r1(flat.iloc[w].sum().sum()), "val": r1(val.iloc[w].sum().sum()),
                     "sessions": int(min(n, len(cal))),
                     "from": str(cal[max(0, len(cal) - n)]), "to": str(cal[-1])}
    print(f"money flow: {out_rows} stocks, {len(cal)} sessions, 1D net Rs {mkt['1D']['in']}cr in / {mkt['1D']['out']}cr out")
    return {"asof": last, "p": [p for p, _ in PERIODS], "v": V, "t": T, "mkt": mkt, "n": out_rows}
