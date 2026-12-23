"""Trading-risk flags from NSE: surveillance (ASM, GSM, ESM, insolvency ...), price bands and promoter pledge.

  python scripts/risk_flags.py        -> config/nse/risk.csv (one row per stock) and config/nse/pledge_hist.csv

Sources (public NSE files; the last good copy is kept when one is not available, with its own date):
  content/cm/REG1_IND<ddmmyy>.csv             surveillance indicators; 100 or blank = not applicable
  content/equities/sec_list_<ddmmyyyy>.csv    price band of every security (2, 5, 10, 20, No Band)
  api/corporate-pledgedata                    promoter shares encumbered, from the latest shareholding filing
compute.py calls attach() to put them on the stock rows."""
import io
import json
import re
from datetime import timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NSE = ROOT / "config" / "nse"
FILE, HIST, META = NSE / "risk.csv", NSE / "pledge_hist.csv", NSE / "risk_meta.json"
HOSTS = ("https://nsearchives.nseindia.com", "https://nsearchives.nseindia.in")
SERIES = ["EQ", "BE", "BZ", "SM", "ST"]
# column of risk.csv -> how the header starts / what it contains (letters and digits only, lower case)
REG = {"gsm": r"^gsm$", "ltasm": r"longtermasm", "stasm": r"shorttermasm", "esm": r"^esm$", "ibc": r"insolvency",
       "dflt": r"^default$", "ica": r"^ica$", "pledge_sv": r"^pledge$", "addon": r"^addonpb", "loss": r"^lossmaking",
       "enc50": r"overallencumbered", "bz": r"^underbz", "fee": r"listingfee", "fnoexit": r"derivativecontracts"}
MUST = ("gsm", "ltasm", "stasm", "esm", "ibc")
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 6: "VI"}


def get(path):
    import requests
    from fetch_nse_daily import UA
    for h in HOSTS:
        for _ in range(2):
            try:
                r = requests.get(h + path, headers=UA, timeout=60)
                if r.status_code == 200 and len(r.content) > 5000 and b"<html" not in r.content[:300].lower():
                    return r.text
                if r.status_code == 404:
                    break
            except requests.RequestException:
                pass
    return None


def parse_reg(text):
    d = pd.read_csv(io.StringIO(text), dtype=str, skipinitialspace=True)
    key = {re.sub(r"[^a-z0-9]", "", str(c).lower()): c for c in d.columns}
    sym, ser = key["symbol"], key["series"]
    out = pd.DataFrame({"symbol": d[sym].str.strip(), "series": d[ser].str.strip()})
    for k, pat in REG.items():
        hit = [c for n, c in key.items() if re.search(pat, n)]
        if len(hit) != 1:
            if k in MUST:
                raise ValueError(f"surveillance file: column for {k} not found ({hit})")
            continue
        v = pd.to_numeric(d[hit[0]].str.strip(), errors="coerce")
        out[k] = v.where(v.between(0, 9))                       # 100 / blank = not applicable
    out = out[out.series.isin(SERIES)].drop_duplicates("symbol")
    if len(out) < 1500 or out.gsm.notna().mean() > .5 or out.ltasm.notna().mean() > .5:
        raise ValueError(f"surveillance file does not look right ({len(out)} stocks)")
    return out.drop(columns="series").set_index("symbol")


def parse_band(text):
    d = pd.read_csv(io.StringIO(text), dtype=str, skipinitialspace=True)
    d.columns = [str(c).strip().lower() for c in d.columns]
    d = d[d.series.str.strip().isin(SERIES)]
    b = d.band.str.strip()
    v = pd.to_numeric(b, errors="coerce").where(~b.str.lower().eq("no band"), 0)         # 0 = no fixed band (F&O stocks)
    s = pd.Series(v.to_numpy(), index=d.symbol.str.strip())
    s = s[~s.index.duplicated()].dropna()
    if len(s) < 1500 or not set(s.unique()) <= {0, 2, 5, 10, 20, 40}:
        raise ValueError(f"price-band file does not look right ({len(s)} stocks, bands {sorted(s.unique())[:9]})")
    return s


