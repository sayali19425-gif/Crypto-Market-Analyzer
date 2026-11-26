# Crypto Market Analyzer

A Python tool that pulls 1 year of daily prices for **Bitcoin (BTC), Ethereum (ETH) and Stellar (XLM)** from the CoinGecko API, validates the data, calculates risk and return metrics, and generates charts and a short report automatically.

![Performance](output/performance.png)
![Correlation](output/correlation.png)

## Key findings (data up to 26 Nov 2026)

- All three coins fell over the year: **BTC -33.3%, ETH -44.1%, XLM -50.6%**. BTC was the best performer (the smallest loss).
- **XLM was the most volatile** at 78% annualised volatility, compared with 61% for ETH and 44% for BTC.
- **ETH had the deepest drawdown** (-53.3% from its peak).
- **BTC and ETH moved almost together** (daily return correlation 0.91), while XLM was less tied to them (0.59).

Full results are in `output/report.md` and `output/summary.csv`.

## What it does

1. **Loads** daily USD prices from the CoinGecko API (or from your own CSV)
2. **Cleans** the data: sorts by date, removes duplicates, fills missing days
3. **Validates** it with 5 automatic checks (see below)
4. **Analyses**: total return, annualised volatility, max drawdown, best/worst day, return correlation
5. **Outputs**: 3 charts, summary CSV, cleaned price CSV and a markdown report

## Data validation checks

Every run prints PASS or FAIL for each check, and the script stops with an error if any check fails:

- No missing values
- All prices are positive
- Dates are continuous (one row per day)
- Compounded daily returns match the first-to-last price change (an independent re-calculation)
- No daily move above 50% (catches bad data spikes)

## Tech stack

Python, pandas, NumPy, matplotlib, requests, CoinGecko API

## How to run

```bash
pip install pandas matplotlib requests

python crypto_analysis.py                    # live data from CoinGecko
python crypto_analysis.py --demo             # offline test with synthetic data
python crypto_analysis.py --csv prices.csv   # your own CSV (columns: date, bitcoin, ethereum, stellar)
```

Results are saved in the `output/` folder.

## Project structure

```
crypto-market-analyzer/
├── crypto_analysis.py     # main script
├── README.md
└── output/
    ├── report.md          # auto-generated findings
    ├── summary.csv        # metrics per coin
    ├── clean_prices.csv   # cleaned daily prices
    └── performance.png, volatility.png, correlation.png
```

## How AI was used

- **Tool:** Claude (Anthropic) helped draft the first version of the script structure.
- **What I checked myself:** [Edit: e.g. compared BTC start and latest prices with coingecko.com and they matched]
- **What I found and fixed:** the first report said "highest return" even though every coin had a loss. I caught the misleading wording and changed it to "best performer (smallest loss)".
- **What I changed:** [Edit: e.g. chose XLM because of my Stellar program, adjusted chart style]

### Prompt log

| Step | Prompt (short) | What I verified |
|------|----------------|-----------------|
| 1 | Asked for a Python crypto analysis project using pandas and an API | Ran it on real data and checked all 5 validation checks passed |
| 2 | Asked to fix the "highest return" wording when returns are negative | Re-ran the script and confirmed the report text was correct |

## Limitations

- Uses daily closing prices from a free API, so it is not suitable for intraday analysis
- Covers only 3 coins and a single year
- Past performance in this data does not predict future results

## Ideas for next steps

- Add more coins and a date-range option
- Build a Power BI or Tableau dashboard on `clean_prices.csv`
- Schedule the script to run daily and refresh the report

## Disclaimer

This project is for learning and portfolio purposes only. It is not financial advice.

## Author

Sayali Nighot, B.Sc. Blockchain Technology student, Savitribai Phule Pune University
