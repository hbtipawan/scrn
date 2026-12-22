"""VCP scanner, rule-based (Scanners -> VCP scanner): Mark Minervini's volatility contraction pattern, turned into
exact rules and tested point-in-time on NSE daily bars 2010-2026 (config/vcp_rules_evidence.json has the results,
how far they can be trusted, and what they do not cover).

December 2026 rebuild. The old detector counted the stock's own last bar as a contraction, so the pivot it told you
to buy above was often just today's intraday high: on a test of recent sessions 51% of listed bases ended in a
one-bar "contraction" and 44% of them would not have passed the rules at all without it. Measured against the right
control - every stock that passed the trend template with the same RS rating on the same day - the old scanner added
nothing (-0.03% per trade, t -0.15). This version finds real bases, and what it lists is graded by how much of the
evidence each one carries.

A stock is listed when, on the last session:
  trend      the Trend Template: close > 50-day > 150-day > 200-day average, the 200-day average higher than 66
             sessions ago, close at least 30% above the 52-week low and within 25% of the 52-week high - and it must
             have held on at least 80% of the sessions in the base, not only today. RS rating 70+;
  base       starts at a high that has not been exceeded since and that was followed by a 5%+ decline; the longest
             such base at least 10 sessions long wins. The stock rose 30%+ into that high (from the lowest low of
             the 126 sessions before it);
  contractions  a zigzag inside the base: a pullback counts when price then rises 5%+ off its low, a new pullback
             starts when price falls 5%+ off a high. Needed: 2 to 6 contractions, the first at most 35% deep, the
             last at most 10% and at most 0.60x the first, each at most 1.05x the one before with at most one
             exception;
  real final contraction  the last one must span at least 4 sessions, its low must be before today, and it must be
             at least max(2%, half the 20-day average daily range) deep. Today's own bar can never be a contraction;
  pivot      the high of the FINAL contraction - never the base high.
Status:
  setting up   the close is inside the last contraction (at or under the pivot, at or above its low);
  breakout     yesterday's base passed every rule, today closed above its pivot, at most 5% above it, on 1.4x+ the
               50-day average volume;
  gap-through  the same but the close is more than 5% above the pivot. Shown apart: it is past the buy zone.
Grade (what the test supports, strongest first):
  A  RS 80+, volume contracting through every pullback, and each contraction's low at or above the one before;
  B  RS 80+ and volume contracting through every pullback;
  C  RS 80+, geometry only - the volume test did not pass;
  D  RS 70-79, geometry only;
  W  watch: a real base with contractions that shrink, but the last one is not yet tight enough against the first
     (0.60x) or the trend template did not hold through the base. Weaker evidence (+1.2% against the control, where
     A-D sit at +3 to +4%); shown so the tab still has something to follow on the many days with no graded base.
Plan shown: buy above the pivot (up to 5% over it); stop 8% under the entry. The final contraction's low is offered
as the alternative stop: it risks about half as much per trade, but it is hit more often.

WHAT THE TEST ACTUALLY FOUND, and what it did not (the full version is in the evidence file, which the tab shows):
grade A and B beat that control by about +3 to +4% per trade once repeat signals in the same stock are collapsed
to one, with a confidence interval running from roughly 0% to +10%; the result is carried by 2017, 2021 and 2023,
and removing those three years removes it. The win rate is 42.7% and the median trade is the stop: the money is in
a few large winners. It does worst in broad recovery rallies (2014 and 2020 were about 10 points behind the
control). The history holds only stocks listed today, so every absolute number is flattered by survivorship.
Treat the grades as a ranking of evidence, not as a promise.

compute.py calls build(). The detector is the one used in the research run (/home/claude/vcp/exp/core.py), ported
here bar for bar and checked row for row against it."""
import numpy as np
import pandas as pd

ZZ = 0.05              # zigzag reversal
WMAX = 250             # how far back a base may start
MIN_LEN = 10           # shortest base, in sessions
MAXCAND = 24           # candidate base starts examined
NC = 14                # contraction slots
MIN_T, MAX_T = 2, 6
MAX_T_SEL = 10         # the base is chosen with this loose limit, then 2..6 is enforced as a rule (as tested)
D1_MAX, DK_MAX = 0.35, 0.10
GEO_MAX = 0.60         # last contraction, as a share of the first
SHRINK_MAX, SHRINK_OVER = 1.05, 1   # each contraction vs the one before, and how many may exceed it
MINSPAN = 4            # sessions the final contraction must span
ADV_MIN = 0.30
RS_MIN, RS_GOOD = 70, 80
TT_FRAC = 0.80         # share of the base's sessions the trend template must hold on
TT_SLOPE = 66          # the 200-day average must be above its value this many sessions back
VOL_STEP, VOL_LAST = 1.10, 0.80     # per-contraction volume: step up allowed, and last vs first
BO_VOL, BO_EXT = 1.4, 1.05


