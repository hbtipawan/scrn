"""Run Pawan's VPCI Streamlit screener (vpci/ folder) headlessly every evening.

Nothing in vpci/ is modified. This script does what clicking "🚀 Run Market
Scan" in app.py does, with the app's default settings:
  data sources : Upstox → (Kite skipped, needs a daily token) → Yahoo fallback
  relaxed mode : off           parallel workers : 12
It runs the scan three times, one per combination of the app's sidebar toggles:
  completed   : "Screen the RUNNING week" OFF (the app's default after market close)
  running     : "Screen the RUNNING week" ON,  "Pro-rate partial-week volume" ON
  running_raw : "Screen the RUNNING week" ON,  "Pro-rate partial-week volume" OFF

The functions it calls (process_symbol, status_label, rank_stocks,
rank_g4_pending, market-cap enrichment ...) are read straight out of
vpci/app.py at run time, so edits to app.py carry over automatically.

Writes docs/data/vpci/{completed,running,running_raw}.json, plus a weekly sector-leadership
snapshot in docs/data/vpci/history/ (one file per week, the app's own format).

Run:  python scripts/vpci_app_run.py            (both modes)
      python scripts/vpci_app_run.py --limit 50 (quick test)
"""
import argparse
import ast
import json
import logging
import os
import sys
import time
import warnings
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "vpci"
OUT = ROOT / "docs" / "data" / "vpci"
IST = timezone(timedelta(hours=5, minutes=30))

warnings.filterwarnings("ignore")
for name in ("streamlit", "streamlit.runtime", "streamlit.runtime.scriptrunner_utils",
             "streamlit.runtime.caching", "streamlit.runtime.state"):
    logging.getLogger(name).setLevel(logging.ERROR)

os.chdir(APP_DIR)                     # app.py reads Stock_List.csv etc. from its own folder
sys.path.insert(0, str(APP_DIR))

import numpy as np                    # noqa: E402
import pandas as pd                   # noqa: E402
import streamlit as st                # noqa: E402

from vpci_engine import analyze_stock_v3, DEFAULT_PARAMS, MIN_BARS            # noqa: E402
from data_sources import fetch_weekly_any, load_upstox_instruments, get_diag  # noqa: E402
from signal_history import classify_fresh_v2, analyze_young_stock, YOUNG_MIN_BARS  # noqa: E402
from sector_history import (load_sector_map, attach_sector_columns,          # noqa: E402
                            build_sector_leadership, build_rotation_view)

# ── Pull functions and constants out of app.py without running its UI ──────────
WANTED = {"parse_mcap_to_crore", "mcap_score", "rank_stocks", "rank_g4_pending",
          "get_universe", "process_symbol", "status_label", "fetch_mcap", "format_mcap"}
CONSTS = {"UNIVERSE_FILES", "MARKET_FLAG"}
_src = (APP_DIR / "app.py").read_text(encoding="utf-8")
_tree = ast.parse(_src)
NS = {"np": np, "pd": pd, "st": st, "re": __import__("re"), "datetime": datetime,
      "analyze_stock_v3": analyze_stock_v3, "DEFAULT_PARAMS": DEFAULT_PARAMS, "MIN_BARS": MIN_BARS,
      "fetch_weekly_any": fetch_weekly_any, "classify_fresh_v2": classify_fresh_v2,
      "analyze_young_stock": analyze_young_stock, "YOUNG_MIN_BARS": YOUNG_MIN_BARS}
_found = set()
for node in ast.walk(_tree):
    if isinstance(node, ast.FunctionDef) and node.name in WANTED and node.name not in _found:
        node.col_offset = 0
        exec(compile(ast.Module(body=[node], type_ignores=[]), "app.py", "exec"), NS)
        _found.add(node.name)
    elif isinstance(node, ast.Assign) and any(getattr(t, "id", None) in CONSTS for t in node.targets):
        exec(compile(ast.Module(body=[node], type_ignores=[]), "app.py", "exec"), NS)
