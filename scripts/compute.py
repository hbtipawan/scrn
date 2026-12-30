"""Turn cache/prices.csv.gz into the small JSON files the website reads.

Writes docs/data/:
  meta.json     date, source, universe counts
  stocks.json   one row per stock: returns for every period (now and 1 week ago),
                RS rating, 52W distance, DMA flags, trend template, stage, turnover, volume ratio
  groups.json   membership lists for Themes / Sectors / NSE Indices
  breadth.json  daily market-breadth history
  scans.json    today's scanner hits

Theme/sector averages are computed in the browser from stocks.json, so every
period x grouping x (mean/median) combination is available without extra files.

Run:  python scripts/compute.py
"""
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

import scanners as SC

ROOT = Path(__file__).resolve().parents[1]
CACHE, CFG, OUT = ROOT / "cache", ROOT / "config", ROOT / "docs" / "data"
S = json.loads((CFG / "settings.json").read_text())
PERIODS = {"1D": 1, "1W": 5, "1M": 21, "3M": 63, "6M": 126, "YTD": None, "1Y": 252}
LAG = 5  # "1 week ago" snapshot for rank-change arrows


def r2(x, nd=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return None
    return round(float(x), nd)


ADJ = []  # corporate actions adjusted here (price_adjust.py)
LONG = None  # full download (about 6 years) for the long-base identifier
PFULL = None  # the same with open/high/low, for the group charts (group_index.py)


def load():
    global LONG
    p = pd.read_csv(CACHE / "prices.csv.gz", dtype={"symbol": str, "date": str})
    u = pd.read_csv(CACHE / "universe.csv", dtype={"symbol": str})
    # a date on which only a handful of stocks have a bar is not an NSE session (e.g. 66 stray bars on Saturday
    # 26 Apr 2025, a day NSE was shut): drop it everywhere
    cnt = p.groupby("date").size()
    stray = set(cnt.index[cnt < 0.2 * cnt.median()])
    if stray:
        p = p[~p.date.isin(stray)]
        print(f"dropped {len(stray)} non-session date(s): {', '.join(sorted(stray)[:5])}")
    # demergers, rights issues and late splits: the price source leaves the gap in (price_adjust.py)
    global ADJ
    import price_adjust as PA
    p, ADJ = PA.apply(p, dict(zip(u.symbol, u.kind)))
    LONG = p[["symbol", "date", "high", "close", "volume"]]     # high: the base ceiling as candles show it (update 37)
    global PFULL
    bcal_full = set(p.loc[p.symbol == S["benchmark"], "date"])
    PFULL = p[p.date.isin(bcal_full)] if bcal_full else p             # full OHLC history for the group charts
    # everything except bases.py works on the usual window, exactly as before the longer download
    cut = (datetime.now(timezone(timedelta(hours=5, minutes=30))).date() - timedelta(days=S["history_calendar_days"])).isoformat()
    p = p[p.date >= cut]
    bench = S["benchmark"]
    cal = sorted(p.loc[p.symbol == bench, "date"].unique()) or sorted(p.date.unique())
    # Use the benchmark's trading calendar; drop stray non-session dates.
    p = p[p.date.isin(set(cal))]
    wide = {f: p.pivot_table(index="date", columns="symbol", values=f, aggfunc="last").reindex(cal)
            for f in ["open", "high", "low", "close", "volume"]}
    import periods
    PERIODS.update(periods.sessions(cal))                              # 3M, 6M, 1Y start on the calendar date
    return wide, u


def period_return(C, n, end=-1):
    """Return over n sessions ending at row `end` (negative index)."""
    if len(C) < n + 1 - end:
        return pd.Series(np.nan, index=C.columns)
    return C.iloc[end] / C.iloc[end - n] - 1


def ytd_return(C, end=-1):
    d = C.index[end]
    prev = C.index[C.index < f"{d[:4]}-01-01"]
    if not len(prev):
        return pd.Series(np.nan, index=C.columns)
    return C.iloc[end] / C.loc[prev[-1]] - 1


def rs_score(C, end=-1):
    """IBD-style: 40% weight on last quarter, 20% each on the three before."""
    parts, w = [], [0.4, 0.2, 0.2, 0.2]
    for n in (63, 126, 189, 252):
        parts.append(period_return(C, n, end) + 1)
    sc = sum(wi * pi for wi, pi in zip(w, parts))
    # Young listings (<1y): use what exists, renormalised.
    avail = sum(wi * pi.notna() for wi, pi in zip(w, parts))
    part_sum = sum(wi * pi.fillna(0) for wi, pi in zip(w, parts))
    sc = sc.fillna(part_sum / avail.replace(0, np.nan))
    return sc


def nse_mcap(asof):
    """Official NSE market cap (Rs crore) per symbol from the daily PR bundle (mcapDDMMYYYY.csv).

    Display only - it does not filter the universe. Tries the as-of date and four days before;
    if NSE can't be reached, the last saved copy (config/mcap_nse.csv) is used.
    """
    import io
    import zipfile
    import requests
    saved = CFG / "mcap_nse.csv"
    d0 = datetime.strptime(asof, "%Y-%m-%d").date()
    for back in range(5):
        d = d0 - timedelta(days=back)
        url = f"https://nsearchives.nseindia.com/archives/equities/bhavcopy/pr/PR{d:%d%m%y}.zip"
        try:
            r = None
            for _ in range(3):
                try:
                    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
                    break
                except requests.RequestException:
                    continue
            if r is None or r.status_code != 200 or r.content[:2] != b"PK":
                continue
            z = zipfile.ZipFile(io.BytesIO(r.content))
            name = next(n for n in z.namelist() if n.lower().startswith("mcap"))
            m = pd.read_csv(z.open(name))
            m.columns = [c.strip() for c in m.columns]
            m["Symbol"], m["Series"] = m["Symbol"].str.strip(), m["Series"].str.strip()
            m = m[m["Series"].isin(S["include_series"])]
            close_col = next(c for c in m.columns if c.startswith("Close Price"))
            out = pd.DataFrame({"Symbol": m["Symbol"], "MarketCapCr": (m["Market Cap(Rs.)"] / 1e7).round(2),
                                "Close": m[close_col], "Date": d.isoformat()}).drop_duplicates("Symbol")
            out.to_csv(saved, index=False)
            print(f"NSE market cap: {len(out)} symbols for {d}")
            return out.set_index("Symbol")
        except Exception as e:  # network or format problem - try an earlier day
            print(f"  mcap {d}: {type(e).__name__}")
    if saved.exists():
        print("NSE market cap: using saved copy")
        return pd.read_csv(saved).set_index("Symbol")
    return None


def pct_rank(s):
    return (s.rank(pct=True) * 98 + 1).round()


def rank_vs(sc, U):
    """RS rating 1–99. Stocks in the liquid universe U are ranked among themselves exactly as before; every other
    stock is placed where its score would fall among them (so a rating means the same thing for both)."""
    out = pct_rank(sc.reindex(U)).reindex(sc.index)
    ref = np.sort(sc.reindex(U).dropna().to_numpy())
    other = sc.index.difference(pd.Index(U))
    v = sc.reindex(other).dropna()
    if len(ref) and len(v):
        lo, hi = np.searchsorted(ref, v.to_numpy(), "left"), np.searchsorted(ref, v.to_numpy(), "right")
        out[v.index] = np.round(np.clip((lo + hi) / 2 / len(ref), 1 / len(ref), 1) * 98 + 1)
    return out


def breadth_frame(C, raw, sma, idx_from, ema=None):
    """Daily breadth of the stocks in C (columns). A stock counts on a day only if it traded that day.
    ema: optional {n: EMA frame} (computed on the long history, so the 200-day EMA has settled) -> % above each EMA."""
    valid = raw.notna()
    dchg = C.pct_change(fill_method=None)
    hiC = C.rolling(252, min_periods=200).max()
    loC = C.rolling(252, min_periods=200).min()

    def pct(mask, base):
        return mask.sum(axis=1) / base.sum(axis=1).replace(0, np.nan) * 100
    adv, dec = ((dchg > 0) & valid).sum(axis=1), ((dchg < 0) & valid).sum(axis=1)
    # McClellan oscillator, ratio-adjusted (net advances per 1,000 issues, so a growing list of stocks
    # does not inflate it): 10% trend (19-day EMA) minus 5% trend (39-day EMA)
    rana = ((adv - dec) / (adv + dec).replace(0, np.nan) * 1000).fillna(0)
    mco = rana.ewm(alpha=0.10, adjust=False).mean() - rana.ewm(alpha=0.05, adjust=False).mean()
    b = pd.DataFrame({
        "a20": pct((C > sma[20]) & valid, sma[20].notna() & valid),
        "a50": pct((C > sma[50]) & valid, sma[50].notna() & valid),
        "a200": pct((C > sma[200]) & valid, sma[200].notna() & valid),
        "adv": adv, "dec": dec, "n": valid.sum(axis=1),
        "nh": ((C >= hiC) & hiC.notna() & valid).sum(axis=1),
        "nl": ((C <= loC) & loC.notna() & valid).sum(axis=1),
        "up4": ((dchg >= 0.04) & valid).sum(axis=1), "dn4": ((dchg <= -0.04) & valid).sum(axis=1),
        "mco": mco,
    })
    for n, e in (ema or {}).items():
        e = e.reindex(index=C.index, columns=C.columns)
        b[f"e{n}"] = pct((C > e) & valid, e.notna() & valid)
    b = b.iloc[idx_from:]
    b["adl"] = (b.adv - b.dec).cumsum()            # advance/decline line over the window shown
    out = {}
    for col in b.columns:
        out[col] = [r2(x, 1) for x in b[col]] if col in ("a20", "a50", "a200", "mco") or col[0] == "e" else [int(x) for x in b[col]]
    return out, b.index


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    W, u = load()
    bench = S["benchmark"]
    stocks = u[u.kind == "stock"].set_index("symbol")
    syms = [s for s in stocks.index if s in W["close"].columns]
    C = W["close"][syms].ffill(limit=3)
    H, L, V = W["high"][syms], W["low"][syms], W["volume"][syms].fillna(0)
    raw_close = W["close"][syms]
    dates = C.index
    last = dates[-1]

    # ---------------- universe filter (as of today)
    bars = raw_close.notna().sum()
    turnover = (raw_close * V / 1e7)  # Rs crore
    med_to = turnover.iloc[-50:].median()
    traded_recently = raw_close.iloc[-3:].notna().any()
    keep = (C.iloc[-1] >= S["min_price"]) & (med_to >= S["min_median_turnover_cr"]) \
        & (bars >= S["min_bars"]) & traded_recently
    # Optional industry + market cap from BSE (made on your PC by pc_bse_industry.py)
    ind = pd.Series(dtype=str)
    mcap = None
    bse = CFG / "industry_bse.csv"
    if bse.exists() and "isin" in stocks.columns:
        b = pd.read_csv(bse).drop_duplicates("ISIN").set_index("ISIN")
        isin = stocks["isin"].reindex(syms)
        ind = isin.map(b["Industry"]).dropna()
        mc = isin.map(b["MarketCapCr"])
        if mc.notna().sum() > 0.5 * len(syms):
            mcap = mc
    mcap_file = CFG / "mcap.csv"  # optional manual override: Symbol,MarketCapCr
    if mcap_file.exists():
        mcap = pd.read_csv(mcap_file).set_index("Symbol")["MarketCapCr"]
    if mcap is not None:
        # stocks missing from the file are kept (new listings), only known small caps are dropped
        keep &= mcap.reindex(C.columns).fillna(1e12) >= S["min_market_cap_cr"]
    U = [s for s in syms if keep.get(s, False)]
    # every stock trading now (no price, turnover or market-cap filter): breadth and sector rotation use these
    A = [s for s in syms if traded_recently.get(s, False)]
    uset = set(U)
    print(f"{len(syms)} stocks with data -> {len(U)} pass the liquidity filters, {len(A)} traded in the last 3 sessions "
          f"(as of {last})")

    Cu, Hu, Lu, Vu = C[U], H[U], L[U], V[U]
    Ou = W["open"][syms][U].fillna(C[U])
    Ca = C[A]

    # ---------------- indicators (every stock; the liquid universe uses the same numbers)
    sma_all = {n: C.rolling(n, min_periods=n).mean() for n in (20, 50, 150, 200)}
    sma = {n: v[U] for n, v in sma_all.items()}
    sma_a = {n: v[A] for n, v in sma_all.items()}
    ema20, ema50 = SC.ema(Cu, 20), SC.ema(Cu, 50)
    hi52_a = H[A].rolling(252, min_periods=60).max()
    lo52_a = L[A].rolling(252, min_periods=60).min()
    hi52, lo52 = hi52_a[U], lo52_a[U]
    avgv50_a = V[A].rolling(50, min_periods=20).mean().shift(1)
    avgv50 = avgv50_a[U]

    rets = {k: (ytd_return(Ca) if n is None else period_return(Ca, n)) for k, n in PERIODS.items()}
    rets_prev = {k: (ytd_return(Ca, -1 - LAG) if n is None else period_return(Ca, n, -1 - LAG))
                 for k, n in PERIODS.items()}
    rs_all, rs_prev_all = rank_vs(rs_score(Ca), U), rank_vs(rs_score(Ca, -1 - LAG), U)
    rs_now, rs_prev = rs_all.reindex(U), rs_prev_all.reindex(U)

    sma200_up = sma_a[200].iloc[-1] > sma_a[200].iloc[-22]
    slope150 = sma_a[150].iloc[-1] / sma_a[150].iloc[-21] - 1
    c_all = Ca.iloc[-1]
    tt_all = ((c_all > sma_a[150].iloc[-1]) & (c_all > sma_a[200].iloc[-1]) & (sma_a[150].iloc[-1] > sma_a[200].iloc[-1])
              & sma200_up & (sma_a[50].iloc[-1] > sma_a[150].iloc[-1]) & (sma_a[50].iloc[-1] > sma_a[200].iloc[-1])
              & (c_all > sma_a[50].iloc[-1]) & (c_all >= 1.3 * lo52_a.iloc[-1]) & (c_all >= 0.75 * hi52_a.iloc[-1])
              & (rs_all >= 70))
    c, tt = c_all.reindex(U), tt_all.reindex(U)

    # ---------------- stage: Weinstein's, read on weekly bars with a memory of the stage before (stages.py; tested on
    # 20 years of NSE data, see config/stage_evidence.json). If it fails, the earlier daily rule below is used instead.
    STG = None
    try:
        import stages as SG
        STG = SG.build(PFULL, A, bench, last)
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"weekly stages skipped, using the daily rule: {e}")

    def stage_daily(s):
        """the earlier rule: today's close against the 150-day SMA and its 20-day slope (used only if stages.py
        fails)"""
        sl, px, m = slope150.get(s), c_all.get(s), sma_a[150].iloc[-1].get(s)
        if pd.isna(sl) or pd.isna(m):
            return None
        if px > m and sl > 0.01:
            return 2
        if px < m and sl < -0.01:
            return 4
        return 3 if px >= m else 1

    def stage(s):
        return STG["stage"].get(s) if STG is not None else stage_daily(s)

    # sectors / names
    # Master classification (config/classification_master.csv): sector and industry for every stock from one file.
    # Without that file the older way below is used (NSE sector lists + industry vote, Yahoo/NSE industry).
    import classify as CL
    m_sec, m_ind, m_rep = CL.classify(A, {s_: str(stocks.loc[s_, "name"]) for s_ in A if s_ in stocks.index}, CFG)
    MASTER = m_sec is not None
    if MASTER:
        print(f"classification master: {m_rep['matched']} of {len(A)} stocks classified ({m_rep['via_bse']} via the BSE listing), "
              f"{m_rep['sectors']} sectors, {m_rep['industries']} industries; not in the file: {m_rep['missing']} "
              f"{m_rep['missing_list'][:10]}; same symbol but another company: {m_rep['refused']} {m_rep['refused_list'][:10]}"
              f"; hand-reviewed corrections (class_overrides.csv): {len(m_rep['overrides'])} {m_rep['overrides'][:10]}")
    sec = pd.read_csv(CFG / "sectors.csv").set_index("Symbol")["Sector"] if (CFG / "sectors.csv").exists() else pd.Series(dtype=str)
    # industry for every stock (Yahoo's classification, NSE's where Yahoo has none; fund_info.csv from fetch_fundamentals.py)
    info_f = CFG / "fund_info.csv"
    if not len(ind) and info_f.exists():
        fi = pd.read_csv(info_f, dtype={"symbol": str}).set_index("symbol")
        ind = fi["industry"].fillna(fi.get("nse_industry")).dropna()
        ind = ind[ind.map(lambda x: isinstance(x, str))]
    # NSE's sector lists cover only the ~750 stocks of its broad indices. Every other stock gets the NSE sector that
    # its industry falls in among the stocks where both are known (only when 60%+ of them agree, from 3+ stocks).
    sec_x = pd.Series(dtype=str)
    sec_check = None
    if len(sec) and len(ind):          # (with the master file this only feeds the Upside model's groups)
        both = pd.DataFrame({"i": ind, "s": sec}).dropna()
        votes = both.groupby("i")["s"].agg(lambda x: (x.value_counts().index[0], x.value_counts().iloc[0] / len(x), len(x)))
        mp = {i: v[0] for i, v in votes.items() if v[1] >= 0.6 and v[2] >= 3}
        sec_x = pd.Series({s: mp[ind[s]] for s in A if s not in sec.index and ind.get(s) in mp})
        agree = (both["i"].map(mp) == both["s"])[both["i"].isin(mp)]
        sec_check = {"derived": len(sec_x), "agree": r2(agree.mean() * 100, 1), "tested": int(len(agree))}
        if not MASTER:
            print(f"sectors: {int(sec.index.isin(A).sum())} from NSE lists, {len(sec_x)} from their industry "
              f"(industry → sector agrees for {sec_check['agree']}% of {sec_check['tested']} stocks with both)")
    sec_all = pd.concat([sec, sec_x])
    # the Upside model was trained with these older groups; it keeps them (a test with the master groups scored lower)
    up_groups = {"sec": sec_all, "ind": ind}
    if MASTER:
        sec_all, ind, sec_x, sec_check = m_sec, m_ind, pd.Series(dtype=str), None
        sec = m_sec

    rows = []
    vr_a = V[A].iloc[-1] / avgv50_a.iloc[-1]
    vr = vr_a.reindex(U)
    if mcap is not None:
        mc_show = mcap
    else:
        # NSE figure, rolled forward to today's close if the file is from an earlier day
        m = nse_mcap(last)
        mc_show = pd.Series(dtype=float) if m is None else \
            (m["MarketCapCr"] * (c_all.reindex(m.index) / m["Close"]).fillna(1.0)).dropna()
    nbars_a = raw_close[A].notna().sum()
    for s in A:
        row = {
            "s": s, "n": str(stocks.loc[s, "name"])[:40], "sec": sec_all.get(s), "ind": ind.get(s),
            "px": r2(c_all[s]), "r": {k: r2(v[s] * 100) for k, v in rets.items()},
            "rp": {k: r2(v[s] * 100) for k, v in rets_prev.items()},
            "rs": None if pd.isna(rs_all[s]) else int(rs_all[s]),
            "rs1w": None if pd.isna(rs_prev_all.get(s)) else int(rs_prev_all[s]),
            "h52": r2((c_all[s] / hi52_a.iloc[-1][s] - 1) * 100, 1),
            "l52": r2((c_all[s] / lo52_a.iloc[-1][s] - 1) * 100, 1),
            "a20": bool(c_all[s] > sma_a[20].iloc[-1][s]) if pd.notna(sma_a[20].iloc[-1][s]) else None,
            "a50": bool(c_all[s] > sma_a[50].iloc[-1][s]) if pd.notna(sma_a[50].iloc[-1][s]) else None,
            "a200": bool(c_all[s] > sma_a[200].iloc[-1][s]) if pd.notna(sma_a[200].iloc[-1][s]) else None,
            "tt": bool(tt_all[s]), "st": stage(s),
            "d20": r2((c_all[s] / sma_a[20].iloc[-1][s] - 1) * 100, 1), "d50": r2((c_all[s] / sma_a[50].iloc[-1][s] - 1) * 100, 1),
            "d200": r2((c_all[s] / sma_a[200].iloc[-1][s] - 1) * 100, 1),
            "to": r2(med_to[s], 1), "vr": r2(vr_a[s], 1),
            "mc": r2(mc_show.get(s), 0),
        }
        if row["rs"] is not None and nbars_a.get(s, 0) < 252:
            row["rsp"] = 1                      # provisional: less than a year of prices, ranked on what exists
        if STG is not None and s in STG["days"]:
            row["std"] = STG["days"][s]         # trading days in the current stage
            if s in STG["capped"]:
                row["stdc"] = 1                 # ...at least: in it since the stage was first read
        if s not in uset:
            row["lq"] = 0                       # outside the liquid universe: breadth and rotation only
        if s in sec_x.index:
            row["secx"] = 1                     # sector taken from the industry, not an NSE list
        rows.append(row)

    # ---------------- groups (membership only; maths happens in the browser) — every trading stock;
    # the site can narrow any group to the liquid universe
    aset = set(A)

    def load_groups(path, key):
        if not path.exists():
            return {}
        g = pd.read_csv(path)
        return {r[key]: [x for x in str(r["Symbols"]).split() if x in aset] for _, r in g.iterrows()}

    groups = {
        "Themes": load_groups(CFG / "themes.csv", "Theme"),     # replaced below when the master file is present
        "Sector": {k: [s for s in sec_all.index[sec_all == k] if s in aset] for k in sorted(sec_all.dropna().unique())},
        "NSE Index": load_groups(CFG / "indices.csv", "Index"),
    }
    if MASTER:
        try:                                   # themes from the master sector/industry (theme_rules.py)
            import theme_rules as TR
            groups["Themes"] = {k: v for k, v in TR.build(sec_all, ind, A).items() if v}
        except Exception as e:                 # never break the daily run: keep config/themes.csv
            print(f"theme rules skipped ({e}); using config/themes.csv")
    SS_IND = (m_rep or {}).get("ss_industries") or []
    if len(ind) and SS_IND:
        # update 46: the Industry groups are StockScans' industries with StockScans' members (every one of them the
        # site carries) - no minimum size, no liquidity filter. A stock StockScans does not rate keeps its master
        # label on its own row but is in no industry group.
        ss_map, _ = CL.load_stockscans(CFG)
        sm = ss_map[ss_map.index.isin(aset)]
        groups["Industry"] = {k: list(sm.index[sm == k]) for k in SS_IND if (sm == k).any()}
        print(f"industries: StockScans list, {len(groups['Industry'])} of {len(SS_IND)} industries with a stock on the site, "
              f"{len(sm)} stocks; not carried here: {[k for k in SS_IND if not (sm == k).any()]}")
    elif len(ind):
        ia = ind[ind.index.isin(aset)]
        groups["Industry"] = {k: list(ia.index[ia == k]) for k in sorted(ia.unique())}
    # mixed-bag sectors / industries (classify.MIXED): still on every stock and in every file, but the Rotation tab
    # and the group alerts leave them out of their rankings (nothing is recalculated: other groups keep their ratings)
    mixed_meta = {k: sorted(n for n in groups.get(k, {}) if n in CL.MIXED.get(k, ()) and not (k == "Industry" and SS_IND))
                  for k in ("Sector", "Industry")}             # StockScans' industries are all ranked, as on StockScans

    # ---------------- breadth history: every stock with prices (no liquidity filter), and the liquid universe
    nb = S["breadth_history_days"]
    # % of stocks above their 20/50/100/200-day EMAs: the EMAs run over the full download (about 6 years), so the
    # 200-day EMA has settled long before the year shown; a stock counts once it has n sessions, as for the SMAs
    ema_b = {}
    try:
        Cl = (PFULL[PFULL.symbol.isin(set(syms))].pivot_table(index="date", columns="symbol", values="close", aggfunc="last")
              .sort_index().ffill(limit=3))
        ema_b = {n: Cl.ewm(span=n, adjust=False, min_periods=n).mean() for n in (20, 50, 100, 200)}
        del Cl
    except Exception as e:  # optional - never break the daily run
        print(f"EMA breadth skipped: {e}")
    breadth, bidx = breadth_frame(C, raw_close, sma_all, -nb, ema_b)
    lq, _ = breadth_frame(Cu, raw_close[U], sma, -nb, ema_b)
    # the same breadth for the members of each broad index (Breadth tab -> index choice); membership is today's list
    broad = {}
    bf = CFG / "indices_broad.csv"
    if bf.exists():
        try:
            for _, rr in pd.read_csv(bf).iterrows():
                broad[str(rr["Index"])] = [x for x in str(rr["Symbols"]).split() if x]
        except Exception as e:  # optional
            print(f"broad indices skipped: {e}")
    by_idx = {}
    for nm in ("Nifty 50", "Nifty 500", "Nifty Midcap 150", "Nifty Smallcap 250", "Nifty Microcap 250"):
        mem = [x for x in broad.get(nm, []) if x in C.columns]
        if len(mem) < 20:
            continue
        sub_e = {n: e.reindex(columns=mem) for n, e in ema_b.items()}
        bb, _ = breadth_frame(C[mem], raw_close[mem], {n: v_[mem] for n, v_ in sma_all.items()}, -nb, sub_e)
        bb["members"] = len(mem)
        by_idx[nm] = bb
    del ema_b
    bench_close = W["close"][bench].reindex(bidx) if bench in W["close"] else pd.Series(np.nan, index=bidx)
    breadth.update({"dates": list(bidx), "bench": [r2(x) for x in bench_close], "bench_name": bench, "lq": lq,
                    "universe": {"all": len(A), "lq": len(U)}})
    # benchmark indices for the Breadth tab (closes on the same sessions)
    breadth["idx"] = {name: [r2(x) for x in W["close"][name].reindex(bidx).ffill()]
                      for name in [bench] + S["extra_indices"] if name in W["close"]}
    # per-index breadth with that index's own closes as the reference line
    IDXW = {"Nifty 50": "NIFTY 50", "Nifty 500": "NIFTY 500", "Nifty Midcap 150": "NIFTY MIDCAP 150",
            "Nifty Smallcap 250": "NIFTY SMLCAP 250", "Nifty Microcap 250": "NIFTY MICROCAP250"}
    for nm, bb in by_idx.items():
        wn = IDXW.get(nm)
        if wn in W["close"]:
            bb["bench"] = [r2(x) for x in W["close"][wn].reindex(bidx).ffill()]
            bb["bench_name"] = wn
    if by_idx:
        breadth["by"] = by_idx
    # distribution days (William O'Neil): NIFTY 500 closes down 0.2% or more on higher volume than the day before.
    # NSE's index volume is the total volume of the members, so the volume here is the summed volume of today's
    # Nifty 500 members. A day counts for 25 sessions, and stops counting once the index closes 5% above it.
    try:
        if bench in W["close"]:
            ix = W["close"][bench].reindex(C.index).ffill()
            mem = [x for x in broad.get("Nifty 500", []) if x in V.columns] or list(U)
            vol = V[mem].sum(axis=1)
            chg = ix.pct_change(fill_method=None)
            is_dd = (chg <= -0.002) & (vol > vol.shift(1)) & (vol.shift(1) > 0)
            ixv, ddv = ix.to_numpy(dtype=float), is_dd.to_numpy()
            T = len(ixv)

            def active(t):
                out = []
                for k in range(max(1, t - 24), t + 1):
                    if ddv[k] and np.nanmax(ixv[k:t + 1]) < ixv[k] * 1.05:
                        out.append(k)
                return out
            first = max(0, T - nb)
            hist = [len(active(t)) for t in range(first, T)]
            now = active(T - 1)
            breadth["dd"] = {"n": len(now), "hist": hist, "dates": [str(C.index[k]) for k in now],
                             "chg": [r2(chg.iloc[k] * 100) for k in now],
                             "vol_up": [r2((vol.iloc[k] / vol.iloc[k - 1] - 1) * 100, 1) for k in now], "members": len(mem)}
            print(f"distribution days (NIFTY 500, last 25 sessions): {len(now)}")
    except Exception as e:  # optional - never break the daily run
        print(f"distribution days skipped: {e}")

    indices = {}
    for name in [bench] + S["extra_indices"]:
        if name in W["close"]:
            ci = W["close"][name].ffill()
            indices[name] = {"px": r2(ci.iloc[-1]),
                             "r": {k: r2(((ytd_return(ci.to_frame()) if n is None else period_return(ci.to_frame(), n)).iloc[0]) * 100)
                                   for k, n in PERIODS.items()}}

    # ---------------- scanners (library in scanners.py)
    bench_s = W["close"][bench].reindex(Cu.index).ffill() if bench in W["close"] else Cu.mean(axis=1)
    # All-time high before today: monthly history (config/ath.csv, from fetch_ath.py) + daily highs since.
    ath_prior = None
    if (CFG / "ath.csv").exists():
        a = pd.read_csv(CFG / "ath.csv", dtype={"symbol": str}).drop_duplicates("symbol").set_index("symbol")
        cutoff = str(a["cutoff"].iloc[0]) if len(a) else last
        # the file is built weekly on the source's basis: put it on today's basis for actions adjusted here and for a
        # split / bonus since it was built; the 6-year file covers a high made after a demerger
        import price_adjust as PA
        built = str(a["built"].iloc[0]) if "built" in a and len(a) else cutoff
        led, here = PA.ledger(), {(x["s"], x["ex"]) for x in ADJ}
        for z in led[led.ex <= last].itertuples():
            if z.symbol in a.index and ((z.symbol, z.ex) in here or (z.q != 1 and z.ex > built)):
                h_ = LONG.loc[(LONG.symbol == z.symbol) & (LONG.date < cutoff), "high"].max()
                a.loc[z.symbol, "ath_before"] = np.fmax(a.loc[z.symbol, "ath_before"] * z.k, h_)
        since = Hu.loc[(Hu.index >= cutoff) & (Hu.index < last)].max()
        ath_prior = pd.Series(np.fmax(a["ath_before"].reindex(U).to_numpy(dtype=float), since.reindex(U).to_numpy(dtype=float)), index=U)
        # stocks missing from the file: only trust the daily data if the whole listed life is inside it
        first = raw_close[U].apply(lambda s_: s_.first_valid_index())
        inside = first > dates[5]
        miss = ath_prior.index[a["ath_before"].reindex(U).isna()]
        ath_prior[miss] = np.where(inside[miss], Hu[miss].iloc[:-1].max(), np.nan)
        print(f"ATH reference: {int(ath_prior.notna().sum())} of {len(U)} stocks")
    sc_meta, sc_hits, sc_metric, per_stock = SC.run_all({
        "O": Ou, "H": Hu, "L": Lu, "C": Cu, "V": Vu, "bench": bench_s, "sma": sma,
        "ema20": ema20, "ema50": ema50, "rs_now": rs_now, "rs_prev": rs_prev.reindex(U),
        "hi52": hi52, "lo52": lo52, "avgv50": avgv50, "vr": vr, "tt": tt, "ath_prior": ath_prior})
    for r in rows:
        if r["s"] in uset:
            for k, ser in per_stock.items():
                r[k] = r2(ser.get(r["s"]), 1)
    cats = list(SC.CATS)

    # ---------------- fundamentals (NSE filings, from fetch_fundamentals.py)
    FR = None
    try:
        import fundamentals as FD
        st_series = pd.Series({s: stage(s) for s in U})
        a_of = lambda n: pd.Series({s: (bool(c[s] > sma[n].iloc[-1][s]) if pd.notna(sma[n].iloc[-1][s]) else None) for s in U})
        FR = FD.build(U, {"mcap": mc_show.reindex(U), "c": c, "rs": rs_now, "st": st_series, "tt": tt, "a200": a_of(200),
                          "a50": a_of(50), "h52": (c / hi52.iloc[-1] - 1) * 100, "vr": vr, "C": Cu, "dates": list(dates),
                          "sector": sec.reindex(U)})
    except Exception as e:  # fundamentals are optional - never break the daily run
        import traceback
        traceback.print_exc()
        print(f"fundamentals skipped: {e}")
    if FR:
        for r in rows:
            r.update(FR["per_stock"].get(r["s"], {}))
            if not MASTER and not r.get("ind") and FR["industry"].get(r["s"]):
                r["ind"] = FR["industry"][r["s"]]
        sc_meta += FR["meta"]
        sc_hits.update(FR["hits"])
        sc_metric.update(FR["metric"])
        cats = [k for k in cats if k != "Weakness"] + FR["cats"][:3] + ["Weakness", FR["cats"][3]]
        if not MASTER and "Industry" not in groups and FR["industry"]:
            iu = pd.Series(FR["industry"])
            groups["Industry"] = {k: sorted(iu.index[iu == k]) for k in sorted(iu.unique())}
        dump_later = {"fund.json": FR["detail"]}
        filed = [v.get("filed") for v in FR["per_stock"].values() if v.get("filed")]
        fund_meta = {"stocks": sum(1 for v in FR["per_stock"].values() if "fr" in v), "latest_filing": max(filed) if filed else None}
        print(f"fundamentals: {fund_meta['stocks']} stocks rated, latest filing {fund_meta['latest_filing']}")
    else:
        dump_later, fund_meta = {}, None
    # ---------------- RS rating history and RS-line blue dots (rs_history.py)
    rs_meta = None
    try:
        import rs_history as RH
        cal_l = sorted(LONG.loc[LONG.symbol == bench, "date"].unique())[-(RH.WINDOW + 280):]
        lp = LONG[LONG.date.isin(set(cal_l)) & LONG.symbol.isin(set(A) | {bench})]
        CLw = lp.pivot_table(index="date", columns="symbol", values="close", aggfunc="last").reindex(cal_l)
        CLa = CLw.reindex(columns=A).ffill(limit=3)
        per_rs, rs_json, R_rs, dot_rs = RH.build(CLa, CLw[bench].ffill(), U, A, rs_all, list(Ca.index[-260:]))
        for r in rows:
            r.update(per_rs.get(r["s"], {}))
        rm, rh, rmet = RH.scans(U, rs_now, per_rs, R_rs, dot_rs, bars, c, hi52.iloc[-1])
        sc_meta += rm
        sc_hits.update(rh)
        sc_metric.update(rmet)
        dump_later["rs.json"] = rs_json
        rs_meta = {"stocks": len(rs_json["rows"]), "dots": len(rh.get("rs_bluedot", [])), "weeks": len(rs_json["weeks"])}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"RS history skipped: {e}")
    # ---------------- delivery (NSE security-wise delivery, config/nse/dlv; delivery.py)
    dlv_meta = None
    try:
        import delivery as DLV
        DR = DLV.build(Ca, V[A], list(dates), U, A, sma_a[50], list(Ca.index[-260:]), dates[max(0, len(dates) - 200)])
        if DR:
            for r in rows:
                r.update(DR["per_stock"].get(r["s"], {}))
            sc_meta += DR["meta"]
            sc_hits.update(DR["hits"])
            sc_metric.update(DR["metric"])
            at = cats.index("Volume") + 1 if "Volume" in cats else len(cats)
            cats = cats[:at] + ["Delivery"] + cats[at:]
            dump_later["dlv.json"] = DR["detail"]
            dlv_meta = {"stocks": len(DR["per_stock"]), "asof": DR["detail"]["asof"]}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"delivery skipped: {e}")
    # ---------------- money flow estimate per stock (money_flow.py), added up per group in the browser
    flow_meta = None
    try:
        import money_flow as MF
        FL = MF.build(PFULL, [r["s"] for r in rows], last)
        if FL:
            dump_later["flow.json"] = FL
            flow_meta = {"asof": FL["asof"], "n": FL["n"], "p": FL["p"], "mkt": FL["mkt"]}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"money flow skipped: {e}")
    # ---------------- NSE index valuations, India VIX, RRG (indices.py) + corporate actions and holidays
    idx_meta = None
    try:
        import indices as IX
        IR = IX.build(last)
        if IR:
            try:  # index fundamentals (index_fund.py): growth bars, P/E history and valuation tiles for 5 broad indices
                import index_fund as IF
                IR["fund"] = IF.build(rows)
            except Exception as e:
                import traceback
                traceback.print_exc()
                print(f"index fundamentals skipped: {e}")
            dump_later["indices.json"] = IR
            p50 = next((x for x in IR["rows"] if x["n"] == "Nifty 50"), {})
            idx_meta = {"asof": IR["asof"], "vix": {k: IR["vix"][k] for k in ("v", "d1", "p1y")} if IR["vix"] else None,
                        "pe50": {"pe": p50.get("pe"), "p": p50.get("pe_p"), "m": p50.get("pe_m")}, "basis": IR["basis"]}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"index valuations skipped: {e}")
    corp_meta = None
    try:
        ca = json.loads((CFG / "nse" / "corp_actions.json").read_text())
        keep_ca = [r for r in ca.get("rows", []) if r.get("symbol") in aset and r.get("ex", "") >= dates[-10]]
        dump_later["corp.json"] = {"fetched": ca.get("fetched"), "rows": keep_ca}
        hol = json.loads((CFG / "nse" / "holidays.json").read_text()).get("trading", []) if (CFG / "nse" / "holidays.json").exists() else []
        nxt = [h for h in hol if h["date"] > last][:2]
        corp_meta = {"n": len(keep_ca), "holidays": nxt}
    except (OSError, ValueError) as e:
        print(f"corporate actions skipped: {e}")
    # ---------------- group charts and group signals (group_index.py): a price series for every theme, sector,
    # NSE index and industry, with breadth, money flow, RS line and group RS rating
    grp_meta = None
    GRK = {}          # (kind, group name) -> group RS rating shown on the site (liquid members if 3+, else all members)
    try:
        import group_index as GI
        bench_full = PFULL.loc[PFULL.symbol == bench].set_index("date")["close"].sort_index()
        ev_f = CFG / "group_evidence.json"
        GS, gtoday, gfiles = GI.build(PFULL, groups, U, bench_full, OUT / "grp", last,
                                      json.loads(ev_f.read_text()) if ev_f.exists() else None)
        lab_f = CFG / "group_label_evidence.json"
        if lab_f.exists():
            GS["labels"] = json.loads(lab_f.read_text())      # the tested group labels (scripts/test_group_labels.py)
        dump_later["grp.json"] = GS
        GRK = {(q["k"], q["n"]): (q.get("l") or q.get("a") or {}).get("rk") for q in GS["rows"]}
        grp_meta = {"groups": len(GS["rows"]), "today": {u: {k: v for k, v in t.items() if v} for u, t in gtoday.items()}}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"group charts skipped: {e}")
    # ---------------- long-base identifier (bases.py; checked on 20 years of NSE data)
    base_meta = None
    try:
        import bases as BS
        BR = BS.build(LONG, U, rs_now)
        for r in rows:
            r.update(BR["per_stock"].get(r["s"], {}))
        bm, bh, bmet = BS.scans(BR)
        sc_meta += bm
        sc_hits.update(bh)
        sc_metric.update(bmet)
        cats = cats[:cats.index("Breakouts") + 1] + ["Bases"] + cats[cats.index("Breakouts") + 1:] if "Breakouts" in cats else cats + ["Bases"]
        dump_later["bases.json"] = {"asof": last, "rows": BR["rows"], "charts": BR["charts"], "evidence": BR["evidence"],
                                    "params": {"d_max": BS.D_MAX, "zone": BS.ZONE, "min_len": BS.MIN_LEN, "recent": BS.RECENT}}
        base_meta = {"stocks": len(BR["rows"]), "history_from": str(LONG.date.min())}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"bases skipped: {e}")

    # ---------------- every stock's stage with its days in the stage, and the Stage 2 list (RS tab → Stage 2)
    stg_meta = None
    if STG is not None:
        try:
            SJ = SG.site_json(STG, last, uset)
            dump_later["stages.json"] = SJ
            stg_meta = {"s2": sum(1 for r in SJ["s2"] if r["s"] in uset), "s2_all": len(SJ["s2"]), "zones": SJ["zones"]}
        except Exception as e:  # never break the daily run
            import traceback
            traceback.print_exc()
            print(f"stages.json skipped: {e}")

    # ---------------- Stage 2 phase: early / mid / late (stage2.py; checked on 20 years of NSE data with the weekly
    # engine): every Stage 2 stock of the Stage column, its advance dated by stages.py
    s2_meta = None
    try:
        import stage2 as S2
        adv = None if STG is None else {s: (d["a0"], d["ab"], bool(d.get("acap")), bool(d.get("aipo")))
                                        for s, d in STG["detail"].items() if d["st"] == 2 and "a0" in d}
        SR = S2.build(LONG, [r["s"] for r in rows if r.get("st") == 2 and r["s"] in uset], rs_now, adv)
        for r in rows:
            r.update(SR["per_stock"].get(r["s"], {}))
        sm, sh, smet = S2.scans(SR)
        sc_meta += sm
        sc_hits.update(sh)
        sc_metric.update(smet)
        at = cats.index("Bases") + 1 if "Bases" in cats else len(cats)
        cats = cats[:at] + ["Stage 2"] + cats[at:]
        dump_later["stage2.json"] = {"asof": last, "rows": SR["rows"], "evidence": SR["evidence"]}
        s2_meta = {"stocks": len(SR["rows"])}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"stage 2 phases skipped: {e}")
    # ---------------- candle chart data for every stock (the Chart button; stock_charts.py)
    sch_meta = None
    try:
        import stock_charts as SCH
        sch_meta = SCH.build(PFULL, A, bench, last, OUT / "sc")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"stock charts skipped: {e}")
    # ---------------- Breadth tab: the five benchmark indices plus gold, silver and bitcoin, each with a candle chart
    # (markets.py). Gold, silver and bitcoin are for reference only: no breadth number, scanner or other page uses them.
    mkt_meta = None
    try:
        import markets as MK
        mkt_meta = MK.build(PFULL, last, OUT)
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"market charts skipped: {e}")
    # ---------------- Rotation tab "Compare lines" pop-up: the Bars view drawn day by day (compare_lines.py)
    cmp_meta = None
    try:
        import compare_lines as CL
        cmp_meta = CL.build(PFULL, rows, groups, bench, last, {"*": S["min_group_size"], "Industry": 1 if SS_IND else S.get("min_industry_size", 2)}, OUT / "cmp")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"compare lines skipped: {e}")
    # ---------------- VCP scanner, rule-based (vcp_rules.py; tested on NSE 2005-26, config/vcp_rules_evidence.json)
    vcp2_meta = None
    try:
        import vcp_rules as VR
        ev2 = CFG / "vcp_rules_evidence.json"
        V2 = VR.build(PFULL, U, rs_all, last, json.loads(ev2.read_text(encoding="utf-8")) if ev2.exists() else None)
        json.dumps(V2, allow_nan=False)
        dump_later["vcp2.json"] = V2
        vcp2_meta = {"setup": sum(1 for r in V2["rows"] if r["st"] == "setup"), "bo": sum(1 for r in V2["rows"] if r["st"] == "bo"),
                     "scanned": V2["scanned"]}
        print(f"vcp rules: {V2['scanned']} stocks with RS 70+ checked -> {vcp2_meta['setup']} setting up, {vcp2_meta['bo']} breakouts")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"vcp rules skipped: {e}")
    # ---------------- chart patterns: breakouts in the last 10 sessions, patterns about to break out, H&S tops
    # (patterns.py; every pattern tested on NSE 2005-26, config/pattern_evidence.json)
    pat_meta = None
    try:
        import patterns as PT
        import time as _time
        t0 = _time.time()
        # RS rating on each of the last sessions (the VCP needs 70+ on its breakout day)
        rs_recent = pd.DataFrame({dates[-1 - k]: rank_vs(rs_score(Ca, -1 - k), U) for k in range(PT.WINDOW + 1)}).T.sort_index()
        ev_p = CFG / "pattern_evidence.json"
        PTR, pt_by = PT.build(PFULL, U, rs_recent, last, OUT / "pat", json.loads(ev_p.read_text()) if ev_p.exists() else None)
        json.dumps(PTR, separators=(",", ":"), allow_nan=False)       # must be writable before anything is attached
        for r in rows:
            if r["s"] in pt_by:
                r["pt"] = pt_by[r["s"]]
        dump_later["patterns.json"] = PTR
        cnt = lambda k: sum(1 for x in PTR["rows"] if x["st"] == k)
        pat_meta = {"bo": cnt("bo"), "fm": cnt("fm"), "bd": cnt("bd"), "scanned": PTR["scanned"]}
        print(f"patterns done in {_time.time() - t0:.0f}s")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"chart patterns skipped: {e}")
    # ---------------- VCP scanner (Scanners -> VCP scanner): the VCP breakout scanner of github.com/hbtipawan/VCP-REVERSAL.
    # vcp_scan.py sends the bars of every stock that could pass under some setting; the scan itself runs in the browser
    # (docs/vcp-engine.js, an exact port of vcp_core.analyze_vcp) so every setting works live.
    vcp_meta = None
    try:
        import vcp_scan as VS
        ev_v = CFG / "vcp_evidence.json"
        VD, VW = VS.build(PFULL, A, U, last, json.loads(ev_v.read_text()) if ev_v.exists() else None)
        for o_ in (VD, VW):
            json.dumps(o_, separators=(",", ":"), allow_nan=False)    # must be writable before anything is attached
        dump_later["vcp.json"] = VD
        dump_later["vcp_w.json"] = VW
        vcp_meta = {"d": VD["sent"]["d"], "w": VW["sent"]["w"], "scanned": VD["scanned"]}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"vcp scanner skipped: {e}")
    # Industry / sector RS rating (Screener, watchlists, stock card): the rating of the stock's OWN industry and
    # sector as shown on the site - the group charts' rating (liquid members if 3+, else all members), the same
    # number as on the Rotation tab and the group chart. Update 44: these used to come from the Upside model's
    # older Yahoo/NSE groups, so a stock could show the RS of a different industry from the one named beside it.
    # (The Upside model itself still uses its older groups, as it was trained.)
    gr_rk = lambda kind, name: None if (v := GRK.get((kind, name))) is None or pd.isna(v) else int(round(v))
    for r in rows:
        r["irs"], r["srs"] = gr_rk("Industry", r.get("ind")), gr_rk("Sector", r.get("sec"))
    # ---------------- Upside score (upside.py): odds of beating the average stock over the next 3 months, from the
    # site's own technicals, RS, sector/industry rotation and breadth (model trained offline, config/upside_model.txt)
    up_meta = None
    try:
        import upside as UP
        UPR, up_by = UP.build(PFULL, syms, bench, up_groups, CFG)
        json.dumps(UPR, separators=(",", ":"), allow_nan=False)       # must be writable before anything is attached
        for r in rows:
            if r["s"] in up_by:
                r["up"] = up_by[r["s"]]
        byS = {r["s"]: r for r in rows}          # industry / sector RS set above, from the group charts
        for x in UPR["rows"]:
            y = byS.get(x["s"], {})
            x["irs"], x["srs"] = y.get("irs"), y.get("srs")
        dump_later["upside.json"] = UPR
        up_meta = {"n": UPR["n"], "asof": UPR["asof"]}
        print(f"upside: {UPR['n']} stocks scored for {UPR['asof']}")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"upside skipped: {e!r}")
    # ---------------- Swing (Trade Edge) score (swing_score.py): the trade-edge-report skill's 0-9 chart score
    # (RS, distance from the 52-week high, 5-day tightness, quiet volume, trend template) for every liquid stock,
    # from the same cached price history above — no extra per-stock network calls.
    swing_meta = None
    try:
        import swing_score as SW
        SWR = SW.main(ctx={
            "U": U, "H": H[A], "L": L[A], "C": Ca, "V": V[A],
            "rs_now": rs_now, "tt_all": tt_all.reindex(U), "med_to": med_to,
            "stocks": stocks, "last": last,
        })
        json.dumps(SWR, separators=(",", ":"), allow_nan=False)       # must be writable before anything is attached
        dump_later["swing.json"] = SWR
        swing_meta = {"n": len(SWR["rows"]), "asof": SWR["asof"]}
        print(f"swing score: {swing_meta['n']} stocks scored for {swing_meta['asof']}")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"swing score skipped: {e!r}")
    # ---------------- Multibagger checks (multibagger.py): seven yes/no checks that about doubled the odds of a 5x
    # within 3 years in the 2016-23 test (config/multibagger_evidence.json)
    mb_meta = None
    try:
        import multibagger as MBG
        MBR, mb_by = MBG.build(PFULL, rows, ath_prior, last, CFG)
        json.dumps(MBR, separators=(",", ":"), allow_nan=False)       # must be writable before anything is attached
        for r in rows:
            if r["s"] in mb_by:
                r["mb"] = mb_by[r["s"]]
        dump_later["multibagger.json"] = MBR
        mb_meta = {"n": MBR["n"], "hi": MBR["hi"], "ab200": MBR["ab200"]}
        print(f"multibagger: {MBR['n']} stocks checked, {MBR['hi']} pass 5 or more; {MBR['ab200']}% above the 200-day")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"multibagger skipped: {e}")
    # ---------------- quarterly results: this season's results, Result Quality and PEAD scores (results.py)
    res_meta = None
    try:
        import results as RES
        RB = RES.build(W, U, {"bench": bench, "names": {r["s"]: r.get("n", "") for r in rows}, "mcap": mc_show.reindex(U)})
        for r in rows:
            r.update(RB["per_stock"].get(r["s"], {}))
        rm, rh, rmet = RES.scans(RB)
        sc_meta += rm
        sc_hits.update(rh)
        sc_metric.update(rmet)
        at = cats.index("Stage 2") + 1 if "Stage 2" in cats else len(cats)
        cats = cats[:at] + ["Results"] + cats[at:]
        dump_later["results.json"] = {k: RB[k] for k in ("asof", "seasons", "rows", "due", "evidence")}
        res_meta = {"season": RB["seasons"][0]["label"], "main": RB["seasons"][0]["main"],
                    "n": sum(1 for x in RB["rows"] if x["sn"] == RB["seasons"][0]["id"])}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"results skipped: {e}")
    # ---------------- mutual-fund flows (monthly fund portfolios; mf_flows.py writes docs/data/mf.json)
    mf_meta = None
    try:
        import mf_scans as MS
        MR = MS.build(CFG / "mf" / "site" / "mf.json", {r["s"]: r for r in rows if r["s"] in uset})
        if MR:
            import shutil
            OUT.mkdir(parents=True, exist_ok=True)
            for f_ in ("mf.json", "mf_detail.json"):
                shutil.copyfile(CFG / "mf" / "site" / f_, OUT / f_)
            for r in rows:
                r.update(MR["per_stock"].get(r["s"], {}))
            sc_meta += MR["meta"]
            sc_hits.update(MR["hits"])
            sc_metric.update(MR["metric"])
            at = cats.index("Ownership") + 1 if "Ownership" in cats else len(cats)
            cats = cats[:at] + [MS.CAT] + cats[at:]
            mf_meta = MR["info"]
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"fund flows skipped: {e}")
    mtc_meta = None
    # ---------------- ready-made lists (ready_lists.py): broad one-click lists, not signals
    try:
        import ready_lists as RL
        fo_f = CFG / "nse" / "fo_list.csv"
        fno = set(pd.read_csv(fo_f)["symbol"].astype(str)) if fo_f.exists() else set()
        rl_meta, rl_hits, rl_metric = RL.build(rows, Cu, Vu, LONG, fno, last)
        sc_meta += rl_meta
        sc_hits.update(rl_hits)
        sc_metric.update(rl_metric)
        at = cats.index("Confluence") + 1 if "Confluence" in cats else 0
        cats = cats[:at] + [RL.CAT] + cats[at:]
        print("ready-made lists: " + ", ".join(f"{m_['id']} {len(rl_hits[m_['id']])}" for m_ in rl_meta))
        # Mentors TC setup (mentor_tc.py, update 35): one more ready-made list, with a detail file for its table and chart
        try:
            import mentor_tc as MTC
            mt_meta, mt_hits, mt_metric = MTC.build(PFULL, rows, last, OUT / "mtc.json")
            sc_meta.append(mt_meta)
            sc_hits["mentor_tc"] = mt_hits
            sc_metric["mentor_tc"] = mt_metric
            mtc_meta = {"n": len(mt_hits)}
        except Exception as e:  # never break the daily run
            import traceback
            traceback.print_exc()
            print(f"mentors TC setup skipped: {e}")
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"ready-made lists skipped: {e}")
    # ---------------- EMA cross list (ema_cross.py): last cross of every EMA pair, for the Scanners tab's "EMA cross"
    emax_meta = None
    try:
        import ema_cross as EX
        emax_meta = EX.build(PFULL, [r["s"] for r in rows if r.get("lq") != 0], last, OUT / "emax.json")  # the liquid universe
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"ema cross skipped: {e}")
    # ---------------- portfolio analysis (portfolio.py): technical + fundamental scores for Watchlists -> Portfolio analysis
    pfa_meta = None
    try:
        import portfolio as PFM
        pfa = PFM.build(PFULL, rows, last)
        evf = CFG / "portfolio_evidence.json"
        if evf.exists():
            pfa["ev"] = json.loads(evf.read_text())
        json.dumps(pfa, separators=(",", ":"), allow_nan=False)        # must be writable before anything is attached
        dump_later["pfa.json"] = pfa
        pfa_meta = {"n": len(pfa["s"]), "t": sum(1 for v in pfa["s"].values() if v["t"] is not None),
                    "f": sum(1 for v in pfa["s"].values() if v["f"] is not None)}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"portfolio scores skipped: {e}")
    # ---------------- PKC 15 (pkc15.py): market switch, buy list, exit lines and gold for the "PKC 15" tab
    k15_meta = None
    try:
        import pkc15 as K15
        k15 = K15.build(PFULL, u, rows, last)
        dump_later["pkc15.json"] = k15
        k15_meta = {"on": k15["sw"]["on"], "since": k15["sw"]["since"], "gold": (k15["gold"] or {}).get("d")}
    except Exception as e:  # never break the daily run
        import traceback
        traceback.print_exc()
        print(f"PKC 15 skipped: {e}")
    # detailed documentation for every scanner (shown in a collapsible panel on the site)
    try:
        import scan_docs as SD
        for m_ in sc_meta:
            if m_["id"] in SD.DOCS:
                m_["doc"] = SD.DOCS[m_["id"]]
        missing = [m_["id"] for m_ in sc_meta if "doc" not in m_]
        if missing:
            print(f"scanner docs missing for: {', '.join(missing)}")
    except Exception as e:  # docs are optional
        print(f"scanner docs skipped: {e}")
    scans = {"cats": cats, "meta": sc_meta, "hits": sc_hits, "metric": sc_metric}

    ist = timezone(timedelta(hours=5, minutes=30))
    fm = json.loads((CACHE / "fetch_meta.json").read_text()) if (CACHE / "fetch_meta.json").exists() else {}
    meta = {"asof": last, "generated": datetime.now(ist).strftime("%Y-%m-%d %H:%M IST"),
            "source": fm.get("source"), "stocks_with_data": len(syms), "universe": len(U), "all_stocks": len(A),
            "sector_from_industry": sec_check,
            "classification": ({**{k: m_rep[k] for k in ("matched", "via_bse", "missing", "sectors", "industries")},
                                "corrected": len(m_rep["overrides"])} if MASTER else None),
            "failed": fm.get("failed_count"), "indices": indices,
            "broad": {k: [x for x in v if x in aset] for k, v in broad.items()},
            "fno": sorted(x for x in (set(pd.read_csv(CFG / "nse" / "fo_list.csv")["symbol"].astype(str))
                                      if (CFG / "nse" / "fo_list.csv").exists() else set()) if x in aset),
            "filters": {"min_price": S["min_price"], "min_median_turnover_cr": S["min_median_turnover_cr"],
                        "min_market_cap_cr": S["min_market_cap_cr"] if mcap is not None else None},
            "min_group_size": S["min_group_size"], "min_ind_size": 1 if SS_IND else S.get("min_industry_size", 2), "ind_src": "stockscans" if SS_IND else "master", "mixed": mixed_meta, "fund": fund_meta, "bases": base_meta, "stage2": s2_meta, "results": res_meta, "mf": mf_meta, "rs": rs_meta, "dlv": dlv_meta, "idx": idx_meta, "flow": flow_meta, "corp": corp_meta, "grp": grp_meta, "pat": pat_meta, "vcp": vcp_meta, "up": up_meta, "swing": swing_meta, "mb": mb_meta, "sc": sch_meta, "vcp2": vcp2_meta, "cmp": cmp_meta, "stg": stg_meta, "mkt": mkt_meta, "emax": emax_meta, "pfa": pfa_meta, "k15": k15_meta, "mtc": mtc_meta}

    def dump(name, obj):
        (OUT / name).write_text(json.dumps(obj, separators=(",", ":"), allow_nan=False))
    dump("meta.json", meta)
    _adj = {x["s"]: x["ex"] for x in ADJ if x["ex"] >= dates[max(0, len(dates) - 260)]}
    for r in rows:
        if r["s"] in _adj:
            r["adjd"] = _adj[r["s"]]
    try:
        import risk_flags
        _c, _h, _l = (W[k] for k in ("close", "high", "low"))
        _bars = {s: (_c[s].iloc[-2], _h[s].iloc[-1], _l[s].iloc[-1], _c[s].iloc[-1]) for s in _c.columns
                 if len(_c) > 1 and _c[s].iloc[-1] == _c[s].iloc[-1] and _c[s].iloc[-2] == _c[s].iloc[-2]}
        meta["risk"] = risk_flags.attach(rows, _bars, last)
        dump("meta.json", meta)
    except Exception as e:                      # optional: the site works without the flags
        print(f"risk flags skipped: {e!r}")
    dump("stocks.json", rows)
    dump("groups.json", groups)
    dump("breadth.json", breadth)
    dump("scans.json", scans)
    # one small file per day with every scan's hits, kept in the repository: a live record that cannot be back-fitted
    try:
        import gzip
        _sc = scans["hits"]
        (CFG / "scanlog").mkdir(exist_ok=True)
        _px = {r["s"]: r["px"] for r in rows}
        _used = {s for v in _sc.values() for s in v}
        with gzip.GzipFile(CFG / "scanlog" / f"{last}.json.gz", "wb", mtime=0) as z:
            z.write(json.dumps({"d": last, "hits": _sc, "px": {s: _px.get(s) for s in sorted(_used)}}, separators=(",", ":")).encode())
    except Exception as e:
        print(f"scan log skipped: {e!r}")
    for name, obj in dump_later.items():
        dump(name, obj)

    # ---------------- last ~1 year of closes for watchlists (sparklines, since-added, stock-card chart)
    def rd(v):
        if v is None or not np.isfinite(v):
            return None
        v = round(float(v), 0 if v >= 1000 else 1 if v >= 100 else 2)
        return int(v) if v == int(v) else v
    tail = Ca.iloc[-260:]
    closes = {"dates": list(tail.index), "c": {s: [rd(v) for v in tail[s].tolist()] for s in A}}
    if bench in W["close"]:
        closes["c"][bench] = [rd(v) for v in W["close"][bench].reindex(tail.index).ffill().tolist()]
    dump("closes.json", closes)
    # instrument keys for the live Telegram alerts (telegram_alerts.py --live); changes rarely
    if "key" in u.columns:
        uk = u.loc[u.kind == "stock", ["symbol", "key"]].dropna().sort_values("symbol")
        uk.to_csv(CFG / "upstox_keys.csv", index=False)
        # update 50: the same keys for the browser - the Watchlists tab's "Refresh prices" button asks Upstox's
        # public candle service for the stocks in the open list only. Instrument codes, not credentials.
        dump("ukeys.json", dict(zip(uk["symbol"], uk["key"])))
    dump("adj.json", PA.site_file(ADJ, last))
    print("scans: " + ", ".join(f"{k}={len(v)}" for k, v in scans["hits"].items()))
    print(f"breadth today: >50DMA {breadth['a50'][-1]}%  >200DMA {breadth['a200'][-1]}%  "
          f"A/D {breadth['adv'][-1]}/{breadth['dec'][-1]}")


if __name__ == "__main__":
    main()