def _sma(a, n, mp=None):
    return pd.Series(a).rolling(n, min_periods=mp or n).mean().to_numpy()


def zigzag(H, L, V, s, t, zz=ZZ):
    """The contraction sequence of the base [s..t]. Returns a dict, or None if there is none.

    Each contraction q runs from the swing high pk[q] (at pkbar[q]) down to the trough tro[q] (at trbar[q]).
    The last one is the most recent CONFIRMED swing high and the lowest low after it, so the stock's own last
    bar can never be a contraction of its own.
    """
    dep, tro, pk, pkbar, trbar, vol = [], [], [], [], [], []
    nd = 0
    P, Pbar, mode, trough, ti, peak, pi = H[s], s, 0, 1e18, s, H[s], s

    def push(p, pbar, tr, tbar):
        if nd < NC:
            dep.append((p - tr) / p if p > 0 else 0.0)
            tro.append(tr); pk.append(p); pkbar.append(pbar); trbar.append(tbar)
            w = V[pbar:tbar + 1]
            w = w[~np.isnan(w)]
            vol.append(float(w.mean()) if len(w) else np.nan)

    for k in range(s + 1, t + 1):
        h, l = H[k], L[k]
        if h != h:
            continue
        if mode == 0:
            if l < trough:
                trough, ti = l, k
            if trough < 1e17 and h >= trough * (1.0 + zz):
                push(P, Pbar, trough, ti)
                nd += 1
                mode, peak, pi = 1, h, k
        else:
            if h > peak:
                peak, pi = h, k
            if l <= peak * (1.0 - zz):
                P, Pbar, mode, trough, ti = peak, pi, 0, l, k
    if mode == 0:
        # the open pullback: its high already saw a >= zz decline, so it is a real contraction
        if nd < NC:
            push(P, Pbar, trough if trough < 1e17 else np.nan, ti)
        nd += 1
    if nd < 1 or nd > NC or not dep:
        return None
    k = len(dep)
    return {"k": k, "dep": dep, "tro": tro, "pk": pk, "pkbar": pkbar, "trbar": trbar, "vol": vol,
            "piv": pk[k - 1], "pivbar": pkbar[k - 1], "low": tro[k - 1], "lowbar": trbar[k - 1]}


def base_at(H, L, V, adr_t, t, min_len=MIN_LEN, zz=ZZ):
    """The base ending at bar t: the longest candidate that passes the structural rules, or None.

    A candidate start is a high not exceeded since, followed by a decline of at least zz, at least min_len back.
    """
    lob = max(0, t - WMAX + 1)
    cand, rmax, rmin = [], -1e308, 1e308
    for k in range(t, lob - 1, -1):
        h, l = H[k], L[k]
        if l == l and l < rmin:
            rmin = l
        if h == h:
            if h >= rmax and (t - k) >= min_len and rmin <= h * (1.0 - zz):
                if len(cand) < MAXCAND:
                    cand.append(k)
            if h > rmax:
                rmax = h
    dmin = max(0.02, 0.5 * adr_t) if adr_t == adr_t else 0.02
    for s in reversed(cand):                      # earliest first: the longest base wins
        z = zigzag(H, L, V, s, t, zz)
        if z is None:
            continue
        k = z["k"]
        if k < MIN_T or k > MAX_T_SEL:
            continue
        d0 = z["dep"][0]
        if d0 != d0 or d0 > D1_MAX:
            continue
        if z["lowbar"] >= t:                      # the base is still falling: no pivot yet
            continue
        if z["lowbar"] - z["pivbar"] + 1 < MINSPAN:
            continue
        if z["pivbar"] <= s:                      # the pivot must be inside the base, not its left edge
            continue
        if z["dep"][k - 1] < dmin:
            continue
        z["s"] = s
        return z
    return None


