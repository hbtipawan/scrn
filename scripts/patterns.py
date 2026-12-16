"""Chart patterns for the Patterns tab: rule-based detectors, run every evening on the liquid universe (update 38).

Every point of a pattern is a significant swing. Swing points come from a threshold zig-zag whose reversal size is a
multiple of the stock's own ATR (1.5, 2.5, 4 and 6 times ATR(20), never under 3%), so a valley or a peak counts only if
price turned by at least that much on both sides of it. A zig-zag pivot is fixed on the day its reversal completes and
never moves afterwards; a pattern breaking out on day t uses only pivots completed by t (no look-ahead). Each pattern
then checks the proportions and the trend into it that its source asks for, and the lines are drawn through those
same swing points - so what is drawn is exactly what was tested.

Patterns (config/pattern_evidence.json lists them in the order they did on NSE 2006-26):
  O'Neil / Minervini bases in uptrends: vcp (VCP), htf (high tight flag / power play), flag (bull flag), flat (flat base),
      abase (ascending base), dbb (double-bottom base), cwh (cup with handle)
  Bulkowski: atri (ascending triangle), ihs (inverse H&S), chs (complex H&S bottom), bigw (Big W), ee (Eve & Eve double
      bottom), tb (triple bottom), 3rv (three rising valleys), rectb/rectt (rectangle bottom/top), rb (rounding bottom),
      scallop (inverted descending scallop), barr (bump-and-run reversal bottom)
  hst: head-and-shoulders top, a sell warning (close below the neckline)

Two lists:
  broke out  the first close through the pattern's confirmation level in the last WINDOW sessions
  forming    the pattern is complete except for that close, and the close it needs is at most NEAR away. Found by adding
             one hypothetical session and asking the same detectors whether that close would confirm a pattern that
             passes every rule; the lowest such close is the trigger shown on the site.

Input: PFULL (symbol, date, open, high, low, close, volume; about 6 years), the liquid universe, RS ratings for the last
sessions. Output: docs/data/patterns.json and docs/data/pat/<n>.json (candles for each listed stock's chart).
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

LN = np.log
M = (1.5, 2.5, 4.0, 6.0)          # zig-zag reversal sizes, in multiples of ATR(20) %
FLOOR = LN(1.03)                  # never smaller than a 3% turn
MARGIN = 60

WINDOW = 10            # "broke out" = in the last 10 sessions
NEAR = 0.05            # "forming" = needs a close at most 5% away
HIST = 900             # daily bars used per stock
NO_TARGET = {"vcp", "htf", "flat", "abase", "dbb"}     # O'Neil / Minervini: no measured target, trail the stop


# ═════════════════════════════════ swings ═════════════════════════════════
def zz_thr(hi, lo, thr):
    """threshold zig-zag on log highs/lows. thr[i]: reversal needed, judged on bar i.
    Returns pivots [(i, type, value, conf)] alternating (-1 low, +1 high); conf = bar on which the turn was confirmed."""
    n = len(hi)
    piv = []
    if n < 3:
        return piv
    mode = 0
    imax = imin = 0
    for i in range(1, n):
        th = thr[i]
        if mode == 0:
            if hi[i] > hi[imax]:
                imax = i
            if lo[i] < lo[imin]:
                imin = i
            if hi[i] - lo[imin] >= th and imin < i:
                piv.append((imin, -1, lo[imin], i))
                mode = 1
                cur = imin + 1 + int(np.argmax(hi[imin + 1:i + 1]))
            elif hi[imax] - lo[i] >= th and imax < i:
                piv.append((imax, 1, hi[imax], i))
                mode = -1
                cur = imax + 1 + int(np.argmin(lo[imax + 1:i + 1]))
        elif mode == 1:
            if hi[i] > hi[cur]:
                cur = i
            elif hi[cur] - lo[i] >= th:
                piv.append((cur, 1, hi[cur], i))
                mode = -1
                cur = cur + 1 + int(np.argmin(lo[cur + 1:i + 1]))
        else:
            if lo[i] < lo[cur]:
                cur = i
            elif hi[i] - lo[cur] >= th:
                piv.append((cur, -1, lo[cur], i))
                mode = 1
                cur = cur + 1 + int(np.argmax(hi[cur + 1:i + 1]))
    return piv


def template_fit(C, iL, iR, PB, top):
    """Best fit of closes iL..iR to an ideal U: y = |(x - xb)/side|^k, bottom xb in [0.25, 0.75], k in [1, 4]."""
    c = C[iL:iR + 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        y = np.clip((c - PB) / (top - PB), -0.2, 1.3)
    x = np.linspace(0, 1, len(c))
    best = (9, None, None)
    for xb in np.linspace(0.25, 0.75, 21):
        side = np.where(x < xb, xb, 1 - xb)
        u = np.abs((x - xb) / side)
        for k in (1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0):
            r = np.sqrt(np.mean((y - u ** k) ** 2))
            if r < best[0]:
                best = (r, k, xb)
    return best


class Bars:
    def __init__(self, d, mirror=False):
        H, L, C, O = (d[c].to_numpy(float) for c in ("high", "low", "close", "open"))
        self.H, self.L, self.C, self.O = H, L, C, O
        self.V = d["volume"].to_numpy(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            self.hi, self.lo, self.cl = LN(H), LN(L), LN(C)
        self.n = n = len(C)
        pc = np.r_[self.cl[0], self.cl[:-1]]
        tr = np.maximum(self.hi, pc) - np.minimum(self.lo, pc)
        self.atr = pd.Series(tr).rolling(20, min_periods=5).mean().bfill().to_numpy()
        r = np.abs(np.diff(self.cl))
        self.big = np.r_[0, (r > LN(1.35)).astype(int)].cumsum()          # one-day moves over 35%: data error / corporate action
        self.v50 = pd.Series(self.V).rolling(50, min_periods=30).mean().shift(1).to_numpy()
        self.hh20 = pd.Series(self.hi).rolling(20).max().shift(1).to_numpy()
        self.thr = {m: np.maximum(FLOOR, m * self.atr) for m in M}
        self.pv = {m: zz_thr(self.hi, self.lo, self.thr[m]) for m in M}
        self._mir = None

    def mirror(self):
        """the same bars upside down (for tops): highs become lows"""
        if self._mir is None:
            b = object.__new__(Bars)
            b.n, b.atr, b.big, b.V, b.v50, b.thr = self.n, self.atr, self.big, self.V, self.v50, self.thr
            b.hi, b.lo, b.cl = -self.lo, -self.hi, -self.cl
            b.hh20 = pd.Series(b.hi).rolling(20).max().shift(1).to_numpy()
            b.pv = {m: zz_thr(b.hi, b.lo, self.thr[m]) for m in M}
            self._mir = b
        return self._mir

    def clean(self, a, b):
        return bool(self.big[b] - self.big[max(0, a - 1)] == 0)

    def width(self, i, Hgt, side=10, frac=0.2, low=True, end=None):
        """bars within `side` sessions of a swing whose low (high) is within frac*Hgt of it - Eve (wide) vs Adam (spike).
        `end`: the breakout bar - nothing after it is looked at"""
        a, b = max(0, i - side), min(self.n, i + side + 1, self.n if end is None else end + 1)
        if low:
            return int((self.lo[a:b] <= self.lo[i] + frac * Hgt).sum())
        return int((self.hi[a:b] >= self.hi[i] - frac * Hgt).sum())

    def prior_high(self, i, w=63):
        a = max(0, i - w)
        return self.hi[a:i + 1].max() if i - a >= 20 else np.nan

    def prior_low(self, i, w=63):
        a = max(0, i - w)
        return self.lo[a:i + 1].min() if i - a >= 20 else np.nan


def windows(piv, types):
    """consecutive pivot windows whose types match `types`; yields (index of first, list)"""
    k = len(types)
    for j in range(len(piv) - k + 1):
        w = piv[j:j + k]
        if all(w[x][1] == types[x] for x in range(k)):
            yield j, w


def search_end(piv, j_last, n, cap):
    """last bar a breakout may come on: before the next low after the last pivot is confirmed, and within `cap`"""
    e = min(n, cap)
    if j_last + 2 < len(piv):
        e = min(e, piv[j_last + 2][3])
    return e


def first_close_above(B, a, b, level, floor):
    """first bar in [a, b) whose close is above level(i); None if a low breaks `floor` first"""
    for i in range(a, b):
        if B.lo[i] < floor:
            return None
        if B.cl[i] > level(i):
            return i
    return None


def closes_above(B, a, b, level):
    """any close in [a, b) above level(i)"""
    if b <= a:
        return False
    ii = np.arange(a, b)
    return bool((B.cl[a:b] > np.array([level(i) for i in ii]) + 1e-12).any())


def dedupe(recs, key="t", win=5, better=lambda a, b: a["Hgt"] > b["Hgt"]):
    found = []
    for r in sorted(recs, key=lambda r: r[key]):
        near = [x for x in found if abs(x[key] - r[key]) <= win]
        if not near:
            found.append(r)
        elif all(better(r, x) for x in near):
            for x in near:
                found.remove(x)
            found.append(r)
    return found


def prior_rise(B, i, back=250):
    """how far the high at i is above the lowest low of the `back` sessions before it (log)"""
    a = max(0, i - back)
    return B.hi[i] - B.lo[a:i + 1].min() if i - a >= 40 else np.nan


# ═════════════════════════════════ head and shoulders ═════════════════════════════════
def _hs(B, t_from):
    """inverse H&S on B (for a top, B is the mirror). Pivots LS-A1-HD-A2-RS, consecutive at one swing size."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M:
        piv = B.pv[m]
        for j, (LS, A1, HD, A2, RS) in windows(piv, (-1, 1, -1, 1, -1)):
            if not (HD[2] < LS[2] and HD[2] < RS[2]):
                continue
            d1, d2 = HD[0] - LS[0], RS[0] - HD[0]
            e = search_end(piv, j + 4, n, RS[0] + max(10, d2) + 1)
            if e < t_from - MARGIN:
                continue
            s = (A2[2] - A1[2]) / (A2[0] - A1[0])
            neck = lambda x: A1[2] + s * (x - A1[0])
            level = (lambda x: neck(x)) if s <= 0 else (lambda x: A2[2])
            Hgt = neck(HD[0]) - HD[2]
            if Hgt < LN(1.06):
                continue
            if closes_above(B, A1[0] + 1, RS[3], level):
                continue                              # price closed through the neckline before the right shoulder was done
            i = first_close_above(B, RS[3], e, level, RS[2])
            if i is None:
                continue
            W = RS[0] - LS[0]
            p0 = max(0, LS[0] - 63)
            out.append(dict(t=i, m=m, LS=LS[0], A1=A1[0], HD=HD[0], A2=A2[0], RS=RS[0], Hgt=Hgt, level=level(i), RSl=RS[2],
                            head=(min(LS[2], RS[2]) - HD[2]) / Hgt, symm=abs(LS[2] - RS[2]) / Hgt,
                            sdL=(neck(LS[0]) - LS[2]) / Hgt, sdR=(neck(RS[0]) - RS[2]) / Hgt,
                            tratio=d2 / d1 if d1 > 0 else np.nan, slope=abs(A2[2] - A1[2]) / Hgt, W=W,
                            prior=(hi[p0:LS[0] + 1].max() - neck(LS[0])) / Hgt if LS[0] - p0 >= 20 else np.nan,
                            wait=i - RS[0], clean=B.clean(LS[0], i),
                            pts=[(LS[0], LS[2], "S"), (A1[0], A1[2], ""), (HD[0], HD[2], "H"), (A2[0], A2[2], ""), (RS[0], RS[2], "S")],
                            lines=[((A1[0], A1[2]), (i, neck(i)))] if s <= 0 else [((A1[0], A1[2]), (A2[0], A2[2])), ((A2[0], A2[2]), (i, A2[2]))]))
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


