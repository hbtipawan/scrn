# PKCSCREEN

A free, ScreeningMantis-style dashboard for NSE stocks:

- **Rotation** – theme / sector / industry / NSE-index returns for Today, 1W, 1M, 3M, 6M, YTD, 1Y, with mean or median, each group's rank (#1/104; green top third, red bottom third — what tested as useful; Today and 1W stay grey), its group RS rating with the 4-week change (red when a group rated 70+ loses 10+ points, the one move that tested as a warning), and a click-through list of the stocks in each group. Uses **every NSE stock** by default (switch to the liquid universe with *Stocks: All / Liquid*). A **Rotation map (RRG)** view plots NSE's sector, theme and size indices against Nifty 500, week by week.
- **Stock chart** – a candle-chart button next to every stock (in every list, and *Candle chart* on the stock card) opens a full-screen daily or weekly chart: EMA 21 / 50 / 200 with an on/off chip each, volume, the RS line against NIFTY 500 with blue dots, and the site's own levels for that stock (long base, VCP base under your VCP settings, chart patterns, 52-week high, your watchlist pivot / stop / target), each switchable (see *Stock chart* below). Every candle chart on the site has **TradingView-style drawing and measuring tools** (see *Drawing and measuring tools*). Indicators → **VPCI v3.1** puts your TradingView indicator *VPCI Investor v3.1 — Audited* on the daily and weekly chart (`docs/vpci31.js`, worked out on weekly bars, checked trade for trade against an independent port of the Pine script): ▲ BUY, ▼ exits labelled with the exit that fired (TRAIL, or EXIT · VPCI<0 / Cl<EMA26 / Cl<40w / Swing low, with P&L and weeks held), ◆ 7/7 Ext, the 3×ATR trail as a stepped line, in-trade weeks shaded, and the indicator's dashboard table (full or compact, follows the crosshair; ⚙ holds the exit, quality-filter, 6/7 and closed-week switches). Signals appear only on closed weeks. A **BUY A** label (bigger arrow) marks an A-grade signal: weekly ATR ≤ 6% and the week closes in the top 10% of its range. It is a label only and never changes a signal; in a Nov 2026 test on 2,152 NSE stocks, A-grade BUYs entered 2024–26 won 56% against 43–44% for the rest. The table shows each week's A-grade check, and LONG carries “· A” for an A-grade trade. Marks sit a fixed gap away from the candles (▲ for BUY with no text, a 2–3 line tag for exits, ◆ for 7/7 extended), and ⚙ → *On the chart* switches off the in-trade shading, the trail line and the ◆ marks. The 📷 button in the chart's top bar saves a PNG of the chart (header with the last candle, the PKCSCREEN mark, and a VPCI summary when it is on); phones open the share sheet.
- **Group charts** – every theme, sector, NSE index and industry has its own daily index. Open a group in Rotation for a 12-month chart; tap it (or 📈) for a full-screen chart: candles with EMA 21 / 50 / 200 (each can be switched off with its chip), members' turnover, RS line vs Nifty 500 with blue dots, % of members above their 50/200-day averages, and the group RS rating — with past signals marked and what followed. Rotation also has a **Rotation radar** (group RS rating against its 4-week change) and **Group signals** (early-rotation signals that held up in testing, plus breakouts and weakness).
- **Compare lines** – one button in the Rotation toolbar (every view) opens the groups as lines on one chart: the Bars view drawn day by day, so each line ends exactly on its bar. 1M to 5Y; Top 5, Top 5 + bottom 3 or up to 8 of your own; % change or against NIFTY 500; one chart or small charts on one scale; a plain-language read-out built only from the tested rules; and a decision table (rank, stocks up, group RS, state). See *Compare lines* below.
- **Breadth** – every NSE main-board stock (no liquidity filter, or the liquid universe with the switch): Nifty 50 / 500 / Midcap 150 / Smallcap 250 / Microcap 250 charts, gold, silver and bitcoin for reference (each card has a **Chart** button for a full candle chart), and the % of stocks above their 20/50/100/200-day EMAs (3M, 6M or 1Y), % above 20/50/200 DMA, advance/decline and the A/D line, McClellan oscillator, 52-week highs/lows, 4% movers, one year of history. Below it, **valuation and volatility**: NSE's own P/E, P/B and dividend yield for 50 indices against their history, and India VIX.
- **Upside** – every liquid stock ranked 1–99 on its odds of beating the average stock over the next 3 months, from the site's own technicals, RS, sector/industry rotation and breadth, with the reasons for each stock and the full walk-forward test (see *Upside score* below).
- **Multibagger** – seven yes/no checks on every liquid stock (market cap ₹300–5,000 Cr, RS 80+, up-day volume ≥ 1.2× down-day volume, no all-time high for 2+ years, P/B under 1.5 or P/S under 1, operating cash flow ≥ 8% of market cap, sales growth 10+ points above the year before). In a 2016–23 test, stocks passing 5+ made 5× within 3 years about twice as often as the average stock (and about 5 in 6 still did not). Shows the market's 200-day breadth, cautions, the business trend, a **Bought** list (buy price, date, quantity → return, multiple towards 5×, vs Nifty 500, flags; Sold moves it to closed positions; kept and synced with the watchlists), a how-to and the full test with its limits (see *Multibagger* below).
- **List summary** – every stock list on the site (Screener, each scanner, RS, Upside, Multibagger, Bases, Stage 2, Fund flows, VCP, Patterns, Results, Watchlists, VPCI) has a **Summary** button above it. It opens a pop-up with a donut and a table of where the list's stocks sit by **sector, industry, theme, market-cap size (large = top 100, mid = next 150, small = next 250, micro = the rest) and result grade**: count, share of the list, how many of that group's stocks are on the list, and the median RS and 3-month return. A line names the group most over-represented against the market. Tap a row to see its stocks. Nothing new is fetched.
- **Screener** – stack any number of filters over 114 fields (price and size, returns, RS, Upside, sector/industry/theme, industry and sector return ranks and rotation, VPCI weekly status, closes-based tightness and days since the 52-week high, trend, volatility, volume and delivery, bases, Stage 2, chart patterns, results, fundamentals, ownership, mutual funds, scanner membership, your watchlists). Each filter shows how many stocks are left after it; fourteen ready screens (including “VPCI fresh signal + Upside 80+”); save your own; add columns; CSV; add the result to a watchlist (see *Screener* below).
- **RS ranking** – every stock ranked 1–99 by relative strength, with where the rating is **coming from** (▲ from 70 / ▼ from 99 over 12 weeks), a 52-week RS path, RS 4 and 12 weeks ago, and **blue dots** (RS line at a 52-week high). Filterable by sector, theme, direction, blue dot, Stage 2, Minervini trend template. A second sub-tab, **Stage 2 stocks**, lists every stock in Stage 2 with its **days in Stage 2** and **when to notice it** (New / Prime / Mature, from a 20-year test — see *Stage* below).
- **Stock window** – price chart, **relative strength** (RS line with every blue dot of the year + the RS rating week by week), **delivery** (NSE delivery % and value delivered for 3 months), **corporate actions** (splits, bonuses, dividends coming up), plus bases, Stage 2, results, fundamentals and mutual funds.
- **Scanners** – 111 stock scanners in 19 colour-coded groups (group signals live in Rotation), including 7 **ready-made lists** (update 20): 64 technical (`scripts/scanners.py`), 4 from the RS history (`scripts/rs_history.py`), 5 from NSE delivery data (`scripts/delivery.py`), 18 from NSE filings, 6 from mutual-fund portfolios and 7 from the long-base, Stage 2 and results models, led by a **Confluence** list (stocks firing in 4+ of the 7 bullish technical groups). Every scanner opens with a collapsible **How this scanner works** panel — what it looks for, the exact rules, how traders use it, what to watch out for and the source (`scripts/scan_docs.py`). A search box finds scanners by any word in their name or write-up ("EMA", "volume", "Minervini"); Enter opens the closest match. Any scan can be limited to the top 5 or 10 themes or by Fund rating.
- **Fund flows** – what mutual funds bought and sold each month, stock by stock, from every scheme's month-end portfolio (Scanners → Fund flows).
- **Watchlists** – multiple lists; an *Add or trim* view (Upside, RS, returns, stage, 50-day, industry RS and rotation, VPCI status and distance to its trailing stop, a 6-point check and trim flags), Rotation, Performance, Fundamentals and *My columns* (any screener field as a column); return since added, pivot/stop/target with buy-zone alerts, notes, flags, track record, import/export, phone ↔ PC sync.
- **VPCI Screener** – your Streamlit screener (`vpci/` folder, files unchanged) run every evening, with each stock's Upside score added to every table and card: Fresh Signals, Buyable, Watchlist, All Results, Ranked, G4 Pending, New Listings, Sector Leadership, Sector Rotation — for both completed weeks and the running week.

**No broker login, no API key, no password.** Prices come from Upstox's public historical-candle service, which answers without an account. Today's candle is added from NSE's official bhavcopy. Yahoo Finance is wired in as a backup.

```
GitHub Actions (4:30 PM IST, Mon–Fri, free)
   ├─ update_reference.py   sector + NSE index lists      (niftyindices.com)
   ├─ fetch_prices.py       2 years of daily candles       (Upstox → NSE bhavcopy for today; Yahoo backup)
   ├─ fetch_nse_daily.py    NSE delivery, index P/E-P/B-yield + VIX, corporate actions, holidays, F&O stock list (config/nse/);
   │                        corrects any close that differs from NSE's official close
   ├─ compute.py            returns, RS + RS history, breadth, delivery, index data, group indices, scans → docs/data/*.json
   ├─ fetch_fundamentals.py new NSE results + shareholding (config/fund_*.csv)
   ├─ fetch_mf.py + mf_flows.py  fund portfolios, 1st–20th of each month (config/mf/)
   └─ publish docs/ to Pages → website updates itself
```

Cost: ₹0. Setup: about 20 minutes, once.

---

## Step 1 — Try it on your PC (optional, 10 minutes)

1. Install Python 3.12 from python.org (tick "Add Python to PATH").
2. Unzip this folder, e.g. to `D:\sector-radar`.
3. Double-click `run_local.bat`. It downloads all ~2,900 NSE stocks (about 6 minutes), computes everything and opens the site at http://localhost:8000.

Quick 20-stock test instead: open Command Prompt in the folder and run
```
pip install -r requirements.txt
python scripts\fetch_prices.py --limit 20
```

## Step 2 — Put it on GitHub