def features(H, L, C, V, adr, ttv, s200, t, z):
    """Every rule of the base as a separate recorded quantity, so the browser can relax any of them."""
    s, k, dep, tro, vol = z["s"], z["k"], z["dep"], z["tro"], z["vol"]
    lo = L[max(0, s - 126):s + 1]
    lo = lo[~np.isnan(lo)]
    mn = lo.min() if len(lo) else np.nan
    adv = H[s] / mn - 1.0 if mn == mn and mn > 0 else np.nan
    mx, nover = (-1e308, 0)
    for q in range(1, k):
        r = dep[q] / dep[q - 1] if dep[q - 1] > 0 else 9.0
        mx = max(mx, r)
        nover += r > 1.0
    if k < 2:
        mx = 9.0
    geo = bool(dep[0] > 0 and dep[k - 1] <= GEO_MAX * dep[0])
    hl = all(tro[q] >= tro[q - 1] * 0.999 for q in range(1, k))
    volmono = True
    for q in range(1, k):
        if not (vol[q] == vol[q] and vol[q - 1] == vol[q - 1]):
            volmono = False
        elif vol[q] > VOL_STEP * vol[q - 1]:
            volmono = False
    vlf = vol[k - 1] / vol[0] if (vol[0] == vol[0] and vol[0] > 0) else np.nan
    mid = s + (t - s) // 2
    dv, dn, uv, un = 0.0, 0, 0.0, 0
    for q in range(max(mid, 1), t + 1):
        if C[q] == C[q] and C[q - 1] == C[q - 1] and V[q] == V[q]:
            if C[q] < C[q - 1]:
                dv += V[q]; dn += 1
            elif C[q] > C[q - 1]:
                uv += V[q]; un += 1
    dnup = (dv / dn) / (uv / un) if (dn > 0 and un > 0 and uv > 0) else np.nan
    ttfrac = float(ttv[s:t + 1].mean()) if t >= s else 0.0
    tt66 = bool(t >= TT_SLOPE and s200[t] == s200[t] and s200[t - TT_SLOPE] == s200[t - TT_SLOPE]
                and s200[t] > s200[t - TT_SLOPE])
    return {"adv": adv, "mx": mx, "nover": int(nover), "geo": geo, "hl": bool(hl),
            "volmono": bool(volmono), "vlf": vlf, "dnup": dnup, "ttfrac": ttfrac, "tt66": tt66}


def grade_of(f, rs):
    """A/B/C/D, or None when the base does not clear the geometry every listed row must have."""
    if not (MIN_T <= f["k"] <= MAX_T and f["d0"] <= D1_MAX and f["dk"] <= DK_MAX
            and f["adv"] == f["adv"] and f["adv"] >= ADV_MIN):
        return None
    if not (f["mx"] <= SHRINK_MAX and f["nover"] <= SHRINK_OVER):
        return None
    if not (f["geo"] and f["ttfrac"] >= TT_FRAC and f["tt66"]):
        return "W"
    volok = bool(f["volmono"] and f["vlf"] == f["vlf"] and f["vlf"] <= VOL_LAST
                 and f["dnup"] == f["dnup"] and f["dnup"] < 1.0)
    if rs >= RS_GOOD:
        return "A" if (volok and f["hl"]) else "B" if volok else "C"
    return "D"