def norm(n):
    n = re.sub(r"\(.*?\)", " ", str(n).lower().replace("&", " and "))
    n = re.sub(r"[^a-z0-9 ]", " ", n)
    return " ".join(w for w in n.split() if w not in ("limited", "ltd", "the", "co", "company", "and"))


def parse_pledge(j, names):
    """names: {symbol: company name}. Pledge rows carry only the company name."""
    m, dup = {}, set()
    for s, n in names.items():
        k = norm(n)
        if k in m:
            dup.add(k)
        m[k] = s
    out = {}
    for r in j.get("data", []):
        k = norm(r.get("comName"))
        s = None if k in dup else m.get(k)
        try:
            enc, tot = float(r["percPromoterShares"]), float(r["percTotShares"])
        except (TypeError, ValueError, KeyError):
            continue
        if s and 0 <= enc <= 100:
            out[s] = (round(enc, 2), round(tot, 2), pd.to_datetime(r.get("shp"), format="%d-%b-%Y", errors="coerce"))
    d = pd.DataFrame.from_dict(out, orient="index", columns=["enc", "enc_tot", "shp"])
    if len(d) < 800:
        raise ValueError(f"pledge list: only {len(d)} companies matched")
    d["shp"] = d.shp.dt.strftime("%Y-%m-%d")
    return d


def main():
    from fetch_nse_daily import nse_api, today_ist
    old = pd.read_csv(FILE, dtype={"symbol": str}).set_index("symbol") if FILE.exists() else pd.DataFrame()
    meta = json.loads(META.read_text()) if META.exists() else {}
    t = today_ist()
    parts = {}

    def latest(name, path, parse):
        for back in range(8):
            d = t - timedelta(days=back)
            x = get(path(d)) if d.weekday() < 6 else None
            if x:
                parts[name], meta[name] = parse(x), d.isoformat()
                return
        print(f"{name}: no file in the last 8 days, keeping the one of {meta.get(name)}")
    for name, path, parse in (("surveillance", lambda d: f"/content/cm/REG1_IND{d:%d%m%y}.csv", parse_reg),
                              ("band", lambda d: f"/content/equities/sec_list_{d:%d%m%Y}.csv", parse_band)):
        try:
            latest(name, path, parse)
        except Exception as e:                       # a changed layout must never put wrong flags on the site
            print(f"{name}: {e}; keeping the one of {meta.get(name)}")
    try:
        u = pd.read_csv(ROOT / "cache" / "universe.csv", dtype=str)
        u = u[u.kind == "stock"]
        j = nse_api("corporate-pledgedata?index=equities")
        parts["pledge"] = parse_pledge(j or {}, dict(zip(u.symbol, u["name"])))
        meta["pledge"] = t.isoformat()
    except Exception as e:
        print(f"pledge: {e}; keeping the one of {meta.get('pledge')}")

    cols = {"surveillance": list(REG), "band": ["band"], "pledge": ["enc", "enc_tot", "shp"]}
    out = []
    for name, cc in cols.items():
        x = parts.get(name)
        if x is None:
            x = old.reindex(columns=cc) if len(old) else pd.DataFrame(columns=cc)
        out.append(x.to_frame("band") if isinstance(x, pd.Series) else x.reindex(columns=cc))
    d = pd.concat(out, axis=1).dropna(how="all").sort_index()
    d.index.name = "symbol"
    d.to_csv(FILE)
    META.write_text(json.dumps(meta))
    if "pledge" in parts:
        h = pd.read_csv(HIST, dtype=str) if HIST.exists() else pd.DataFrame(columns=["symbol", "shp", "enc"])
        n = parts["pledge"].reset_index(names="symbol")[["symbol", "shp", "enc"]].dropna().astype(str)
        h = pd.concat([h, n]).drop_duplicates(["symbol", "shp"], keep="last").sort_values(["symbol", "shp"])
        h.groupby("symbol").tail(6).to_csv(HIST, index=False)
    print(f"risk.csv: {len(d)} stocks; dates {meta}; ASM {int((d.ltasm.gt(0) | d.stasm.gt(0)).sum())}, GSM {int(d.gsm.notna().sum())}, "
          f"ESM {int(d.esm.gt(0).sum())}, band 5% or less {int(d.band.between(1, 5).sum())}, pledge 25%+ {int(d.enc.ge(25).sum())}")


