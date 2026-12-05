"""Index fundamentals for the Breadth tab's Valuation section (update 26): five broad NSE indices.

For each index (members from config/indices_broad.csv, today's list):

  growth   quarterly sales and profit growth against the same quarter a year earlier, like for like: only members
           that filed both quarters on the same basis (consolidated or standalone) are counted, and their figures are
           summed before the growth is taken. Sales = revenue from operations; profit = profit from continuing
           operations before exceptional items, after tax (PBT - exceptional items - tax), so a demerger gain, a sold
           business or a one-off write-off does not swing the bar (Tata Motors PV's Rs 76,170 Cr demerger gain in
           Sep 2025 alone would add 23 points to Nifty 500's growth that quarter). Banks and lenders are included (their "sales" is interest income); the
           number of companies counted is shipped with every bar.
  pe       NSE's official index P/E at each month-end since 31 Mar 2021 (the consolidated basis, see indices.py),
           its median, the 3-year average of daily readings, and the range.
  tiles    P/E, P/B and dividend yield (NSE), P/S = members' market cap / their last-4-quarter sales, median member P/E
           (market cap / last-4-quarter reported profit, profitable members), median member EV/EBITDA (non-lenders with positive EBITDA; EV = market cap + debt -
           cash from the latest balance sheet filed; EBITDA = last 4 quarters of PBT - other income - exceptional
           items + finance cost + depreciation), total market cap, and loss-making members.

Input: config/fund_results.csv (fetch_fundamentals.py), config/nse/idx (fetch_nse_daily.py), stocks.json rows.
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config"
IDX = CFG / "nse" / "idx"
BASIS = "2021-03-31"
NAMES = ["Nifty 50", "Nifty 500", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty Microcap 250"]


def fy_label(qe):
    """2026-09-30 -> Q2FY27 (Indian financial year, April to March)"""
    y, m = int(qe[:4]), int(qe[5:7])
    q = {6: 1, 9: 2, 12: 3, 3: 4}[m]
    return f"Q{q}FY{(y + (1 if m >= 4 else 0)) % 100:02d}"


def year_ago(qe):
    return f"{int(qe[:4]) - 1}{qe[4:]}"


def r1(x, nd=1):
    return None if x is None or not np.isfinite(x) else round(float(x), nd)


def members():
    b = pd.read_csv(CFG / "indices_broad.csv", dtype=str)
    return {r["Index"]: str(r["Symbols"]).split() for _, r in b.iterrows() if r["Index"] in NAMES}


def growth(R, syms):
    """[[label, qe, sales %, profit %, companies counted], ...] oldest first"""
    Q = R[R.symbol.isin(syms)]
    out = []
    for qe in sorted(Q.qe.unique()):
        base = year_ago(qe)
        a = Q[Q.qe == qe].set_index("symbol")
        b = Q[Q.qe == base].set_index("symbol")
        both = a.index.intersection(b.index)
        both = [s for s in both if a.at[s, "basis"] == b.at[s, "basis"]]
        if len(both) < 0.5 * len(syms):            # too few companies (early quarters, or a season still filing)
            continue
        a, b = a.loc[both], b.loc[both]
        ok_s = a.rev.notna() & b.rev.notna()
        ok_p = a.p.notna() & b.p.notna()
        s0, s1 = b.rev[ok_s].sum(), a.rev[ok_s].sum()
        p0, p1 = b.p[ok_p].sum(), a.p[ok_p].sum()
        out.append([fy_label(qe), qe, r1((s1 / s0 - 1) * 100) if s0 > 0 else None,
                    r1((p1 / p0 - 1) * 100) if p0 > 0 else None, int(ok_s.sum()), int(ok_p.sum())])
    return out


def ttm(R, syms):
    """per member: last-4-quarter sales, EBITDA, lender flag, latest debt and cash (needs 4 consecutive quarters)"""
    out = {}
    for s, g in R[R.symbol.isin(syms)].sort_values("qe").groupby("symbol"):
        g = g.tail(4)
        if len(g) < 4 or g.basis.nunique() > 1:
            continue
        months = (pd.to_datetime(g.qe.iloc[-1]) - pd.to_datetime(g.qe.iloc[0])).days
        if months > 300:                            # not 4 consecutive quarters
            continue
        ebitda = (g.pbt - g.oi.fillna(0) - g.exc.fillna(0) + g.fin.fillna(0) + g.dep.fillna(0)).sum(min_count=4)
        bs = R[(R.symbol == s)].sort_values("qe")
        debt = bs.borrow.dropna().iloc[-1] if bs.borrow.notna().any() else np.nan
        cash = bs.cash.dropna().iloc[-1] if bs.cash.notna().any() else np.nan
        out[s] = {"rev": g.rev.sum(min_count=4), "ebitda": ebitda, "pat": g.pat_own.where(g.pat_own.notna() & ~((g.pat_own == 0) & (g.pat != 0)), g.pat).sum(min_count=4), "bank": int(g.bank.max()) == 1, "debt": debt, "cash": cash}
    return out


def pe_history(name):
    files = sorted(glob.glob(str(IDX / "*.csv.gz")))
    d = pd.concat(pd.read_csv(f, usecols=["date", "index", "pe", "pb", "dy"]) for f in files if int(Path(f).name[:4]) >= 2021)
    d = d[(d["index"] == name) & (d.date >= BASIS)].dropna(subset=["pe"]).sort_values("date")
    return d


def build(stock_rows):
    R = pd.read_csv(CFG / "fund_results.csv", dtype={"symbol": str, "qe": str, "basis": str})
    for c in ("rev", "pat", "pat_own", "pbt", "oi", "exc", "fin", "dep", "borrow", "cash", "bank", "tax"):
        R[c] = pd.to_numeric(R[c], errors="coerce")
    R["p"] = R.pbt - R.exc.fillna(0) - R.tax     # continuing operations, before exceptional items, after tax
    S = {r["s"]: r for r in stock_rows}
    out = {"names": [], "data": {}, "note": __doc__.split("\n\n")[1].strip()}
    for name, syms in members().items():
        d = pe_history(name)
        if d.empty:
            continue
        d["m"] = d.date.str[:7]
        me = d.groupby("m").tail(1)
        last = d.iloc[-1]
        d3 = d[d.date >= (pd.Timestamp(last.date) - pd.DateOffset(years=3)).strftime("%Y-%m-%d")]
        T = ttm(R, syms)
        mc = {s: S[s].get("mc") for s in syms if s in S and S[s].get("mc")}
        ps_n = [s for s in syms if s in T and s in mc and T[s]["rev"] and T[s]["rev"] > 0]
        # member P/E = market cap / last-4-quarter reported profit (attributable to shareholders)
        pes = [mc[s] / T[s]["pat"] for s in syms if s in T and s in mc and T[s]["pat"] > 0]
        loss = [s for s in syms if s in T and np.isfinite(T[s]["pat"]) and T[s]["pat"] <= 0]
        nodata = [s for s in syms if s not in T or s not in mc]
        ev = []
        for s in syms:
            t = T.get(s)
            if not t or t["bank"] or s not in mc or not (t["ebitda"] > 0) or not np.isfinite(t["debt"]) or not np.isfinite(t["cash"]):
                continue
            ev.append((mc[s] + t["debt"] - t["cash"]) / t["ebitda"])
        out["names"].append(name)
        out["data"][name] = {
            "asof": last.date, "n": len(syms), "found": len([s for s in syms if s in S]),
            "pe": r1(last.pe), "pb": r1(last.pb, 2), "dy": r1(last.dy, 2),
            "pe_avg3": r1(d3.pe.mean()), "pe_med": r1(me.pe.median()), "pe_lo": r1(d.pe.min()), "pe_hi": r1(d.pe.max()),
            "pe_lo_d": d.date.iloc[int(np.argmin(d.pe.to_numpy()))], "pe_hi_d": d.date.iloc[int(np.argmax(d.pe.to_numpy()))],
            "pe_m": [[r.m, r1(r.pe), r1(r.pb, 2)] for r in me.itertuples()],
            "ps": r1(sum(mc[s] for s in ps_n) / sum(T[s]["rev"] for s in ps_n), 2) if ps_n else None, "ps_n": len(ps_n),
            "pe_mid": r1(float(np.median(pes))) if pes else None, "pe_mid_n": len(pes), "loss": len(loss), "loss_s": loss, "nodata": len(nodata),
            "ev_ebitda": r1(float(np.median(ev))) if ev else None, "ev_n": len(ev),
            "mc": r1(sum(mc.values()), 0),
            "growth": growth(R, syms)}
    return out


if __name__ == "__main__":
    import json
    rows = json.loads((ROOT / "docs" / "data" / "stocks.json").read_text())
    o = build(rows)
    for n in o["names"]:
        x = o["data"][n]
        print(n, {k: v for k, v in x.items() if k not in ("pe_m", "growth")})
        for g in x["growth"]:
            print("   ", g)
