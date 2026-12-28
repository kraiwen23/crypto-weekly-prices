#!/usr/bin/env python3
"""Собирает публичный датасет недельных цен из projects/crypto-dca-calc/data → csv/, weekly.json, README.md.
Запуск из корня репо: python3 projects/crypto-price-data/build.py ; публикация:
python3 tools/gh_publish.py projects/crypto-price-data crypto-weekly-prices "<desc>" https://cryptodcacalc.com <topics>"""
import csv, datetime, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "crypto-dca-calc", "data")
SITE = "https://cryptodcacalc.com"
meta = json.load(open(os.path.join(SRC, "_meta.json")))
newest = max(m["last"] for m in meta)
coins = [m for m in meta if newest - m["last"] < 14 * 86400]
os.makedirs(os.path.join(HERE, "csv"), exist_ok=True)
d = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d")
allp = {}
rows = []
for m in coins:
    pts = json.load(open(os.path.join(SRC, m["sym"] + ".json")))
    allp[m["sym"]] = {"name": m["name"], "prices": [[d(t), p] for t, p in pts]}
    with open(os.path.join(HERE, "csv", m["sym"] + ".csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["week_start", "close_usdt"])
        w.writerows([d(t), p] for t, p in pts)
    slug = m["name"].lower().replace(" ", "-").replace("(", "").replace(")", "")
    rows.append(f"| {m['name']} | {m['sym']} | {d(pts[0][0])} | {len(pts)} | [csv](csv/{m['sym']}.csv) | "
                f"[DCA calculator]({SITE}/{slug}/) · [price history]({SITE}/{slug}/price-history/) |")
json.dump({"source": "Binance public market data (weekly klines, close price in USDT)", "updated": d(newest),
           "coins": allp}, open(os.path.join(HERE, "weekly.json"), "w"), separators=(",", ":"))
# с.378: снимок цен коллекционных подарков Telegram (data/gifts.json из fetch_gifts.py) → csv/telegram-gifts.csv
GJ = os.path.join(HERE, "..", "crypto-dca-calc", "data", "gifts.json")
gifts_md = ""
if os.path.exists(GJ):
    gj = json.load(open(GJ))
    with open(os.path.join(HERE, "csv", "telegram-gifts.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["date", "collection", "fragment_slug", "lowest_listing_ton", "highest_sale_ton", "highest_sale_date", "items"])
        w.writerows([gj["date"], g["name"], g["slug"], g["min"], g["top"], g["top_date"], g["supply"]] for g in gj["gifts"])
    gifts_md = f"""
## Telegram collectible gifts — price snapshot

`csv/telegram-gifts.csv` — {len(gj["gifts"])} Telegram gift collections: the lowest listing and the highest sale on Fragment, in TON
(snapshot **{gj["date"]}**, refreshed about weekly). Searchable table with USD values:
**[Telegram gifts price list]({SITE}/telegram-gifts-price/)**. Source: public pages of fragment.com/gifts; other marketplaces
(MRKT, Portals, Getgems) are not included and often list lower.

Telegram Stars and Premium prices in the App Store of 36 countries (local currency and USD) plus the Fragment price list:
separate dataset **[kraiwen23/telegram-stars-prices](https://github.com/kraiwen23/telegram-stars-prices)**.
"""
# с.403: итоги календарного года — тот же расчёт, что в блоке главной cryptodcacalc (crypto-dca-calc/ytd.py)
import html, sys, types
sys.path.insert(0, os.path.join(HERE, "..", "crypto-dca-calc"))
import ytd
_day = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).date()
_g = types.SimpleNamespace(UPDATED=_day(newest + 6 * 86400), day=_day, esc=html.escape,
                           price=lambda x: f"${x:,.2f}" if x >= 1 else (f"${x:,.4f}" if x >= 0.01 else f"${x:.8f}".rstrip("0")),
                           COINS=[dict(m, slug=m["name"].lower().replace(" ", "-").replace("(", "").replace(")", "")) for m in coins],
                           DATA={m["sym"]: [[t + 6 * 86400, p] for t, p in json.load(open(os.path.join(SRC, m["sym"] + ".json")))] for m in coins})  # как gen.py: дата закрытия недели
ytd_md = ""
_sm = ytd.summary(_g)
if _sm:
    _y, _rs = ytd.rows(_g)
    _inv = _rs[0]["inv"]
    ytd_md = (f"## Crypto {_sm[1]}: weekly DCA vs a lump sum in the first week of January\n\n{_sm[2]}\n\n"
              f"| Coin | Price change | ${ytd.AMOUNT}/week (${_inv:,.0f} in) | ${_inv:,.0f} in week 1 | Avg buy price |\n|---|---:|---:|---:|---:|\n"
              + "\n".join(f"| [{r['m']['name']}]({SITE}/{r['m']['slug']}/) | {ytd._p(r['chg'])} | ${r['val']:,.0f} ({ytd._p(r['val'] / r['inv'] - 1)}) | "
                          f"${r['lump']:,.0f} ({ytd._p(r['lump'] / r['inv'] - 1)}) | {_g.price(r['avg'])} |" for r in _rs)
              + f"\n\nComputed from this dataset (weekly closes, fees not included). Interactive version with any amount and start date: "
              f"[Crypto DCA Calculator]({SITE}/).\n\n")
readme = f"""# Crypto weekly prices — free CSV/JSON dataset

Weekly closing prices (in USDT) for {len(coins)} major cryptocurrencies since 2017, in plain CSV and one JSON file.
No API key, no rate limits — just `curl` the raw file. Updated regularly; last data point: **{d(newest)}**.

Useful for backtesting dollar-cost averaging (DCA), charting, spreadsheets, teaching and quick research.

{ytd_md}## Coins

| Name | Symbol | Since | Weeks | File | Interactive |
|------|--------|-------|-------|------|-------------|
{chr(10).join(rows)}

## Usage

```bash
curl -s https://raw.githubusercontent.com/kraiwen23/crypto-weekly-prices/main/csv/BTC.csv | head
```

```python
import pandas as pd
btc = pd.read_csv("https://raw.githubusercontent.com/kraiwen23/crypto-weekly-prices/main/csv/BTC.csv", parse_dates=["week_start"])
```

Google Sheets: `=IMPORTDATA("https://raw.githubusercontent.com/kraiwen23/crypto-weekly-prices/main/csv/ETH.csv")`

### DCA backtest in a few lines (`dca.py`, no dependencies)

```bash
python3 dca.py BTC 100 2020-01-01      # $100 every week since 2020
```

Prefer a UI? The same data powers the free **[Crypto DCA Calculator]({SITE}/)** — pick a coin, amount and start date,
compare coins head-to-head ([BTC vs ETH]({SITE}/compare/bitcoin-vs-ethereum/)) or see yearly results.

## Format

- `csv/<SYMBOL>.csv` — `week_start` (YYYY-MM-DD, Monday, UTC), `close_usdt` (weekly close).
- `weekly.json` — `{{"coins": {{"BTC": {{"name": "Bitcoin", "prices": [["2017-08-14", 4086.29], ...]}}}}}}`.
- Delisted pairs are dropped (e.g. MATIC after the POL migration — see POL).
- Renamed coins are joined 1:1: `POL.csv` starts with MATIC/USDT history; `TON.csv` continues with GRAM/USDT after Toncoin was
  renamed Gram on 2 July 2026 (the old TON/USDT pair stopped trading).

{gifts_md}
## Source & license

Prices are weekly klines from the Binance public market data API (USDT pairs), compiled as-is without adjustments.
USDT ≈ USD but is not exactly USD. Not financial advice; check critical numbers against an official source.
Code is MIT. The dataset is provided under CC0 as far as the compiler's rights go.
"""
open(os.path.join(HERE, "README.md"), "w").write(readme)
print(len(coins), "coins, newest", d(newest))
