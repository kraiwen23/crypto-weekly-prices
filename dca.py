#!/usr/bin/env python3
"""Weekly DCA backtest on csv/<SYMBOL>.csv. Usage: python3 dca.py BTC 100 2020-01-01"""
import csv, os, sys

sym, amount, start = sys.argv[1].upper(), float(sys.argv[2]), sys.argv[3]
rows = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "csv", sym + ".csv"))))
rows = [r for r in rows if r["week_start"] >= start]
units = sum(amount / float(r["close_usdt"]) for r in rows)
invested, value = amount * len(rows), units * float(rows[-1]["close_usdt"])
print(f"{sym}: {len(rows)} buys of ${amount:g} from {rows[0]['week_start']} to {rows[-1]['week_start']}")
print(f"invested ${invested:,.0f} -> worth ${value:,.0f} ({(value / invested - 1) * 100:+.1f}%), avg price ${invested / units:,.6g}")
print("Interactive version: https://crypto-dca-calculator.pages.dev/")
