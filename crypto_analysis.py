"""
Crypto Market Analyzer
----------------------
Pulls 1 year of daily prices for Bitcoin, Ethereum and Stellar (XLM) from the
free CoinGecko API, cleans the data, runs validation checks, calculates risk and
return metrics, draws charts and writes a short auto-generated report.

Usage:
    pip install pandas matplotlib requests
    python crypto_analysis.py            # live data from CoinGecko
    python crypto_analysis.py --demo     # synthetic data (no internet needed)
    python crypto_analysis.py --csv prices.csv   # your own CSV (date, bitcoin, ethereum, stellar)
"""
import argparse
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests

COINS = {"bitcoin": "BTC", "ethereum": "ETH", "stellar": "XLM"}
DAYS = 365
OUT = "output"


# ---------- 1. LOAD ----------
def fetch_coin(coin_id: str) -> pd.Series:
    url = f"https://api.coingecko.com/api/v3/coins/{coin_id}/market_chart"
    r = requests.get(url, params={"vs_currency": "usd", "days": DAYS, "interval": "daily"}, timeout=30)
    r.raise_for_status()
    df = pd.DataFrame(r.json()["prices"], columns=["ts", coin_id])
    df["date"] = pd.to_datetime(df["ts"], unit="ms").dt.normalize()
    return df.drop_duplicates("date").set_index("date")[coin_id]


def load_live() -> pd.DataFrame:
    series = []
    for coin in COINS:
        print(f"Fetching {coin} ...")
        series.append(fetch_coin(coin))
        time.sleep(2)  # be polite to the free API rate limit
    return pd.concat(series, axis=1)


def load_demo() -> pd.DataFrame:
    """Synthetic random-walk prices so the pipeline can be tested offline."""
    rng = np.random.default_rng(42)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=DAYS)
    start = {"bitcoin": 60000, "ethereum": 3000, "stellar": 0.12}
    vol = {"bitcoin": 0.025, "ethereum": 0.035, "stellar": 0.045}
    data = {c: start[c] * np.exp(np.cumsum(rng.normal(0.0004, vol[c], DAYS))) for c in COINS}
    return pd.DataFrame(data, index=dates)


def load_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["date"], index_col="date")


# ---------- 2. CLEAN + VALIDATE ----------
def clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="first")]
    full = pd.date_range(df.index.min(), df.index.max(), freq="D")
    missing = len(full) - len(df)
    if missing:
        print(f"Note: {missing} missing day(s) filled forward.")
    return df.reindex(full).ffill()


def validate(prices: pd.DataFrame, returns: pd.DataFrame) -> list:
    """Never trust the output blindly: every check prints PASS or FAIL."""
    checks = []
    checks.append(("No missing values", not prices.isna().any().any()))
    checks.append(("All prices are positive", bool((prices > 0).all().all())))
    checks.append(("Dates are continuous (daily)", bool((prices.index.to_series().diff().dropna() == pd.Timedelta(days=1)).all())))
    # Independent re-calculation: compounding daily returns must equal first->last price change
    compounded = (1 + returns).prod() - 1
    direct = prices.iloc[-1] / prices.iloc[0] - 1
    checks.append(("Compounded returns match first/last price", bool(np.allclose(compounded, direct, rtol=1e-6))))
    checks.append(("Daily moves under 50% (no bad data spikes)", bool((returns.abs() < 0.5).all().all())))
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
    return checks


# ---------- 3. ANALYSE ----------
def max_drawdown(series: pd.Series) -> float:
    return float((series / series.cummax() - 1).min())


def analyse(prices: pd.DataFrame):
    returns = prices.pct_change().dropna()
    summary = pd.DataFrame({
        "Start price (USD)": prices.iloc[0],
        "Latest price (USD)": prices.iloc[-1],
        "Total return %": (prices.iloc[-1] / prices.iloc[0] - 1) * 100,
        "Annualised volatility %": returns.std() * np.sqrt(365) * 100,
        "Max drawdown %": [max_drawdown(prices[c]) * 100 for c in prices],
        "Best day %": returns.max() * 100,
        "Worst day %": returns.min() * 100,
    }).round(2)
    summary.index = [COINS[c] for c in summary.index]
    corr = returns.corr().round(2)
    corr.index = corr.columns = [COINS[c] for c in corr.columns]
    return returns, summary, corr