def ihs(B, t_from=0):
    return _hs(B, t_from)


def hst(B, t_from=0):
    out = _hs(B.mirror(), t_from)
    for p in out:
        p["mirror"] = True
    return out


def complex_hs(B, t_from=0):
    """complex inverse H&S: 4 or 5 valleys; one or two heads (valleys within 12% of the height of the lowest) in the middle,
    the others shoulders. All valleys are confirmed swings."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M:
        piv = B.pv[m]
        for nv in (4, 5):
            for j, w in windows(piv, [-1, 1] * (nv - 1) + [-1]):
                V = w[0::2]; PK = w[1::2]
                last = w[-1]
                e = search_end(piv, j + len(w) - 1, n, last[0] + 21)
                if e < t_from - MARGIN:
                    continue
                mn = min(v[2] for v in V); top = max(p[2] for p in PK)
                hb = [x for x, v in enumerate(V) if v[2] <= mn + 0.12 * (top - mn)]
                if not (hb[0] > 0 and hb[-1] < len(V) - 1 and hb == list(range(hb[0], hb[-1] + 1)) and len(hb) <= 2):
                    continue
                L_arm = max(PK[:hb[0]], key=lambda p: p[2]); R_arm = max(PK[hb[-1]:], key=lambda p: p[2])
                s_ = (R_arm[2] - L_arm[2]) / (R_arm[0] - L_arm[0])
                neck = lambda x: L_arm[2] + s_ * (x - L_arm[0])
                level = (lambda x: neck(x)) if s_ <= 0 else (lambda x: R_arm[2])
                if closes_above(B, L_arm[0] + 1, last[3], level):
                    continue
                i = first_close_above(B, last[3], e, level, mn)
                if i is None:
                    continue
                headlow = min(V[x][2] for x in hb); hc = float(np.mean([V[x][0] for x in hb]))
                Hgt = neck(hc) - headlow
                if Hgt <= 0:
                    continue
                sh = [x for x in range(len(V)) if x not in hb]
                nleft, nright = hb[0], len(V) - 1 - hb[-1]
                sds = [(neck(V[x][0]) - V[x][2]) / Hgt for x in sh]
                tl = hc - V[0][0]; trr = V[-1][0] - hc
                mid_ok = True
                if len(hb) == 2:
                    pm = PK[hb[0]]
                    mid_ok = (pm[2] - headlow) >= 0.25 * Hgt and pm[2] <= neck(pm[0])
                out.append(dict(t=i, m=m, nheads=len(hb), complex=(len(hb) >= 2) or (nleft + nright >= 3), Hgt=Hgt, level=level(i),
                                RSl=V[-1][2], sd_min=min(sds), sd_max=max(sds), head=(min(V[x][2] for x in sh) - headlow) / Hgt,
                                osym=abs(V[0][2] - V[-1][2]) / Hgt, tratio=trr / tl if tl > 0 else np.nan, W=V[-1][0] - V[0][0],
                                mid_ok=mid_ok, wait=i - V[-1][0], prior=(B.prior_high(V[0][0]) - neck(V[0][0])) / Hgt,
                                slope=(R_arm[2] - L_arm[2]) / Hgt, clean=B.clean(V[0][0], i),
                                pts=[(v[0], v[2], "H" if x in hb else "S") for x, v in enumerate(V)] + [(p[0], p[2], "") for p in PK],
                                lines=[((L_arm[0], L_arm[2]), (i, neck(i)))] if s_ <= 0 else [((L_arm[0], L_arm[2]), (R_arm[0], R_arm[2])), ((R_arm[0], R_arm[2]), (i, R_arm[2]))]))
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


# ═════════════════════════════════ double / triple bottoms ═════════════════════════════════
def double_bottoms(B, t_from=0):
    """B1-P-B2 consecutive swing pivots; confirmation = first close above P"""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M:
        piv = B.pv[m]
        for j, (B1, P, B2) in windows(piv, (-1, 1, -1)):
            gap = B2[0] - B1[0]
            e = search_end(piv, j + 2, n, B2[0] + max(15, gap) + 1)
            if e < t_from - MARGIN:
                continue
            low = min(B1[2], B2[2])
            i = first_close_above(B, B2[3], e, lambda x: P[2], low - LN(1.06))
            if i is None:
                continue
            Hgt = P[2] - low
            rec = dict(t=i, m=m, B1=B1[0], P=P[0], B2=B2[0], Hgt=Hgt, level=P[2], RSl=low, diff=abs(B1[2] - B2[2]), gap=gap,
                       rise=P[2] - B1[2], wait=i - B2[0],
                       prior=(B.prior_high(B1[0]) - P[2]) / Hgt if Hgt > 0 else np.nan,
                       prior30=(hi[max(0, B1[0] - 30):B1[0] + 1].max() - P[2]) / Hgt if Hgt > 0 else np.nan,
                       w1=B.width(B1[0], Hgt, end=i), w2=B.width(B2[0], Hgt, end=i), clean=B.clean(B1[0], i),
                       pts=[(B1[0], B1[2], "B1"), (P[0], P[2], ""), (B2[0], B2[2], "B2")], lines=[((P[0], P[2]), (i, P[2]))])
            a = max(0, B1[0] - 126)                       # Big W: tall, straight left side
            A = a + int(np.argmax(hi[a:B1[0] + 1]))
            rec["A"] = A
            rec["left"] = (hi[A] - B1[2]) / (P[2] - B1[2]) if P[2] > B1[2] else np.nan
            if B1[0] - A >= 10:
                x = np.arange(A, B1[0] + 1); y = cl[A:B1[0] + 1]
                rec["straight"] = float(np.corrcoef(x, y)[0, 1] ** 2)
            else:
                rec["straight"] = np.nan
            rec["left_len"] = B1[0] - A
            rec["b1_lowest"] = bool(lo[A:B1[0] + 1].min() >= B1[2] - 1e-12)
            rec["Ah"] = hi[A]
            out.append(rec)
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


def dbb(B, t_from=0):
    """O'Neil / IBD double-bottom base: H0 (left-side high after an advance) - B1 - P - B2 (undercuts B1) ; buy above P"""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M[1:]:
        piv = B.pv[m]
        for j, (H0, B1, P, B2) in windows(piv, (1, -1, 1, -1)):
            e = search_end(piv, j + 3, n, B2[0] + 31)
            if e < t_from - MARGIN:
                continue
            i = first_close_above(B, B2[3], e, lambda x: P[2], B2[2] - 1e-9)
            if i is None:
                continue
            depth = H0[2] - B2[2]
            out.append(dict(t=i, m=m, H0=H0[0], Hgt=depth, level=P[2], RSl=B2[2], depth=depth, under=B1[2] - B2[2],
                            mid=(P[2] - B2[2]) / depth if depth > 0 else np.nan, below=H0[2] - P[2], L=i - H0[0],
                            lefthi=bool(hi[max(0, H0[0] - 40):H0[0] + 1].max() <= H0[2] + 1e-12), prior=prior_rise(B, H0[0]),
                            wait=i - B2[0], clean=B.clean(H0[0], i),
                            pts=[(H0[0], H0[2], ""), (B1[0], B1[2], "B1"), (P[0], P[2], "pivot"), (B2[0], B2[2], "B2")],
                            lines=[((P[0], P[2]), (i, P[2]))]))
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


