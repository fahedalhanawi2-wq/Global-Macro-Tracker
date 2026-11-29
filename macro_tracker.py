"""Global Macro Volatility Dashboard.

Pulls the S&P 500, crude oil and gold from Yahoo Finance, rebases them to 100 on day 1,
and saves a chart plus a summary table (return, volatility, correlation of daily moves).

    python macro_tracker.py                 # last month, saves the chart and updates README.md
    python macro_tracker.py --period 3mo    # any yfinance period: 5d, 1mo, 3mo, 6mo, 1y, ytd ...
    python macro_tracker.py --show          # also open the chart in a window
"""
import argparse
import re
from datetime import date

import matplotlib
import pandas as pd
import yfinance as yf

parser = argparse.ArgumentParser(description="Base-100 macro dashboard")
parser.add_argument("--period", default="1mo", help="yfinance period, e.g. 1mo, 3mo, 1y (default: 1mo)")
parser.add_argument("--show", action="store_true", help="open the chart in a window as well as saving it")
args = parser.parse_args()
if not args.show:
    matplotlib.use("Agg")  # no screen needed, so it also runs on a server (GitHub Actions)
import matplotlib.pyplot as plt

ASSETS = {  # ticker -> (label, colour, line style)
    "^GSPC": ("S&P 500 (Equity)", "#1f77b4", "-"),
    "CL=F": ("Crude Oil (Geopolitics)", "#d62728", "--"),
    "GC=F": ("Gold (Safe Haven)", "#ff7f0e", "-"),
}

# 1. Pull the data and drop any days where a market was closed for a holiday
macro_data = yf.download(list(ASSETS), period=args.period, threads=False, progress=False)["Close"].dropna()
if len(macro_data) < 3:
    raise SystemExit(f"Not enough trading days returned for period={args.period!r}")

# 2. THE QUANTITATIVE FIX: Normalize all data to Base 100
# This divides every row by the first row, then multiplies by 100.
normalized_data = (macro_data / macro_data.iloc[0]) * 100

# 3. The numbers behind the picture
daily_returns = macro_data.pct_change().dropna()
summary = pd.DataFrame({
    "Change over period": (macro_data.iloc[-1] / macro_data.iloc[0] - 1) * 100,
    # standard deviation of daily % moves, scaled to a year (252 trading days)
    "Annualised volatility": daily_returns.std() * (252 ** 0.5) * 100,
})
corr = daily_returns.corr()

# 4. Set up the visual architecture
plt.figure(figsize=(12, 6))
for ticker, (label, colour, style) in ASSETS.items():
    plt.plot(normalized_data.index, normalized_data[ticker], color=colour, linestyle=style,
             linewidth=2.5 if ticker == "^GSPC" else 2, label=label)

# 5. Institutional Formatting
start, end = macro_data.index[0], macro_data.index[-1]
plt.title(f"Macro Volatility: Percentage Shift (Base 100 Index), {start:%d %b %Y} to {end:%d %b %Y}",
          fontsize=14, fontweight="bold")
plt.xlabel("Date", fontweight="bold")
plt.ylabel("Performance (Day 1 = 100)", fontweight="bold")
plt.grid(True, linestyle="--", alpha=0.5)

# Add a baseline so you can easily see what went negative
plt.axhline(y=100, color="black", linestyle="-", linewidth=1, alpha=0.5)
plt.legend(loc="best", framealpha=0.9)
plt.tight_layout()

# Execute Render
print("\n--- FINAL RENDER INITIATED: BASE-100 NORMALIZATION ---")
plt.savefig("Normalized_Macro_Dashboard.png", dpi=150)
print("Saved Normalized_Macro_Dashboard.png")

# 6. Print the summary and write it into README.md between the markers
names = {t: ASSETS[t][0].split(" (")[0] for t in ASSETS}
rows = [f"| {names[t]} | {macro_data[t].iloc[-1]:,.2f} | {summary.loc[t, 'Change over period']:+.1f}% | "
        f"{summary.loc[t, 'Annualised volatility']:.1f}% |" for t in ASSETS]
pairs = [("^GSPC", "CL=F"), ("^GSPC", "GC=F"), ("CL=F", "GC=F")]
corr_rows = [f"| {names[a]} vs {names[b]} | {corr.loc[a, b]:+.2f} |" for a, b in pairs]
block = "\n".join([
    f"*Window: {start:%d %b %Y} to {end:%d %b %Y} ({len(macro_data)} trading days). "
    f"Last updated {date.today():%d %b %Y}.*",
    "",
    "| Asset | Last close | Change over window | Annualised volatility |",
    "|---|---:|---:|---:|",
    *rows,
    "",
    "| Correlation of daily moves | |",
    "|---|---:|",
    *corr_rows,
])
print("\n" + block)

try:
    readme = open("README.md", encoding="utf-8").read()
    new = re.sub(r"(<!-- MACRO-SUMMARY:START -->\n).*?(\n<!-- MACRO-SUMMARY:END -->)",
                 lambda m: m.group(1) + block + m.group(2), readme, flags=re.S)
    if new != readme:
        open("README.md", "w", encoding="utf-8").write(new)
        print("\nREADME.md summary updated")
except FileNotFoundError:
    pass

if args.show:
    plt.show()