missing = WANTED - _found
if missing:
    sys.exit(f"app.py no longer defines: {', '.join(sorted(missing))} — update scripts/vpci_app_run.py")


# ── weekly bars from the site's own price file ─────────────────────────────────────────────────────────────────
# One price source for the whole site: cache/prices.csv.gz (NSE's official closes, demergers and late splits adjusted).
#   completed = Pawan's STUDY view, as in his app: a stock whose volume so far this week is already 25%+ of last week's
#               is shown on this week's unfinished candle (volume not scaled), to see what is coming up. Not for trades.
#   finished  = weeks that are really over (holidays counted): the trade view, and what the stock card, Screener,
#               watchlists, Telegram and the sector history use.
#   running   = the week so far; volume scaled by this week's real number of sessions (4 in a holiday week, not 5).
# BSE-only stocks are not in that file: they are still downloaded, and get the same two rules.
_ORIG_FETCH = fetch_weekly_any
_PX, _CAL, _HOL, _ASOF, _STUDY = {}, [], set(), None, False


def load_site_prices():
    global _CAL, _HOL, _ASOF
    f = ROOT / "cache" / "prices.csv.gz"
    if not f.exists():
        return
    import price_adjust as PA
    p = pd.read_csv(f, dtype={"symbol": str, "date": str})
    u = pd.read_csv(ROOT / "cache" / "universe.csv", dtype={"symbol": str})
    kinds = dict(zip(u.symbol, u.kind))
    p, _ = PA.apply(p, kinds)
    bench = p[p.symbol == "NIFTY 500"].date
    _CAL = sorted(set(bench)) or sorted(p.date.unique())
    _ASOF = _CAL[-1]
    p = p[p.date.isin(set(_CAL)) & (p.date >= (pd.Timestamp(_ASOF) - pd.Timedelta(days=760)).date().isoformat())
          & (p.close > 0) & p.symbol.map(kinds).eq("stock")]
    h = ROOT / "config" / "nse" / "holidays.json"
    _HOL = {x["date"] for x in json.loads(h.read_text()).get("trading", [])} if h.exists() else set()
    d = pd.to_datetime(p.date)
    wd = d.dt.weekday
    # weeks run Monday-Friday and are labelled by their Friday; a weekend session belongs to the week before it
    p = p.assign(wk=d + pd.to_timedelta(4 - wd, unit="D"))
    g = p.groupby(["symbol", "wk"], sort=True)
    w = g.agg(Open=("open", "first"), High=("high", "max"), Low=("low", "min"), Close=("close", "last"), Volume=("volume", "sum"))
    for s, x in w.groupby(level=0):
        _PX[s] = x.droplevel(0).astype(float)


def _week():
    """(Friday label of the latest session's week, sessions held so far, sessions in the whole week)"""
    d = pd.Timestamp(_ASOF)
    fri = d + pd.Timedelta(days=4 - d.weekday())
    days = [(fri - pd.Timedelta(days=k)).date().isoformat() for k in range(4, -1, -1)]
    held = [x for x in days if x in set(_CAL)]
    left = [x for x in days if x > _ASOF and x not in _HOL]
    return fri, len(held), len(held) + len(left)