def three_valleys(B, t_from=0):
    """V1-P1-V2-P2-V3 consecutive swing pivots; confirmation = first close above the higher peak"""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M:
        piv = B.pv[m]
        for j, (V1, P1, V2, P2, V3) in windows(piv, (-1, 1, -1, 1, -1)):
            d23 = V3[0] - V2[0]
            e = search_end(piv, j + 4, n, V3[0] + max(15, d23) + 1)
            if e < t_from - MARGIN:
                continue
            top = max(P1[2], P2[2])
            vals = np.array([V1[2], V2[2], V3[2]])
            if closes_above(B, P1[0] + 1, V3[3], lambda x: top):
                continue
            i = first_close_above(B, V3[3], e, lambda x: top, vals.min() - LN(1.06))
            if i is None:
                continue
            Hgt = top - vals.min()
            legs = np.array([P1[2] - V1[2], P1[2] - V2[2], P2[2] - V2[2], P2[2] - V3[2]])
            out.append(dict(t=i, m=m, Hgt=Hgt, level=top, RSl=vals.min(), spread=vals.max() - vals.min(),
                            d12=V2[0] - V1[0], d23=d23, wait=i - V3[0],
                            r1=(P1[2] - max(V1[2], V2[2])) / Hgt, r2=(P2[2] - max(V2[2], V3[2])) / Hgt,
                            up12=V2[2] - V1[2], up23=V3[2] - V2[2], legs=legs.max() / max(1e-9, legs.min()), pk=abs(P1[2] - P2[2]) / Hgt,
                            prior=(B.prior_high(V1[0]) - top) / Hgt if Hgt > 0 else np.nan,
                            w1=B.width(V1[0], Hgt, end=i), w2=B.width(V2[0], Hgt, end=i), w3=B.width(V3[0], Hgt, end=i), clean=B.clean(V1[0], i),
                            pts=[(V1[0], V1[2], "V1"), (P1[0], P1[2], ""), (V2[0], V2[2], "V2"), (P2[0], P2[2], ""), (V3[0], V3[2], "V3")],
                            lines=[((P1[0] if P1[2] >= P2[2] else P2[0], top), (i, top))]))
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


# ═════════════════════════════════ boxes, triangles ═════════════════════════════════
RECT_LENS = (20, 25, 30, 40, 50, 60, 80, 100, 130, 160, 200, 250)


def _touch(piv, a, b, typ, test):
    """pivots of type `typ` in [a, b] passing `test`, at least 3 sessions apart"""
    r = []
    for p in piv:
        if a <= p[0] <= b and p[1] == typ and test(p[2]):
            if not r or p[0] - r[-1][0] >= 3:
                r.append(p)
    return r


def rectangles(B, t_from=0):
    """first close above a horizontal box: 2+ swing highs near its top and 2+ swing lows near its bottom (5+ in all),
    both lines touched in each half, no bar poking far outside, closes not drifting."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    piv = [p for p in B.pv[M[0]]]
    out = []
    last = -99
    for t in range(max(70, t_from - MARGIN), n):
        if not (cl[t] > B.hh20[t] and cl[t - 1] <= B.hh20[t - 1]) or t - last < 10:
            continue
        best = None
        for Ln in RECT_LENS:
            s, e = t - Ln, t - 1
            if s < 60:
                break
            top, bot = hi[s:e + 1].max(), lo[s:e + 1].min()
            h = top - bot
            if not (LN(1.04) <= h <= LN(1.30)) or not cl[t] > top:
                continue
            tol = max(LN(1.015), 0.12 * h)
            pv = [p for p in piv if p[3] <= t]
            th = _touch(pv, s, e, 1, lambda v: v >= top - tol)
            tb = _touch(pv, s, e, -1, lambda v: v <= bot + tol)
            if not (len(th) >= 2 and len(tb) >= 2 and len(th) + len(tb) >= 5):
                continue
            mid = s + Ln / 2
            halves = (any(x[0] < mid for x in th) and any(x[0] >= mid for x in th) and any(x[0] < mid for x in tb) and any(x[0] >= mid for x in tb))
            allt = sorted([x[0] for x in th + tb])
            if allt[0] - s > 0.25 * Ln or e - allt[-1] > 0.25 * Ln:
                continue
            x = np.arange(Ln); sl_ = np.polyfit(x, cl[s:e + 1], 1)[0] * Ln
            pre_lo, pre_hi = lo[max(0, s - 63):s].min(), hi[max(0, s - 63):s].max()
            into = "up" if (bot - pre_lo) >= 0.5 * h and (bot - pre_lo) > (pre_hi - top) else ("down" if (pre_hi - top) >= 0.5 * h else "none")
            best = dict(t=t, s=s, Ln=Ln, Hgt=h, level=top, RSl=bot, ntop=len(th), nbot=len(tb), drift=sl_ / h, into=into, halves=halves,
                        tol=tol, clean=B.clean(s, t), pts=[(p[0], p[2], "") for p in th] + [(p[0], p[2], "") for p in tb],
                        lines=[((s, top), (t, top)), ((s, bot), (t, bot))])
        if best is not None:
            out.append(best); last = t
    return out


def asc_triangles(B, t_from=0):
    """ascending triangle (Bulkowski): 3+ swing highs at a flat top (within 2%), 2+ rising swing lows on a support line
    that no low breaks, first close above the top before the lines meet."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    last = -99
    for t in range(max(70, t_from - MARGIN), n):
        if not (cl[t] > B.hh20[t] and cl[t - 1] <= B.hh20[t - 1]) or t - last < 10:
            continue
        best = None
        for m in M[:2]:
            pv = [p for p in B.pv[m] if p[3] <= t and t - 130 <= p[0] < t]
            highs = [p for p in pv if p[1] == 1]
            if len(highs) < 3:
                continue
            top = hi[max(0, t - 130):t].max()
            # the flat top: the recent swing highs within 2% of the highest one, counted back until one is far below
            tops = []
            for p in reversed(highs):
                if p[2] >= top - LN(1.02):
                    tops.append(p)
                elif tops:
                    break
            tops = tops[::-1]
            if len(tops) < 3 or tops[-1][0] - tops[0][0] < 15:
                continue
            s = tops[0][0]
            topv = max(p[2] for p in tops)
            if hi[s:t].max() > topv + 1e-12 or cl[t] <= topv:
                continue
            lows = [p for p in pv if p[1] == -1 and p[0] > s]
            if len(lows) < 2:
                continue
            # support: line through the first low and the later low that keeps every low on or above it
            L0 = lows[0]
            best_l = None
            for L1 in lows[1:]:
                sl = (L1[2] - L0[2]) / (L1[0] - L0[0])
                if sl <= 0:
                    continue
                line = lambda x, sl=sl: L0[2] + sl * (x - L0[0])
                ii = np.arange(L0[0], t)
                if (lo[L0[0]:t] < line(ii) - LN(1.005)).any():
                    continue
                best_l = (L1, sl)
            if best_l is None:
                continue
            L1, sl = best_l
            line = lambda x: L0[2] + sl * (x - L0[0])
            Hgt = topv - L0[2]
            if Hgt < LN(1.05) or line(t) >= topv:
                continue
            rows = [p for p in lows if abs(p[2] - line(p[0])) <= max(LN(1.01), 0.15 * Hgt)]
            best = dict(t=t, m=m, s=s, Ln=t - s, Hgt=Hgt, level=topv, RSl=lows[-1][2], ntop=len(tops), nbot=len(rows),
                        rise=(line(t) - L0[2]) / Hgt, apex=(t - s) / max(1, (topv - L0[2]) / sl + L0[0] - s), clean=B.clean(s, t),
                        pts=[(p[0], p[2], "") for p in tops] + [(p[0], p[2], "") for p in rows],
                        lines=[((s, topv), (t, topv)), ((L0[0], L0[2]), (t, line(t)))])
            break
        if best is not None:
            out.append(best); last = t
    return out