def build(PFULL, symbols, rs_today, last, ev=None):
    """-> vcp2.json content for the liquid stocks of the last session. rs_today: Series symbol -> RS rating."""
    P = PFULL[PFULL.symbol.isin(set(symbols))].sort_values(["symbol", "date"])
    rows, scanned = [], 0
    for sym, g in P.groupby("symbol", sort=True):
        g = g.drop_duplicates("date")
        if len(g) < 260 or g["date"].iloc[-1] != last:
            continue
        rs = rs_today.get(sym)
        if rs is None or not np.isfinite(rs) or rs < RS_MIN:
            continue
        scanned += 1
        D = g["date"].to_numpy()
        H, L, C, V = (g[k].to_numpy(dtype=float) for k in ("high", "low", "close", "volume"))
        V = np.nan_to_num(V, nan=0.0)
        s50, s150, s200 = _sma(C, 50), _sma(C, 150), _sma(C, 200)
        v50 = _sma(V, 50, 40)
        hi52 = pd.Series(H).rolling(252, min_periods=200).max().to_numpy()
        lo52 = pd.Series(L).rolling(252, min_periods=200).min().to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            adr = _sma((H - L) / C, 20)
        n = len(C)
        core = ((C > s50) & (s50 > s150) & (s150 > s200) & (C >= 1.3 * lo52) & (C >= 0.75 * hi52))
        s200_22 = pd.Series(s200).shift(22).to_numpy()
        ttv = np.nan_to_num(core & np.isfinite(s200_22) & (s200 > s200_22), nan=False).astype(bool)
        ttv[:22] = False

        def look(t, need_tt=True):
            """the base at bar t with all its rules, or None.

            need_tt is False for the bar before a breakout: what matters there is that the trend template holds
            TODAY and held through the base (ttfrac), not that it held on the base's own last day.
            """
            if need_tt and not ttv[t]:
                return None
            z = base_at(H, L, V, adr[t], t)
            if z is None:
                return None
            f = features(H, L, C, V, adr, ttv, s200, t, z)
            f.update({"k": z["k"], "d0": z["dep"][0], "dk": z["dep"][z["k"] - 1],
                      "span": z["lowbar"] - z["pivbar"] + 1})
            return z, f

        t = n - 1
        if not ttv[t]:                                    # the trend template must hold today, whatever the status
            continue
        vr = V[t] / v50[t - 1] if v50[t - 1] > 0 else 0.0
        st = None
        y = look(t - 1, need_tt=False)                    # a breakout clears yesterday's base
        if y and vr >= BO_VOL and C[t] > y[0]["piv"]:
            st, (z, f), src = ("bo" if C[t] <= y[0]["piv"] * BO_EXT else "gap"), y, t - 1
        else:
            cur = look(t)
            if cur and cur[0]["low"] <= C[t] <= cur[0]["piv"]:
                st, (z, f), src = "setup", cur, t
        if not st:
            continue
        gr = grade_of(f, rs)
        if gr is None:
            continue
        vs = V[max(0, t - 4):t + 1]
        dry = float(vs.mean() / v50[t]) if v50[t] > 0 else 9.0
        r2 = lambda x: None if x is None or x != x or not np.isfinite(x) else round(float(x), 2)
        rows.append({"s": sym, "st": st, "gr": gr, "piv": r2(z["piv"]), "low": r2(z["low"]), "c": r2(C[t]),
                     "dist": r2((C[t] / z["piv"] - 1) * 100), "k": z["k"],
                     "dep": [round(d * 100, 1) for d in z["dep"]],
                     "vol": [r2(v / v50[src]) if v50[src] > 0 else None for v in z["vol"]],
                     "hl": bool(f["hl"]), "vm": bool(f["volmono"]), "vlf": r2(f["vlf"]), "dnup": r2(f["dnup"]),
                     "dry": r2(dry), "vr": r2(vr), "adv": round(f["adv"] * 100),
                     "blen": int(t - z["s"]), "span": int(f["span"]), "ttf": round(f["ttfrac"] * 100),
                     "rs": int(rs), "stop8": r2(C[t] * 0.92), "stopb": r2(z["low"]),
                     "pts": [[str(D[z["pkbar"][q]]), r2(z["pk"][q]), "H"] for q in range(z["k"])]
                            + [[str(D[z["trbar"][q]]), r2(z["tro"][q]), "L"] for q in range(z["k"])]})
    for r in rows:
        r["pts"].sort(key=lambda p: p[0])
    order = {"A": 0, "B": 1, "C": 2, "D": 3, "W": 4}
    rows.sort(key=lambda r: (order.get(r["gr"], 9), r["st"] != "bo", -r["rs"]))
    mkt = None
    try:
        W = P.pivot_table(index="date", columns="symbol", values="close", aggfunc="last").sort_index().iloc[-300:]
        r = W.pct_change(fill_method=None).clip(-0.4, 0.4).mean(axis=1).fillna(0)
        ew = (1 + r).cumprod()
        m200 = ew.rolling(200).mean().iloc[-1]
        mkt = {"up": bool(ew.iloc[-1] > m200), "vs200": round(float((ew.iloc[-1] / m200 - 1) * 100), 1)}
    except Exception:
        pass
    counts = {k: sum(1 for r in rows if r["gr"] == k) for k in "ABCDW"}
    return {"asof": last, "scanned": scanned, "v": 2,
            "rules": {"zz": ZZ, "wmax": WMAX, "min_len": MIN_LEN, "max_t": MAX_T, "d1": D1_MAX, "dk": DK_MAX,
                      "geo": GEO_MAX, "shrink": SHRINK_MAX, "minspan": MINSPAN, "adv": ADV_MIN, "rs": RS_MIN,
                      "tt_frac": TT_FRAC, "tt_slope": TT_SLOPE, "vol_step": VOL_STEP, "vol_last": VOL_LAST,
                      "bo_vol": BO_VOL, "bo_ext": BO_EXT},
            "grades": counts, "market": mkt, "rows": rows, "evidence": ev}