def site_weekly(symbol, source_order, min_bars=MIN_BARS, live=False, project_volume=True):
    s = str(symbol).strip().upper()
    if not _PX:
        return _ORIG_FETCH(symbol, source_order, min_bars=min_bars, live=live, project_volume=project_volume)
    fri, held, total = _week()
    if s in _PX:
        w, src, exch = _PX[s].copy(), "Site prices", "NSE"
    else:
        w, src, exch = _ORIG_FETCH(symbol, source_order, min_bars=min_bars, live=True, project_volume=False)
        if w is None:
            return None, "", ""
        w = w.copy()
        w.index = pd.DatetimeIndex(w.index).normalize()
        w = w[w.index <= fri]
    if held < total and not live:                       # the running week is not a completed week
        last = w[w.index == fri]
        prev = w[w.index < fri]
        keep = _STUDY and len(last) and len(prev) and last.Volume.iloc[-1] >= .25 * prev.Volume.iloc[-1] > 0
        if not keep:
            w = prev
    want = fri if (live or held >= total) else fri - pd.Timedelta(days=7)
    w = w[(w.Close > 0) & (w.Volume > 0)]
    if len(w) < min_bars or w.index[-1] < want:        # not traded in the week looked at: no current signal
        return None, "", ""
    if live:
        raw, mult = float(w.Volume.iloc[-1]), 1.0
        if project_volume and 0 < held < total:
            mult = total / held
            w.iloc[-1, w.columns.get_loc("Volume")] = raw * mult
        w.attrs.update({"partial_week": held < total, "elapsed_sessions": held, "raw_partial_volume": raw,
                        "volume_projected": mult > 1, "projection_mult": round(mult, 2),
                        "week_confidence": round(held / total, 2) if total else 1.0, "asof": _ASOF})
    return w, src, exch


NS["fetch_weekly_any"] = site_weekly
process_symbol, status_label = NS["process_symbol"], NS["status_label"]
rank_stocks, rank_g4_pending = NS["rank_stocks"], NS["rank_g4_pending"]
fetch_mcap, format_mcap = NS["fetch_mcap"], NS["format_mcap"]
MARKET_FLAG = NS["MARKET_FLAG"]


def get_universe():
    syms, path = NS["get_universe"]()
    return syms, path or NS["UNIVERSE_FILES"][0]


def split(df):
    """DataFrame -> compact JSON-safe {columns, rows}."""
    if df is None or len(df) == 0:
        return {"columns": [], "rows": []}
    j = json.loads(df.to_json(orient="split", index=False, date_format="iso", force_ascii=False))
    return {"columns": j["columns"], "rows": j["data"]}


def run_scan(live, symbols, project_volume=True, workers=12):
    """Mirror of the `if run_scan:` block in app.py (checkpointing omitted)."""
    params = {**DEFAULT_PARAMS, "relaxed": False}
    results, young, failed = [], [], []
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(process_symbol, s, params, ["Upstox", "Kite", "Yahoo"], live, project_volume): s
                for s in symbols}
        for n, f in enumerate(as_completed(futs), 1):
            sym = futs[f]
            try:
                kind, r = f.result()
                if kind == "full" and r:
                    results.append(r)
                elif kind == "young" and r:
                    young.append(r)
                else:
                    failed.append(sym)
            except Exception:
                failed.append(sym)
            if n % 400 == 0:
                print(f"  [{'running' if live else 'completed'}] {n}/{len(symbols)}  {time.time() - t0:.0f}s", flush=True)
    df = pd.DataFrame(results)
    if len(df):
        df["status"] = df.apply(status_label, axis=1)
        df = df.sort_values(["gate_count", "pct_near_52w"], ascending=[False, False])
    return df, pd.DataFrame(young), failed, round(time.time() - t0)


def bar_week(df, live):
    """Monday–Friday (IST) of the most common latest weekly bar, and whether it is unfinished."""
    if "week_ending" not in df:
        return None
    ts = pd.Timestamp(df["week_ending"].mode().iloc[0])
    if live:                          # W-FRI resample: label is the Friday
        fri = ts
    else:                             # Upstox weekly candle: Monday 00:00 IST stored as Sunday 18:30 UTC
        mon = (ts + pd.Timedelta(hours=5, minutes=30)).normalize()
        mon = mon + pd.Timedelta(days=(7 - mon.weekday()) % 7) if mon.weekday() != 0 else mon
        fri = mon + pd.Timedelta(days=4)
    today = pd.Timestamp(datetime.now(IST).date())
    return {"monday": (fri - pd.Timedelta(days=4)).date().isoformat(), "friday": fri.date().isoformat(),
            "unfinished": bool(today < fri or (today == fri and datetime.now(IST).hour < 16))}


