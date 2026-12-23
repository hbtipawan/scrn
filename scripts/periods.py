"""How many sessions back each return period starts, counted from the calendar: 1Y = the last session on or before the
same date a year earlier, and so on. (A fixed 252 sessions reaches back about a week too far: NSE has ~247 a year.)
The RS rating keeps its own fixed 63 / 126 / 189 / 252 sessions."""
import bisect

import pandas as pd


def sessions(cal):
    cal = [str(d) for d in cal]
    end, L = pd.Timestamp(cal[-1]), len(cal) - 1
    out = {"1D": 1, "1W": 5, "YTD": None}
    for k, off, dflt in (("1M", pd.DateOffset(months=1), 21), ("3M", pd.DateOffset(months=3), 63),
                         ("6M", pd.DateOffset(months=6), 126), ("1Y", pd.DateOffset(years=1), 252)):
        i = bisect.bisect_right(cal, (end - off).date().isoformat()) - 1
        out[k] = L - i if i >= 0 else dflt
    return {k: out[k] for k in ("1D", "1W", "1M", "3M", "6M", "YTD", "1Y")}