# ---------- 4. CHARTS ----------
def charts(prices, returns, corr):
    os.makedirs(OUT, exist_ok=True)
    labels = {c: COINS[c] for c in prices}

    norm = prices / prices.iloc[0] * 100
    ax = norm.rename(columns=labels).plot(figsize=(10, 5), title="Performance (start = 100)")
    ax.set_ylabel("Indexed price"); ax.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{OUT}/performance.png", dpi=150); plt.close()

    vol = returns.rolling(30).std() * np.sqrt(365) * 100
    ax = vol.rename(columns=labels).plot(figsize=(10, 5), title="30-day rolling volatility (annualised %)")
    ax.grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(f"{OUT}/volatility.png", dpi=150); plt.close()

    fig, ax = plt.subplots(figsize=(5, 4))
    im = ax.imshow(corr.values, vmin=-1, vmax=1, cmap="RdYlGn")
    ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns)
    ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.index)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, corr.values[i, j], ha="center", va="center")
    ax.set_title("Daily return correlation"); fig.colorbar(im)
    plt.tight_layout(); plt.savefig(f"{OUT}/correlation.png", dpi=150); plt.close()


# ---------- 5. REPORT ----------
def write_report(summary, corr, checks, source):
    best = summary["Total return %"].idxmax()
    riskiest = summary["Annualised volatility %"].idxmax()
    deepest = summary["Max drawdown %"].idxmin()
    passed = sum(ok for _, ok in checks)
    lines = [
        "# Crypto Market Report",
        f"_Data source: {source}_\n",
        "## Key findings",
        f"- **{best}** was the best performer ({summary.loc[best, 'Total return %']}%" + (", the smallest loss)." if summary.loc[best, 'Total return %'] < 0 else ")."),
        f"- **{riskiest}** was the most volatile ({summary.loc[riskiest, 'Annualised volatility %']}% annualised).",
        f"- **{deepest}** had the deepest drawdown ({summary.loc[deepest, 'Max drawdown %']}%).",
        f"- Validation: {passed}/{len(checks)} data checks passed.\n",
        "## Summary table",
        summary.to_markdown() if hasattr(summary, "to_markdown") and _has_tabulate() else summary.to_string(),
        "\n## Correlation of daily returns",
        corr.to_string(),
        "\n_Charts: performance.png, volatility.png, correlation.png_",
    ]
    with open(f"{OUT}/report.md", "w") as f:
        f.write("\n".join(lines))


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


# ---------- MAIN ----------
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--demo", action="store_true", help="use synthetic data (offline)")
    p.add_argument("--csv", help="path to your own CSV with columns: date, bitcoin, ethereum, stellar")
    args = p.parse_args()

    if args.demo:
        raw, source = load_demo(), "SYNTHETIC DEMO DATA (not real prices)"
    elif args.csv:
        raw, source = load_csv(args.csv), f"CSV file: {args.csv}"
    else:
        raw, source = load_live(), "CoinGecko API (USD, daily)"

    prices = clean(raw)
    returns, summary, corr = analyse(prices)
    checks = validate(prices, returns)

    os.makedirs(OUT, exist_ok=True)
    prices.to_csv(f"{OUT}/clean_prices.csv")
    summary.to_csv(f"{OUT}/summary.csv")
    charts(prices, returns, corr)
    write_report(summary, corr, checks, source)
    print(f"\nDone. Open the '{OUT}' folder for the report, charts and CSVs.\n")
    print(summary)
    if not all(ok for _, ok in checks):
        sys.exit("Some validation checks failed. Review the data before using results.")


if __name__ == "__main__":
    main()