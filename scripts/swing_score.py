"""Trade Edge swing score (0-9) for every stock in the liquid universe, from the same cached
price history compute.py already loaded — no extra per-stock network calls.

This is the identical scoring formula used by the trade-edge-report skill's engine.measure():
RS (PKCSCREEN scale), distance from the 52-week high, 5-day tightness in ATR units, quiet
volume, and the 150/200-day uptrend template (same template compute.py already computes as
"tt"). Keeping this in lockstep with engine.py is deliberate — read evidence.md there before
changing any threshold.

Writes docs/data/swing.json: {asof, rows: [{s, n, score, rs, off_high, atr_pct, vdry, turnover,
t7, close}, ...]}, liquid universe only, one row per stock (all scores, not just high ones —
the Swing sub-tab filters client-side so the user can move the cutoff without a re-run).

Run after compute.py, from the same process' DataFrames when imported, or standalone via main().
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "data"


def true_range(H, L, C):
    prev_c = C.shift(1)
    a = H - L
    b = (H - prev_c).abs()
    c = (L - prev_c).abs()
    return pd.concat([a, b, c], axis=1).max(axis=1)


def wilder_atr(tr, n=14):
    """Same recursive definition engine.py uses (seed = first value, then exponential roll)."""
    out = pd.Series(index=tr.index, dtype=float)
    a = tr.iloc[0]
    out.iloc[0] = a
    for i in range(1, len(tr)):
        x = tr.iloc[i]
        if pd.isna(x):
            out.iloc[i] = a
            continue
        a = a + (x - a) / n
        out.iloc[i] = a
    return out


def score_universe(U, H, L, C, V, rs_now, tt_all, med_to):
    """U: liquid symbols. H, L, C, V: wide DataFrames (all stocks, enough history). rs_now: Series
    of RS (1-99) indexed like U. tt_all: Series of bool (trend template) indexed like U. med_to:
    median turnover (Rs crore), indexed like U. Returns list of row dicts, one per symbol in U with
    >= 260 bars of history (same floor engine.py enforces)."""
    rows = []
    for s in U:
        c, h, l, v = C[s], H[s], L[s], V[s]
        n = c.notna().sum()
        if n < 260:
            continue
        tr = true_range(h, l, c)
        atr = wilder_atr(tr.dropna())
        if atr.empty or atr.iloc[-1] <= 0:
            continue
        a = atr.iloc[-1]
        close = c.iloc[-1]
        hi252 = h.iloc[-252:].max()
        off = 100 * (close / hi252 - 1)
        t5 = (h.iloc[-5:].max() - l.iloc[-5:].min()) / a
        v50 = v.iloc[-51:-1].mean()
        vdry = (v.iloc[-5:].mean() / v50) if v50 else None
        rs = rs_now.get(s)
        if rs is None or pd.isna(rs):
            continue
        t7 = bool(tt_all.get(s, False))
        pts = 0
        pts += (1 if rs >= 70 else 0) + (1 if rs >= 90 else 0)
        pts += 2 if -10 <= off <= -2 else (1 if off >= -15 else 0)
        pts += (1 if t5 < 2.5 else 0) + (1 if t5 < 1.75 else 0)
        if vdry is not None:
            pts += (1 if vdry < 0.9 else 0) + (1 if vdry < 0.55 else 0)
        pts += 1 if t7 else 0
        rows.append({
            "s": s,
            "score": int(pts),
            "rs": int(rs),
            "off_high": round(float(off), 1),
            "atr_pct": round(float(100 * a / close), 1),
            "t5": round(float(t5), 2),
            "vdry": None if vdry is None else round(float(vdry), 2),
            "to": round(float(med_to.get(s)), 1) if med_to.get(s) is not None and pd.notna(med_to.get(s)) else None,
            "t7": t7,
            "px": round(float(close), 2),
        })
    return rows


def main(ctx=None):
    """ctx: optional dict handed in by compute.py with the DataFrames already in memory
    ({U, H, L, C, V, rs_now, tt_all, med_to, stocks, last}). Standalone (no ctx): re-derive the same
    universe from cache/prices.csv.gz the way compute.py does, so this can also be run on its own."""
    OUT.mkdir(parents=True, exist_ok=True)
    if ctx is None:
        import compute as CP
        W, u = CP.load()
        bench = CP.S["benchmark"]
        stocks = u[u.kind == "stock"].set_index("symbol")
        syms = [s for s in stocks.index if s in W["close"].columns]
        C = W["close"][syms].ffill(limit=3)
        H, L, V = W["high"][syms], W["low"][syms], W["volume"][syms].fillna(0)
        raw_close = W["close"][syms]
        bars = raw_close.notna().sum()
        turnover = (raw_close * V / 1e7)
        med_to = turnover.iloc[-50:].median()
        traded_recently = raw_close.iloc[-3:].notna().any()
        keep = (C.iloc[-1] >= CP.S["min_price"]) & (med_to >= CP.S["min_median_turnover_cr"]) \
            & (bars >= CP.S["min_bars"]) & traded_recently
        U = [s for s in syms if keep.get(s, False)]
        rs_all = CP.rank_vs(CP.rs_score(C[U]), U)
        sma = {n: C.rolling(n, min_periods=n).mean() for n in (50, 150, 200)}
        hi52 = H[U].rolling(252, min_periods=60).max()
        lo52 = L[U].rolling(252, min_periods=60).min()
        c_last = C[U].iloc[-1]
        sma200_up = sma[200][U].iloc[-1] > sma[200][U].iloc[-22]
        tt_all = ((c_last > sma[150][U].iloc[-1]) & (c_last > sma[200][U].iloc[-1])
                  & (sma[150][U].iloc[-1] > sma[200][U].iloc[-1]) & sma200_up
                  & (sma[50][U].iloc[-1] > sma[150][U].iloc[-1]) & (sma[50][U].iloc[-1] > sma[200][U].iloc[-1])
                  & (c_last > sma[50][U].iloc[-1]) & (c_last >= 1.3 * lo52.iloc[-1]) & (c_last >= 0.75 * hi52.iloc[-1]))
        last = C.index[-1]
        name_map = stocks["name"].to_dict()
        rows = score_universe(U, H, L, C, V, rs_all, tt_all, med_to)
    else:
        U, H, L, C, V = ctx["U"], ctx["H"], ctx["L"], ctx["C"], ctx["V"]
        rs_now, tt_all, med_to = ctx["rs_now"], ctx["tt_all"], ctx["med_to"]
        last, stocks = ctx["last"], ctx["stocks"]
        name_map = stocks["name"].to_dict()
        rows = score_universe(U, H, L, C, V, rs_now, tt_all, med_to)

    for r in rows:
        r["n"] = str(name_map.get(r["s"], r["s"]))[:40]

    rows.sort(key=lambda r: (-r["score"], -r["rs"]))
    out = {"asof": str(last), "rows": rows}
    if ctx is None:
        (OUT / "swing.json").write_text(json.dumps(out, separators=(",", ":"), allow_nan=False))
    hi = sum(1 for r in rows if r["score"] >= 5)
    print(f"swing_score: {len(rows)} scored, {hi} score 5+ -> docs/data/swing.json")
    return out


if __name__ == "__main__":
    main()
