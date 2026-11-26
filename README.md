# Crypto Market Analyzer (Python + pandas)

Analyses 1 year of daily prices for Bitcoin, Ethereum and Stellar (XLM) using the CoinGecko API.

## What it does
- Fetches daily USD prices through an API (or reads your own CSV)
- Cleans data (sorts, removes duplicates, fills missing days)
- Runs 5 validation checks (no nulls, positive prices, continuous dates, independent return re-calculation, spike detection)
- Calculates total return, annualised volatility, max drawdown, best/worst day, return correlation
- Saves charts (performance, volatility, correlation) and an auto-generated `report.md`

## Run it
    pip install pandas matplotlib requests
    python crypto_analysis.py            # live data
    python crypto_analysis.py --demo     # offline test with synthetic data

## How AI was used (fill this in with your own words)
- Tool: Claude drafted the script structure.
- What I checked: compared BTC start and latest prices with CoinGecko's website, and read through the validation checks.
- What I changed or found: spotted a misleading "highest return" line when all returns were negative, and had it fixed to "best performer (smallest loss)".

## Prompt log
| Step | Prompt (short) | What I verified |
|------|----------------|-----------------|
| 1 | | |
