# Global Macroeconomic Volatility Dashboard

A Python pipeline that pulls live market data for the S&P 500, crude oil and gold and shows how they moved against each other. Every series is rebased to 100 on the first day, so a stock index near 7,000 points and a barrel of oil under $100 sit on one scale. A GitHub Actions workflow re-runs it every Monday, so the chart and the table below stay current.

![Base-100 dashboard: S&P 500, crude oil and gold](Normalized_Macro_Dashboard.png)

## Latest numbers

<!-- MACRO-SUMMARY:START -->
*Window: 29 Oct 2026 to 27 Nov 2026 (21 trading days). Last updated 29 Nov 2026.*

| Asset | Last close | Change over window | Annualised volatility |
|---|---:|---:|---:|
| S&P 500 | 7,297.49 | -5.5% | 32.4% |
| Crude Oil | 83.08 | -18.5% | 50.9% |
| Gold | 3,668.50 | -9.0% | 37.8% |

| Correlation of daily moves | |
|---|---:|
| S&P 500 vs Crude Oil | -0.49 |
| S&P 500 vs Gold | +0.59 |
| Crude Oil vs Gold | -0.57 |
<!-- MACRO-SUMMARY:END -->

- **Change over window:** last close vs. first close in the window.
- **Annualised volatility:** standard deviation of daily % moves × √252, a standard way to compare how jumpy assets are.
- **Correlation of daily moves:** +1 means two assets move together day to day, −1 means they move in opposite directions, around 0 means unrelated.

## Why Base 100

The first version (March 2026) plotted raw prices on two axes. Oil, at under $100 a barrel, shared an axis with gold at around $5,000, so a 48% rise in oil showed up as a flat line:

![Version 1: raw prices on two axes](archive/2026-03-20_raw_prices.png)

Dividing every row by the first row and multiplying by 100 fixes that. Day 1 is 100 for every asset, so 148 means "up 48%" whatever the price level:

```python
normalized_data = (macro_data / macro_data.iloc[0]) * 100
```

## What the March 2026 window showed

From 23 February to 20 March 2026 (chart below):

- **Crude oil rose about 48%**, most of it in the first two weeks of March.
- **The S&P 500 fell about 5%.**
- **Gold fell about 12%.** It did not behave like the textbook safe haven that rises when stocks fall: in this window it fell further than equities.

![Base-100 dashboard, 23 Feb to 20 Mar 2026](archive/2026-03-20_base100.png)

A single month is too short to say why. A sharp oil-driven shock can, for example, raise inflation and interest-rate expectations, which tends to weigh on gold, but this chart alone doesn't show that. The weekly refresh makes it possible to check whether the pattern holds over longer windows (`--period 6mo`, `--period 1y`).

## How it works

| Step | What happens |
|---|---|
| **Extract** | `yfinance` downloads daily closes for `^GSPC` (S&P 500), `CL=F` (WTI crude futures) and `GC=F` (gold futures). |
| **Clean** | Days when one of the markets was closed are dropped, so all three series line up. |
| **Transform** | Prices are rebased to 100; daily returns give volatility and the correlation matrix. |
| **Load / present** | The chart is saved as `Normalized_Macro_Dashboard.png` and the table above is rewritten between the `MACRO-SUMMARY` markers in this README. |
| **Schedule** | `.github/workflows/update-dashboard.yml` runs the script every Monday and commits the new chart and table. |

## Run it yourself

```bash
pip install -r requirements.txt
python macro_tracker.py                # last month
python macro_tracker.py --period 1y    # any yfinance period: 5d, 1mo, 3mo, 6mo, 1y, ytd
python macro_tracker.py --show         # also open the chart in a window
```

## Tech

Python 3 · `yfinance` (Yahoo Finance data) · `pandas` · `matplotlib` · GitHub Actions

## Limitations

- Yahoo Finance data through `yfinance` is unofficial and meant for research and education, not trading.
- `CL=F` and `GC=F` are front-month futures, so a contract roll can show up as a one-day jump.
- Correlation over one month rests on about 20 data points. Treat it as a description of that window, not a stable relationship.

---

Built by Fahed Alhanawi.