1. Create a free account at github.com.
2. Click **New repository** → name it `sector-radar` → choose **Private** or **Public** (see Step 3) → Create.
3. On the empty repo page click **uploading an existing file** and drag in everything from the folder. Make sure the `.github` folder goes in too (on Windows, turn on "show hidden items" if you can't see it). Commit.
4. Go to **Actions** → enable workflows if asked → **Daily update** → **Run workflow**. It takes about 10 minutes. A green tick means `docs/data` now holds fresh data.

From now on it runs at 4:30 PM IST every weekday (Monday to Friday, never Saturday or Sunday). GitHub's own scheduler gives no time guarantee (it has started runs hours late), so the exact 4:30 PM start comes from a free cron-job.org job that presses *Run workflow* with `run_kind = auto` (set-up in HOW-TO-UPDATE.txt of update 23). GitHub's schedule stays as a backup at 4:30, 5:07, 6:13 and 7:19 PM IST. A quick *check* job lets an automatic run through only on a weekday, at or after 4:29 PM IST, and only if no update has succeeded since 4:29 PM that day, so the update runs once a day, a late or failed run is retried the same evening, and nothing ever sits waiting (the old *wait until 4:30* step made early starts hit the 2 h 10 min limit and get cancelled). Manual runs (`run_kind = manual`, the default) always run, at any time. At 4:30 PM today's prices come from Upstox's end-of-day candle (NSE's official bhavcopy and delivery file are usually published later in the evening); the next day's run adds today's NSE delivery and index files and corrects any close that differs from NSE's official close.

## Step 3 — Host the website (free)

There is nothing secret in the repo, so pick based on who may see the dashboard:

**Public, simplest (2 minutes).** Make the repo public → **Settings → Pages** → Source: *Deploy from a branch* → Branch: `main`, folder `/docs` → Save. Your site is at `https://<your-username>.github.io/sector-radar/`. Anyone with the link can view it.

**Private, only you.** GitHub Pages needs a paid plan for private repos, so use Cloudflare Pages:
1. Free account at dash.cloudflare.com.
2. **Workers & Pages → Create → Pages → Connect to Git** → pick `sector-radar`.
3. Framework preset: **None**. Build command: empty. Build output directory: `docs`. Deploy.
4. You get a link like `sector-radar-xyz.pages.dev`. Each evening's data commit redeploys it.
5. Lock it to you: **Zero Trust → Access → Applications → Add → Self-hosted**, enter the pages.dev address, allow only your email.

## Step 4 — Sector, industry and themes

**Sector and industry** for every stock come from one master list, `config/classification_master.csv` (columns `companyId` as `NSE:SYMBOL` or `BSE:SYMBOL`, `Name`, `Industry`, `Sector`; about 6,000 NSE and BSE companies). `scripts/classify.py` reads it:

- a stock is matched to `NSE:SYMBOL`; if the list has the company only as `BSE:SYMBOL` with the same symbol, that row is used when the company names agree;
- spelling variants of one label are merged ("IT - Software" and "IT Software"), and a few old-style labels get the current one (`MANUAL_IND` in `classify.py`);
- a stock missing from the list stays unclassified — it is never guessed. Each daily run prints how many matched.
- **hand-reviewed corrections** in `config/class_overrides.csv` (symbol, sector, industry, reason) win over the master — only where its label is plainly wrong for the company's business today, each moved to the sector its listed peers carry. Since update 17: Premier Energies (Trading → Capital Goods Electrical Equipment, like Waaree), Aegis Logistics (Trading → Logistics), Raymond (Air Transport Service → Realty), Prime Focus (Realty → Entertainment), NBCC and RITES (Miscellaneous → Infrastructure Developers and Operators, like RVNL and IRCON), Siemens Energy India (Power Generation and Distribution → Capital Goods Electrical Equipment) and Bhagyanagar India (Power Generation and Distribution → Non Ferrous Metals). They survive a refresh of the master list; delete a line once the master gets it right. A label the master does not use anywhere is reported in the run log (a spelling check). Effect on groups: those 8 stocks move between sector groups (and the themes built from sectors); *Power Generation and Distribution* now holds power companies only (its RS rating fell from about 50 to about 29 — Siemens Energy had been carrying it), and the sector *Air Transport Service* drops to 2 stocks, below the 3 a group needs, so it is no longer ranked (IndiGo stays in Travel & Hospitality, Nifty India Tourism, Nifty Mobility and its industry).
- checked against the StockScans database (Nov 2026): 89 of 90 sampled companies carry exactly the same sector and industry, and NSE index memberships matched exactly (Defence 22/22, Capital Markets 17/17, Auto 15/15).

**To refresh it**, export the same list again and replace `config/classification_master.csv` on GitHub (same four columns). Nothing else needs changing; the next run uses it everywhere (Rotation, group charts, Screener, Summary pop-ups, watchlists, Telegram group alerts). `vpci/Stock_List.csv` (VPCI tab) uses the same labels; it was rewritten from the master list once and keeps its own rows.

Lenders, brokers and insurers (master sectors Finance, Banks, Insurance, Stock and Commodity Brokers, Financial Services) are treated as financial companies in the fundamentals and results scoring.

The **Upside** model keeps the sector and industry groups it was trained on (NSE sector lists and the Yahoo/NSE industry). A retrain with the master groups was tested: it scored lower on 2019–26 (top-10% excess return +3.7% against +4.4%), so the trained groups stay inside the model only.

**Mixed-bag groups are not ranked on the Rotation tab** (update 17): the sectors *Trading*, *Miscellaneous* and *Diversified*, and the industries *Trading*, *Miscellaneous*, *Diversified*, *Finance* and the "… Others" labels (*Pharma Others*, *NBFC Others*, *Services Others* …; the list is `MIXED` in `classify.py`). Their companies share only the label. Tested on the site's own group indices (weekly, Jul 2021 – Aug 2026): when a mixed-bag industry ranked in the top fifth, its stocks did −2.5% against the average stock over the next 3 months (−1.5% in 2021–23, −3.6% in 2024–26), while real industries in the top fifth did +3.5% (+5.3%, +1.7%); leaving them out lifted the top-vs-bottom gap of the industry ranking from 6.6% to 6.9% in both periods. Nothing is recalculated: the labels stay on every stock, the groups keep their charts and ratings in the files, and the other groups' ratings do not change — they are only left out of the Bars, Heatmap, Rotation radar and Group signals views and the Telegram group alerts. Their stocks still count in their themes and NSE indices.

**Does the classification hide a rotation? (tested, update 17).** From prices alone (weekly returns against the average liquid stock, no labels), every set of 4+ stocks that moves together was found for Jul 2020 – Jun 2023 and Jul 2023 – Nov 2026; 35 of them beat the average stock by 25%+ within 26 weeks. In 34 of 35 a site group holding at least half of the stocks reached RS rating 80+ (13 at or before the rally began, 8 within 4 weeks, 9 within 13 weeks, 4 later); the one it missed was a small +26% move in PSU fertilisers. Where one label splits a move another lens catches it (ABB, Siemens, CG Power and Cummins sit in four industries, but Power T&D and Nifty Capital Goods were already 80+). The late ones were held by the right group — the RS rating, which weights 12 months, climbs slowly after a long fall. An all-PSU theme (the 60 BSE PSU stocks) was tested and flagged PSU rallies later, not sooner, so it was not added; the one business group that moved as a block with no group holding it — Adani — now has a theme.

**Themes** (50) are built every day by `scripts/theme_rules.py`, the way index providers build thematic indices: a theme takes every company whose master sector or industry is its core business (e.g. Private Banks = industry *Private Banks*; Defence = sector *Aerospace and Defence* plus shipyards and defence explosives), plus a short named list of companies from other industries with a large business in the theme (Havells in Wires & Cables, Bharat Forge in Defence), minus named exclusions where a label does not fit (each with its reason). A new listing joins its themes as soon as the master list has it. To change a theme, edit its line in `theme_rules.py` (`sec=`, `ind=`, `add=`, `drop=`). `config/themes.csv` holds the same lists written out and is used only if the master file is missing.

*Adani Group* (update 17) is a business group, not a sector: Adani Enterprises, Ports, Power, Green Energy, Energy Solutions and Total Gas. These six moved as one block (+94% against the average stock in the 26 weeks from Oct 2020; +39% from Nov 2025) and no sector, industry or index held them — the first group to flag the 2020 move reached RS 80 23 weeks late; the theme would have reached it 2 weeks in, and 2 weeks before the Nov 2025 move. ACC and Ambuja stay in Cement: with them in, the basket flagged the 2025 move 22 weeks late. It moves on group news as well (−64% in the month after the Jan 2023 short-seller report), which no ranking can see coming.

**NSE Index** groups are equal-weighted members of 41 sectoral and thematic indices; they refresh automatically. Update 17 added *Nifty MidSmall Financial Services* and *Nifty MidSmall India Consumption* (mid and small companies only; no existing group shares more than a quarter of their stocks). Nifty Private Bank (half the same stocks as the Private Banks theme) and Nifty Transportation & Logistics (two-thirds the same as Nifty Mobility) were left out as near-duplicates; both are on the NSE index map (RRG).

## Optional — Industry for every stock and the ₹500 Cr filter

BSE blocks cloud servers, but its public company list works from a home connection and has every company's industry and market cap:

```
python scripts\pc_bse_industry.py
```

Upload the `config/industry_bse.csv` it writes to `config/` on GitHub. From the next run you get an **Industry** tab covering all stocks, and stocks below ₹500 Cr are dropped. Re-run monthly.

Without it, the universe is filtered by liquidity: price ≥ ₹20 and median daily turnover ≥ ₹1 Cr over 50 days (about 1,550 stocks).

## Watchlists

Tap **☆** next to any stock name (Rotation, RS ranking, Scanners, VPCI, stock card) to put it in one or more lists. The **Watchlists** tab then shows, per list:

- **Since added** — price and NIFTY 500 level are recorded on the day you add a stock: return since added, return vs NIFTY, days on the list, best gain and worst dip since added, 3-month sparkline. The added date/price can be edited (change the date and the price fills in from that day's close).
- **Your levels** — pivot (buy-above), stop, target, flag colour and a note. Setup column: below pivot / near pivot / **buy zone** (pivot to +5%, IBD) / extended / below stop / target hit. Risk %, reward/risk and a position-size calculator from your risk per trade.
- **Needs your attention today** (below the stock list; the *Alerts today* tile links down to it) — stop hit, breakout above your pivot, buy zone, near pivot or stop, target reached, warnings (4% breakdown, lost 50 DMA, RS falling below 70, red flags), new hits in key scans, results due within 7 days, fresh VPCI signals. The tab shows a count of urgent items.
- Columns: Tracking / Performance / Fundamentals; sort and CSV like every table.
- **PKC Eye** (update 18) — a health card for one stock: every yes/no check the site already measures (up to about 35; a typical stock gets 20–25 with a clear answer), split into *Going for it* and *Against it*, under five headings — **Trend** (Stage 2 on the weekly chart, trend template, above the 50- and 200-day, ADX trend strength), **Strength** (RS 80+, RS not falling 15+ points in 4 weeks, RS trend over 12 weeks, a recent blue dot, within 15% of the 52-week high, industry and sector strong / weak / strong but fading), **Setup** (not stretched — under 5 ATRs above the 50-day and not 100%+ above the 200-day; ATR 6% or less; RSI 50–75 healthy, over 80 overbought, under 40 weak; today's close in the top or bottom quarter of the range; near or just out of a base pivot, or extended above it; Base Score 70+; early, mid or late Stage 2; results due within 7 days), **Money** (a 4%+ move today on 1.5× volume, heavy-delivery up or down days, delivery % over 20 sessions, FII + DII and mutual-fund holding up or down half a point or more in a year, promoter holding 50%+ or selling, VPCI gates) and **Business** (Upside 80+ or under 50, profit and revenue growth, ROE, debt for non-financial companies, result quality and the post-result reaction, fund rating, red flags, multibagger checks). Only checks with a clear answer count, so the score reads "19 of 24", not out of a fixed number: 75%+ *Mostly healthy*, 50–74% *Mixed*, under 50% *Weak*. It is a summary of what the site measures, not a tested score; where a check has a test behind it (Upside 80+ vs under 50, strong vs fading industries, late Stage 2, stretched above the 200-day) the line's tooltip says so. Shown at the top of every stock window (*PKC Eye* in its section bar), and for a whole list at once: Watchlists → Columns → **PKC Eye** (score, checks passed, every failed check as a tag; tap the score for the card). For holdings, keep a list called Holdings and open it in this view.
- **Track record** — removed stocks are logged with their return and return vs NIFTY, giving your hit rate.
- Import (paste symbols, TradingView `.txt`, Kite lists), export to TradingView, backup file, share link, and **☆ Add all** on every scanner.

Watchlists are saved in your browser. **Sync devices** keeps phone and PC identical through a secret GitHub gist: create a token with only the `gist` permission (the button links to the right GitHub page), paste it once on each device. The first connect on a device that already has lists merges both.

`compute.py` also writes `docs/data/closes.json` (one year of daily closes, ~0.8 MB compressed) for the sparklines, back-dated adds and the 12-month chart in every stock card.

## Long-base identifier

The **Long bases** tab lists every stock that is in a base on the daily chart, sorted by how many trading days it has been there.

- **Definition.** A base is the stretch a stock has spent below a closing high (the **pivot**) without falling more than 50% below it. All of it is measured on daily closes, so one wick does not move the pivot.
- **Where the count starts.** After an advance, it starts at the left-side high: the first close within 5% of the pivot. If the stock fell into the base, it starts at the bar after the last close above the pivot. The advance or decline that led into the base is not counted.
- **What each stock shows:**
  - base days (and years), the start date, pivot, base low and depth;
  - where the price is (breakout, back at the pivot, extended, within 5%, 5–15% below, deeper);
  - how many times the pivot was tested;
  - the last-15-day range (tightness) and volume dry-up;
  - up/down volume, an older high above the pivot (overhead supply), and the next pivot above;
  - a measured-move target (pivot + 85% of the base height);
  - a breakout from a shorter base inside the long one in the last 20 sessions;
  - a mini chart.
- **Stock card.** It shows the same with a large chart and the Base Score broken down.
- **Base Score (0–100), built from the backtest:**

  | Part | Points |
  |---|---|
  | Base length (most for 200–399 days, then 400–799) | 25 |
  | RS rating | 25 |
  | Uptrend (above a rising 150-day and the 200-day average) | 20 |
  | Tight right side | 15 |
  | Built after an advance | 10 |
  | Little overhead supply | 5 |

- **Three scanners in the Scanners tab, under Bases:**
  - Long-base breakout (100+ days)
  - Long base near pivot (200+ days)
  - Big base with a top score
  - The first two also feed watchlist alerts and the Telegram digest.

**Checked on 20 years of NSE data** (Oct 2006 – Oct 2026, about 59,000 breakouts, returns 1 year after the breakout against NIFTY 500). The full tables are in the tab under "What 20 years of NSE data say" and in `config/base_evidence.json`.

- **Length alone did not predict a bigger move.** In an uptrend with RS 70+ it did: 200–399-day bases beat the index by about 20% on average against 11% for 25–49-day bases. Outside an uptrend, long bases gave no edge.
- **The Base Score sorted outcomes in both halves of the period.** It ran from about +3% under 40 to about +17% at 80+.
- **Caveat.** Only stocks still listed today are included.

**Data.**
- `fetch_prices.py` now downloads `base_history_calendar_days` (2,300 days, about 6 years) in the same single request per stock. Everything else still uses the usual 760-day window, so all other numbers are unchanged.
- `fetch_bse_backfill.py` adds the older BSE closes for stocks that moved from BSE to NSE recently, so their bases are not cut at the NSE listing. Stocks with no older BSE data are remembered in `config/bse_skip.csv`.
- The detection code is `scripts/bases.py`. It uses numba and runs in a few seconds.

## Chart patterns (Patterns tab)

The **Patterns** tab lists every liquid stock showing one of 19 chart patterns (classic Bulkowski patterns and O'Neil/Minervini bases; update 38), plus head-and-shoulders tops as sell warnings. The patterns are listed in the order they did on NSE from 2006 to 2026, best first.

- **Broke out:** the first close through the pattern's level in the last 10 sessions.
- **Forming:** everything is in place except that close, and the close it needs is at most 5% above today's. Set an alert at the level.
- **Sell warnings:** a head-and-shoulders top that closed below its neckline, or is within 5% of it.

**The patterns, in the site's order.** The rules for each are written out in the tab and in `config/pattern_evidence.json`.

| Pattern | Source | On NSE, 2006–26 (update 38) |
|---|---|---|
| VCP (volatility contraction) | Minervini | **beat plain breakouts by 7.6 points over 3 months** (likely +2.0 to +16.4), 127 cases |
| High tight flag, ascending base, bull flag, ascending triangle, complex H&S bottom, inverted descending scallop, Big W, triple bottom, rectangle top, inverse H&S, three rising valleys, rectangle bottom, rounding bottom, Eve & Eve double bottom | O'Neil, Minervini, Edwards & Magee, Bulkowski | no better than a plain breakout from the same depth (−3.1 to +2.4 points; none proven) |
| Cup with handle | O'Neil, Bulkowski | too few cases to judge (16) |
| Flat base, double-bottom base, bump-and-run reversal bottom | O'Neil, Bulkowski | worse than a plain breakout (−1.1 to −2.5 points) |
| Head and shoulders top (sell warning) | Bulkowski | stocks lagged the average stock 57% of the time afterwards, the same as on any random day |

- **How each one was tested.** Every liquid NSE stock, 2006–2026, buying at the next day's open. Each pattern was compared with **plain breakouts**: a close at a 60-day high, from the same distance below the 6-month high, in the same years.
- **What the tab shows.**
  - A table of results for every pattern: cases, gain over a plain breakout, how often it beat the average stock, Bulkowski's "fails to move 5%" and "average move" next to his US figures, and how many of 12 random signals looked right on the chart.
  - The same numbers are in `config/pattern_evidence.json`.
- **Rounding top is not included.** It showed up only 7 times in 22 years.
- **What each stock shows:**
  - a small chart with the pattern drawn on it;
  - the breakout level (or the close it needs), the stop (the pattern low) and the measured target;
  - the pattern's height and length, RS rating and stage.
- **Pattern chart.** Click a chart to open the pattern chart: candles and volume, the pattern's points and lines, the breakout day, stop and target. Below the chart are the rules and the NSE test results for that pattern.
- **Stock card.** Any stock that has a pattern shows a "Chart pattern" section, whether you open it from search or from anywhere else. The section has the chart, the levels, what the pattern is, and how it did.
- **How the forming list works.** The code adds one hypothetical session (today's close moved up, or down for the head-and-shoulders top) and asks the same detectors whether that close would confirm a pattern that passes every rule. The lowest such close is the trigger shown.
- **The VCP's base must start at a peak.** There can be no higher high in the 10 sessions before it, as in Minervini's charts. Without that rule, most "bases" began at a lower high after an earlier, bigger top.
- **Checks (update 38).**
  - Every point is a zig-zag swing fixed on the day its turn completed; 491 random signals were re-found identically with the history cut at the signal day (no look-ahead).
  - 12 random cases of each pattern were drawn and compared with the book definition: 8–11 of 12 matched.
- **Run time.** About a minute in the evening run, for about 1,300 stocks.
- **Caveat.** Some delisted stocks are missing from the test data. Patterns can overlap: one stock can show two of them at once.

## Stage (Weinstein, weekly) and RS → Stage 2 stocks

The **Stage** shown everywhere on the site (tables, stock window, candle chart, screener, watchlists, scanners that say "in Stage 2") comes from `scripts/stages.py`. It reads each stock's **weekly** chart against its **30-week line** the way Stan Weinstein does, and it **remembers the stage before**, so a flat line after a fall is a base (Stage 1) and a flat line after a rise is a top (Stage 3).

- **Weekly bars:** Monday–Friday weeks; this week's bar is the latest, as on a live weekly chart. 30-week simple average of weekly closes. The line is *rising* / *falling* when it is more than 1.5% above / below its value 6 weeks earlier; price is *above* / *below* it when the weekly close is more than 2% over / under it. Each stage remembers its range (highest weekly high, lowest weekly low since it began).
- **1 → 2:** close above the line, the line not falling, close above the base's high, and the base at least 6 weeks old (Weinstein's breakout from the base).
- **2 → 3:** once the line has risen, it stops rising and price closes under it, or it stays flat 4 weeks, or price closes more than 5% under it two weeks running even while it still rises (a sharp break).
- **3 → 4:** close below the top's low, or below a falling line two weeks running. **4 → 1:** once the line has fallen, it stops falling with price back at it two weeks running, or it stays flat 4 weeks, or price closes more than 8% over it two weeks running.
- **Failed moves:** a breakout that slips back under the line before the line turns up returns the stock to the same base (its clock keeps running); the same for a breakdown from a top. **Direct moves:** 2 → 4 below a falling line; 3 → 2 above a rising line and the top's high, or 4 weeks above a rising line; 4 → 2 (a V-turn) above a rising line and every high since the decline began.
- **Days in the stage** = NSE trading days since the session the stage began (for Stage 2: the first close above the breakout level). Shown in the stock window ("Days in Stage 2"), on the candle chart and as a tooltip on every Stage pill. A stock that has not traded for 25 sessions is read afresh after the gap; "≥" marks a stage held since its prices begin.
- If `stages.py` fails, the daily run falls back to the old daily rule, so the site always has a stage.

**Why it changed — tested on 20 years of NSE data** (liquid stocks, weekly, 2006–2026; full tables on the site and in `config/stage_evidence.json`):

| | Old rule (150-day line, no memory) | Weekly engine |
|---|---|---|
| Clear bases called Stage 1 | 76% | 98% |
| Clear tops called Stage 3 | 59% | 79% |
| Stage changes per stock per year | 6.2 | 2.3 |
| Stage 2 runs of 4 weeks or less | 42% | 5% |
| Stage 2, next 6 months vs the average stock | +1.8% | +2.0% |
| Stage 3, next 6 months | −0.9% | −0.4% |
| Stage 4, next 6 months | −3.0% | −2.8% |

- About a third of liquid stocks show a different stage than before (the two agreed on 66% of liquid stocks on 9 Nov 2026). Most of the changes are tops the old rule called Stage 1, bases it called Stage 3, and stocks above a rising line that have not yet broken out of their base (now Stage 1 until they do).
- **The breakout matters:** weeks where price had been above a rising line for 4 weeks but the stock had not closed above its base's high did no better than the average stock over the next 6 months (−0.4%); the same picture after a breakout beat it by +2.5%, in both halves of the 20 years.
- **Sharp breaks:** Stage 2 weeks sitting more than 5% under a still-rising line behaved like tops (−0.4% to −2.6%, 76–91% fell into Stage 4 within 6 months), so two such closes now end Stage 2.

**RS tab → Stage 2 stocks** (sub-tab next to *RS ranking*) lists every liquid stock in Stage 2, newest first, with **Days in Stage 2** (and the date it began), **When to notice** (zone), RS rating, Mansfield RS (price ÷ NIFTY 500 against its own 52-week average), gain from the breakout level, distance above the 30-week line, the line's 6-week rise, breakout-week volume (× the 10 weeks before; Weinstein wanted 2×+) and **how the run began** (base breakout / resumed after Stage 3 / V-turn). Filters: zone, minimum RS, how it began, Mansfield RS above 0, include illiquid stocks; watchlist add-all and CSV.

**When to notice a Stage 2 stock** (what came next, against the average liquid stock, 2006–2026):

| Days in Stage 2 | Next 6 months: all / RS 70+ | Next year: all / RS 70+ | Fell into Stage 4 within 6 months |
|---|---|---|---|
| New, day 0–40 | −0.2% / +2.6% | +1.6% / +6.3% | 33% / 29% |
| Prime, day 41–250 | +2.2% / +3.7% | +3.0% / +5.4% | 36% / 31% |
| Mature, day 251+ | +0.9% / +0.7% | −0.1% / −0.8% | 50% / 46% |

- **RS 70+:** notice it from day 0. **Others:** wait for day 41 — in the first 40 days they did no better than the average stock over the next 6 months.
- **Day 41–250** is the window to buy. **After day 250** it is a mature Stage 2: about half fell into Stage 4 within 6 months — manage what you hold, be choosy with new buys. Both halves of the 20 years show the same shape (the early RS 70+ edge was smaller in 2006–15).
- For a swing trade of a few weeks the age hardly matters (next 4 weeks within −0.1% to +0.7% in every bucket). In every bucket fewer than half of the stocks beat the average stock, so the stop-loss still does the work.
- Caveats: stocks delisted before today are missing; weekly snapshots overlap, so these are averages, not independent trades; ages are weeks × 5.

Files: `scripts/stages.py` (engine, run by `compute.py`), `config/stage_evidence.json` (the test results shown on the site), `docs/data/stages.json` (made every evening). Each stock in `stocks.json` carries `st` (stage) and `std` (days in it).

## Stage 2: early, mid or late

**Scanners → Stage 2: early · mid · late** lists every liquid stock the Stage column marks as Stage 2 — the same weekly engine and the same stocks as **RS → Stage 2 stocks** (a stock listed under about 8 months ago, too new for a 150-day line, gets no phase). Each stock gets a **phase** and a **Stage 2 Score**. The list is sorted Early → Mid → Late, highest score first within each phase.

- **When the advance started ("Advance began"):** from the weekly engine — the first Stage 2 week after the last Stage 1 or 4. A Stage 3 pause that turns back into Stage 2 stays in the same advance, so for those stocks the advance is older than the current Stage 2 run on the RS tab; for the rest it is the same date.
- **Phase points (0–9):**
  - O'Neil base count since the start, 0–4 (the base the advance broke out of is the first). A base counts after a 20%+ gain from the last counted pivot, and undercutting the previous base's low restarts the count at 1. Two bases = 1 point, three = 2, four = 3, five or more = 4.
  - Months since the advance began, 0–2: 6–12 months = 1, over 12 months = 2.
  - Gain from the low before the start, 0–2: 150–300% = 1, over 300% = 2.
  - 150-day slope slowing, 0–1.
  - **Early** 0–1 · **Mid** 2–4 · **Late** 5+.
- **Stage 2 Score (0–100):**

  | Part | Points |
  |---|---|
  | RS | 25 |
  | 150-day slope | 20 |
  | Close to the advance's peak | 20 |
  | Above the 150-day (30–100% best) | 15 |
  | Above the 50-day | 10 |
  | Highest close in 6 years | 10 |

- **Warnings:** below the 50-day, 15%+ off the peak, slope slowing, and climax (100%+ above the 200-day).
- **Two scanners:** "Early Stage 2, score 70+" (also used in watchlist alerts and Telegram) and "Late Stage 2, weakening".

**Re-checked with the weekly engine on 20 years of NSE data** (update 12: 101,745 Stage 2 snapshots every 2nd week, Oct 2006 – Oct 2025, 1,491 stocks; returns against the equal-weight average of liquid stocks; full tables in the tab and in `config/stage2_evidence.json`). The phase rules did not change; the test confirmed them:

- **Late phase:** more risk in both halves of the period — 47–48% fell into Stage 4 within 6 months, against 34% for Early, and the median worst 6-month drop was about −15% to −16.5% against −11.5%. Lower returns showed up only in 2017–26 (−2.2% a year vs +2.1% for Early); in 2007–16 there was no return gap.
- **Early vs Mid:** Mid returned more in both halves (+2.9% vs +1.3%, +4.8% vs +2.1%); Early's edge is lower risk (34% vs 39% fell into Stage 4).
- **Time and base count:** the edge held for about the first 12 months, then faded (about half fell into Stage 4 at 12–24 months); four or more bases meant −2% to 0% a year with about half falling into Stage 4.
- **Distance above the moving averages** turned out to be bullish rather than a warning, so it is not counted as lateness.
- **Stage 2 Score** sorted outcomes in both halves: −0.9% a year under 40 to +9.0% at 85+.
- **Best group:** Early with a score of 70+ (+10.2% a year, 20% fell into Stage 4). **Worst:** Late with a score under 55 (−2.1%, 60% fell into Stage 4).
- The earlier test (old daily rule, returns against NIFTY 500) showed the same order with bigger numbers, because small and mid caps beat NIFTY 500 over these years.

The code is `scripts/stage2.py`. It uses the long-base breakouts from `bases.py` to count bases.

## VCP scanner (Scanners → VCP scanner) — rule-based, tested

Mark Minervini's volatility contraction pattern written as exact rules (`scripts/vcp_rules.py`, run every evening on the liquid universe) and tested on NSE daily data 2005–2026 (`config/vcp_rules_evidence.json`; the page shows the full test).

- **Trend:** Minervini's Trend Template — close above the 50-, 150- and 200-day averages, 50 > 150 > 200, the 200-day higher than a month ago, 30%+ above the 52-week low, within 25% of the 52-week high — and RS rating 70+ (80+ by default).
- **Base:** the left-side high is the highest high of the last 250 sessions (at least 10 back), with a 30%+ advance into it.
- **Contractions:** every 5% swing inside the base (high to low) counts; 2 to 6 contractions, each shallower than the one before, the first at most 35%, the last at most 10%. Options: higher lows (each contraction's low at or above the previous one's; on by default), volume dry-up (last 5 sessions at most 0.8× the 50-day average; on by default), prior advance 100%+.
- **Status:** *Setting up* — the close is inside the last contraction (buy-stop at its high, the pivot); *Breakout today* — closed above yesterday's pivot, at most 5% over it, on 1.4×+ the 50-day volume.
- **Plan:** buy above the pivot (up to 5% over it); stop 8% under the entry; no fixed target. The last contraction's low is shown, but in the test a stop there was hit by ordinary noise (the trades broke even), and a 2R or +20% target halved the result.
- **What the test found** (setting up, 3-month return after costs minus the average liquid stock): default settings +4.6% (1,405 trades), classic scanner +1.4%, plain 60-day breakouts +0.6%. RS rating, higher lows and how strictly contractions are counted made most of the difference; results were much better when the average stock was above its 200-day average (+5.5% a trade vs +0.5%), and lumpy year to year. Most bases it finds are 2–4 weeks long. Limits: today's listed stocks only (no delisted companies), fills assumed at the pivot.
- Tap a row for the stock chart with the contractions drawn (T1, T2… with their depth), the pivot, the last contraction low and the 8% stop. *Classic breakout scanner* (the segment above the list) is the previous scanner, unchanged.

## Classic breakout scanner (Scanners → VCP scanner → Classic breakout scanner)

**Nov 2026 audit of every base type** (each type alone, 2005–2026, 3-month return after costs minus the average liquid stock; the full table is in the scanner's evidence panel):

| Base type | App rules (coiling / breakout) | Improved + RS 80+ | What the improved rules change |
|---|---|---|---|
| Flat | +1.4% / +1.2% | +2.8% / +1.8% | nothing (RS filter only) |
| Sloping / wedge | +1.0% / +1.1% | +2.2% / +1.7% | nothing (RS filter only) |
| High tight flag | +1.5% / −1.0% | +2.3% / +1.4% | O'Neil: pole up 100%+ within 8 weeks, flag 2+ weeks and at most 20% deep |
| Cup with handle | +0.3% / +0.3% | +0.8% / +2.3% | O'Neil: cup 7+ weeks, handle 1+ week and at most 12% deep |
| Darvas box | +1.1% / +1.2% | +1.9% / +1.4% | nothing (a tighter box helped 2005–15 only) |
| Pocket pivot | – / +0.8% | – / +1.9% | Kacher & Morales: close at or just above the 10-day average, 50-day not falling |
| Episodic pivot | – / −2.9% | – / +2.3% | the EP day closes above the prior 52-week high |

The improved rules are a tick box (*Improved base rules*) plus an *RS rating 80+* filter; *Use the best tested settings* turns both on (with the tested slider values: pole 100%, flag 20%, handle 12%, pocket-pivot extension 3%). *Reset to the app's defaults* restores the app exactly — with the box unticked the engine's output was checked identical to before on every stock-day. Coiling cups did not beat the market under any rule tested. Every type did better with an 8% stop held 63 sessions than with the base-low stop and 2R target (now shown as *Stop 8%*).

The **classic breakout scanner** is the VCP breakout scanner from your Streamlit app ([VCP-REVERSAL](https://github.com/hbtipawan/VCP-REVERSAL), `vcp_core.analyze_vcp`), built into the site. The reversal scanner is not included. It is a sub-tab of Scanners only; it adds nothing to the stock card.

- **Same engine, same results.** `docs/vcp-engine.js` is a line-by-line JavaScript port of `vcp_core.analyze_vcp`: the same trend gates, near-high and 52-week-low filters, the flat base and all six extra base types, the score weights and A/B/C grades, and the app's `clean_df` and weekly bars. Even the small Python details that can change a result are reproduced (pandas' rolling mean, numpy's sums and rounding). It was checked bar by bar against your Python on 9,847 signals and 1,500 random non-signal days: identical in every field.
- **Every setting of the app, live.** Timeframe, trend strictness, within % of the 52-period high, max base tightness, min base length, recent listings, minimum grade, status, base type, the distance-from-52-week-low band, and the wedge / high-tight-flag / cup-with-handle / Darvas / pocket-pivot / episodic-pivot toggles with all their sliders. Change one and the list updates at once — the scan runs in your browser. There are also Sector, Search and "Liquid stocks / All traded" filters.
- **How the data gets there.** Each evening `scripts/vcp_scan.py` writes `docs/data/vcp.json` (daily) and `docs/data/vcp_w.json` (weekly, loaded only when you pick Weekly). They hold the last 260 sessions (or 80 weeks) of every stock that could pass under *some* slider position — about 900 of the ~2,400 traded stocks. Prices travel as whole paise, so the browser rebuilds exactly the numbers in the data. Stocks that did not trade on the last session are left out, because their last bar would be stale.
- **The chart.** Click a row (or the chart button) to open:
  - candles and volume, with the scanner's own moving averages (50/150/200-day, or 10/30/40-week);
  - the base drawn as the scanner found it — the tight box, wedge lines, the flag and its pole, the cup and handle, or the Darvas box — plus the range of each third of the last 30 sessions, which is the scanner's contraction test;
  - the pivot, stop and 2R target;
  - **Why the scanner kept it**: every gate it passed, with the stock's own numbers;
  - the **score breakdown** (the app's eight parts, out of 100);
  - how signals like it did on NSE.
- **What 21 years of NSE data say** (2005–2026, liquid stocks, your default settings; `config/vcp_evidence.json`, shown in the tab):
  - Coiling bases that filled a buy-stop at the pivot beat plain breakouts by **+1.9 points** over 3 months (likely +1.4 to +2.4). Only 53% broke out within 20 sessions; the rest broke the base low first.
  - Breakouts on the day: **+1.1 points** (+0.4 to +1.8).
  - **The biggest lever is your own 52-week-low setting.** At 100%+ above the low: coiling **+3.7**, breakouts **+2.3**; at 150%+ coiling **+5.3**. Below 100% the edge almost disappears. It held in 2005–12, 2013–19 and 2020–26.
  - **"Use the best tested settings"** changes only that floor, from 30% to 100%. "Reset to the app's defaults" puts everything back.
  - No other single setting beat the defaults.
  - Grades separate results only weakly.
  - The extra base types showed no clear edge over the flat base; high-tight-flag and episodic-pivot breakouts did worse than plain breakouts.
- **Checks.** The JavaScript engine was run against the Python on every bar of 12 stocks under 5 settings (2018–26) and on random settings across 660 stocks. The exported site data was also checked against the Python on the full price history, for every stock's last bar.

## Screener (Screener tab)

**Stocks / Groups switch.** *Groups* runs the same screener on the 204 themes, sectors, industries and NSE indices (group RS rating and its 4-week change, strength, returns and return rank, distance from the 52-week high, Stage, % of members above their 50/200-day averages and at 52-week highs, turnover trend, the rotation signals from Rotation → Group signals, and member quality: median RS, % with RS 80+ and Upside 80+, members with 5+ multibagger checks or a Quality 70+ result). Eleven ready screens; each shows its test result from the group-signal study (green = held up, grey = watch only, red = warning). The group screener keeps its own open and saved screens.


Every number the site computes for a stock can be a filter. A filter is a range (min / max, with one-tap presets such as *Within 10%* of the 52-week high), a yes/no, or a choice (any of the picked values — sector, industry, theme, stage, base status, chart pattern, scanner, watchlist). Filters are joined with AND and applied in order, and each row shows the stocks left after it and how many it removed, so the filter that cuts hardest is easy to spot. A stock with no value for a field (no P/E, no base) does not pass a filter on that field.

- **Fields (92):** price, market cap, turnover · returns today to 1 year, distance from the 52-week high and low · RS rating, its 1/4/12-week change, direction, blue dots · Upside score, industry and sector RS rating, sector, industry, theme · stage, trend template, price against the 20/50/200-day averages, Stage 2 phase and score · ATR, ADR, RSI, ADX, volume ratio, close in the day's range, delivery % and heavy-delivery days · base length, Base Score, price against the pivot, base status, depth, pivot tests, chart pattern · Result Quality, PEAD, days since / to results · fund rating, P/E, PEG, P/B, P/S, ROE, ROCE, debt, growth (YoY, QoQ, 4 quarters), margins, cash flow, red flags · promoter / FII / DII / mutual-fund / retail holding and their change, fund buying and streak · "in scanner" (any of the 99) and "in my watchlist".
- **Ready screens:** leaders near their highs, top Upside in Stage 2, trend template with growth, at a long-base pivot, early Stage 2 with strong RS, strong result still near it, funds buying leaders, quiet pullback in an uptrend, quality at a fair price, strong group strong stock. They are starting points, not tested systems.
- **Your screens** are saved in the browser (like watchlists). The table shows a column for every active filter; *+ Column* adds any other field; CSV and *Add to a watchlist* work on the result.
- `compute.py` adds a few per-stock fields for it: price against the 20/50/200-day averages (`d20`, `d50`, `d200`), industry and sector RS rating (`irs`, `srs`), and from `bases.py` price against the pivot, base status, depth and pivot tests (`bfp`, `bst`, `bdp`, `btc`).

**Market cap** is now the second column of every stock table (added automatically where a table did not have it).

**Lines on pattern and base charts (Nov 2026).** Every line now shows where price actually meets it:
- *Patterns:* for each drawn line `patterns.py` lists the bars whose high (for a ceiling) or low (for a floor or neckline) comes within 0.5% of the line (`tch`), at least 3 sessions apart; the charts ring those bars, and the small card charts now draw the high–low range so the touches are visible. Rectangles show the two zones their rule uses (top and bottom fifth of the box) with the swing highs and lows counted inside them. On 9 Nov 2026 all 102 drawn lines had at least one ringed touch and every trendline started on a real bar's high or low.
- *Long bases:* the base chart keeps the pivot bar, the base low and every test of the pivot and the floor (the same rule that counts "pivot tests": a close within the zone of the level, counted again only after moving twice the zone away), and rings them; long bases are no longer thinned in a way that could drop the very bar that set the pivot (each bucket keeps its highest and lowest close).

**Fixed: rank-change arrows in Rotation.** `results.py` wrote the PEAD score into the same per-stock field (`rp`) that holds last week's returns, so for every stock with a result this season (1,164 of 2,593 on 9 Nov) last week's return was lost and the arrows compared this week's full group with last week's partial one. The PEAD score now lives in `pead`.

## Upside score (Upside tab)

`scripts/upside.py` ranks every liquid stock with a year of history 1–99 on its odds of beating the average stock over the next 3 months. It uses only numbers the site already computes, and it has two equal halves:

1. **A trained model** (`config/upside_model.txt`, LightGBM, 300 trees, 88 inputs) that gives the chance a stock finishes the next 63 sessions in the top 20% of the liquid universe. Inputs: the RS rating and its 12-week path; 1-week to 1-year returns; the RS line against Nifty 500 and blue dots; price against the 10/20/50/150/200-day averages and their slopes, stage and the trend template; distance from the 52-week high and low; ATR, daily range, 63-day volatility, range tightness and pullback depth; volume against its average, up/down volume and turnover trend; for the stock's **sector and industry** (equal-weight indices of their liquid members) returns and their rank changes, the group RS rating and its 4- and 12-week change, % of members above the 50/200-day average and near their highs, money flow and the stock against its group; and market breadth. Every input except the market ones is turned into a percentile among that day's stocks.
2. **A plain leadership score**: the average percentile of the RS rating, closeness to the 52-week high and the industry's RS rating.

Upside rank = percentile of the two percentiles averaged. The chips on each row are the model's reasons (SHAP contributions grouped into trend, RS & momentum, near the high, sector, industry, volatility, volume & size and market).

**How it was tested (Nov 2026).** NSE daily prices 2006–2026 ([EOD2](https://github.com/BennyThadikaran/eod2_data), corporate actions checked), liquid stocks (price ≥ ₹20, median turnover ≥ ₹1 Cr) with a year of history, every 5th session — 505,000 stock-days. The score is read at the close; the trade starts at the next session's open and is measured over 63 sessions against the average liquid stock. The model was retrained for each year on data whose 3-month outcome was known before that year began (walk-forward, 13-week gap). The design — inputs, target, the 50/50 blend — was chosen on 2010–2018 and written down, and 2019–2026 was then read once.

| Top 10% of each ranking, 2019–2026 | 3 months vs the average stock | +20% before −8% | Beat the average, % of weeks |
|---|---|---|---|
| **Upside score** | **+4.4%** | **33.5%** | **83%** |
| Model half alone | +4.4% | 34.0% | 82% |
| RS rating alone | +2.7% | 31.5% | 72% |
| RS + near high + industry RS | +2.5% | 31.1% | 73% |
| Sector and industry RS only | +2.7% | 31.4% | 68% |
| All stocks | 0 | 28.3% | – |

- 2010–2018: the top 10% did +3.7% (RS alone +2.7%). The top 10% beat the average stock in every calendar year 2010–2026 (weakest 2022, +1.1%); RS alone lagged in 2010, 2016 and 2022. The bottom 10% did −3.5%.
- Over 1 month the edge is +1.6%. It is larger in strong markets (+5.7% when 55%+ of stocks are above their 50-DMA) than weak ones (+2.8%), and larger in small and mid caps than large caps.
- About 4 in 10 top-10% stocks were still lower after 3 months, and their worst drop along the way was as deep as other stocks' (median −12%). It ranks odds; stops are still needed.
- Sector rotation on its own predicted little — rank-change arrows and RRG-type turns had no edge — but strong sectors and industries matter as context: the top 10% is mostly leaders in leading groups (median RS 90, 8% below the high, 88% in Stage 2).
- Inside the scan-shortlist gate the top half by Upside did +3.9% against +0.7% for the bottom half.
- Limits: the price history has no delisted companies; sector and industry membership is today's; fixed 3-month holds are not real exits.

**Second round (Nov 2026): can it be made more accurate?** Six changes were tried on 2010–2018 only, with the same walk-forward rules. Top-10% result over 3 months against the average stock, blended as on the site: live design +3.69%; five models averaged +3.69%; smaller trees +3.78%; trained on 1-month outcomes +3.72%; on 1-, 2- and 3-month outcomes together +3.75%; on 2-month outcomes +3.32%; averaging the rank over the last 2–5 weekly readings +3.67% to +3.76%. Rising, falling, new and long-standing top-10% names all did about the same (+3.2% to +4.1%). Nothing moved the result by more than 0.1 point, which is inside the noise, so the model is unchanged — changing it for that would be fitting. Delivery % could not be tested this way (NSE delivery history starts in 2019).

**Live record.** What the test cannot give is proof on days the model has never seen, so `upside.py` now keeps one: every 5th session the ranks are saved to `config/upside_history.csv.gz`, and each saved day is followed exactly like a test trade — bought at the next open, measured at the close for up to 63 sessions against the average of all stocks scored that day. The Upside tab shows every saved day (top 10%, all stocks, the gap, bottom 10%). Nothing is back-filled; the record starts with the first run of this version.

**Checked on the live code:** run on the site's own price file for 6 Nov 2026, `upside.py` reproduces the research code's 88 inputs exactly for 1,335 of 1,335 stocks (one input differs for 3 stocks at the edge of the 900-session window). The nightly run takes about 15 seconds and needs `lightgbm` (in `requirements.txt`). If the model file or the package is missing, the step is skipped and the rest of the site is unaffected. The model is retrained offline about once a year; the evidence shown on the site is `config/upside_evidence.json`.

## Quarterly results (Results tab)

**Results** shows every result announced in the current results season — the calendar quarter in which it was announced: 1 Oct – 31 Dec, 1 Jan – 31 Mar, and so on (the Oct–Dec season is mostly the September quarter, Q2). The season before it is one tap away, and the next 14 days of announced results dates are listed at the bottom. Each result is a card (revenue, EBITDA, net profit and EPS with YoY and QoQ change, EBITDA margin and its change in points) or a row in a sortable list.

- **Basis:** consolidated when the company files it, else standalone. YoY and QoQ compare only against quarters filed on the same basis. Banks show net interest income and operating profit before provisions; other lenders show operating profit without adding back finance cost.
- **Result date:** the first filing, or the board meeting that approved the results when that came 1–3 days earlier (the XBRL file often follows the results by a day). Revised filings keep the original date. Filings more than 100 days after the quarter ended (old quarters, revisions) are left out.
- **Result Quality Score (0–100)** — is the quarter good, and is the profit real? Revenue growth 20 · operating profit growth 20 · margins 20 (best margin in five quarters, change on the year) · consistency 20 (quarters in a row with operating profit up, revenue growth speeding up) · clean profit 20 (points off for a net loss, an exceptional gain, a tax rate under 10%, other income above 30% of PBT; 8 or less caps the score at 54). Grades: 85+ Excellent · 70+ Very good · 55+ Good · 40+ Weak · under 40 Very weak. A result with no like-for-like quarter a year ago is not rated.
- **PEAD score (0–9)** — how likely the price keeps drifting up after the result: profit surprise 2 (standardised unexpected EBITDA) · profit jump vs share price 1 · revenue surprise 2 · two-session price reaction vs NIFTY 500 2 · strong close 1 · within 10% of the 52-week high before the result 1. It is filled in once two full sessions from the result day are in; until then the card shows the points already known (out of 6).
- **Scanners:** "Strong results, PEAD 7+" (Quality 70+ and PEAD 7+; also in watchlist highlights and the Telegram digest) and "Excellent results (Quality 85+)".

**Tested on 22,188 NSE results from Jul 2019 to Jul 2026** (full tables in the tab and in `config/results_evidence.json`); returns are from the close of the second session after the result, against NIFTY 500:

- **PEAD 9/9:** +8.3% on average over the next 60 sessions, 58% beat the index. **0/9:** -1.3%, 39%. The order held in every year 2019–2026 and in every market-cap band, strongest in smaller companies.
- **Quality 85+:** next quarter's operating profit was also up on the year 91% of the time (under 40: 40%), and the stock did +5.0% over 60 sessions (under 40: +0.1%).
- The two-session reaction and the revenue surprise were the strongest single signs; result-day volume added little once those were known.

The code is `scripts/results.py` (it reads `config/fund_results.csv` from the fundamentals step).

## Fund flows (what mutual funds bought)

**Scanners → Fund flows** (address `#fundflows`) shows, stock by stock, what active mutual funds bought and sold each month: net ₹ Cr bought, the share of the company that is, a bar for each of the last 12 months, how many schemes and fund houses bought vs sold, new positions and exits, how many schemes hold it, ₹ held, and the buying streak. Filter by size (Large / Mid / Small, AMFI's method) and period (last month, 3, 6, 12 months); sort by most bought, most schemes buying, most fund houses, streak, % of company or most sold. Every stock window has a **Mutual funds** section with the monthly bars and the schemes that moved most (NEW / EXIT marked). Six scanners use it (group *Fund flows*): most bought, buying streak, broad buying, new entries, buying in leaders, most sold. The Telegram digest adds a short note when a new month is in.

**Where it comes from.** SEBI makes every fund house publish each scheme's full portfolio for the last day of the month within 10 days. `scripts/fetch_mf.py` reads those files straight from the fund houses' own websites (`scripts/mf_sources.py` has one reader per fund house; `scripts/mf_browser.py` opens Bandhan's site in a headless browser because its file list is encrypted) and saves a compact copy per fund house per month in `config/mf/YYYY-MM/`. `scripts/mf_flows.py` turns the months into flows (`config/mf/site/mf.json`).

**How a flow is measured — the accuracy rules**

- *Shares, not rupees.* Net buying = change in shares held × the month's average price. Value changes from price moves are not buying.
- *Same scheme, both months.* A scheme counts only when it is in both months' files — matched by name, or, when a scheme was renamed (many were renamed in Aug 2026), by an almost identical portfolio. A fund house counts only when both of its months were read completely; a fund house that suddenly shows 20% fewer schemes is treated as not yet complete. So a file that failed to download never looks like a sale.
- *Bonus issues and splits* are put on today's share basis from the price inside the file itself (value ÷ quantity) against the split-adjusted close.
- *Left out:* new schemes investing their NFO money (two months from allotment, from AMFI's scheme list), a scheme whose money more than doubles in a month (a merger into it — a merger found in the files is added back instead), and IPO allotments in the month a stock lists (shown, not counted).
- *Active funds only* in the table and scanners. Index funds/ETFs, arbitrage funds and hedged hybrids (balanced advantage, equity savings, multi-asset) are shown separately in the stock window.
- Units (₹ lakh vs crore) are checked against NSE closing prices for every file: across the year, 99.98% of 916,595 holdings agree with the close within 3% (every fund-house month at least 99.4%).

**Checked against independent data** (October 2026; the same text is in the *How this is counted* panel):

- NSE shareholding filings name every fund house that holds 1%+ of a company. For 5,031 such positions named in consecutive quarter-end filings (Dec 2025 → Sep 2026), the change in shares found here matched the company's own filing within 1% of the position in 93% of cases; for the 2,929 positions that moved 2% or more, the direction matched in 100% and the size within 10% in 89%.
- Scheme by scheme against AMFI NAVs (Oct 2025 – Sep 2026, ~456 active schemes a month): buying plus the change in cash came within ±1% of the money that went into the scheme (worked out from its NAV and AUM) for 91% of schemes; correlation 0.96. The gap is mostly dividends the funds received, largest in July–September.
- The checking tools are not part of the daily run; they were run once on the full year.

**Coverage.** 34 fund houses — every large one; together they hold about 95% of the stocks owned by active equity funds (₹35 lakh Cr in September 2026, against AMFI's industry totals). Not read yet (their sites block automated reading or encrypt the list): Edelweiss, Mahindra Manulife, JM Financial, ITI, Union, Navi, Jio BlackRock and a few very small ones. Quantum was added in update 36. Bandhan takes ~5 minutes in a browser each month.

**Does it work as a signal?** The panel *Does following fund buying pay?* measures it point-in-time (returns from the 11th of the next month, when the files are public) and updates itself every month. With the first year of data there is **no reliable edge** from fund buying on its own — use it as context with price, RS and results.

**Daily workflow.** From the 1st to the 20th of each month the daily job installs `requirements-mf.txt`, reads any new files (a fund house read before the 12th is checked again until its file list stops changing), downloads AMFI's scheme list and rebuilds the flows. On other days it does nothing. Each month adds about 2 MB to `config/mf/`. (The first year of portfolios came packed in `config/mf_seed/`; the first run after the update unpacks it into `config/mf/` and removes the packed copy.) To rebuild by hand: **Actions → Daily update → Run workflow → Rebuild mutual-fund flows**; after the 20th this also reads any fund-house month still missing (e.g. a fund house whose website changed and was fixed late), without re-reading the saved ones.

## NSE daily data (delivery, index valuations, India VIX, corporate actions)

`scripts/fetch_nse_daily.py` keeps NSE's own end-of-day files in `config/nse/` (the idea and the early index history come from [EOD2](https://github.com/BennyThadikaran/eod2), which builds the same data from the same NSE reports):

| File | What | From |
|---|---|---|
| `dlv/YYYY-MM.csv.gz` | every stock's traded shares, number of trades and **delivered shares** (EQ, BE, BZ, SME), since Jan 2024 | `sec_bhavdata_full_DDMMYYYY.csv` |
| `idx/YYYY.csv.gz` | every NSE index incl. **India VIX**: open, high, low, close, **P/E, P/B, dividend yield**, since 2012 | `ind_close_all_DDMMYYYY.csv` |
| `corp_actions.json` | splits, bonuses, dividends, rights, demergers, buybacks — last 10 days to 60 days ahead | NSE corporate-actions list |
| `holidays.json`, `symbol_changes.json` | trading holidays; old → new symbols | NSE |

Each evening it adds every session not stored yet (it catches up after a missed day, and tries weekends too, for budget-day sessions). NSE serves the previous day's file under a holiday's name, so the date *inside* each file is checked. Past months never change, so the repository grows by about 10 MB a year.

**Checks made when it was built (Oct 2026):** delivered shares, volume and trades equal NSE's file for 100% of stocks on five test days from 2024 to 2026; delivery % matches NSE's published `DELIV_PER` to rounding for all 2,343 EQ stocks; index closes and P/E agree with EOD2 for all 167 indices. The price file is checked every evening: the last session's close of every stock is compared with NSE's official close and corrected if it differs by more than 0.1%. When the job runs on the same night, Upstox's newest candle can still carry the last traded price instead of NSE's official close (the weighted average of the last 30 minutes) — on 6 Nov 2026 that was 988 of 2,589 stocks, up to 7% apart. NSE's file is first checked to be for the same session (the date inside it), and then its close replaces ours. A stock whose NSE close lies outside our candle's range, or more than 20% away, is left alone and listed in `status.json` (`skipped_examples`), because that points to a different security, not a late price.

**Delivery (stock window + 5 scanners, group *Delivery*).** NSE's quantities are raw, so delivered shares are put on the split-adjusted basis of the price file (NSE delivery % × adjusted volume); value per trade (₹) needs no adjustment. BE/BZ stocks trade for delivery only, so their delivery % is left out. Tested point-in-time on Mar 2021 – Jul 2026 (weekly signals, against the average stock): *quiet delivery build-up* +1.7% over 3 months (54% beat the median stock), *delivery accumulation* +1.1%, *heavy delivery selling* −0.7%; plain *delivery spikes* and *big-ticket trades* showed **no edge** — information, not signals.

**Index valuations.** NSE moved index P/E, P/B and yield to consolidated earnings on 31 Mar 2021 (Nifty 50 P/E fell from 40.4 to 33.2 overnight with the index flat), so each index is compared only with its readings since then. The Breadth tab shows the P/E of Nifty 50 / 500 / Midcap 150 / Smallcap 250 week by week, India VIX for a year, and a table of 50 indices; the header shows India VIX and the Nifty 50 P/E.

**Rotation map (RRG).** Weekly closes of NSE's sector, theme and size indices against Nifty 500. The original RRG formulas are not published; the site uses a smoothed approximation (`scripts/indices.py`): RS-Ratio = 100 × 10-week ÷ 30-week EMA of index/Nifty 500, RS-Momentum = 100 × RS-Ratio ÷ its 10-week EMA. Leading → weakening → lagging → improving, clockwise.

To rebuild the history: `python scripts/fetch_nse_daily.py --backfill 2024-01-01 2026-10-13` (delivery) and `--backfill-idx 2016-01-01 2026-10-13` (indices).

## Stock chart (full-screen workspace, update 19)

Every stock has a small candle icon next to its symbol (and a **Candle chart** button on the stock card). It opens a full-screen workspace laid out like Deepvue and TradingView:

- **Left: the list you came from.** Open a chart from any table (a scanner, RS, Upside, a watchlist…) and every stock in that table is listed on the left with its change and price. Click a name, or press **↑ / ↓**, to move through the list. The list title says which table it came from.
- **Top: symbol search.** Just start typing (no need to click): a search box takes the letters, shows matching stocks, and **Enter** opens the first one. ← / → pan the chart.
- **D / W / M** — daily (about 2 years), weekly (about 6 years) and monthly bars (all history since 2020). Range buttons under the chart (1M to All) depend on the interval.
- **Indicators** menu: EMA 21 / 50 / 200, SMA 50 / 150 / 200, Bollinger Bands (20, 2), volume with its average (20 bars by default, any length — update 24), RS line vs NIFTY 500 with blue dots, RSI 14 and MACD (12, 26, 9). Each lower indicator gets its own pane; values for the bar under the cursor show at the top of each pane, as on TradingView. Choices are remembered.
- **Levels** menu: long base box and pivot, VCP contractions, pattern lines, 52-week high, your watchlist pivot / stop / target (daily and weekly only).
- **Full chart** hides the list and the data panel together (press again to bring them back); **Data** hides or shows the data panel alone; the panel also has its own ✕, and a **Show data panel** button appears under the chart while it is hidden.
- The chart itself carries no open / high / low / close / volume numbers — only the symbol, interval and the indicator values.
- **Log** scale, a pencil button to show or hide the drawing toolbar (a vertical bar on the left, as on TradingView; hidden by default on phones), and buttons for the **Stock card** (opens on top of the chart; Esc goes back to the chart) and **TradingView**.
- **Right: data panel** — price, RS / Stage / Upside / Fund / Result Q / PKC Eye ratings, the columns of the table you opened it from, price and trend, fundamentals, themes and the scanners the stock is in. The panel and the list can each be hidden.

Why these pieces: Deepvue's chart page (docs.deepvue.com) is built around a watchlist on the left, a data panel on the right, type-anywhere symbol change and arrow-key navigation; those are the parts copied here. Nothing else on the site changed concept.

Data: `docs/data/sc/_common.json` (calendar, NIFTY 500 daily and month-end closes) and one file per stock, `docs/data/sc/<symbol>.json` (daily, weekly and monthly bars), about 70 MB in all; written by the daily run, not committed. EMAs are worked out on each stock's full price history (since 2020) and the shipped EMA state is checked against the full-history EMA every run.

## Rotation sort by RS (update 19)

The Rotation tab's **Sort** now also has **RS rating** (the group's 3–12 month RS rating, highest first) and **RS change** (biggest rise in the RS rating first — the groups rotating in). The RS change follows the **Period** you pick: Today compares with yesterday's rating, 1W with a week ago, 1M with a month ago, and so on for 3M, 6M, YTD and 1Y. The ▲/▼ number next to each group's RS uses the same period. The red "fading" warning (a group rated 70+ that lost 10+ points) only shows on 1M, because that is the window it was tested on. Both use the Stocks setting (All or Liquid). `scripts/group_index.py` ships the rating at the start of each period (`rka` in `grp.json`).

## VPCI screener v2 (VPCI tab → Screener: VPCI v2) — update 22

A second VPCI screener, kept completely apart from the first: its own data file (`docs/data/vpci2.json`), its own script (`scripts/vpci2_scan.js`), its own names in the page (everything starts with `vs2`). Its results appear only in this view — not in the stock card, watchlists, the Screener or any other tab — and the first screener (VPCI v1, your Streamlit app's logic) is unchanged.

- **Engine:** VPCI Investor v3.1 — `docs/vpci31.js`, the same file the chart indicator uses, with its default settings.
- **Signals on any day:** every evening, for each of the last 65 sessions, the running week's bar is built from Monday to that session (open = Monday's open, high and low so far, close = that day's close, volume so far) and placed after the closed weeks; the engine then tests the 7 gates, quality filters and the extension check on it. A BUY shows on the day it first appears, without waiting for Friday's close. Whether a stock is already in a position comes from the closed weeks, as on the chart.
- **Fresh signals:** stocks whose most recent BUY appeared within the chosen window — Today, last 3 / 5 / 10 / 20 / 65 sessions, or any "from–to sessions ago" — filtered by **A only / Normal only / All**. Columns: A signal (yes / no), signal date, sessions ago, weekly candles ago, still showing today, status, gates and the usual VPCI columns.
- **All results:** every stock with 60+ weeks of history, with the same columns as VPCI v1's All results plus *A signal*, *Buy, sessions ago*, *Buy, weekly candles ago* and *Buy signal date*; the same filters, plus *Every column*.
- **A signal** = the week's ATR is 6% or less and it closes (so far) in the top 10% of its range (vpci31.js). For a signal shown on several days of a week, the grade is read on the latest of those days.
- A signal older than the 65 sessions checked day by day is taken from the closed-week run and dated by that week's last session ("wk close").
- **Provisional:** a mid-week signal can disappear by Friday. The page shows how often that happened in the last 65 sessions (on the data to 9 Nov 2026: 190 finished signal weeks, 111 still a BUY at the weekly close; 135 seen before the close, of which 56 held and 79 faded).
- **Checks every run:** the day-by-day read of the last session must equal the full engine run for every stock (it did for 2,131 of 2,131), and weekly bars rebuilt from daily bars equal the chart's weekly bars.
- Runs in the daily job after compute.py (about 3 minutes); if it fails, the rest of the site is published as usual.

## Update 34 — iPad turn fix, lighter daily run

- **Blank area after turning the iPad to landscape:** iOS (Safari and Chrome) kept the chart window at its portrait
  width because it was sized `100vw`. The window now hangs on all four screen edges (`inset:0`) and is laid out again
  on every turn or resize, so the chart takes the full landscape width at once.
- **Daily run:** the volume flags (`vf`) for the removed Volume Pro indicator are no longer computed or written
  (about 25 s less per run and smaller chart files). Measured locally, `compute.py` takes about 4½ minutes in all
  (stock chart files 60 s, chart patterns 67 s, group stages 48 s); the portfolio scores take 3 s and the EMA-cross
  data 5 s. The rest of the ~35-minute Actions run is downloading (prices, NSE files, results).


## Update 35 — Mentors TC setup (Scanners → Ready-made lists)

A new ready-made list built from the mentor's newsletters (Chartitude Chronicles, Dec 2024 – Jun 2026) and his
written method letter of 11 Apr 2025. Code: `scripts/mentor_tc.py`; detail file `docs/data/mtc.json`.

- **TC (tight consolidation):** the longest 7/6/5/4-session window whose high-low range is under 10%. 6% or less is
  shown in green ("super tight").
- **Gate:** close above EMA50 above EMA200, EMA200 rising over 20 sessions, RS 70+, close within 15% of the 52-week
  high. Stocks listed 15-250 sessions ago may pass as IPO bases instead.
- **Setups (any of):** long base (one-line, 40+ sessions, 35% deep at most, 2+ touches of the top); follow-through
  base; flag (40%+ in 15 sessions, held within 15% of the top); IPO base (within 25% of the top since listing);
  unfilled gap-up of 3%+ in the last 40 sessions; 21-EMA shakeout.
- **Line (TBP):** the base top for long base / follow-through / flag / IPO, otherwise the TC high. Status: Trigger
  today (close over the line on 1.5x volume), Near the line (0-3% below), Above the line (0-3% above), Setting up
  (3-8% below). **Stop** = TC low. **Risk %** = line to stop (red above 8%). **Results** shows results due within 7 days.
- **Chart:** Levels → "Mentors TC setup" draws the line, the TC box and the stop (daily chart).
- **Backtest** (every 5th session 2008-2026, liquid stocks, 60-session return vs the median liquid stock):
  hits vs other leaders — median +3.0% vs +2.2% (2008-18) and +3.2% vs +2.0% (2019-26); win rate 58% vs 56% and
  55% vs 52%; median 60-day drawdown −7.7% vs −9.1% and −8.1% vs −9.7%. IPO bases vs other young stocks: median
  +4.5% vs −0.9%. TC 6% or less: smaller median drawdown (−5.1% to −6.8% vs −7.2% to −8.8% for wider TCs). The edge is modest and mostly in smaller
  drawdowns; it is a shortlist to study, not a buy signal.

## Update 36 — mutual funds: "All funds incl. arbitrage" view, Quantum added

Why other sites show different fund buying (checked on DIVISLAB, Nov 2026): most fund-flow sites add every scheme type
together. This site's headline counts **active funds only**, because arbitrage funds buy the share and sell its future at
the same moment (no view on the stock) and index funds buy whatever money comes in. For DIVISLAB in November active funds
sold ₹173 Cr while arbitrage funds bought ₹1,226 Cr, so an all-schemes figure showed "+₹1,027 Cr of buying".

- **Stock window → Mutual funds:** a switch above the monthly bars, *Active funds* (default) / *All funds incl. arbitrage*.
  The choice is remembered. New rows: *Hedged hybrids*, *Arbitrage funds* (was one row, *Hybrid & arbitrage*) and
  *All funds incl. arbitrage* for the latest month. Tables and scanners still count active funds only.
- **Data:** `mf_flows.py` adds `arb` (arbitrage net, latest month) and `allm` (all scheme types, each month; left out when
  it equals active) to `mf.json`. Fund-of-funds stay out of every total (they would count the same shares twice).
- **Quantum Mutual Fund** is read now (`mf_sources.quantum`, one "All Funds" workbook a month from its portfolio page);
  15 months of its portfolios (Sep 2025 – Nov 2026) are included so its flows count from the first rebuild.
- WhiteOak, Bajaj Finserv and Angel One publish late (their October files arrived on 18 Nov); their November files are
  picked up automatically by the daily run until the 20th.
- Still not read: Edelweiss, Mahindra Manulife, JM Financial, Union, ITI, Navi, Jio BlackRock, Zerodha, Shriram, Abakkus —
  their sites block automated reading or need a private interface.

## Update 39 — iPad right-hand controls, slimmer top, speed and accessibility

- **iPad chart window:** on touch tablets the controls that change the chart are now under the right hand: a large
  pill at the bottom-right holds List, Previous and Next. The stock list opens from the right edge and the data
  panel from the left. Swiping the chart left or right still changes the stock. Desktop and phone are unchanged.
- **Market summary:** Rotation now starts with the same one-line market summary as the other tabs, so the group
  bars are higher on the screen. "Market detail" opens the full panel and the choice is remembered.
- **Tab counts** (Scanners, Results, Watchlists) show again on laptops and iPads.
- **Faster loading:** `meta.json` is always checked with the server; every other data file is requested by the
  update time in `meta.json`, so the browser keeps them until the next daily update.
- **Rotation:** the long RS note sits behind "What RS and the red tag mean"; the unused previous-week ranking
  calculation was removed.
- **Tables:** a text column (Stock) sorts A to Z on the first click, number columns high to low.
- **Heat maps:** the white text on mid-tint cells (about 2 to 1 contrast on the light theme) is gone; the normal text
  colour is used (at least 6 to 1 on light, 4.7 to 1 on dark).
- **Fonts:** the unused Archivo and IBM Plex fonts are no longer downloaded; chart text uses Inter.
- **Accessibility:** a "Skip to main content" link; each Rotation row has a real button (the chart button is no longer
  inside another button); the Multi sub-tabs use `aria-selected`; skeleton blocks instead of the word "Loading…".
- Smaller fixes: CSV downloads free their temporary link; "Today in brief" says when it counts all NSE stocks
  while a filter is set; the valuation charts are drawn at the real width so their labels stay readable on a phone.
- No new tab and no change to any data, rule or scan.

## Update 38 — Patterns: every point is a real swing; 6 more patterns

Audit of the Patterns tab against Bulkowski (*Encyclopedia of Chart Patterns*), O'Neil/IBD, Minervini, Edwards & Magee
and Lo-Mamaysky-Wang, with 20 years of NSE data (2006–2026, liquid stocks) and an eye check of 12 random charts per pattern.

- **Why patterns looked drawn at random.** Swing points came from a small fractal window, and the last valley was taken
  "in real time" as the lowest bar since the last peak — often a 1-day dip right after a peak. Three rising valleys and
  BARR bottoms were hit worst (old code: 6 and 5 of 12 random cases matched the book; BARR's second trendline touch could
  sit after the bump). Now `scripts/patterns.py` takes every point from a threshold zig-zag sized to the stock's own ATR
  (1.5 / 2.5 / 4 / 6 × ATR(20), at least 3%): a valley or peak counts only if price turned that much on both sides, the
  turn complete by the breakout day. Lines are drawn through those same points. Checked: 491 random signals re-found
  identically with the history cut at the signal day (no look-ahead).
- **Rules tightened from the sources:** 3 rising valleys must be proportional (legs within 2.5×, peaks within a quarter
  of the height, height 8–60%); BARR lead-in = two swing highs before the bump, bump ≥ 2× the lead-in; H&S and complex
  H&S need no close through the neckline before the right shoulder, and a rising neckline is drawn flat from the right
  armpit (the real breakout level); cup with handle: the left lip is the cup's high, U-shape stricter, handle ≤ 15%;
  rectangles: touches within 1.5% or an eighth of the box; rounding bottoms must spend time near the low.
- **New patterns:** high tight flag / power play, bull flag, flat base, ascending base, double-bottom base (O'Neil W) and
  ascending triangle. O'Neil/Minervini bases show "None (trail)" for target.
- **NSE results (config/pattern_evidence.json, new tier "Worse than a plain breakout"):** only the VCP beat plain
  breakouts (+7.6 points over 3 months, 127 cases). High tight flag (+2.4) and ascending base (+1.1) leaned positive but
  are not proven; flat base, double-bottom base and BARR did worse than a plain breakout. H&S tops: no better than a
  random day. The daily run takes about a minute for the patterns.
- **Also in this zip:** the update-38 workflow fix (publishing retried when GitHub cannot find the site files).
## Update 37 — Bases: touch-point audit and fix

Checked the long-base identifier against the books (O'Neil/IBD, Minervini, Bulkowski, Darvas, Weinstein, Lo-Mamaysky-Wang)
and 20 years of NSE breakouts (89,514 first breakouts 2007–2025, 23,470 in an uptrend with RS 70+).

- **Bug fixed — bases the stock fell into.** The pivot was the highest close after the first 5% drop, which was often
  just a bar of the fall itself: the line touched nothing and the box began with closes above its own top. Now the
  pivot must be a real swing high (a close above the 3 closes on each side — Darvas's 3-day rule) and the base starts
  after the last close above it (what this README always said). Removed ≈42,000 of 116,000 test breakouts and moved
  ≈16,000 to their proper base; the removed ones did worse (median −4.4 to −4.8% a year vs NIFTY 500). Bases built after
  an advance are unchanged. `stage2.py` counts bases with the same code.
- **Touch points are not required.** Bases whose pivot was touched once (the left-side high) did as well or better than
  those touched 2–4+ times and failed less (36% vs 39–40%).
- **The pivot stays a closing high.** First close above it beat waiting for a close above the base's highest intraday
  high (median +0.8% vs −1.4% a year; 18% never got there). So wicks may poke above the line — the candle chart now shows
  them: a ring on every touch (a session whose high came within 1.5% of the pivot) and a dashed "Highest intraday high"
  line when it is 1%+ above. Clean ceilings (intraday high within 2% of the pivot) failed least (35%).
- **Site:** Bases table column *Touches* (highs within 1.5%); stock window adds *Touches* and *Highest intraday high*;
  the evidence card has a new touch-point section. New fields in bases.json: `hi`, `wk`, `th`, `tht`. `compute.py` now
  passes highs to `bases.py`.
## Update 33 — earnings table under the stock chart

- **Earnings** strip below the chart in the chart workspace (stocks only; Indicators → *Earnings table* to turn it
  off, ✕ hides it, ▾ folds it): the last 8 quarters as Q1–Q4 FY (Jun = Q1 … Mar = Q4), rows **EPS ₹**, **Sales ₹ Cr**
  and **OPM %** (net margin for banks and lenders), latest quarter underlined.
- **YoY / QoQ / Both:** each cell shows the change against the same quarter a year earlier, the quarter before, or
  both (colour then follows YoY). Colour: green for growth, red for a fall, deepening smoothly with the size of the
  change (no steps: 6% + 56% × (1 − e^(−|change|/60%)) tint; margins by percentage points, scale 4 pts). From or to a loss there is no meaningful %: "turnaround",
  "loss narrowed", "loss widened" or "to loss".
- **EPS on today's share count:** filed EPS is not adjusted for bonus issues and splits, so earlier quarters are scaled
  by shares then / shares now (paid-up capital ÷ face value, new 7th field in fund.json); marked with *. MM Forgings'
  1:1 bonus (Sep 2024) made its Q1 FY26 EPS look −68% before; now −36%, as on other platforms.
- fund.json now carries 12 quarters (was 10) so every one of the 8 shown has its year-earlier quarter after the next
  Daily update; the stock card still shows the latest 10.

## Update 32 — pinch zoom, − / + zoom, full-width chart on iPad landscape, Volume Pro removed

- **Pinch to zoom** on the chart workspace: two fingers apart = fewer bars, together = more bars, around the point
  between the fingers. Before, iPad Safari zoomed the whole page instead (the chart area now takes all its touches:
  `touch-action:none`). One finger still drags the chart in every direction.
- **− / +** next to the range buttons under the chart zoom out / in (×1.43 per tap), keeping the latest bar in place.
- **iPad landscape blank strip fixed:** with the list and the data panel both hidden, an empty 292 px column was left
  on the right (the 1366 px rules lacked the "both hidden" case). Turning the iPad now re-applies the layout: list and
  panel slide over the chart in portrait and sit beside it in landscape.
- **Volume Pro removed** from the chart's indicator list (and switched off where it was saved on). The old
  **Volume + average** stays. The daily volume flags (`vf`) are still written by stock_charts.py but nothing shows them.
- Smoother touch: no grey tap flash or double-tap delay on the workspace buttons; the page behind no longer bounces.

## Update 31 — iPad and tablets; ‹ › to change the chart by touch

- **Chart workspace on tablets.** Up to 1100 px wide (iPad portrait) the chart takes the full width; the stock list
  and the data panel slide in over it from their top-bar buttons (picking a stock from the list slides the list away).
  Up to 1366 px (iPad landscape) the list and panel are narrower (212 / 292 px), the top bar shows icons without
  labels ("TV ↗" for TradingView, no company name under 1280 px) and wraps onto a second line rather than cutting off
  the last buttons (Full chart, Data, Close were off-screen before). Group columns show from 1101 px.
- **‹ › next / previous** in the chart's top bar, with the position ("2 / 5"): the same as ↓ ↑ on a keyboard — the
  next stock in the list the chart was opened from (or the recently viewed stocks); on a group's own chart, the next
  group. A sideways swipe on the bar under the chart (1M · 3M · … · Daily bars to …) does the same. The buttons grey
  out at the ends of the list. Works on PC too.
- **Windows sized to the visible screen.** iPad Safari counts the area under its toolbar in `vh`, which cut off the
  bottom of the stock card, group window and scanner summary; they now use `dvh` (the visible height) where the
  browser supports it. The stock card's header wraps its buttons on tablets.
- Portfolio analysis: the holdings table turns into cards up to 1100 px (it was cut off at the right on iPad).

## Update 30 — Portfolio analysis (Watchlists → Portfolio analysis)

A second sub-tab in Watchlists. Upload your broker's holdings file (Zerodha Kite → Holdings → Download: `Instrument,
Qty., Avg. cost, LTP, Invested, Cur. val, P&L ...`; any CSV with a symbol, quantity and average-price column works, or
paste the text) and press **Analyse**. The file is read in the browser and kept only there (`localStorage`), never
uploaded or synced.

- **Two scores per stock, 0–100** (`scripts/portfolio.py`, written daily to `docs/data/pfa.json`):
  - **Technical** = 30% RS rating + 30% closeness to the 52-week high (percentile) + 20% industry strength (6-month
    median return of the industry's liquid stocks, percentile among industries) + 20% trend (Stage 2 with close > EMA
    21 > 50 > 200 = 1, other Stage 2 = 0.75, Stage 1/3 above the 200-day EMA = 0.5, other Stage 1/3 = 0.35, Stage 4 = 0).
  - **Fundamental** = 50% Fund rating + 30% revenue growth over 4 quarters + 20% operating-margin change (percentiles;
    missing parts re-weighted).
  - **Overall** = 60% technical + 40% fundamental (Positional), or 45/55 (Long-term style).
- **Action** (tested): **Exit** if overall < 35, technical < 20, or overall < 50 and dead money (1-year return within
  ±10% and RS < 50); **Reduce** if overall < 50 or technical < 35; **Add** if overall ≥ 65, technical ≥ 65, Stage 2,
  no climax run and within −3% to +10% of the 50-day; otherwise **Hold** (climax runs — 100%+ above the 200-day, or
  70%+ with +25% in 3 weeks — are Holds). Your settings (not tested): **Trim** a Hold over your max position (default
  10%) or a climax run that is 1.5× an equal share; no adding over the max position or into a sector over the max
  sector weight (default 30%).
- **Per holding:** the reasons for and against (most serious first), notes (climax, dead money, RS down 20+ points in 4
  weeks, heavy-volume break of the 50-day, up/down volume, ATR, results due, below-cost and tax reminders), levels
  (30-week average, 50-day, add zone, 52-week high) and, for Exit / Reduce, up to 3 stronger stocks in the same sector.
- **Portfolio:** value-weighted score, value and P&L, the tested 6-month edge of the holdings' score bands, market
  breadth (context), largest position, top-5 share and effective number of stocks, sector weights against your limit,
  industries with 3+ holdings, money in Exit / Reduce stocks, unscored holdings (ETFs, SME, new listings).
- **Sold** (below the holdings table): when you upload a newer holdings file, every stock in the previous file that is
  missing from the new one moves to Sold, with the sold date and price filled from the data date's close (both
  editable) and the NIFTY 500 close that day; you can also add a sold stock by hand (blank price = that day's close).
  Each sold stock is checked daily against the tested Add rule — overall 65+, technical 65+, Stage 2, no climax run,
  within −3% to +10% of the 50-day — and shows **In buy range** (with the add zone), **Nearly** (only the distance from
  the 50-day fails) or **Not yet** (the first check that fails; hover for all five). Performance since sold: the stock
  and NIFTY 500 since the sold date, and a verdict (sold well = 5+ points worse than the index, ran on = 5+ points
  better). A stock that appears in your holdings again leaves the list. Kept in the browser with the holdings.
- **How it was tested** (`config/portfolio_evidence.json`, shown under *How the engine works*): NSE daily prices
  2006–2026 from Upstox (split/bonus adjusted), stocks listed today, every 10th session, liquid stocks (median 50-day
  turnover ≥ ₹1 Cr, price ≥ 20, a year of history) — 277,538 stock-dates, 260,660 with a 6-month outcome. Returns are 6-month excess over the
  equal-weight average of the same stocks. Weights were chosen on 2007–18 and checked on 2019–26:
  technical 80+ did +4.5% / +4.7%, under 20 −3.4% / −4.8%; the tested actions did Add +3.3% / +3.3%, Hold +1.6% /
  +2.0%, Reduce −2.3% / −1.0%, Exit −2.7% / −3.3% (Exit beat the market in 3 of 12 and 1 of 8 years). RS, 52-week
  high, industry and trend each worked alone in 16–20 of 20 years; up/down volume, RS change over 4 weeks, ATR and
  last month's move added little once they were known (notes only). Fundamentals point-in-time (results used only
  after their original filing date), May 2025 – Aug 2026, 42,820 stock-dates: Fund rating 80+ +4.8% over 6 months
  (better in 16 of 16 months), revenue falling −2.6% (0 of 16), margin down 3+ points −3.0%; ROE, debt, P/E and cash
  conversion showed no edge and are not scored. Combined: overall 80+ +10.8%, under 20 −5.2%; Add +4.6%, Hold +3.3%,
  Reduce −0.1%, Exit −3.8% (1 of 14 months better). Strong stocks 100%+ above the 200-day kept outperforming (+11%)
  but 25% of them fell 30%+ within 6 months (hence Trim, not Exit); a weak chart with a strong business still lagged
  (−1.1%), hence technical < 35 → Reduce. Dead money: −2.6% (better in 4 of 20 years).
- Sources of the rules that were tested: O'Neil (sell the weakest first, average up not down, 70–100% above the
  200-day), Minervini (sell into strength / weakness), Weinstein (Stage 2 / Stage 4, 30-week average), Fisher (three
  reasons to sell), Lynch (story ends: slowing growth, margins), Dreman (dead money). Fixed-% loss cuts from your cost
  are not used: your buy price is not information about the stock.
- Not investment advice. Limits: survivorship (stocks listed today), averages over many stocks, a 16-month
  fundamental test.

## Update 29 — Volume Pro rebuilt from the published source, old Volume kept

Update 28's Volume Pro was rebuilt to follow the open Pine source of "Simple Volume Pro - HVE/HVY/HVQ" (PriceEV),
rule by rule. Update 28's own settings are replaced. The old **Volume + average** indicator is back, unchanged, and can
be shown on its own or together with Volume Pro (Indicators → Volume + average / Volume Pro).

- **Bar colours (source order):** blue = listing day or pocket pivot (up bar whose volume beats the largest down-bar
  volume of the previous 10 bars, and that largest is above 0), power up / down (optional, volume above a set number
  of shares), green / red = up / down bar (close against open, or against the previous close if chosen) above the
  average, orange = dry (below average ÷ 5), grey = the rest. Average: SMA or EMA, 50 bars, listing day left out.
- **HVE / HVY / HVQ** on up bars (priority HVE > HVY > HVQ): highest volume ever (since Jul 2020 or listing) / of 252
  sessions / of 63 (weekly 52 / 13, monthly 12 / 3), label with the value. **Y / Q** in orange: lowest of the year /
  quarter. A stock without a listing day needs a full year / quarter of bars first. Daily flags are worked out in the
  daily run over the whole history (`stock_charts.vol_flags`, shipped as `vf`; JS and Python checked identical on
  24,198 bars); until the run, the browser works them out over the 500-bar window.
- **Bull Snort:** volume > 3 × SMA 50, close in the top 35% of the bar's range, close above the previous close —
  purple dot at the foot of the volume bar (price-pane shading optional).
- **Liquidity table** (top right of the pane; a row under the read-out on phones): AvgRVol ₹ Cr (average turnover over
  the average's 50 bars, green at ≥ 5 Cr), RVol × (today's volume against the average, green at ≥ 1×), 1mL lakh (average turnover per
  minute, green at ≥ 0.5 L); RVol % optional. Thresholds in the settings.
- **Added for the site:** spike clipping (on by default) — the pane scales to 1.25 × the 98th percentile, taller bars
  are cut and marked "▲ value", so one huge day no longer flattens the rest (GEOJITFSL: 96M spike, other bars readable);
  read-out with the scanner's pocket-pivot check, up/down volume (50), pocket pivots (20), accumulation /
  distribution (25); pane height Normal / Tall / Extra tall; optional paint bars.
- **Settings:** Indicators → Volume Pro → *Volume Pro settings*, every source input plus the extras, and Reset. Group
  charts keep only the plain Volume.

## Update 27 — Group charts in the chart workspace, FNO mark

- **Every group chart icon** (theme, sector, industry, NSE index: Rotation rows, the radar, group tables, the stock
  card's group links, Compare) now opens the group in the same full-screen workspace as a stock chart:
  - **left:** the groups of the list it was opened from (same order; click, or ← →), with label colour, return for the
    Rotation period, up / down counts and the S mark;
  - **middle:** the group's own chart with all workspace tools (D / W / M bars, ranges, indicators, drawings, Auto,
    log, screenshot) and four group-only indicators (Indicators → *Group chart*): tested group signals ▲, other
    signals (● breakouts, ▼ weakness), % of members above the 50- and 200-day averages, and the group RS rating.
    The volume pane is the members' turnover (₹ Cr). VPCI is not run on group charts. Drawings are shared with the
    old group window (same key);
  - **right:** the group's data panel (close, today, group RS with its 4-week move, label, stage, up / down,
    returns 1D–1Y, breadth and turnover, the five S checks, signals of the last 20 sessions, index source). ✕ or the
    *Data* button hides it.
- **Constituents** (panel button, the ☰ button, or the list's ✕) opens a second column with the member stocks, sorted
  by the period's return; it works like a scanner list: click or ↑ ↓ opens a stock's chart (with the stock's own data
  panel), and the top row "◂ … chart" goes back to the group chart.
- **Group card / Signal history ↗** opens the old group window (signal history, test results, member table,
  compare) on top of the workspace; Esc closes it and returns to the workspace.
- **FNO:** stocks with futures and options on NSE carry an **FNO** box at the top right of their chart and an F&O tag in
  the workspace lists (from the daily F&O list, Scanners → F&O stocks).
- The Tracker keeps its behaviour (a group row loads its stocks and the first stock's chart).

## Update 26 — Index fundamentals (Breadth → Valuation)

A card for **Nifty 50, Nifty 500, Nifty Midcap 150, Nifty Smallcap 250 and Nifty Microcap 250** (buttons switch the
index; the choice is remembered), made daily by `scripts/index_fund.py` into `indices.json` → `fund`:

- **Tiles:** P/E (with its gap to the median since Mar 2021), 3-year average P/E, P/E range since Mar 2021, P/B and
  dividend yield (all NSE's official figures), P/S (members' market cap ÷ last-4-quarter sales), median member P/E
  (market cap ÷ last-4-quarter profit, profitable members), median EV/EBITDA (non-lenders; EBITDA = operating profit
  before depreciation, other income and exceptional items left out), total market cap.
- **Quarterly sales and profit growth, year on year, like for like:** today's members that filed the quarter and the
  same quarter a year earlier on the same basis; figures summed, then the growth taken; the number of companies
  counted is under each bar. Profit = continuing operations before exceptional items, after tax (PBT − exceptional −
  tax): with reported profit, Tata Motors PV's ₹76,170 Cr demerger gain (Sep 2025) alone added 23 points to Nifty
  500's Q2FY26 growth and took about 20 off Q2FY27. Quarters with fewer than half the members counted are left out.
- **P/E at each month-end** since 31 Mar 2021 (NSE's consolidated basis) with the median line.

Checked against an outside Nifty 500 summary (27 Nov 2026): sales growth within about 1.5 points each quarter, the
same 16 loss-making members, median member P/E 33.2 vs 32.6. Profit growth differs in two quarters (that summary's
figures are read off a chart and its profit definition is not stated). Note: the `pat_own` field is 0 for some
companies in the filings data (e.g. Hindustan Zinc); reported profit is used for those.

## Update 25 — S: structural rotation (Rotation tab)

A green **S** next to a theme, sector, industry or NSE index means all five checks hold on the last session:

1. **Leading** — group RS rating 70+ and not lower than 20 sessions ago
2. **Lasting** — RS 70+ on at least 15 of the last 20 sessions (not a one-week jump)
3. **Broad** — at least 60% of the group's stocks above their 50-day *and* 200-day averages
4. **Trend** — the group index closes above its 50-day EMA, and the 50-day EMA is above the 200-day EMA
5. **Near the high** — the close is within 10% of its 52-week closing high

It shows on the Rotation rows (before the RS trail), in the Tracker next to the label, and in the group card, which
lists the five checks with today's values (✓/✗), so a group that is "not yet" S shows what is missing.

**Tested** (`scripts/test_group_labels.py`, every 5th session 2021-08 to 2026-08, next-3-month return minus the
median group of the same kind): S groups beat the median 63% of the time (+5.2% on average) against 57% (+3.3%) for
Leading groups that were not S; S was ahead in both halves (2021–23 and 2024–26) and in all four kinds of group. It
does **not** cut big losses: a 3-month shortfall of 10%+ happened in about 9% of S cases and 10% of the others. The
rule was set from the checklist before the test and not tuned. Worked out daily in `group_index.struct_rot`; the test
checks that it gives the same answer as the backtest on the last day for every group.

## Update 24 — EYE GAP, EMA cross, screener filters in Scanners, the Multi tab, chart drag, volume average, VPCI v3

- **Multi tab.** RS, Multibagger, Upside, Bases and Pattern are now sub-tabs of one tab, **Multi**, with the same names
  and the same pages. Their addresses still work (`#rs`, `#multi`, `#upside`, `#bases`, `#patterns`), and Multi opens on
  the sub-tab you used last.
- **Scanners → Ready-made lists → EYE GAP.** Every liquid stock's PKC Eye score read as a gap: checks with an answer
  minus checks passed (26/28 → gap 2). Smallest gap first (equal gaps: more checks passed first). “Gap up to” narrows
  it; the PKC Eye column opens the card. Worked out in the browser from the same checks as the stock card.
- **Scanners → Ready-made lists → EMA cross.** Pick the faster and slower EMA (21 and 50 by default; 5, 8, 9, 10, 13,
  20, 21, 26, 34, 50, 100, 150, 200), the direction (cross above / below) and how recent (today, 3, 5, 10, 20, 50,
  100 days or any time). Sorted by days since the cross. Data: `docs/data/emax.json`, made by
  `scripts/ema_cross.py` in the daily run — the last cross of every pair over the whole price history, with the same
  EMA definition as the charts (checked against the chart's own EMAs). The list is empty until the first Daily update
  after this update.
- **Scanners → Screener filters.** Every filter of the Screener can be added under any scanner (or “Use a screen's
  filters” to copy a ready or saved screen). The filters stay on for every scanner until cleared, and each one adds a
  column to the table.
- **PKC Eye: RS over 4 weeks.** RS rating up over the last 4 weeks counts for the stock (“RS increasing”); down counts
  against it (“RS declining”); unchanged is left out. (Before: only a fall of 15+ points counted against.)
- **Stock chart: drag in every direction.** Press and drag on the price pane to move the chart left, right, up and
  down, as on TradingView. Moving it up or down switches price auto-fit off; **Auto** in the top bar (or a
  double-click on the price axis) fits the prices again. Drawing tools work as before.
- **Volume average.** Indicators → Volume: the average line is 20 bars by default and can be set to any length
  (2–250); the read-out shows the volume and the average.
- **VPCI v3 (Ultimate)** as a separate chart indicator next to VPCI v3.1 (Indicators → Systems; one at a time): no
  quality filters, all five exits (only the 40-week exit can be switched off), exit tags naming one cause, and a signal
  can appear on the running week. `docs/vpci31.js` gained `V3` and an exit field `why3`; v3.1, the VPCI tab and the
  VPCI v2 screener are unchanged.

## Update 20 — breadth, the Tracker, group labels, ready-made lists, chart grids

Ideas from the AayQ demo, built on numbers the site already has (no paid data).

**Breadth tab**
- **Today in brief** — six or seven lines written from the day's numbers: advancers vs decliners (ratio), 4% movers, Nifty 500 and small vs large caps, 52-week highs vs lows (and for how many sessions in a row), the two leading and the weakest industry (median stock, industries with 5+ stocks), stocks at twice their usual volume, % above the 50-day and its weekly change, and the distribution-day count.
- **Index** switch — Whole market, Nifty 50, Nifty 500, Midcap 150, Smallcap 250, Microcap 250. Every tile and chart then uses only that index's members (today's list from niftyindices.com, `config/indices_broad.csv`), against the index itself.
- Three new tiles with the change against yesterday: **advance / decline ratio**, **net new highs**, **net 4% movers**; and two new charts: the 10-day A/D ratio and net 4% movers a day.
- **Breadth by market cap** — up / down bars and the median stock for large (top 100 by market cap), mid (101–250), small (251–500) and micro.
- **Distribution days** (William O'Neil) — the Nifty 500 down 0.2%+ on higher volume than the day before (volume = the members' total, as NSE adds it up), counted over 25 sessions; a day drops out once the index closes 5% above it. 5+ = under pressure. With the list of the days and the count over the year.

**Rotation tab → View: Tracker**
- Every group with its **label**, RS rating and its change for the period, the **median RS of its stocks**, how many stocks are **up and down** over the period, and the return.
- Tap a group: the full-screen chart opens with **groups on the left, that group's stocks next to them, the chart, and the data panel**. ← → moves through groups, ↑ ↓ through stocks.
- **Labels** from the group RS rating and its 4-week change: Leading (70+, rising or flat), Holding (70+, down up to 10), Fading (70+, down more), Improving (40–69, up 10+), Middle, Slipping (40–69, down 10+), Igniting (under 40, up 10+), Lagging. Tested on the site's own group indices 2021–26 (`scripts/test_group_labels.py` → `config/group_label_evidence.json`, shown in the tab): Leading +4.1% and Holding +3.5% against the median group over the next 3 months, both halves of the period positive; Lagging −0.5%; Igniting (+0.5%) had no edge on its own.

**Scanners → Ready-made lists** (`scripts/ready_lists.py`)
- RS 80+ leaders (RS 80+, above the 200-day EMA, ₹500 Cr+, ₹10 Cr+ turnover, price ₹10+; new listings on provisional RS), 1-month gainers (+15%), 3-month gainers (+30%), highest volume on record (HVE, since mid-2020 or listing, up day), new on NSE in the last 12 months, liquid large caps (top 100, ₹50 Cr+ a day), F&O stocks (NSE's market-lot file, `config/nse/fo_list.csv`).
- New pattern scans: tight closes over 10 days, tight monthly closes, short base breakout (7 weeks), inside week (finished weeks only), highest volume in a quarter. None of these count in Confluence, so that tested count is unchanged.

**Screener**
- New fields: EPS growth YoY (latest and previous quarter), profit and revenue growth YoY for the previous quarter, EPS growth QoQ, quarters in a row with EPS above a year earlier, quarters in a row with a profit, margin change for the previous quarter, lowest operating margin of the last 4 quarters, **result grade** (Blockbuster: sales +20% and profit +30%; Good: +10% and +15%; Turnaround; Steady; Mixed; Weak; Loss), **in NSE index**, **F&O stock**.
- **Must pass: at least N of M filters** — the count beside each filter then shows how many pass it alone, and a "Filters passed" column appears.
- Three ready screens: O'Neil two strong quarters, Blockbuster or good results with a strong chart, consistent margins and profits.
- **Provisional RS** — a stock with less than a year of prices shows its RS with a `*`.

**Chart grid** — Scanners, Screener and Watchlists have **List | Charts**: the list as small daily candle charts (EMA 21 and 50, volume), 2, 3 or 4 a row, in the table's sort order; tap a chart for the full workspace with the list on the left.

**Watchlists**
- **Ready-made lists**: Nifty 50, Next 50, 100, 200, 500, Midcap 150, Smallcap 250, Microcap 250 and every NSE sector and theme index — read-only, with *Copy into a new watchlist*.
- **Today in this list**: up / down and the average move, top gainers and losers, within 1% of the 52-week high, volume 2×+, results in the next 7 days.
- **Add to a watchlist from any big chart**: the ☆ next to the name in the full-screen chart (and the pattern and VCP chart windows).

## Look (update 19)

Inter typeface, flat cards and buttons, quieter header, and the same layout in dark mode. No tab was added or removed.

## Group charts and group signals (spotting rotation early)

`scripts/group_index.py` builds a daily price series for every group on the site (about 200: themes, sectors, NSE indices, industries), for all member stocks and for the liquid members only:

- **Price.** NSE's official index (open/high/low/close from `config/nse/idx`) for the NSE-index groups whose history NSE publishes in full (20 of them); for everything else an **equal-weight index** of the members — each day the index moves by the average of the members' daily returns (base 100); open, high and low are the averages of each member's open, high and low against its previous close, so every candle is a real candle. A member counts only on days it traded; a move over ±40% in a day is treated as a data error (120 member-days in six years). Membership is today's list. Checked against NSE's own indices: daily returns correlate 0.88–0.96 (equal weight and cap weight differ in level — Nifty Bank's 14 members equal-weighted rose 8.9% in a year while the official index fell 1.2%, because the smaller banks did better).
- **With it, per day:** members' turnover (₹ Cr), % of members above their 50- and 200-day averages, members at 52-week highs/lows, and the **group RS rating** (1–99): the IBD formula on the group's own index, ranked against the other groups of the same kind.
- **Stage** of the group's index: the same weekly Weinstein engine as the stocks (`scripts/stages.py`, see *Stage* above) with one group setting — a group also leaves its base after **two weekly closes above a rising 30-week line**, before its base's high is cleared. Shown with its days in the stage on the group chart (e.g. *Stage 2 · 45d*), in the Rotation row's mini chart and in the group screener.
- **Website:** `docs/data/grp.json` (latest readings, signals, 26-week sparklines) and one file per group in `docs/data/grp/` (loaded when its chart opens). Charts use TradingView Lightweight Charts™ v5.2.1 (Apache 2.0), kept in `docs/vendor/` so nothing loads from outside.

**Signals, tested point-in-time** on every 5th session from Jul 2021 to Jul 2026 — each group's return over the next 3 months against the average group of the same kind (`config/group_evidence.json`, shown on the site):

| Signal | Rule | Next 3 months vs average group (liquid / all stocks) |
|---|---|---|
| RS rating climbing | group RS rating 70+, up 20+ points in 4 weeks | +2.4% / +1.8%, both periods positive |
| Stage 2 start | the group's weekly stage moves from a base (Stage 1) into Stage 2 (since update 12) | +0.3% / +0.8% (all stocks: both periods positive; liquid: −0.6% in 2021–23) |
| Stage 2 start with money | the same with turnover 1.2× its usual | +0.5% / +1.7% (all stocks: both periods positive; liquid: −0.3% in 2021–23) |
| Money flowing in | 20-day turnover 1.5× its 120-day average, index up | +1.4% / +1.1% |
| Leaders (RS 80+) / laggards (RS 20 or less) | state, not a signal | +2.3% / −2.1% |
| Fresh 52-week high, base breakout, coiling, breadth thrust, new-highs expansion | breakout patterns | about 0 or negative — no edge on their own |
| RS line breakdown, 52-week low, breadth collapse | weakness | −0.4% to −1.1% (RS line breakdown); others no edge |

**Why the Stage 2 start signals changed (update 12).** They used to fire when the index crossed above its rising 150-day line after 3 months mostly below. They now follow the group's weekly stage, so a "Stage 2 start" chip never disagrees with the group's Stage. On 20 years of group indices rebuilt from NSE prices (2006–2026, today's membership, next 13 weeks against the average group of the same kind) the new start beat the average group by +1.0% (+0.8% in 2006–15, +1.2% in 2016–26) and by +1.5% with money (+0.9%, +2.0%); the old cross did +0.1% (−0.1%, +0.2%) and +0.2% with money (+2.5%, −0.8%). In 2021–26 alone the old cross did better on the site's own data (+3.1% liquid, +2.1% all stocks), so the table above is the recent window and the 20-year test is the long one. The group engine itself, on the same 20 years: clear bases called Stage 1 97% (old rule 73%), clear tops called Stage 3 92% (old 69%), 2.4 stage changes per group per year (old 5.5). The old rule's Stage 2 had a slightly bigger 3-month edge (+0.8% against +0.7%) because it is pure momentum; the weekly engine reads bases and tops correctly and changes far less often.

A turn from lagging to improving on a group RRG did *not* help (−1.2%), which is why the Rotation radar uses the group RS rating instead. Groups share stocks and membership is today's, so treat these as tendencies, not guarantees.

**6-week RS trail (update 17).** Beside each group on the Rotation tab: its RS rating at the last 6 weekly closes, this week first in bold, with an arrow between weeks for the move into the newer week (e.g. *RS **45** ▲ 29 ▼ 39 ▲ 29 ▲ 23 ▼ 27* — green ▲ up, red ▼ down), so the rotation shows without opening the chart; hover for the dates. It follows the All / Liquid switch, as the rating does. A display only — no new calculation. Small groups zigzag week to week; read the direction over the 6 weeks, not one jump (the path is context, not a signal on its own).

**Which period to read (tested, update 17).** Every week from Jul 2021 to Aug 2026, groups were ranked by their past 1W, 1M, 3M, 6M and 1Y return and by the RS rating; the top third against the bottom third of the same kind, next 1 month and next 3 months: **for a swing trade (next month)** 1M, 6M, 1Y and the RS rating all did about the same (gap 1.3–1.5%); in 2024–26 1M and 1Y did best (1.1%) and 3M worst (0.8%); 1W was weakest throughout. **For a positional trade (next 3 months)** the longer the look-back the better: RS rating 4.1%, 1Y 4.0%, 6M 3.5%, 3M 3.1%, 1M 2.7% (2024–26: 1Y 2.7%, RS rating 2.2%, 1M 1.4%, 3M 1.0%). So: *Period 1M* for swing trades, the *RS rating* (and its trail) for positional ones. A faster rating (1, 3 and 6 months) was also tested as an "early" mark: it flagged rallies about 5 weeks sooner, but about half of its early flags faded and in 2024–26 they beat the average group by only 0.9% (liquid) and not at all on all stocks, so it was not added — the 1M view already gives that early read.

## Compare lines (Rotation tab)

The **Compare lines** button sits in the Rotation toolbar, so it works from every view (Bars, Heatmap, Rotation radar, Group signals, NSE index map). It opens on what you are looking at: the same group type (the NSE index map opens NSE indices), the same period (Today and 1W open on 1M — a line needs more points), Stocks (All / Liquid) and Average (Mean / Median).

- **What a line is.** The Bars view drawn day by day: the mean (or median) % change of the group's stocks since the first day of the window — the same stocks, the same closes and the same start day as the bar — so every line ends exactly on its bar, and the pop-up's ranks and green / red thirds are the Bars view's. The daily run checks it: on 9 Nov 2026 all 7,244 line ends (4 group types × All / Liquid × Mean / Median × 1M–1Y) matched the bars to within 0.005 points. 3Y and 5Y use week-end closes and count only stocks listed for the whole period. A row opens the group's own chart, which plots its index; the two can differ — on 9 Nov 2026, over 3M, Air Transport Service was +19.0% as the average of its 3 stocks and +15.1% as its index, which rebalances every day so one stock's big run counts for less.
- **Kept readable.** It opens with the top 5 and NIFTY 500. *Lines*: Top 5, Top 5 + bottom 3, or up to 8 of your own (search and tick; the list starts from what is on the chart). Eight, because beyond eight some line colours can no longer be told apart, especially by colour-blind readers; the eight colours were checked in both themes, and every line also carries its name. Tap a line, its name or its chip to focus on it; point at a table row to light up its line. Names on / off (a legend row takes their place), NIFTY 500 on / off, *vs NIFTY 500* (the group's move divided by NIFTY 500's, so a line above 0 is ahead of the market), and *Small charts* (one chart per group, all on the same scale). 3Y and 5Y switch to a log scale when a line is up 300%+, so one big winner does not flatten the rest. A group keeps its colour while it stays on the chart. On phones *Chart options* fold away and the table turns into cards. Your choices are remembered.
- **What the chart says** uses only rules the site has tested: *Leading* (top third with a group RS rating of 70+), *Fading* (rated 70+ but down 10+ points in 4 weeks), *Lagging* (bottom third), and how many lines are ahead of NIFTY 500 — plus one factual caution, *Check*, when a group has fewer than 5 stocks, because one stock can carry its average.
- **Decision table**: return, vs NIFTY 500, rank (#k of N, green top third / red bottom third, as in Bars), stocks up, group RS with its 4-week change, % of members above the 50-day average, and state. A row opens the group's full chart.

Data: `scripts/compare_lines.py`, called by the daily run (a few seconds), writes `docs/data/cmp/<type>.<a|l>.<mean|median>.json` — 16 files, about 6.5 MB in all, not committed. The page downloads one of them (65–365 KB) only when the pop-up opens, so the site loads exactly as before. If the step ever fails, the button does not appear and nothing else is affected.

## Drawing and measuring tools (every candle chart)

The stock, group, pattern, VCP and market chart windows have a toolbar above the chart, as on TradingView:

- **Lines:** trend line (Alt+T), ray, extended line, horizontal line (Alt+H), horizontal ray (Alt+J), vertical line (Alt+V), parallel channel, rectangle (Alt+Shift+R) and Fib retracement (Alt+F; levels 0, 0.236, 0.382, 0.5, 0.618, 0.786 and 1 with their prices).
- **Measure:** the ruler (or hold **Shift and click** on the chart: price change, % change, bars and calendar days; it goes away with the next click), and price range, date range, date and price range, which stay on the chart.
- **Drawing:** pick a tool, then click the start and the end (or press and drag). On a phone, tap the start and the end. After one drawing the toolbar goes back to the pointer.
- **Editing:** click a drawing to select it, then drag it or its points; Delete (or the bin) removes it, Ctrl+Z undoes, Esc cancels or deselects (a second Esc closes the window). Colour, line width and dashed/dotted apply to the selected drawing, or to the next one when nothing is selected. Magnet snaps points to the bar's open, high, low or close; the eye hides every drawing; *Clear all* asks for a second tap.
- **Kept per stock, group or market** as dates and prices, so they stay in place on daily or weekly bars, any range, and log scale. The stock, pattern and VCP windows of a stock share its drawings. They are saved in this browser with your watchlists, and **Sync** (Watchlists tab) carries them to your other devices.
- Charts scroll with momentum after a drag, and drawings are painted in the same frame as the candles, so they move smoothly with every pan and zoom.
- **Chart only** (button next to Close, or the **F** key) hides everything in the window except the chart, its read-out line, the drawing toolbar and the Range / Bars buttons, and widens the window, so the chart gets nearly the whole screen. One switch for every chart window, remembered; **Show details** brings the rest back.

## Index, gold, silver and bitcoin charts (Breadth tab)

The five index cards (Nifty 50, Nifty 500, Nifty Midcap 150, Nifty Smallcap 250, Nifty Microcap 250) and the **gold, silver and bitcoin** cards each have a **Chart** button. It opens a candle chart like the stock chart: about 3 years of daily and 10 years of weekly bars, EMA 21 / 50 / 200 (worked out on the full history), the 52-week high, linear or log scale, the drawing tools, and for the four indices other than Nifty 500 an RS line against NIFTY 500 with blue dots.

- **Indices:** NSE's own open/high/low/close, the same daily file the rest of the site uses.
- **Gold and silver:** COMEX futures, front month (Yahoo Finance `GC=F`, `SI=F`), US$ per troy ounce. **Bitcoin:** `BTC-USD`, US$, trading every day. A **₹ view** multiplies each bar by that day's US$/₹ rate (Yahoo `INR=X`): gold per 10 g, silver per kg — the world price in rupees; Indian prices (MCX) also carry import duty and GST, so they run a few percent higher. The latest bar may still have been trading at the evening update; it is corrected the next day.
- **For reference only:** gold, silver and bitcoin are not part of any breadth number, scanner, ranking or other page — nothing else on the site reads them.
- `scripts/markets.py` (called by `compute.py`, never breaks the daily run) keeps the three in `config/markets/*.csv.gz` (10 years on the first run, then the last 3 months re-read each evening; if Yahoo does not answer, the stored history is used) and writes `docs/data/mkt.json` and `docs/data/mkt/<key>.json`. It checks that the shipped EMA state reproduces the full-history EMA.

## Breadth and rotation on every stock

The Breadth tab also shows **Nifty 50, Nifty 500, Nifty Midcap 150, Nifty Smallcap 250 and Nifty Microcap 250** (Upstox's index candles) and the **% of stocks above their 20, 50, 100 and 200-day EMAs** over 3 months, 6 months or a year. The EMAs run over the full price download (about six years), so the 200-day EMA has settled long before the year shown; a stock counts once it has that many sessions, as for the moving averages. On 8 Nov 2026: above the 20/50/100/200-day EMA 63.7% / 42.7% / 39.1% / 37.9% of all stocks.

Breadth and rotation count **every NSE main-board stock that traded** (about 2,570 a day) — as NSE counts advances and declines — instead of only the ~1,440 liquid ones. The liquid universe still drives the scanners and the RS ranking; stocks outside it appear in rotation, breadth, search and the stock window, with a note. *Stocks: All / Liquid* switches Rotation, Breadth and the header. Checked: the all-stock % above the 50 and 200 DMA matches EOD2's independent market tracker within 0.3–0.4 points on average over a year, and advances/declines agree with NSE's daily file within a few stocks. NSE lists a sector only for the ~750 stocks of its broad indices; other stocks take the NSE sector their industry belongs to (the two agree for 91% of stocks where both are known), marked in the data. Small, thinly traded stocks swing more, so the median is steadier than the mean in *All* mode.

## RS history and blue dots

`scripts/rs_history.py` computes the RS rating for every session of the last year (the same formula and universe as today's rating — checked identical for 100% of stocks today). So a 90 can be read: **▲ from 70** (climbing — the 12-week low is 10+ points below) or **▼ from 99** (slipping — the 12-week high is 10+ points above; the more recent swing wins when both). A **blue dot** marks a session on which the RS line (stock ÷ Nifty 500) closed at a 52-week high (MarketSmith). Four scanners: *RS line at a 52-week high*, *RS rating climbing* (80+, up 20+ in 4 weeks), *RS 90+ for 8 weeks*, *Leader losing RS* (95+ within 8 weeks, now 80 or lower). Tested Jul 2021 – Jul 2026: holding 90+ for 8 weeks +4.2% over 3 months against the average stock; blue dot +1.7%; leader losing RS −0.7%; ratings of 85–95 that came from ≤75 and those that came down from 99 did about the same (+1.6% / +2.9%), so the path is context, not a signal on its own.

## Telegram alerts

Two kinds of message, both sent by your own Telegram bot:

- **Evening digest** (after each daily update, ~6:50 PM; not sent on NSE holidays): NIFTY 500 and breadth verdict (all stocks), India VIX and the Nifty 50 P/E, top themes, today's tested group signals (RS rating climbing, Stage 2 start, money flowing in), every watchlist alert from the Watchlists tab (stop, breakout, buy zone, near pivot, target, warnings incl. leader losing RS and heavy delivery selling, blue dots, results due, ex-dates of splits/bonuses/dividends in the next 7 days, fresh VPCI) and today's key scanner hits, with TradingView links. If the day's prices did not arrive it says so. When a new month of mutual-fund portfolios is in, it adds what funds bought and sold most, and any of your watchlist stocks they traded.
- **Live alerts** (every 15 minutes, 9:15 AM–3:30 PM on weekdays, skipped on NSE holidays): for each stock in your watchlists, today's live price from Upstox is checked against your levels — **crossed your pivot** (with volume pace vs the 50-day average and an "extended" warning above +5%), **within 1% of pivot**, **below your stop**, **target hit**, and **±5% move today**. Each alert is sent once per stock per day.

Setup (10 minutes, once):

1. In Telegram open **@BotFather** → `/newbot` → give it any name and a username ending in `bot`. Copy the token it gives you.
2. Open your new bot and press **Start** (or send it "hi") — a bot can only message you after you've messaged it.
3. Repository → **Settings → Secrets and variables → Actions → New repository secret**:
   - `TELEGRAM_BOT_TOKEN` = the BotFather token
   - `GIST_TOKEN` = the same `ghp_…` token you pasted in **Sync devices** (Sync must be on — that's how the bot sees your lists and levels)
4. **Actions → Telegram live alerts → Run workflow** (mode `test`). Open the run: the log shows `YOUR TELEGRAM_CHAT_ID IS: …`. Add that number as a third secret, `TELEGRAM_CHAT_ID`.
5. Run it again with mode `test` — you get a "connected" message listing how many lists and levels it found.

Optional: a variable (same page, **Variables** tab) `SITE_URL` with your dashboard address if it isn't `https://<user>.github.io/<repo>/`; `MOVE_PCT` changes the 5% move alert.

Notes: GitHub can start scheduled runs 5–15 minutes late on busy days, so treat these as a heads-up — keep real stop-loss / GTT orders in Kite. Live alerts cover NSE stocks (BSE-only names get the evening digest only). Without the secrets the workflow simply skips. Which alerts were already sent is kept in the same secret gist (`pkc-radar-alert-state.json`).

## Fundamentals (automatic, from NSE filings)

`scripts/fetch_fundamentals.py` reads the companies' own quarterly filings on NSE every evening — no login, no uploads:

- **Quarterly results** (about 10 quarters per stock): revenue, every expense line, profit before tax, net profit attributable to shareholders, EPS; balance sheet and cash flow from the half-year (Sep) and year-end (Mar) filings.
- **Shareholding pattern** (latest 5+ quarters): promoter, FII, DII, mutual funds, retail, number of shareholders.
- **Results calendar** (board meetings for the next 60 days) and **industry** (Yahoo Finance classification).

The first run downloads everything (~35,000 small files, about 45 min); after that each run fetches only filings published since the previous one, usually a few minutes. Data is kept in `config/fund_results.csv`, `config/fund_holdings.csv` and `config/fund_info.csv`.

`scripts/fundamentals.py` turns this into: profit and revenue growth (YoY, QoQ, trailing four quarters), three-quarter earnings acceleration, operating margin and its change, P/E, P/S and PEG on today's market cap, ROE, ROCE, debt/equity, free cash flow, CWIP share of assets, and shareholding changes over 1 quarter and 1 year. A **Fund rating 1–99** (70% growth, 30% quality, percentile across the universe; loss-makers capped low) sits next to the RS rating, and every scanner can be limited to Fund 60+ or 80+.

Fundamental scanners: growth leaders 25/25, earnings acceleration, CANSLIM-style, SEPA, margin expansion, revenue streak, turnaround, post-results breakout, results in the next 7 days, quality compounders, GARP, capex cycle, net-cash small caps, smart-money accumulation, mutual funds moving in, promoter buying, under-followed leaders, and fundamental red flags.

Banks and lenders skip margin, ROCE, debt and cash-flow tests. Growth is only computed from a profitable base.

## VPCI Screener

`vpci/` holds your screener exactly as in the `rojiroti` repo (`app.py`, `vpci_engine.py`, `data_sources.py`, `signal_history.py`, `sector_history.py`, `Stock_List.csv`). `scripts/vpci_app_run.py` does what clicking **Run Market Scan** does, with the app's defaults (Upstox → Yahoo, relaxed off, 12 workers), twice: once with "Screen the RUNNING week" off and once on (volume pro-rated). It reads its functions straight from `vpci/app.py`, so when you change the screener, copy the new files into `vpci/` and the website follows.

Checked against the real app: running `app.py` through Streamlit's test harness on 140 stocks gave identical values in every column, the same statuses and the same market caps.

Kite isn't used here (it needs a fresh token every day). Sector-rotation history is saved as one snapshot per week in `docs/data/vpci/history/`.

## Settings

`config/settings.json`:

| Setting | Default | Meaning |
|---|---|---|
| `base_history_calendar_days` | 2300 | Days of daily candles downloaded for the long-base identifier (everything else uses `history_calendar_days`, 760) |
| `min_price` | 20 | Ignore stocks below this price |
| `min_median_turnover_cr` | 1.0 | Median 50-day traded value, ₹ crore |
| `min_market_cap_cr` | 500 | Used only if `industry_bse.csv` or `mcap.csv` exists |
| `min_group_size` | 3 | Smallest group shown on the Rotation tab |
| `include_series` | EQ, BE | NSE series included |
| `upstox_requests_per_second` | 10 | Download speed; lower it if you ever see refusals |

## How the numbers are calculated

- **Prices** are adjusted for splits and bonuses (checked: HDFC Bank's 1:1 bonus and Bajaj Finance's split show no jumps). Upstox closes and volumes matched NSE's bhavcopy exactly for all 2,912 stocks tested.
- **Group return** = equal-weighted mean (or median) of member stocks' returns. Rank arrows compare with the same calculation 5 sessions ago.
- **RS rating** = percentile (1–99) of 0.4 × 3-month + 0.2 × 6-month + 0.2 × 9-month + 0.2 × 12-month performance.
- **Stage** = Weinstein's stage on the weekly chart against the 30-week line, with memory of the stage before (see *Stage (Weinstein, weekly)* above). Before update 12 it was price vs the 150-day SMA and its 20-day slope. Group indices use the same engine with one group setting (see *Group charts*).
- **Trend template** = Minervini's 8 conditions with RS ≥ 70.
- **Darvas breakout** = prior 20-session range ≤ 15%, close above its high, volume ≥ 1.5× the 50-day average.
- **Breadth** counts every main-board stock that traded on each day (the liquid version uses today's liquid universe across the history). McClellan oscillator = 19-day minus 39-day EMA of daily (advances − declines) per 1,000 issues; A/D line = running total of advances − declines over the year shown.

## Combining scanners (Scanners tab, update 18)

Open any scanner, then **AND also in → Combine with another scanner…** and pick one or more more. The table keeps only the stocks that are in **all** of them today (e.g. *Stage 2 breakout* AND *Volume spike* AND *Funds buying*); the big count shows how many are in all of them, each added scanner shows its own count, ✕ removes one and *Clear* goes back to the single scanner. The combination is remembered on this device and stays as you switch the main scanner; *Top themes*, *Fund 60+* and *Add all to a watchlist* work on the combined list. For ranges and other fields (RS 80+, within 10% of the high …) the Screener tab's *In scanner* filter does the same with any other filter.

## Scanner audit (October 2026)

Every scanner was checked against its published definition and against a second, independent implementation.

**Indicators now match TradingView exactly.** RSI, ATR, ADX and ±DI use Wilder's average seeded with a simple average (Pine `ta.rma`); EMAs start from the first close (`ta.ema`); Bollinger bands use the population standard deviation (`ta.stdev`); Supertrend is a line-by-line port of Pine's `ta.supertrend`. Days a stock did not trade (suspensions) are skipped, as TradingView has no bar for them. All 11 indicators were compared bar by bar on 417 stocks against a separate reference: identical.

**Every technical scan was rebuilt from scratch** in plain Python, one stock at a time, straight from the published rules, and compared with the site's code on 9 dates across the last year: 0 differences on all 57 scans.

What changed (counts are for 12 Oct 2026, before → after):

| Scanner | Change | Count |
|---|---|---|
| Launch pad | Now Deepvue's definition: close within 3% of the 21-day SMA, 50-day SMA and 65-day EMA, stacked 21 > 50 > 65, all three rising over the week. The old version bunched the 10 EMA, 21 EMA and 50 DMA within 2%. | 32 → 12 |
| Pocket pivot | Added Kacher & Morales' "not extended" rule (close no more than 5% above the 10-day SMA) and a 50-day SMA that is not falling. All 41 removed stocks were more than 5% above the 10-day. | 55 → 14 |
| Power trend | Follows IBD: low above the 21-day EMA for 10 sessions, 21 EMA above the 50-day SMA for 5 sessions, 50-day rising, up close. | — |
| Buyable gap-up | Gap measured in 40-day ATR as of the day before the gap (Morales & Kacher). | — |
| Stage 2 breakout | Added Weinstein's volume confirmation, which was missing: at least 1.5× average volume on one of the last 5 sessions, so the day of the 150-day cross counts. | 18 → 15 |
| Wedge pop | Uses the 10- and 20-day EMAs, as Oliver Kell defines it (it used the 21-day). | — |
| Power of 3 | No longer fires on new listings that don't have a 50-day average yet. | — |
| Inside day, double inside day | A bar that touches yesterday's high or low still counts as inside, as long as its range is smaller. | — |
| Bollinger breakout, strong ADX | Exact TradingView maths. | +1 each |
| Turnaround | Needs a profit this quarter and the last one after a loss a year ago; recent IPOs with no year-ago quarter are left out. | 31 → 17 |
| Post-results drift | Uses the date results were first filed, not a later revised filing. | — |
| Confluence | Follows from the changes above. | 56 → 42 |

Attributions were corrected too: Ants is David Ryan's indicator; the bull snort is a trader's term for a power candle, not Oliver Kell's; the high-octane list notes that Deepvue uses ADR above 3% while the site asks for 5%.

## Troubleshooting

| Problem | Fix |
|---|---|
| Actions run is red | Open it and read the step that failed. If Upstox failed, the Yahoo step should have run instead. |
| Site says "Data files could not be loaded" | The workflow hasn't succeeded yet — check the Actions tab. |
| Today's candle missing | NSE publishes the bhavcopy around 6 PM; on rare late days the run uses Upstox's own end-of-day candle. Run the workflow again later if needed. |
| Want data now | Actions → Daily update → Run workflow (choose `yahoo` if Upstox is down). |
| Workflow stopped running | GitHub pauses schedules after 60 days without repo activity on public repos. The daily data commit counts as activity, so this only happens if runs keep failing. |

## A note on the data source

Upstox's historical-candle endpoint is meant for its API users, and it currently answers without a login. That could change without notice; if it does, the job falls back to Yahoo automatically and you'll see "Yahoo (backup)" in the site header. Keep the dashboard for personal use; don't resell the data.

## Multibagger (Multibagger tab)

`scripts/multibagger.py` runs inside the daily job (after the fundamentals) and writes `docs/data/multibagger.json`; each stock also gets `mb` (checks passed, 0–7) for the Screener. The tested record shown on the tab is `config/multibagger_evidence.json` (a fixed file from the study: 44,370 monthly snapshots of liquid NSE stocks, July 2016 – 2023, followed for 3 years).

| Check | Rule | Data |
| --- | --- | --- |
| Size | market cap ₹300–5,000 Cr | NSE market cap |
| RS | RS rating 80+ | the site's RS rating |
| Volume | up-day volume ≥ 1.2 × down-day volume, 50 sessions | daily prices |
| Forgotten | no new all-time high for 504 sessions | daily highs + `config/ath.csv` |
| Cheap | P/B < 1.5 or P/S < 1 | NSE filings (last four quarters, latest balance sheet) |
| Cash | last financial year's operating cash flow ≥ 8% of market cap | NSE filings (March year-end) |
| Sales | last financial year's sales growth ≥ 10 points above the year before | NSE filings (three March year-ends) |

A check with no data counts as not passed. The **Bought** list is stored with the watchlists (`mb.open` / `mb.closed` in the same object), so it follows the same device sync. Limits: the test covers only companies still listed today (failed companies are missing, so real odds are lower), the fundamentals part covers 2016–23 only, and in 2016–19 the typical high scorer lost money — the tab says so and shows the market state first.

## Update 40
- ✕ close button in the stock-list header (iPad / narrow screens).
- Price-change strip (1D 1W 1M 3M 6M 1Y) in the chart bottom bar, on PC and iPad; chart height unchanged on PC.
- Modern visual layer: pill tabs on a frosted bar, softer rounded cards, segmented controls, dot-style KPI tiles, rounded Rotation bars, calmer tables. Light and dark. No content or tab changes.

## Update 41 - Nova theme
Aurora background, glass cards, floating pill navigation, gradient page titles, RS rings, gradient Rotation bars, new brand mark. Light and dark. 

- Rotation page: new headline hero (top and bottom group of the chosen period, index level and chart, breadth ring), rotation map (bubbles: return over the period vs return over the last week; tap a bubble to open its row) and top-3 cards. Breadth page: headline hero and gauge. All from numbers the page already computes; nothing new is calculated or stored.

## Update 42 - Momentum sub-tab (Multi)
Multi > Momentum: Pradeep Bonde's (Stockbee) momentum ranking in the Deepvue preset layout for NSE stocks: 3/5/10/25/63-day momentum (close / close N sessions ago), TI65 (7-day avg / 65-day avg), MDT (close / 126-day avg), MDT25 and MDT50 (MDT 25 and 50 sessions ago), plus NSE-style momentum score (6M and 12M return / 1-year volatility, z-scored, 1-99), 12M return and Clenow 90 (annualised 90-day exponential slope x R2). Presets: TI65 bullish, Young TI65, MDT bullish, New MDT, TI65 + MDT, Top 50 NSE score, Bearish. Every column sorts; CSV download. Worked out in the browser from data/closes.json, so no change to the daily run. Backtest on NSE (58 month-ends, Nov 2021 - Sep 2026) shown in the tab.

## Update 43 - Momentum portfolio
Multi > Momentum > Portfolio: the tested rules as a tracker. Enter capital and number of stocks (default 20); each month-end it lists the holdings to sell (rank worse than 2.5x the stock count, i.e. 50) and the top-ranked stocks to buy, with quantities from equal sizing, at the latest close. "Record" logs the trades; holdings, cash, return vs Nifty 500 and closed trades are kept with the watchlists (same storage and gist sync). Edit a holding for your real fill price; add, sell or remove by hand. Ranking universe: liquid list, price Rs 20+, median turnover Rs 1 Cr+. No orders are placed.

## Update 44 - RS corrections (industry and sector)
Checked every RS on the site against independent recalculations and StockScans' industry strength list:
- Stock RS rating: correct (all 2,181 rated stocks match an independent calculation within 1 point).
- Fixed: the Screener / watchlist / stock-card "Industry RS" and "Sector RS" came from the Upside model's older
  Yahoo/NSE groups, not the industry and sector shown on the site, so a stock could carry another industry's RS
  (114 industries had members with different values). They now use the group charts' rating of the stock's own
  industry and sector (liquid members if 3+, else all members) - the same number as on the Rotation tab - and every
  stock with an industry gets one (2,377 instead of 1,257). The Upside model still uses its older groups, as trained.
- Fixed (group_index.py): a group's index only started once 3 members traded, so when a 3rd member listed recently the
  earlier history was dropped and the RS came from a few months only (23 industries, 2 sectors). Days before 3 members
  had listed now use every member listed by then. Independent check: industries now match within 1 point for 95%.
Takes effect on the next daily run (scripts only; index.html unchanged).

## Update 45 - industries as on StockScans
Of StockScans' 251 industries, 246 already existed on the site under the same names (classification_master.csv is a
StockScans export); the site showed fewer because a group needed 3+ stocks and the Rotation tab's liquid view needs 3+
liquid stocks. Changes:
- Industries need 2 stocks (as on StockScans, where many industries have 2): group charts, industry RS, Rotation,
  Compare lines (min_industry_size, default 2). Themes, sectors and NSE indices still need 3.
- "Auto Ancillaries - Others" is no longer merged into "Auto Others" (StockScans keeps them apart).
- class_overrides.csv: GRAPHITE and HEGAM -> "Graphite Electrode" (StockScans' current industry; the master export still
  has "Electrodes Welding Equipment"); HEGRAPHITE (HEG Ltd, demerged, not in the export yet) -> "Electrodes Graphites".
Test on the price history: 244 of StockScans' 251 industries now get a chart and RS rating. Not possible: the 3 REIT /
InvIT industries (the site carries equity series EQ/BE only) and 3 industries whose other members are SME or BSE-only
stocks (CCTV Camera, Contraceptives and Protectives, Air Transport Service). "Auto Ancillaries - Others" appears once
its two stocks (listed Sep 2026) have 60 sessions.
Includes update 44 (RS corrections).

## Update 46 - Industry = StockScans' industry list, exactly
config/industry_stockscans.csv holds StockScans' 251 industries with their 1,753 member companies (Market Scans
industry pages, 18 Dec 2026), 1,617 of them matched to this site's NSE symbols. The Industry grouping everywhere
(Rotation, group charts, industry RS, Compare lines, stock Industry RS) is now exactly these industries with these
members: no minimum stock count, no liquidity filter, no mixed-bag exclusion (as on StockScans). Stocks StockScans
does not rate keep their master label on their own row but are in no industry group.
Not on the site: the 3 REIT / InvIT industries (the site carries equity series EQ/BE only) and members that are SME,
BSE-only or outside the site's universe (136 companies). Test on the price history: 248 industries listed, 247 rated
(Auto Ancillaries - Others once its two Sep-2026 listings have 60 sessions).
Refresh: re-fetch the StockScans industry pages and replace config/industry_stockscans.csv.
Supersedes update 45's 2-stock minimum for industries. Includes updates 44-45.

## Update 47 - classification gaps, chart style
- The 30 stocks missing from the classification export (new listings: ATOMBERG, ENCUBE, MAHACOAL, PRISMOYO ...) get
  StockScans' sector and industry through class_overrides.csv; override labels in another spelling of a master label
  now take the master's spelling. Every stock now has a sector and an industry. Sectors and themes keep the liquid /
  all-stocks switch (only StockScans' industries ignore it, as asked in update 46).
- Stock and market charts: Indicators menu > Chart style - Candles / Bars / Line, thickness of the site's level lines
  (Thin / Normal / Thick), and a colour and thickness (0.75-4 px) for each EMA, SMA, Bollinger band and the price line.
  Kept in this browser; "Reset colours and thickness" restores the defaults.
- Drawings: thinner by default (1.5 px), thickness button cycles 0.75 / 1 / 1.5 / 2 / 3 / 4 px and shows the value,
  plus a free colour picker next to the six colours.
Includes updates 44-46.

## Update 48 - industry RS closer to StockScans, Min stocks filter, liquid industries
- Industry RS rating: the average of each industry's percentile rank (among industries) of its 1-, 2-, 3-, 6- and
  9-month index returns, ranked 1-99 (group_index.ind_composite). Themes, sectors, NSE indices and stocks keep the
  IBD formula. On 18 Dec 2026 it put 13-14 of StockScans' top 20 industries in its top 20 (the IBD formula: 9).
  StockScans' score itself cannot be rebuilt exactly: it ranks ~5,000 NSE and BSE stocks and smooths the industry score.
- Rotation > Industry has a "Min stocks" filter (1+ to 10+, saved in the browser). It counts members in the chosen
  universe (All / Liquid), and the industry RS rating is re-ranked in the browser among the industries it keeps -
  in the list, the Tracker, the Compare view, the stock tables' Industry RS column and the strength labels. With 1+
  it equals the daily run's rating exactly. The group chart's RS panel ranks among all industries.
- Industries follow the All / Liquid switch again (a liquid version from 1 liquid member).
- Rotation map: "Today" plots today's return against the week's; with 40+ groups it shows the 15 leaders and 10 laggards.

## Update 50 - live prices for one watchlist
- Watchlists tab: "Refresh prices" asks Upstox's public candle service, from the browser, for today's price of the
  stocks in the open list only (up to 150). Nothing is saved and nothing is sent anywhere else; reloading the page
  goes back to the closes, and "Back to closes" does it at once.
- The live price drives the price column, today's change, the "Today in this list" card, the setup pill, the
  distances to pivot / stop / target, return since added and the alerts. Everything the daily run computes - RS,
  scans, stage, 52-week numbers, volume, groups - stays on the close, and the bar says so.
- compute.py also writes docs/data/ukeys.json (symbol -> Upstox instrument code, the same pairs as
  config/upstox_keys.csv) so the browser can ask for the right instrument. Instrument codes, not credentials.
- Outside market hours Upstox returns the last session's candle; the bar says "last session (market closed)".

## Update 51 - the VCP scanner rebuilt and re-tested
Four audits (rules against Minervini's definition, code, a point-in-time backtest, and an independent attempt to
break the result) found the old detector was not finding VCPs at all: it counted the stock's own last bar as a
contraction, so 51% of listed bases ended in a one-bar "contraction", 44% would not have passed the rules without
it, and the pivot it told you to buy above was often just today's intraday high. Measured against the right control
- the stocks that passed the same trend template with the same RS rating on the same day, which it did NOT list -
the old scanner added nothing: -0.03% a trade (t -0.15).
- scripts/vcp_rules.py rewritten. The base starts at a high not exceeded since (the longest candidate wins, 10+
  sessions); the final contraction must span 4+ sessions with its low behind us and be at least max(2%, half the
  20-day ADR) deep; the pivot is its high. Contractions must shrink (each <= 1.05x the one before, one exception
  allowed; the last <= 0.60x the first), the trend template must have held on 80%+ of the base and the 200-day
  average must be above its value 66 sessions ago. Grades A-D add RS 80+, volume falling through every contraction
  and higher lows; grade W (watch) is a real base whose geometry is not yet there.
- Tested on 16 years (2010-2026) of NSE daily bars against the matched control. Grades A and B come to about 38
  signals a year and beat the control by roughly +3 to +4% a trade once repeat signals in the same stock are
  collapsed, with a 95% range of about 0% to +10%. The result is carried by 2017, 2021 and 2023.
- config/vcp_rules_evidence.json rewritten: the ladder, what the independent re-test could and could not break,
  the shape of the trades, and the limits. The panel in the tab shows all of it.
- The detector was checked against the research engine on 120 random dates: all 327 rows identical.
- Front end: a Grade column and filter (all / A-D / A and B), a gap-through status, the final contraction's length,
  the share of the base the trend template held, and the volume-contraction check in place of the 5-day dry-up.

## Update 52 - vertical zoom on charts, and EMA stacks and crossovers in the Screener
- Charts: the wheel over the PRICE SCALE now stretches or squeezes the price axis around the pointer, as TradingView
  does; a double-click on the scale goes back to automatic. The wheel over the chart itself still zooms time, and
  dragging the scale and pinching on a phone are unchanged. Every chart on the site gets it (axisZoom, called through
  azChart because the library's namespace is frozen).
- Screener: a new "EMA stacks & crossovers" group with 13 filters, three EMAs you pick (fast / mid / slow, from the
  13 lengths ema_cross.py already computes), kept in the same store entry as the Scanners tab's EMA-cross list.
- scripts/ema_cross.py also writes "r": one bit per length saying whether that EMA rose today, which is what the
  stack filters need and is far cheaper than shipping yesterday's values.
- Two ready screens, both tested: "EMA stack in control" (stack aligned and rising, price within 3% of the fast EMA,
  fast within 5% of the mid) beat same-RS peers by +0.78 points over 60 sessions, +0.47 in 2011-17 and +0.91 in
  2018-26; "Fresh EMA stack" (the same stack plus a 21/50 cross up in the last 10 sessions) by +0.83 points.
- The evidence panel on the tab says plainly what did NOT work: a plain two-EMA cross beat same-RS peers in none of
  46 pairs, crossing up through the 100-, 150- or 200-EMA was worse than peers, a cross 61-120 sessions old was
  -0.45, and adding an RS floor made 2011-17 negative. Tested on 2.7 million stock-days, 2011-2026, both halves,
  with a reshuffled-signal placebo setting the noise floor at t = 2.5.

## Update 53 - Money flow in the Rotation tab, and a tidier toolbar
- New view, Rotation > Money flow: where the value traded went. A reservoir on the left splits the market's traded
  value into up-day and down-day money; ribbons carry it out to the themes, sectors or industries, widest and
  brightest where the net is largest; tap one and a third column shows the stocks the money moved through, with
  its own ribbons. Animated on canvas, still ribbons when the device asks for reduced motion, stacked lists with
  no canvas on a phone.
- scripts/money_flow.py writes data/flow.json: per stock, for 1D / 1W / 1M / 3M, the value traded and the net
  (value on up days minus value on down days), in Rs crore. About 160 KB. The browser adds the stocks up per group
  with the same lists the rest of the tab uses, so a total always matches the group on screen, and the All/Liquid
  switch and the Min stocks filter apply to it.
  It is an ESTIMATE of direction and the tab says so: every share traded had a buyer and a seller, so this is where
  price went while the money changed hands, not a record of who bought. The quarterly FII/DII/MF holdings already
  on the site remain the real ownership data.
- Toolbar: the View strip now leads, Period / Group by / Stocks sit under it, and Average, Sort and Min stocks fold
  into "More settings" (remembered). The long paragraph under the heading moved into "How to read this".

## Update 54 - Money flow fixes: header, order, direction, and a better-looking flow
- Header: the floating nav pill sits over the page, so anything scrolling past it showed in fragments around its
  edges - worst on the Rotation toolbar. A scrim behind the pill now fades the page out before it reaches it
  (.tabbar::before, absolute so it travels with the bar and never covers the brand at the top of the page).
- The Rotation toolbar was pushed to the right: .toolbar sets align-items:flex-end, which in a column flex
  container means "right". Fixed with align-items:stretch.
- Money flow is now listed from the biggest money in at the top down to the biggest money out at the bottom. The
  18 shown are still the 18 biggest moves either way; only the order changed.
- Direction: money-out particles now travel from the theme back towards the reservoir, money-in particles out
  from it, so the picture reads the way the money went.
- The ribbons are tapered bands rather than flat lines - wide where they leave the reservoir, narrow where they
  land - with brighter colour and a soft glow on the particles, and the channels between the three columns are
  much wider so the ribbons are actually visible instead of hiding behind the cards.