# ═════════════════════════════════ round turns ═════════════════════════════════
def rounding_bottoms(B, t_from=0):
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    C = np.exp(cl)
    last = -99
    for t in range(max(330, t_from - MARGIN), n):
        if not (cl[t] > B.hh20[t]) or t - last < 10:
            continue
        seg = hi[t - 326:t][::-1]
        rec_ = np.flatnonzero(seg >= np.maximum.accumulate(seg) - 1e-12)
        cand = [t - 1 - r for r in rec_ if hi[t - 1 - r] < cl[t]]
        if not cand:
            continue
        L = min(cand)
        if not (cl[t - 1] <= hi[L]):
            continue
        Ln = t - L
        if not (35 <= Ln <= 325):
            continue
        b = L + int(np.argmin(lo[L:t])); PB = lo[b]
        depth = hi[L] - PB
        if not (LN(1.12) <= depth <= LN(1.60)):
            continue
        rm, kk, xb = template_fit(C, L, t, np.exp(PB), np.exp(hi[L]))
        bpos = (b - L) / Ln
        lpeak = bool(hi[L] >= hi[max(0, L - 15):L + 1].max() - 1e-12)
        zone = PB + 0.25 * depth                       # time spent near the bottom: a round turn, not a V
        out.append(dict(t=t, L=L, b=b, Ln=Ln, Hgt=depth, level=hi[L], RSl=PB, rmse=rm, kexp=kk, bpos=bpos, lpeak=lpeak,
                        wB=B.width(b, depth, side=20, end=t), low_share=float((cl[L:t] <= zone).mean()), clean=B.clean(L, t),
                        pts=[(L, hi[L], "rim"), (b, PB, "low")], lines=[((L, hi[L]), (t, hi[L]))]))
        last = t
    return out


def inv_desc_scallops(B, t_from=0):
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    Cm = np.exp(-cl)
    for m in M[1:]:
        piv = B.pv[m]
        for j, (a, b, c) in windows(piv, (-1, 1, -1)):
            al, bh, cl_ = a[2], b[2], c[2]
            if not cl_ < al:
                continue
            W = c[0] - a[0]
            e = search_end(piv, j + 2, n, c[0] + W + 1)
            if e < t_from - MARGIN:
                continue
            i = first_close_above(B, c[3], e, lambda x: bh, cl_)
            if i is None:
                continue
            up, dn = bh - al, bh - cl_
            back = np.flatnonzero(lo[b[0]:c[0] + 1] <= al)
            c1 = b[0] + int(back[0]) if len(back) else c[0]
            rm, kk, xb = template_fit(Cm, a[0], c1, np.exp(-bh), np.exp(-al)) if c1 - a[0] >= 8 else (9, None, None)
            topw = float((hi[a[0]:c1 + 1] >= bh - 0.2 * up).mean()) if c1 > a[0] else 0.0
            out.append(dict(t=i, m=m, W=W, Hgt=dn, level=bh, RSl=cl_, ratio=up / dn, rmse=rm, kexp=kk, topw=topw,
                            wait=i - c[0], clean=B.clean(a[0], i), pts=[(a[0], al, "A"), (b[0], bh, "B"), (c[0], cl_, "C")],
                            lines=[((b[0], bh), (i, bh))]))
    return dedupe(out, better=lambda a, b: a["rmse"] < b["rmse"])