def enrich(df_sorted, mcap_dict, upath):
    """Market-cap + company-name enrichment, as in app.py."""
    df_sorted = df_sorted.copy()
    df_sorted["raw_mcap"] = df_sorted["symbol"].map(mcap_dict).fillna(0)
    df_sorted["Market Cap"] = df_sorted["raw_mcap"].apply(format_mcap)
    df_sorted = df_sorted.drop(columns=["raw_mcap"])
    try:
        uni = pd.read_csv(upath)
        uni.columns = [str(c).strip() for c in uni.columns]
        if {"companyId", "Name"}.issubset(uni.columns):
            name_map = dict(zip(uni["companyId"].astype(str).str.strip().str.upper(), uni["Name"]))
            df_sorted.insert(1, "Company Name", df_sorted["symbol"].str.upper().map(name_map).fillna(""))
    except Exception:
        pass
    return df_sorted


def with_sector(df, sector_map):
    """Display-only: add Sector / Industry from Stock_List.csv to each result row."""
    if sector_map is None or sector_map.empty or "symbol" not in df:
        return df
    m = sector_map.set_index("symbol")
    out = df.copy()
    key = out["symbol"].astype(str).str.strip().str.upper()
    out["Sector"] = key.map(m["sector"]).fillna("")
    out["Industry"] = key.map(m["industry"]).fillna("")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--modes", default="completed,finished,running,running_raw")
    a = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "history").mkdir(exist_ok=True)
    symbols, upath = get_universe()
    if a.limit:
        symbols = symbols[:a.limit]
    load_site_prices()
    # liquid stocks missing from the app's own list (new listings, renamed companies) are scanned too
    extra = {}
    sj = ROOT / "docs" / "data" / "stocks.json"
    if sj.exists() and not a.limit:
        have = {str(s).strip().upper() for s in symbols}
        for r in json.loads(sj.read_text()):
            if r.get("lq") != 0 and r["s"].upper() not in have and r["s"] in _PX:
                extra[r["s"]] = r
        symbols = list(symbols) + sorted(extra)
        print(f"added {len(extra)} liquid stocks that are not in {Path(upath).name}")
    inst = load_upstox_instruments()
    print(f"Universe {len(symbols)} symbols from {upath}; Upstox master "
          f"{len(inst.get('NSE', {})):,} NSE + {len(inst.get('BSE', {})):,} BSE")

    scans = {}
    for mode in a.modes.split(","):
        # running     = "Screen the RUNNING week" ON, "Pro-rate partial-week volume" ON
        # running_raw = "Screen the RUNNING week" ON, "Pro-rate partial-week volume" OFF
        global _STUDY
        _STUDY = mode == "completed"
        df, young, failed, secs = run_scan(mode.startswith("running"), symbols,
                                           project_volume=(mode != "running_raw"))
        scans[mode] = (df, young, failed, secs)
        print(f"{mode}: {len(df)} analysed, {len(young)} young, {len(failed)} failed, {secs}s")

    # Market cap once for every 5+ gate stock in either scan (yfinance, as in app.py)
    need = []
    for df, *_ in scans.values():
        if len(df):
            need += [(r["symbol"], r.get("exchange", "NSE")) for _, r in df[df["gate_count"] >= 5].iterrows()]
    need = list(dict.fromkeys(need))
    mcap_dict = {}
    if need:
        t0 = time.time()
        with ThreadPoolExecutor(max_workers=5) as ex:
            for fut in as_completed([ex.submit(fetch_mcap, s, e) for s, e in need]):
                try:
                    sym, mval = fut.result()
                    mcap_dict[sym] = mval
                except Exception:
                    pass
        print(f"Market cap for {len(need)} stocks in {time.time() - t0:.0f}s "
              f"({sum(1 for v in mcap_dict.values() if v)} found)")

    sector_map = load_sector_map(upath)
    if extra and not sector_map.empty:
        add = pd.DataFrame([{"symbol": s, "name": r.get("n") or "", "sector": r.get("sec") or "Unknown",
                             "industry": r.get("ind") or "Unknown"} for s, r in extra.items()])
        sector_map = pd.concat([sector_map, add], ignore_index=True)
    now = datetime.now(IST)
    for mode, (df, young, failed, secs) in scans.items():
        out = {"mode": mode, "live": mode.startswith("running"), "project_volume": mode != "running_raw",
               "scan_time": now.strftime("%Y-%m-%d %H:%M IST"), "seconds": secs,
               "universe_file": Path(upath).name, "total": len(df) + len(failed), "failed": sorted(failed)}
        if len(df) == 0:
            out.update({"results": split(None), "young": split(young), "ranked": split(None),
                        "g4": split(None), "sector": {}})
        else:
            df = enrich(df, mcap_dict, upath)
            if "Company Name" in df and extra:
                df["Company Name"] = [n or (extra.get(s) or {}).get("n", "") for n, s in zip(df["Company Name"], df["symbol"])]
            ranked = rank_stocks(df, include_relaxed=False)
            g4 = rank_g4_pending(df)
            lead = build_sector_leadership(attach_sector_columns(df, sector_map)) if not sector_map.empty else None
            out.update({
                "week_ending": str(df["week_ending"].mode().iloc[0]) if "week_ending" in df else None,
                "bar_week": {**(bar_week(df, True) or {}), "unfinished": bool(mode.startswith("running") and _PX and _week()[1] < _week()[2])},
                **({"study": {"friday": str(_week()[0].date()), "open": bool(_week()[1] < _week()[2]),
                              "n": int((pd.to_datetime(df["week_ending"]) == _week()[0]).sum())}} if mode == "completed" and _PX else {}),
                "source_counts": df["source"].value_counts().to_dict() if "source" in df else {},
                "exchange_counts": df["exchange"].value_counts().to_dict() if "exchange" in df else {},
                "results": split(with_sector(df, sector_map)),
                "young": split(young.sort_values(["accumulating", "vpci"], ascending=[False, False])
                               if len(young) else young),
                "ranked": split(ranked), "g4": split(g4),
                "sector": {k: split(v) for k, v in lead.items()} if lead else {},
            })
            # Weekly snapshot (completed-week scan only), app's own schema,
            # one file per week: re-runs during the week overwrite it.
            if mode == "finished" and lead is not None and lead["sector_both"]["stocks_passing"].sum() > 0:
                wk = pd.Timestamp(out["week_ending"]) if out.get("week_ending") else pd.Timestamp(now.date())
                friday = (wk + pd.offsets.Week(weekday=4)) if wk.weekday() != 4 else wk
                snap = {"scan_date": friday.date().isoformat(),
                        "scan_timestamp": now.isoformat(timespec="seconds"), "market": MARKET_FLAG,
                        **{k: lead[k].to_dict(orient="records")
                           for k in ("sector_both", "industry_both", "sector_either", "industry_either")}}
                (OUT / "history" / f"sector_{snap['scan_date']}_{MARKET_FLAG}.json").write_text(
                    json.dumps(snap, indent=1, default=str))
        (OUT / f"{mode}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":"), default=str))

    # Rotation view across saved weeks (app's build_rotation_view)
    hist = []
    for f in sorted((OUT / "history").glob("sector_*.json")):
        try:
            hist.append(json.loads(f.read_text()))
        except Exception:
            pass
    rot = build_rotation_view(hist, top_n=12)
    rotation = {"weeks": len(hist), "table": split(rot.reset_index()) if not rot.empty else split(None)}
    if not rot.empty and rot.shape[1] >= 2:
        delta = (rot.iloc[:, -1] - rot.iloc[:, -2]).sort_values(ascending=False)
        rotation["rot_in"] = [[k, int(v)] for k, v in delta[delta > 0].head(8).items()]
        rotation["rot_out"] = [[k, int(v)] for k, v in delta[delta < 0].head(8).items()]
    (OUT / "rotation.json").write_text(json.dumps(rotation, separators=(",", ":"), default=str))
    diag = get_diag()
    if len(diag):
        print(f"Fetch diagnostics: {len(diag)} entries; reasons: {diag['reason'].value_counts().head(3).to_dict()}")


if __name__ == "__main__":
    main()
