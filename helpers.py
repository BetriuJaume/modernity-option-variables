import pandas as pd
import numpy as np
import pandas_market_calendars as mcal
from datetime import date, timedelta
from typing import List, Tuple
from functools import reduce
from pathlib import Path
from pandas_market_calendars.market_calendar import MarketCalendar

def get_calendar() -> MarketCalendar:
    return mcal.get_calendar('CBOE_Equity_Options')

def load_trading_days(min_date: date, max_date: date, calendar: MarketCalendar) -> List[date]:
    """Pre-charge the trading days"""

    buffer_start = min_date - timedelta(days=60)
    buffer_end = max_date + timedelta(days=60)

    schedule = calendar.schedule(start_date=buffer_start, end_date=buffer_end)
    
    return sorted([d.date() for d in schedule.index])

def calculate_diff_trading_days(earnings_dates: pd.Series, offset: int, calendar: MarketCalendar) -> np.ndarray[date]:

    min_date = earnings_dates.min()
    max_date = earnings_dates.max()
    trading_days_list = load_trading_days(min_date - timedelta(days=30), max_date + timedelta(days=30), calendar)

    earn = pd.to_datetime(earnings_dates).dt.normalize()
    td = pd.to_datetime(trading_days_list).to_numpy()
    pos = np.searchsorted(td, earn.to_numpy(), side="left")
    idx = pos + offset
    idx = np.clip(idx, 0, len(td) - 1)

    return pd.to_datetime(td[idx]).date

def get_tickers(path: str) -> List[str]:
    folder = Path(path)
    files = [f.name for f in folder.iterdir() if f.is_file()]
    return [f.split("_")[0] for f in files]

def get_data(folder_path_options: str, folder_path_stocks: str, ticker: str) -> Tuple[pd.DataFrame]:
    calendar = get_calendar()

    options = pd.read_parquet(f"{folder_path_options}/{ticker}_options_with_oi.parquet")
    options["four_days_pre_earnings"] = calculate_diff_trading_days(earnings_dates=options["earnings_date"], offset=-4, calendar=calendar)
    options["timestamp_date"] = pd.to_datetime(options["timestamp"]).dt.date

    stocks = pd.read_csv(f"{folder_path_stocks}/{ticker}_full_1day_adjsplitdiv.csv")[["date", "close"]]
    stocks["date"] = pd.to_datetime(stocks["date"]).dt.date

    return (options, stocks)