def reasons(r):
    """[(level, short tag, plain words)] for one row; level 2 = serious, 1 = caution"""
    v = lambda k: None if pd.isna(r.get(k)) else int(r[k])
    out = []
    g, l, s, e = v("gsm"), v("ltasm"), v("stasm"), v("esm")
    if g is not None:
        out.append((2 if g else 1, f"GSM {g}", f"Graded surveillance (GSM), stage {ROMAN.get(g, g)}" if g else "Shortlisted for graded surveillance (GSM stage 0)"))
    if l:
        out.append((2 if l >= 3 else 1, f"ASM {ROMAN.get(l, l)}", f"Long-term additional surveillance (ASM), stage {ROMAN.get(l, l)}"))
    if s:
        out.append((2 if s >= 2 else 1, f"ST-ASM {ROMAN.get(s, s)}", f"Short-term additional surveillance (ASM), stage {ROMAN.get(s, s)}"))
    if e:
        out.append((2, f"ESM {ROMAN.get(e, e)}", f"Enhanced surveillance for micro and small companies (ESM), stage {ROMAN.get(e, e)}"))
    for k, tag, txt in (("ibc", "IBC", "Insolvency process (IBC) disclosed or under way"), ("dflt", "Default", "Has disclosed a default on debt"),
                        ("ica", "ICA", "Lenders' restructuring agreement (ICA)"), ("bz", "BZ", "In BZ/SZ series for not complying with listing rules")):
        if v(k) is not None:
            out.append((2, tag, txt))
    if v("pledge_sv") is not None:
        out.append((2, "High pledge", "Under NSE's surveillance for high promoter pledge"))
    for k, tag, txt in (("enc50", "Enc 50%+", "Encumbered shares are at least half of the company"), ("loss", "Loss-making", "Losses in at least 8 straight quarters"),
                        ("addon", "Add-on band", "Extra price-band limits apply"), ("fee", "Fee unpaid", "Annual listing fee not paid"),
                        ("fnoexit", "Leaving F&O", "To be removed from F&O")):
        if v(k) is not None:
            out.append((1, tag, txt))
    return sorted(out, key=lambda x: -x[0])


def attach(rows, last_bars, asof):
    """rows: stock rows of stocks.json. last_bars: {symbol: (previous close, high, low, close)} of the last session.
    Adds sv [[level, tag, words]], band, pl (% of promoter shares encumbered), pl4 (change in points), lk (U / L)."""
    if not FILE.exists():
        return None
    d = pd.read_csv(FILE, dtype={"symbol": str}).set_index("symbol")
    meta = json.loads(META.read_text()) if META.exists() else {}
    prev = {}
    if HIST.exists():
        h = pd.read_csv(HIST, dtype={"symbol": str})
        for s, g in h.sort_values("shp").groupby("symbol"):
            if len(g) > 1:
                prev[s] = round(float(g.enc.iloc[-1] - g.enc.iloc[-2]), 1)
    n = {"sv": 0, "tight": 0, "pledged": 0, "lock": 0}
    for r in rows:
        s = r["s"]
        if s not in d.index:
            continue
        x = d.loc[s]
        w = reasons(x)
        if w:
            r["sv"] = [list(z) for z in w]
            n["sv"] += 1
        if pd.notna(x.band):
            r["band"] = int(x.band)
            n["tight"] += int(0 < x.band <= 5)
        if pd.notna(x.enc):
            r["pl"] = float(x.enc)
            n["pledged"] += int(x.enc >= 25)
            if prev.get(s):
                r["pl4"] = prev[s]
        b = last_bars.get(s)
        if b and pd.notna(x.band) and x.band > 0 and b[0] and b[0] > 0:
            pc, hi, lo, c = b
            tick = max(.06, pc * .0011)                     # limits are rounded to the tick
            if c >= hi - 1e-6 and abs(c - pc * (1 + x.band / 100)) <= tick:
                r["lk"] = "U"
            elif c <= lo + 1e-6 and abs(c - pc * (1 - x.band / 100)) <= tick:
                r["lk"] = "L"
            n["lock"] += "lk" in r
    print(f"risk flags: {n}")
    return {**meta, **n}


if __name__ == "__main__":
    main()
