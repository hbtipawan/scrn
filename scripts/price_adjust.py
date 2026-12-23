"""Corporate actions the price source does not adjust for, and the split/bonus factors the website needs.

Upstox adjusts its history for splits and bonus issues, NOT for demergers, rights issues or very large special
dividends. Left alone, a spin-off looks like a crash (HEGAM -63% in a day) and spoils the stock's returns, RS, stage
and 52-week distance for a year, and its industry's averages too.

config/nse/price_adjust.csv is a permanent list, one row per event:
  symbol, ex, kind, k, q, source
  k = what earlier PRICES are multiplied by      (demerger, rights: ex-day open / previous close, an estimate that
                                                  includes that morning's market move; bonus 1:1: 0.5; split 10->2: 0.2)
  q = what earlier SHARE COUNTS are multiplied by (1 for a demerger or rights issue; 2 for a bonus 1:1)

New rows are added by themselves on every run:
  * from NSE's corporate-action list (config/nse/corp_actions.json): splits, bonuses, demergers, rights;
  * by the price rule: a stock outside F&O cannot open more than 20% down in an ordinary session (NSE price bands),
    so an opening gap below -20.5% between two consecutive sessions is a corporate action.
A row is applied only while the price file still shows the gap, so nothing is adjusted twice if the source ever does
it itself - and a split or bonus the source is late with is adjusted here on the ex-date.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config"
FILE = CFG / "nse" / "price_adjust.csv"
COLS = ["symbol", "ex", "kind", "k", "q", "source"]
MIN_GAP = 0.05          # demerger / rights: smaller opening gaps than 5% are left alone (cannot be told from the market)
NEW_DAYS = 15           # the price rule adds events of the last 15 calendar days only


def ledger():
    if not FILE.exists():
        return pd.DataFrame(columns=COLS)
    return pd.read_csv(FILE, dtype={"symbol": str, "ex": str}, comment="#")[COLS]


def _official():
    """Rows of NSE's corporate-action list -> (symbol, ex, kind, k or None, q)."""
    f = CFG / "nse" / "corp_actions.json"
    if not f.exists():
        return []
    out = []
    for r in json.loads(f.read_text()).get("rows", []):
        s = str(r.get("subject", ""))
        if r["kind"] == "bonus":
            m = re.search(r"(\d+)\s*:\s*(\d+)", s)
            if m and int(m[2]):
                f_ = (int(m[1]) + int(m[2])) / int(m[2])
                out.append((r["symbol"], r["ex"], "bonus", 1 / f_, f_))
        elif r["kind"] == "split":
            m = re.search(r"from\s*(?:rs\.?|re\.?|₹)?\s*([\d.]+).*?to\s*(?:rs\.?|re\.?|₹)?\s*([\d.]+)", s.lower())
            if m and float(m[2]) > 0 and float(m[1]) != float(m[2]):
                f_ = float(m[1]) / float(m[2])
                out.append((r["symbol"], r["ex"], "split", 1 / f_, f_))
        elif r["kind"] in ("demerger", "rights"):
            out.append((r["symbol"], r["ex"], r["kind"], None, 1.0))
    return out


