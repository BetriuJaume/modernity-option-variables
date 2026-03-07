from pathlib import Path
import pandas as pd

from options_dataset_generator.infrastructure.calendar import (
    calculate_trading_day_offset,
    calculate_trading_day_offset_from_anchor,
    get_calendar,
)

def discover_tickers(options_dir: Path) -> list[str]:
    """
    Discover ticker symbols from files in the options directory.

    Expected filename example:
        AAPL_options_with_oi.parquet
    """
    files = [file.name for file in options_dir.iterdir() if file.is_file()]
    tickers = [file.split("_")[0] for file in files]
    return sorted(set(tickers))

def load_options_data(
    options_dir: Path,
    ticker: str,
    file_pattern: str,
) -> pd.DataFrame:
    """
    Load options data for one ticker.
    """
    file_path = options_dir / file_pattern.format(ticker=ticker)
    options = pd.read_parquet(file_path)

    return options

def load_stock_data(
    stocks_dir: Path,
    ticker: str,
    file_pattern: str,
) -> pd.DataFrame:
    """
    Load stock daily data for one ticker.
    """
    file_path = stocks_dir / file_pattern.format(ticker=ticker)
    stocks = pd.read_csv(file_path, usecols=["date", "close"])

    return stocks

def preprocess_options_data(
    options: pd.DataFrame,
) -> pd.DataFrame:
    """
    Add derived date fields used across the pipeline.
    """
    df = options.copy()

    calendar = get_calendar('CBOE_Equity_Options')

    df["four_days_pre_earnings"] = calculate_trading_day_offset(
        earnings_dates=df["earnings_date"],
        offset=-4,
        calendar=calendar
    )
    df["one_month_before_pre_earnings"] = calculate_trading_day_offset_from_anchor(
        anchor_dates=df["four_days_pre_earnings"],
        offset=-30,
        calendar=calendar,
    )

    df["timestamp_date"] = pd.to_datetime(df["timestamp"]).dt.date
    df["earnings_date"] = pd.to_datetime(df["earnings_date"]).dt.date
    df["expiration"] = pd.to_datetime(df["expiration"]).dt.date

    return df

def preprocess_stocks_data(stocks: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize stock daily data types.
    """
    df = stocks.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    return df

