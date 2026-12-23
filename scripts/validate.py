"""Last check before the site is published:  python scripts/validate.py
Stops the job (exit 1, the site keeps its last good data) when the day is wrong or half filled. Smaller gaps are published
with a plain note at the top of the page (meta.json -> health)."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D, CFG = ROOT / "docs" / "data", ROOT / "config"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
SECTIONS = {"fund": "Fundamentals", "bases": "Long bases", "stage2": "Stage 2", "results": "Results", "mf": "Fund flows",
            "rs": "RS history", "dlv": "Delivery", "idx": "Index valuations", "corp": "Corporate actions", "grp": "Group charts",
            "pat": "Patterns", "vcp": "VCP", "up": "Upside", "mb": "Multibagger", "sc": "Stock charts", "vcp2": "Rule-based VCP",
            "cmp": "Compare lines", "stg": "Stages", "mkt": "Markets", "emax": "EMA crosses", "pfa": "Portfolio scores", "mtc": "Mentors TC", "k15": "PKC 15"}


def J(n):
    f = D / n
    try:
        return json.loads(f.read_text()) if f.exists() else None
    except ValueError:
        return None


def day(s):
    return f"{dt.date.fromisoformat(s):%d %b}"


def check(now=None):
    now = now or dt.datetime.now(IST)
    stop, warn = [], []
    m, S, B, C = J("meta.json"), J("stocks.json"), J("breadth.json"), J("closes.json")
    if any(k is None for k in (m, S, B, C)):
        return ["a core file (meta, stocks, breadth or closes) is missing"], warn, m
    h = CFG / "nse" / "holidays.json"
    hol = {x["date"] for x in json.loads(h.read_text()).get("trading", [])} if h.exists() else set()
    d = now.date()
    if now.hour * 60 + now.minute < 16 * 60 + 25:
        d -= dt.timedelta(1)
    while d.weekday() > 4 or d.isoformat() in hol:
        d -= dt.timedelta(1)
    asof = m["asof"]
    if asof < d.isoformat():
        stop.append(f"prices end on {asof}, expected {d}")
    if m["stocks_with_data"] < 2400:
        stop.append(f"only {m['stocks_with_data']} stocks have prices")
    if (m.get("failed") or 0) > 0.02 * m["stocks_with_data"]:
        stop.append(f"{m['failed']} downloads failed")
    flat = sum(1 for s in S if (s.get("r") or {}).get("1D") == 0) / max(1, len(S))
    if flat > 0.06:
        stop.append(f"{flat:.0%} of stocks unchanged today: today's candles are missing")
    if B["dates"][-1] != asof or C["dates"][-1] != asof:
        stop.append("files disagree on the date")
    # no unexplained crash: a gap this deep outside F&O is a corporate action nobody adjusted
    fno = set(m.get("fno") or [])
    bad = [s["s"] for s in S if (s.get("r") or {}).get("1D") is not None and s["r"]["1D"] < -21 and s["s"] not in fno]
    if bad:
        warn.append(f"Unexplained falls of over 21%, check for a corporate action: {', '.join(bad[:5])}")
    for k, name in (("dlv", "Delivery scans"), ("idx", "India VIX and index P/E")):
        if m.get(k) and m[k].get("asof") != asof:
            warn.append(f"{name} are from {day(m[k]['asof'])}")
    lost = [n for k, n in SECTIONS.items() if not m.get(k)]
    if lost:
        warn.append(f"Not available today: {', '.join(lost)}")
    V = J("vpci/finished.json")
    if not V or V.get("scan_time", "")[:10] < asof:
        warn.append("The VPCI scan did not run today")
    rk = m.get("risk") or {}
    for k, name in (("surveillance", "Surveillance flags"), ("band", "Price bands")):
        if not rk.get(k):
            warn.append(f"{name} are not available")
        elif (dt.date.fromisoformat(asof) - dt.date.fromisoformat(rk[k])).days > 4:
            warn.append(f"{name} are from {day(rk[k])}")
    if m.get("k15") and m["k15"].get("gold") != asof:
        warn.append("GOLDBEES price is not available today" if not m["k15"].get("gold") else f"GOLDBEES price is from {day(m['k15']['gold'])}")
    st = CFG / "nse" / "status.json"
    cc = json.loads(st.read_text()).get("close_check", {}) if st.exists() else {}
    n = cc.get("checked") if cc.get("date") == asof else 0
    if not n:
        warn.append("Closing prices not yet checked against NSE's official file")
    m["health"] = {"warn": warn, "closes": n or 0}
    return stop, warn, m


if __name__ == "__main__":
    stop_, warn_, meta = check()
    if meta and not stop_:
        (D / "meta.json").write_text(json.dumps(meta, separators=(",", ":"), allow_nan=False))
    print("STOP:", stop_ or "nothing")
    print("NOTE:", warn_ or "nothing")
    sys.exit(1 if stop_ else 0)