def update(p):
    """Add events that are new since the last run. p: price file sorted by symbol, date with columns pc (previous close)."""
    L = ledger()
    have = set(zip(L.symbol, L.ex, L.kind))
    new, day = [], p.set_index(["symbol", "date"])[["open", "pc"]]
    names, last = set(p.symbol), p.date.max()
    for s, ex, kind, k, q in _official():
        if s not in names or (s, ex, kind) in have:
            continue
        if k is None:                                    # demerger, rights: known only once the ex-day has traded
            if ex > last or (s, ex) not in day.index:
                continue
            o, pc = day.loc[(s, ex)]
            if not (pc > 0) or not (o / pc < 1 - MIN_GAP):
                continue
            k = o / pc
        new.append((s, ex, kind, round(k, 6), round(q, 6), "NSE corporate actions"))
    fo_f = CFG / "nse" / "fo_list.csv"
    fo = set(pd.read_csv(fo_f)["symbol"].astype(str)) if fo_f.exists() else set()
    since = (pd.Timestamp(last) - pd.Timedelta(days=NEW_DAYS)).date().isoformat()
    g = p[(p.date >= since) & (p.open / p.pc < 0.795) & p.consec & ~p.symbol.isin(fo) & p.is_stock]
    known = set(zip(L.symbol, L.ex)) | {(x[0], x[1]) for x in new}
    for r in g.itertuples():
        if (r.symbol, r.date) not in known:
            new.append((r.symbol, r.date, "unknown", round(r.open / r.pc, 6), 1.0, "price rule: opened over 20% down"))
            print(f"CHECK: {r.symbol} opened {100 * (r.open / r.pc - 1):.0f}% down on {r.date} with no action in NSE's list - adjusted")
    if new and fo:                                       # without the F&O list the price rule cannot be trusted
        L = pd.concat([L, pd.DataFrame(new, columns=COLS)], ignore_index=True) if len(L) else pd.DataFrame(new, columns=COLS)
        L = L.drop_duplicates(["symbol", "ex", "kind"]).sort_values(["ex", "symbol"])
        L.to_csv(FILE, index=False)
        print(f"price_adjust.csv: {len(new)} new event(s): {', '.join(sorted({x[0] for x in new}))}")
    return L


def apply(p, kinds):
    """Adjust the price frame. Returns (frame, [events applied])."""
    p = p.sort_values(["symbol", "date"], kind="stable").reset_index(drop=True)
    g = p.groupby("symbol", sort=False)
    p["pc"] = g["close"].shift(1)
    cal = {d: i for i, d in enumerate(sorted(p.date.unique()))}
    di = p.date.map(cal)
    p["consec"] = di - di.groupby(p.symbol, sort=False).shift(1) == 1
    p["is_stock"] = p.symbol.map(kinds).fillna("stock").eq("stock")
    L = update(p)
    done = []
    pos = {s: (ix[0], ix[-1]) for s, ix in p.groupby("symbol", sort=False).indices.items()}
    # several events on one day (Bosch 23 Dec 2026: split and bonus) act together
    for (s, ex), e in L.groupby(["symbol", "ex"]):
        if s not in pos:
            continue
        a, b = pos[s]
        d = p.date.iloc[a:b + 1]
        n = int((d < ex).sum())
        if n == 0 or n > b - a:                          # no history before it, or not traded since
            continue
        i = a + n                                        # first bar on or after the ex-date
        k, q = float(e.k.prod()), float(e.q.prod())
        gap = p.open.iat[i] / p.close.iat[i - 1]
        if not (0.8 < gap / k < 1.25) or abs(gap / k - 1) > abs(gap - 1):
            continue                                     # the source has already adjusted it
        p.loc[a:i - 1, ["open", "high", "low", "close"]] *= k
        if q != 1:
            p.loc[a:i - 1, "volume"] *= q
        done.append({"s": s, "ex": ex, "kind": "+".join(e.kind), "k": round(k, 4)})
    print(f"corporate actions adjusted here: {len(done)}" + (" (" + ", ".join(f"{x['s']} {x['ex']}" for x in done[-12:]) + ")" if done else ""))
    return p.drop(columns=["pc", "consec", "is_stock"]), done


def site_file(done, asof, days=800):
    """adj.json: for each stock its events [ex, k, q, adjusted here 0/1] - used by the browser and the Telegram bot to
    move saved entry prices, stops, pivots and targets on the ex-date. Includes announced splits / bonuses ahead."""
    L = ledger()
    since = (pd.Timestamp(asof) - pd.Timedelta(days=days)).date().isoformat()
    here = {(x["s"], x["ex"]) for x in done}
    out = {}
    for (s, ex), e in L[L.ex >= since].groupby(["symbol", "ex"]):
        q = float(e.q.prod())
        if q == 1 and (s, ex) not in here:
            continue
        out.setdefault(s, []).append([ex, round(float(e.k.prod()), 6), round(q, 6), "+".join(e.kind)])
    return {"asof": asof, "s": out}