def barr_bottoms(B, t_from=0):
    """bump-and-run reversal bottom (Bulkowski): a gentle down trendline through 2+ swing highs of the lead-in (a month or
    more), then the bump - price falls away fast to at least twice the lead-in's distance below the line - then the run:
    first close above the line."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M[1:]:
        highs = [p for p in B.pv[m] if p[1] == 1]
        for x, A in enumerate(highs):
            if A[0] + 300 < t_from - MARGIN:
                continue
            for T2 in highs[x + 1:x + 5]:
                if T2[0] - A[0] < 20 or T2[2] >= A[2]:
                    continue
                s = (T2[2] - A[2]) / (T2[0] - A[0])
                line = lambda i, s=s: A[2] + s * (i - A[0])
                seg = np.arange(A[0], T2[0] + 1)
                if (hi[A[0]:T2[0] + 1] > line(seg) + LN(1.01)).any():
                    continue
                lead_h = (line(seg) - lo[A[0]:T2[0] + 1]).max()
                # the bump: the lowest point (furthest below the line) after T2, before price gets back to the line
                i = None
                deep, bot = 0.0, None
                for k in range(T2[0] + 1, min(n, A[0] + 300)):
                    dd = line(k) - lo[k]
                    if dd > deep:
                        deep, bot = dd, k
                    if cl[k] > line(k):
                        i = k
                        break
                    if hi[k] > line(k) + LN(1.01):
                        break
                if i is None or bot is None or i < t_from - MARGIN:
                    break
                if T2[3] > i:
                    break
                bump_drop = (lo[T2[0]] - lo[bot]) / max(1, bot - T2[0])          # speed of the fall into the bump
                lead_slope = -s
                out.append(dict(t=i, m=m, A=A[0], T2=T2[0], Ln=i - A[0], lead_len=T2[0] - A[0], Hgt=deep, level=line(i), RSl=lo[bot],
                                lead_h=lead_h, ratio=deep / lead_h if lead_h > 0 else np.nan,
                                steep=bump_drop / lead_slope if lead_slope > 0 else np.nan, run=i - bot, bot=bot, clean=B.clean(A[0], i),
                                pts=[(A[0], A[2], "A"), (T2[0], T2[2], ""), (bot, lo[bot], "bump")],
                                lines=[((A[0], A[2]), (i, line(i)))]))
                break
    return dedupe(out, better=lambda a, b: a["ratio"] > b["ratio"])


# ═════════════════════════════════ uptrend bases (O'Neil, Minervini) ═════════════════════════════════
def pct_zigzag(hi, lo, a, b, thr):
    piv = [(a, 1, hi[a])]; mode = -1
    cur_i, cur_v = a, lo[a]
    for i in range(a + 1, b):
        if mode == -1:
            if lo[i] < cur_v:
                cur_i, cur_v = i, lo[i]
            if hi[i] - cur_v >= thr:
                piv.append((cur_i, -1, cur_v)); mode = 1; cur_i, cur_v = i, hi[i]
        else:
            if hi[i] > cur_v:
                cur_i, cur_v = i, hi[i]
            if cur_v - lo[i] >= thr:
                piv.append((cur_i, 1, cur_v)); mode = -1; cur_i, cur_v = i, lo[i]
    piv.append((cur_i, mode, cur_v))
    return piv


def vcps(B, rs=None, t_from=0):
    """VCP (Minervini) - unchanged from update 29 (it already measured each contraction with a percentage zig-zag)."""
    lo, hi, cl, n, V = B.lo, B.hi, B.cl, B.n, B.V
    C = B.C
    s50 = pd.Series(C).rolling(50).mean().to_numpy(); s150 = pd.Series(C).rolling(150).mean().to_numpy()
    s200 = pd.Series(C).rolling(200).mean().to_numpy()
    hi252 = pd.Series(B.H).rolling(252, min_periods=200).max().to_numpy(); lo252 = pd.Series(B.L).rolling(252, min_periods=200).min().to_numpy()
    hh5 = pd.Series(hi).rolling(5).max().shift(1).to_numpy()
    out = []; last = -99
    for t in range(max(260, t_from - MARGIN), n):
        if not cl[t] > hh5[t] or t - last < 10:
            continue
        if not ((C[t] > s150[t] > s200[t]) and (s50[t] > s150[t]) and (C[t] > s50[t])):
            continue
        seg = hi[max(0, t - 326):t][::-1]
        recs = np.flatnonzero(seg >= np.maximum.accumulate(seg) - 1e-12)
        H0s = [t - 1 - r for r in recs if 15 <= r + 1 <= 325]
        found = None
        for H0 in H0s:
            if H0 >= 10 and hi[H0] < hi[H0 - 10:H0].max() - 1e-12:
                continue
            for thr in (1.03, 1.045, 1.06, 1.08):
                piv = pct_zigzag(hi, lo, H0, t, LN(thr))
                pairs = [(piv[x], piv[x + 1]) for x in range(len(piv) - 1) if piv[x][1] == 1 and piv[x + 1][1] == -1]
                if not (2 <= len(pairs) <= 6):
                    continue
                depths = [ph[2] - pl[2] for ph, pl in pairs]
                pivot = pairs[-1][0][2]
                if not (cl[t] > pivot and cl[t - 1] <= pivot):
                    continue
                if not (all(depths[x + 1] < depths[x] for x in range(len(depths) - 1)) and depths[0] >= LN(1.10) and depths[-1] <= LN(1.10)):
                    continue
                ends = [pairs[x + 1][0][0] for x in range(len(pairs) - 1)] + [t]
                durs = [e - ph[0] for (ph, pl), e in zip(pairs, ends)]
                falls = [pl[0] - ph[0] for ph, pl in pairs]
                if min(durs) < 5 or min(falls) < 3:
                    continue
                found = dict(H0=H0, pairs=pairs, depths=depths, pivot=pivot, durs=durs)
                break
            if found:
                break
        if not found:
            continue
        d = found["depths"]; pairs = found["pairs"]; H0 = found["H0"]
        lows = [pl[2] for ph, pl in pairs]
        fc_start = pairs[-1][0][0]
        vol_last = V[fc_start:t].mean(); vol_base = V[H0:t].mean()
        tt = (C[t] > s150[t] > s200[t]) and (s200[t] > s200[t - 21]) and (s50[t] > s150[t]) and (C[t] > s50[t]) \
            and (C[t] >= 1.30 * lo252[t]) and (C[t] >= 0.75 * hi252[t])
        h0sup = int((hi[max(0, H0 - 10):H0 + 4] >= hi[H0] - LN(1.03)).sum())
        out.append(dict(t=t, H0=H0, nT=len(d), d1=d[0], dlast=d[-1], higher_lows=all(lows[x + 1] > lows[x] for x in range(len(lows) - 1)),
                        h0sup=h0sup, weeks=(t - H0) / 5, vol_rel50=vol_last / B.v50[t] if B.v50[t] > 0 else np.nan,
                        vol_dry=vol_last / vol_base if vol_base > 0 else np.nan,
                        trend_template=bool(tt), rs=(rs[t] if rs is not None else np.nan),
                        Hgt=hi[H0] - min(lows), level=found["pivot"], RSl=pairs[-1][1][2], clean=B.clean(H0, t),
                        depths=[float(x) for x in d],
                        pts=[(H0, hi[H0], "")] + [(ph[0], ph[2], "") for ph, pl in pairs[1:]] + [(pl[0], pl[2], f"T{x+1}") for x, (ph, pl) in enumerate(pairs)],
                        lines=[((pairs[-1][0][0], found["pivot"]), (t, found["pivot"]))]))
        last = t
    return out


CWP = dict(h_min=5, h_max=60, h_depth_max=0.15, cup_min=35, cup_max=325, depth_min=0.12, depth_max=0.35,
           lip_lo=0.90, lip_hi=1.03, bpos_lo=0.2, bpos_hi=0.8, u_zone=0.33, u_share=0.30, guard=0.35, wedge=0.0005, rmse=0.16)


def cups(B, t_from=0, P=CWP):
    """cup with handle (O'Neil, Bulkowski): left lip = the high the cup starts from (nothing higher in the 6 weeks before
    it or inside the cup), U-shaped, 12-35% deep, 7+ weeks; handle a week or more, in the upper half, drifting down or
    sideways, no deeper than 15%; buy on the first close above the right lip (the handle's high)."""
    O, H, L, C, V = B.O, B.H, B.L, B.C, B.V
    n = len(C)
    if n < 120:
        return []
    r = np.abs(np.diff(C) / C[:-1])
    big = np.r_[0, (r > P["guard"]).astype(int)].cumsum()
    v50 = B.v50
    hh5 = pd.Series(H).rolling(5).max().shift(1).to_numpy()
    out = []
    last_t = -999
    for t in range(max(60, t_from - MARGIN), n):
        if not (C[t] > hh5[t]) or t - last_t < 10:
            continue
        lo_ = max(0, t - 1 - P["h_max"])
        seg = H[lo_:t][::-1]
        sufmax = np.maximum.accumulate(seg)
        recs = np.flatnonzero(seg >= sufmax - 1e-12)
        found = None
        for k in recs:
            iR = t - 1 - k
            hl = t - 1 - iR
            if hl < P["h_min"]:
                continue
            PR = H[iR]
            if not (C[t] > PR and C[t - 1] <= PR):
                continue
            iH = iR + 1 + int(np.argmin(L[iR + 1:t])); PH = L[iH]
            hd = 1 - PH / PR
            if not (0.015 <= hd <= P["h_depth_max"]):
                continue
            a = max(0, iR - P["cup_max"])
            lows_b = L[a:iR][::-1]
            runmin = np.minimum.accumulate(lows_b)
            dip = np.flatnonzero(runmin <= PR * (1 - P["depth_min"]))
            if not len(dip):
                continue
            jd = dip[0]
            highs_b = H[a:iR][::-1]
            lipk = np.flatnonzero(highs_b[jd:] >= P["lip_lo"] * PR)
            if not len(lipk):
                continue
            j0 = iR - 1 - (jd + lipk[0])
            w0 = max(0, j0 - 30)
            iL = w0 + int(np.argmax(H[w0:j0 + 1]))          # the left lip: the highest high just before the cup
            PL = H[iL]
            cl_ = iR - iL
            if not (P["cup_min"] <= cl_ <= P["cup_max"]):
                continue
            if not (P["lip_lo"] <= PR / PL <= P["lip_hi"]):
                continue
            if H[iL + 1:iR].max() > max(PL, PR) or (iL > 0 and H[max(0, iL - 30):iL].max() > PL):
                continue
            if hl > max(P["h_min"], 0.5 * cl_):
                continue
            iB = iL + int(np.argmin(L[iL:iR + 1])); PB = L[iB]
            depth = 1 - PB / PL
            if not (P["depth_min"] <= depth <= P["depth_max"]):
                continue
            bpos = (iB - iL) / cl_
            if not (P["bpos_lo"] <= bpos <= P["bpos_hi"]):
                continue
            top = min(PL, PR)
            ushare = float((C[iL:iR + 1] <= PB + P["u_zone"] * (top - PB)).mean())
            if ushare < P["u_share"]:
                continue
            if PH < PB + 0.5 * (PR - PB):
                continue
            x = np.arange(hl)
            slope = np.polyfit(x, L[iR + 1:t] / PR, 1)[0] if hl >= 3 else 0.0
            if slope > P["wedge"]:
                continue
            rm, kk, xb = template_fit(C, iL, iR, PB, top)
            if rm > P["rmse"]:
                continue
            if big[t] - big[max(0, iL - 1)] > 0:
                continue
            p0 = max(0, iL - 250)
            prior = PL / L[p0:iL + 1].min() - 1 if iL - p0 >= 60 else np.nan
            sixm = H[max(0, iL - 126):iL + 1].max() / PL if iL >= 60 else np.nan
            vx = V[t] / v50[t] if v50[t] > 0 else np.nan
            hv = V[iR + 1:t].mean() / v50[iR] if v50[iR] > 0 else np.nan
            found = dict(t=t, iL=iL, iB=iB, iR=iR, iH=iH, PL=PL, PB=PB, PR=PR, PH=PH, depth=depth, prior=prior, vx=vx, hvol=hv,
                         sixm=sixm, ushare=ushare, rmse=rm, clean=True, Hgt=math.log(PR / PB), level=math.log(PR), RSl=math.log(PH),
                         pts=[(iL, math.log(PL), "lip"), (iB, math.log(PB), "low"), (iR, math.log(PR), "lip"), (iH, math.log(PH), "handle")],
                         lines=[((iR, math.log(PR)), (t, math.log(PR)))])
            break
        if found:
            out.append(found)
            last_t = t
    return out


def flat_bases(B, t_from=0):
    """flat base (O'Neil): after an advance of 20%+, price moves sideways 5+ weeks within 15% of its high; buy on the first
    close above the high of the range."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    last = -99
    for t in range(max(150, t_from - MARGIN), n):
        if not (cl[t] > B.hh20[t]) or t - last < 10:
            continue
        best = None
        for L_ in (25, 30, 35, 40, 50, 60, 75):
            s = t - L_
            seg = hi[s:t]
            H0 = s + int(np.argmax(seg))
            top = hi[H0]
            if H0 > s + 0.25 * L_ or not (cl[t] > top and cl[t - 1] <= top):
                continue
            if hi[max(0, s - 20):s].max() > top:                 # the base starts at the high: nothing higher just before it
                continue
            bl = H0 + int(np.argmin(lo[H0:t]))               # the base's low: after its high
            depth = top - lo[bl]
            if depth > LN(1 / 0.85) or depth < LN(1.04):
                continue
            pr = prior_rise(B, H0, 130)
            best = dict(t=t, s=H0, H0=H0, Ln=t - H0, Hgt=depth, level=top, RSl=lo[bl], depth=depth, prior=pr,
                        clean=B.clean(H0, t), pts=[(H0, top, "high"), (bl, lo[bl], "low")],
                        lines=[((H0, top), (t, top)), ((H0, lo[bl]), (t, lo[bl]))])
        if best is not None:
            out.append(best); last = t
    return out


def asc_bases(B, t_from=0):
    """ascending base (O'Neil): three pullbacks of 8-25%, each low above the one before and each rally to a higher high,
    8-20 weeks in all; buy on the first close above the third pullback's high."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    for m in M[1:]:
        piv = B.pv[m]
        for j, w in windows(piv, (1, -1, 1, -1, 1, -1)):
            H0, L1, H1, L2, H2, L3 = w
            e = search_end(piv, j + 5, n, L3[0] + 31)
            if e < t_from - MARGIN:
                continue
            i = first_close_above(B, L3[3], e, lambda x: H2[2], L3[2] - 1e-9)
            if i is None:
                continue
            pulls = [H0[2] - L1[2], H1[2] - L2[2], H2[2] - L3[2]]
            out.append(dict(t=i, m=m, Hgt=H2[2] - L1[2], level=H2[2], RSl=L3[2], pulls=pulls, L=i - H0[0],
                            steps=[H1[2] - H0[2], H2[2] - H1[2]], lefthi=bool(hi[max(0, H0[0] - 40):H0[0] + 1].max() <= H0[2] + 1e-12),
                            hh=bool(H1[2] > H0[2] and H2[2] > H1[2]), hl=bool(L2[2] > L1[2] and L3[2] > L2[2]),
                            prior=prior_rise(B, H0[0], 130), clean=B.clean(H0[0], i),
                            pts=[(H0[0], H0[2], ""), (L1[0], L1[2], "1"), (H1[0], H1[2], ""), (L2[0], L2[2], "2"), (H2[0], H2[2], ""), (L3[0], L3[2], "3")],
                            lines=[((H2[0], H2[2]), (i, H2[2]))]))
    return dedupe(out, better=lambda a, b: a["m"] > b["m"])


def high_tight_flags(B, t_from=0):
    """high tight flag / power play (O'Neil, Minervini, Bulkowski): a 90%+ rise in at most 8 weeks, then a flag that gives
    back no more than 25% over 1-6 weeks; buy on the first close above the flag's high (the top of the pole)."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    last = -99
    for t in range(max(60, t_from - MARGIN), n):
        if not (cl[t] > B.hh20[t]) or t - last < 10:
            continue
        best = None
        for fl in range(5, 31):
            T = t - 1 - fl                      # pole top: the highest high of the flag area
            if T < 45:
                break
            if hi[T] < hi[T:t].max() - 1e-12:
                continue
            if not (cl[t] > hi[T] and cl[t - 1] <= hi[T]):
                continue
            a = max(0, T - 40)
            L0 = a + int(np.argmin(lo[a:T + 1]))
            rise = hi[T] - lo[L0]
            if rise < LN(1.9):
                continue
            fdrop = hi[T] - lo[T + 1:t].min()
            if fdrop > LN(1 / 0.75):
                continue
            best = dict(t=t, T=T, L0=L0, pole=T - L0, rise=rise, fl=t - T, fdrop=fdrop, Hgt=rise, level=hi[T], RSl=lo[T + 1:t].min(),
                        clean=B.clean(L0, t), pts=[(L0, lo[L0], "pole"), (T, hi[T], "top"), (T + 1 + int(np.argmin(lo[T + 1:t])), lo[T + 1:t].min(), "flag")],
                        lines=[((T, hi[T]), (t, hi[T]))])
            break
        if best is not None:
            out.append(best); last = t
    return out


def flags(B, t_from=0):
    """bull flag (Edwards & Magee, Bulkowski): a steep pole of 20%+ in at most 4 weeks, then a short flag (1-4 weeks) that
    drifts down or sideways between parallel lines and gives back at most half the pole; buy on the first close above the
    flag's upper line."""
    lo, hi, cl, n = B.lo, B.hi, B.cl, B.n
    out = []
    pv = B.pv[M[0]]
    for j in range(len(pv) - 1):
        L0, T = pv[j], pv[j + 1]
        if not (L0[1] == -1 and T[1] == 1):
            continue
        pole = T[2] - L0[2]
        if pole < LN(1.20) or T[0] - L0[0] > 20 or pole / max(1, T[0] - L0[0]) < LN(1.012):
            continue
        if T[0] + 25 < t_from - MARGIN:
            continue
        floor = T[2] - 0.5 * pole
        # upper line: from the pole top through the highest later swing high (flat if none); breakout = first close above it
        res = None
        for i in range(T[0] + 4, min(n, T[0] + 21)):
            if lo[i] < floor:
                break
            hs = [p for p in pv if T[0] < p[0] < i and p[1] == 1 and p[3] <= i]
            if hs:
                P2 = max(hs, key=lambda p: p[2])
                sl = min(0.0, (P2[2] - T[2]) / (P2[0] - T[0]))
            else:
                sl = 0.0
            line = lambda x, sl=sl: T[2] + sl * (x - T[0])
            ii = np.arange(T[0] + 1, i)
            if (hi[T[0] + 1:i] > line(ii) + LN(1.005)).any():
                continue
            if cl[i] > line(i):
                if cl[T[0] + 1:i].size and (cl[T[0] + 1:i] > line(ii)).any():
                    break
                res = (i, sl)
                break
        if res is None:
            continue
        i, sl = res
        fl = lo[T[0] + 1:i]
        if not len(fl):
            continue
        fb = T[0] + 1 + int(np.argmin(fl))
        drop = T[2] - lo[fb]
        if drop < LN(1.03):
            continue
        line = lambda x: T[2] + sl * (x - T[0])
        xs = np.arange(T[0] + 1, i)
        c0 = float((lo[T[0] + 1:i] - sl * (xs - T[0])).min())       # lower line: parallel, through the lowest point of the flag
        low_line = lambda x: c0 + sl * (x - T[0])
        out.append(dict(t=i, L0=L0[0], T=T[0], pole=pole, pole_len=T[0] - L0[0], fl=i - T[0], drop=drop, retr=drop / pole, slope=sl,
                        Hgt=pole, level=line(i), RSl=lo[fb], clean=B.clean(L0[0], i), conf_ok=bool(T[3] <= i),
                        pts=[(L0[0], L0[2], "pole"), (T[0], T[2], ""), (fb, lo[fb], "")],
                        lines=[((T[0], T[2]), (i, line(i))), ((T[0], low_line(T[0])), (i, low_line(i)))]))
    return dedupe(out, better=lambda a, b: a["pole"] > b["pole"])


# ═════════════════════════════════ rules ═════════════════════════════════
def _hs_rule(p):
    return (p["Hgt"] >= LN(1.10) and p["head"] >= 0.20 and p["symm"] <= 0.20 and 0.30 <= p["sdL"] <= 0.85 and 0.30 <= p["sdR"] <= 0.85
            and 0.5 <= p["tratio"] <= 2.0 and p["slope"] <= 0.40 and 20 <= p["W"] <= 250 and p["prior"] >= 0.5)


def _complex_hs(p):
    return (p["complex"] and p["mid_ok"] and p["sd_min"] >= 0.25 and p["sd_max"] <= 0.85 and p["head"] >= 0.2
            and p["osym"] <= 0.25 and 0.5 <= p["tratio"] <= 2.0 and 25 <= p["W"] <= 250 and p["Hgt"] >= LN(1.10) and p["prior"] >= 0.5
            and abs(p["slope"]) <= 0.4 and p["wait"] <= 20)


def _eve_eve(p):
    return (p["diff"] <= LN(1.06) and 10 <= p["gap"] <= 60 and p["rise"] >= LN(1.10) and p["wait"] <= max(15, p["gap"])
            and p["prior"] >= 1.0 and p["prior30"] >= 0.75 and p["Hgt"] >= LN(1.12) and p["w1"] >= 8 and p["w2"] >= 8)


def _big_w(p):
    return (p["diff"] <= LN(1.06) and 10 <= p["gap"] <= 60 and p["rise"] >= LN(1.10) and p["wait"] <= max(15, p["gap"])
            and p["left"] >= 2.0 and p["straight"] >= 0.70 and 15 <= p["left_len"] <= 126 and p["b1_lowest"] and p["Hgt"] >= LN(1.12))


def _triple_bottom(p):
    return (p["spread"] <= min(LN(1.05), 0.25 * p["Hgt"]) and p["r1"] >= 0.4 and p["r2"] >= 0.4 and p["d12"] >= 8 and p["d23"] >= 8
            and p["d12"] + p["d23"] <= 250 and p["prior"] >= 0.5 and p["Hgt"] >= LN(1.10) and p["wait"] <= max(15, p["d23"]))


def _three_rising(p):
    w = (p["w1"], p["w2"], p["w3"])
    return (p["up12"] >= LN(1.02) and p["up23"] >= LN(1.02) and max(w) <= 2.5 * min(w) and p["legs"] <= 2.5 and p["pk"] <= 0.25
            and p["Hgt"] <= LN(1.60) and p["r1"] >= 0.3
            and p["r2"] >= 0.3 and p["d12"] >= 6 and p["d23"] >= 6 and p["d12"] + p["d23"] <= 200 and p["Hgt"] >= LN(1.08)
            and p["wait"] <= max(15, p["d23"]))


def _rect_ok(p):
    return p["halves"] and LN(1.05) <= p["Hgt"] <= LN(1.20) and abs(p["drift"]) <= 0.25


def _atri(p):
    return p["ntop"] >= 3 and p["nbot"] >= 2 and 15 <= p["Ln"] <= 130 and p["rise"] >= 0.30 and p["Hgt"] >= LN(1.06)


def _rounding_bottom(p):
    return (p["rmse"] <= 0.16 and 0.2 <= p["bpos"] <= 0.8 and p["kexp"] is not None and p["kexp"] >= 1.25 and 40 <= p["Ln"] <= 325
            and p["wB"] >= 8 and p["lpeak"] and p["low_share"] >= 0.20)


def _scallop(p):
    return (0.3 <= p["ratio"] <= 0.85 and p["rmse"] <= 0.18 and p["kexp"] is not None and p["kexp"] >= 2.0 and p["topw"] >= 0.25
            and 15 <= p["W"] <= 200 and p["Hgt"] >= LN(1.10) and p["wait"] <= p["W"])


def _barr(p):
    return (p["ratio"] >= 2.0 and p["lead_len"] >= 20 and p["steep"] >= 2.5 and 40 <= p["Ln"] <= 300 and p["run"] >= 5
            and p["Hgt"] >= LN(1.15))


def _vcp(p):
    return (2 <= p["nT"] <= 6 and LN(1.10) <= p["d1"] <= LN(1.40) and p["dlast"] <= LN(1.10) and 6 <= p["weeks"] <= 65
            and p["vol_rel50"] < 1 and p["trend_template"] and p["rs"] >= 70 and p["h0sup"] >= 2 and p["higher_lows"])


def _cwh(p):
    return p["prior"] >= 0.30 and p["sixm"] <= 1.05 and p["vx"] >= 1.4 and p["hvol"] <= 1.10


def _dbb(p):
    return (p["prior"] >= LN(1.30) and p["lefthi"] and 0 < p["under"] <= LN(1.08) and p["mid"] >= 0.5 and p["below"] > 0
            and LN(1.12) <= p["depth"] <= LN(1.40) and 35 <= p["L"] <= 325)


def _flat(p):
    return p["prior"] >= LN(1.20) and p["Ln"] >= 25


def _abase(p):
    return (p["hh"] and p["hl"] and all(LN(1.08) <= x <= LN(1.25) for x in p["pulls"]) and 40 <= p["L"] <= 100
            and max(p["steps"]) <= LN(1.20) and p["Hgt"] <= LN(1.45) and p["lefthi"]
            and p["prior"] >= LN(1.20))


def _htf(p):
    return True


def _flag(p):
    return p["retr"] <= 0.5 and 4 <= p["fl"] <= 20 and p["conf_ok"]


def _safe(rule):
    def f(p):
        try:
            return bool(rule(p))
        except (TypeError, KeyError):
            return False
    return f


# (id, detector, rule, kind)
PATTERNS = [
    ("vcp", "vcp", _safe(_vcp), "buy"),
    ("htf", "htf", _safe(_htf), "buy"),
    ("flag", "flag", _safe(_flag), "buy"),
    ("flat", "flat", _safe(_flat), "buy"),
    ("abase", "abase", _safe(_abase), "buy"),
    ("dbb", "dbb", _safe(_dbb), "buy"),
    ("cwh", "cup", _safe(_cwh), "buy"),
    ("atri", "atri", _safe(_atri), "buy"),
    ("ihs", "ihs", _safe(_hs_rule), "buy"),
    ("chs", "chs", _safe(_complex_hs), "buy"),
    ("bigw", "double", _safe(_big_w), "buy"),
    ("ee", "double", _safe(_eve_eve), "buy"),
    ("tb", "valleys", _safe(_triple_bottom), "buy"),
    ("3rv", "valleys", _safe(_three_rising), "buy"),
    ("rectb", "rect", _safe(lambda p: p["into"] == "down" and _rect_ok(p)), "buy"),
    ("rectt", "rect", _safe(lambda p: p["into"] == "up" and _rect_ok(p)), "buy"),
    ("rb", "rbottom", _safe(_rounding_bottom), "buy"),
    ("scallop", "scallop", _safe(_scallop), "buy"),
    ("barr", "barr", _safe(_barr), "buy"),
    ("hst", "hst", _safe(_hs_rule), "sell"),
]
DETECT = {"vcp": vcps, "htf": high_tight_flags, "flag": flags, "flat": flat_bases, "abase": asc_bases, "dbb": dbb, "cup": cups,
          "atri": asc_triangles, "ihs": ihs, "chs": complex_hs, "double": double_bottoms, "valleys": three_valleys,
          "rect": rectangles, "rbottom": rounding_bottoms, "scallop": inv_desc_scallops, "barr": barr_bottoms, "hst": hst}
BUY_DET = [k for k in DETECT if k != "hst"]


def run(B, dets, rs, t_from):
    res = {}
    for k in dets:
        f = DETECT[k]
        pats = f(B, rs=rs, t_from=t_from) if k == "vcp" else f(B, t_from=t_from)
        res[k] = [p for p in pats if p["t"] >= t_from]
    return res


def hits(B, dets, rs, t_from):
    found = run(B, dets, rs, t_from)
    out = []
    for pid, det, rule, kind in PATTERNS:
        if det not in found:
            continue
        for p in found[det]:
            if p.get("clean", True) and rule(p):
                out.append((pid, p))
    return out


# ═════════════════════════════════ daily scan ═════════════════════════════════
def with_bar(d, close, vol):
    """d plus one hypothetical session that closes at `close` (opens at today's close; high/low span both)."""
    c0 = float(d["close"].iloc[-1])
    row = {"date": "next", "open": c0, "high": max(c0, close), "low": min(c0, close), "close": close, "volume": vol}
    return pd.concat([d, pd.DataFrame([row])], ignore_index=True)


def trigger(d, pid, det, rule, sign, g_hi, rs, vol):
    """lowest close (highest for the H&S top) in (today, today*(1+g_hi)] that confirms pattern `pid` tomorrow, by bisection"""
    c0 = float(d["close"].iloc[-1])
    def ok(g):
        dd = with_bar(d, c0 * (1 + sign * g), vol)
        B = Bars(dd)
        r = np.r_[rs, rs[-1]] if rs is not None else None
        return [p for q, p in hits(B, [det], r, len(dd) - 1) if q == pid]
    lo, hi = 0.0, g_hi
    best = ok(hi)
    if not best:
        return None
    for _ in range(7):
        mid = (lo + hi) / 2
        m = ok(mid)
        if m:
            hi, best = mid, m
        else:
            lo = mid
    return hi, best[0]


def scan_stock(d, rs):
    """d: one stock's last HIST sessions (date, open, high, low, close, volume); rs: RS rating per row (NaN where unknown).
    Returns broke-out hits [(pid, rec, None)] and forming hits [(pid, rec, gap)] (gap = % move the trigger needs)."""
    n = len(d)
    B = Bars(d)
    out = [(pid, p, None) for pid, p in hits(B, list(DETECT), rs, n - WINDOW)]
    v50 = B.v50[-1] if np.isfinite(B.v50[-1]) else float(d["volume"].iloc[-30:].mean())
    vol = 2.0 * v50                                     # a breakout-sized volume for the hypothetical session
    c0 = float(d["close"].iloc[-1])
    seen = set()
    for sign, dets in ((1, BUY_DET), (-1, ["hst"])):
        for g in (NEAR, 0.02):
            dd = with_bar(d, c0 * (1 + sign * g), vol)
            r = np.r_[rs, rs[-1]] if rs is not None else None
            for pid, p in hits(Bars(dd), dets, r, n):
                if pid in seen:
                    continue
                seen.add(pid)
                det, rule = next((dt, ru) for q, dt, ru, _ in PATTERNS if q == pid)
                tr = trigger(d, pid, det, rule, sign, g, rs, vol)
                if tr:
                    out.append((pid, tr[1], tr[0]))
    return out


# ═════════════════════════════════ output ═════════════════════════════════
def rd(v):
    if v is None or not np.isfinite(v):
        return None
    v = round(float(v), 0 if v >= 1000 else 1 if v >= 100 else 2)
    return int(v) if v == int(v) else v


def plain(o):
    """numpy numbers -> plain Python (json cannot write numpy ints); non-finite floats -> None"""
    if isinstance(o, dict):
        return {k: plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [plain(v) for v in o]
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if np.isfinite(o) else None
    return o


def card(pid, p, d, gap, kind):
    """everything the site shows for one pattern on one stock"""
    n = len(d)
    mir = p.get("mirror", False)
    px = (lambda y: math.exp(-y)) if mir else (lambda y: math.exp(y))
    dates = d["date"].tolist()
    if pid == "bigw" and "A" in p:                  # show the tall left side the Big W needs
        p = dict(p, pts=[(p["A"], p["Ah"], "top")] + p["pts"])
    t = p["t"]
    fm = gap is not None
    last_real = n - 1
    dt = lambda i: dates[i] if i < n else "next"
    level = px(p["level"])
    stop = px(p["RSl"])
    if pid == "cwh":
        target = p["PR"] + (p["PR"] - p["PB"])
        ht = p["PR"] / p["PB"] - 1
    elif pid in NO_TARGET:                          # O'Neil / Minervini bases: no measured target - trail the stop
        target = None
        ht = math.exp(p["Hgt"]) - 1
    elif pid == "flag":                             # Bulkowski: the pole's height added to the flag's low
        target = math.exp(p["RSl"] + p["Hgt"])
        ht = math.exp(p["Hgt"]) - 1
    else:
        target = level * math.exp(-p["Hgt"]) if mir else level * math.exp(p["Hgt"])
        ht = math.exp(p["Hgt"]) - 1
    first = int(min([a for a, _, _ in p["pts"]] + [l[0][0] for l in p["lines"]]))
    t = int(t)
    c_now = float(d["close"].iloc[-1])
    row = {"id": pid, "st": "fm" if fm else ("bd" if kind == "sell" else "bo"),
           "d": None if fm else dt(t), "ago": None if fm else last_real - t,
           "lvl": rd(level), "stop": rd(stop), "tgt": rd(target) if target is not None else None,
           "ht": round(ht * 100, 1), "wk": round((t - first) / 5, 1), "start": dt(first),
           "pts": [[dt(int(i)), rd(px(y)), lab] for i, y, lab in p["pts"]],
           "lines": [[[dt(int(a[0])), rd(px(a[1]))], [dt(min(int(b[0]), last_real)), rd(px(a[1] + (b[1] - a[1]) * (min(int(b[0]), last_real) - a[0]) / max(1e-9, b[0] - a[0])))]]
                     for a, b in p["lines"]]}
    if fm:
        trig = c_now * (1 - gap) if kind == "sell" else c_now * (1 + gap)
        if abs(trig / level - 1) < 0.003:          # the bisection lands a hair past the level: show the level itself
            trig = level
        row["trig"] = rd(trig)
        row["gap"] = round(abs(trig / c_now - 1) * 100, 2)
    else:
        row["since"] = round((c_now / level - 1) * 100, 1)                # today's close vs the confirmation level
        # failed since: closed back below the pattern low (above the right shoulder for an H&S top)
        row["fail"] = bool(c_now > stop) if kind == "sell" else bool(c_now < stop)
    # where price really touches each drawn line: bars between the line's two ends whose high (for a ceiling) or low
    # (for a floor or neckline under price) comes within 0.5% of the line; touches are at least 3 sessions apart
    Hh, Ll, Cc = d["high"].to_numpy(float), d["low"].to_numpy(float), d["close"].to_numpy(float)
    tch = []
    for a_, b_ in p["lines"]:
        i0, i1 = int(a_[0]), min(int(b_[0]), last_real)
        if i1 <= i0:
            tch.append([])
            continue
        ii = np.arange(i0, i1 + 1)
        ln = np.array([px(a_[1] + (b_[1] - a_[1]) * (i - a_[0]) / max(1e-9, b_[0] - a_[0])) for i in ii])
        ceil_ = np.median(Cc[i0:i1 + 1] - ln) < 0
        ext = Hh[i0:i1 + 1] if ceil_ else Ll[i0:i1 + 1]
        gap_ = np.abs(np.log(ext / ln))
        hit, lastk = [], -9
        for k in np.flatnonzero(gap_ <= 0.005):
            if int(ii[k]) == t and not fm:
                continue                                  # the breakout bar itself is not a touch
            if k - lastk < 3:
                if gap_[k] < gap_[hit[-1]]:
                    hit[-1] = int(k)
                lastk = k
                continue
            hit.append(int(k)); lastk = k
        tch.append([[int(ii[k]), float(ext[k])] for k in hit])
    row["tch"] = [[[dt(i), rd(v)] for i, v in L_] for L_ in tch]
    row["nt"] = int(sum(len(L_) for L_ in tch))
    if pid.startswith("rect") and len(p["lines"]) == 2:
        # a rectangle's rule: a touch is a swing high near the top (a swing low near the bottom), within the box's tolerance.
        # zn = [lower edge of the ceiling zone, upper edge of the floor zone], drawn as bands so every counted swing sits inside one
        top_, bot_ = p["lines"][0][0][1], p["lines"][1][0][1]
        row["zn"] = [rd(px(top_ - p["tol"])), rd(px(bot_ + p["tol"]))]
    if pid == "vcp":
        row["nT"] = p["nT"]
        row["dep"] = [round((math.exp(x) - 1) * 100, 1) for x in p["depths"]]
    # small chart for the cards: closes from 15 sessions before the pattern, points and lines by position in that window
    a = max(0, first - 15)
    m_lines = []
    for (i0, y0), (i1, y1) in p["lines"]:
        j1 = min(int(i1), last_real)
        y1c = y0 + (y1 - y0) * (j1 - i0) / max(1e-9, i1 - i0)
        m_lines.append([[int(i0) - a, rd(px(y0))], [j1 - a, rd(px(y1c))]])
    row["m"] = {"c": [rd(x) for x in d["close"].iloc[a:].tolist()], "h": [rd(x) for x in d["high"].iloc[a:].tolist()],
                "lo": [rd(x) for x in d["low"].iloc[a:].tolist()], "p": [[int(i) - a, rd(px(y)), lab] for i, y, lab in p["pts"]],
                "l": m_lines, "b": None if fm else int(t) - a, "t": [[[i - a, rd(v)] for i, v in L_] for L_ in tch]}
    return row, first


def build(PFULL, U, rs_hist, last, out_dir, evidence=None):
    """PFULL: long price table; U: liquid symbols; rs_hist: DataFrame (dates x symbols) of RS ratings for recent sessions."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in out_dir.glob("*.json"):
        f.unlink()
    uset = set(U)
    P = PFULL[PFULL.symbol.isin(uset)].sort_values(["symbol", "date"])
    rows, files, nfile = [], {}, 0
    stats = {"stocks": 0, "short": 0}
    for sym, g in P.groupby("symbol", sort=True):
        d = g[["date", "open", "high", "low", "close", "volume"]].dropna(subset=["open", "high", "low", "close"])
        d = d[(d.close > 0) & (d.low > 0) & (d.high >= d.low)].drop_duplicates("date").tail(HIST).reset_index(drop=True)
        d["volume"] = d["volume"].fillna(0)
        if len(d) < 300 or d["date"].iloc[-1] != last:
            stats["short"] += 1
            continue
        stats["stocks"] += 1
        rs = rs_hist[sym].reindex(d["date"]).to_numpy(dtype=float) if sym in rs_hist.columns else np.full(len(d), np.nan)
        try:
            found = scan_stock(d, rs)
        except Exception as e:                       # one bad series must not stop the run
            print(f"patterns: {sym} skipped ({type(e).__name__}: {e})")
            continue
        if not found:
            continue
        firsts = []
        for pid, p, gap in found:
            kind = "sell" if pid == "hst" else "buy"
            try:
                row, first = card(pid, p, d, gap, kind)
                row = plain(row)
                json.dumps(row, allow_nan=False)            # a row that cannot be written is dropped, not the run
            except (TypeError, ValueError, KeyError, IndexError) as e:
                print(f"patterns: {sym} {pid} left out ({type(e).__name__}: {e})")
                continue
            row["s"] = sym
            rows.append(row)
            firsts.append(first)
        if not firsts:
            continue
        # candles for the chart window: from 40 sessions before the earliest pattern point, at least a year
        a = max(0, min(min(firsts) - 40, len(d) - 260))
        w = d.iloc[a:]
        files[sym] = nfile
        (out_dir / f"{nfile}.json").write_text(json.dumps({
            "s": sym, "d": w["date"].tolist(), "o": [rd(x) for x in w.open], "h": [rd(x) for x in w.high],
            "l": [rd(x) for x in w.low], "c": [rd(x) for x in w.close], "v": [int(x) for x in w.volume]}, separators=(",", ":")))
        nfile += 1
    order = (evidence or {}).get("order") or [q for q, *_ in PATTERNS]
    rk = {q: i for i, q in enumerate(order)}
    rows.sort(key=lambda r: (rk.get(r["id"], 99), {"bo": 0, "bd": 0, "fm": 1}[r["st"]], r["ago"] if r["ago"] is not None else r.get("gap", 0)))
    per_stock = {}
    for r in rows:
        per_stock.setdefault(r["s"], []).append(r["id"])
    summary = {k: sum(1 for r in rows if r["st"] == k) for k in ("bo", "fm", "bd")}
    print(f"patterns: {stats['stocks']} stocks scanned ({stats['short']} skipped: short history or no bar today) -> "
          f"{summary['bo']} breakouts in {WINDOW} sessions, {summary['fm']} forming, "
          f"{summary['bd']} H&S-top breakdowns; " + ", ".join(f"{q}={sum(1 for r in rows if r['id'] == q)}" for q in order))
    return plain({"asof": last, "window": WINDOW, "near": NEAR * 100, "rows": rows, "files": files, "evidence": evidence,
                  "scanned": stats["stocks"]}), per_stock
