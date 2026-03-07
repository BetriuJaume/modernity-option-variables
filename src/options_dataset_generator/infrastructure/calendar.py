from datetime import date, timedelta
from typing import List

import numpy as np
import pandas as pd
import pandas_market_calendars as mcal
from pandas_market_calendars.market_calendar import MarketCalendar


def get_calendar(calendar_name: str) -> MarketCalendar:
    """Return the market calendar."""
    return mcal.get_calendar(calendar_name)


def load_trading_days(
    min_date: date,
    max_date: date,
    calendar: MarketCalendar,
) -> List[date]:
    """
    Preload trading days around the target interval.

    A buffer is used to ensure offsets (e.g. -4 trading days)
    can be computed safely near the boundaries.
    """

    buffer_start = min_date - timedelta(days=60)
    buffer_end = max_date + timedelta(days=60)

    schedule = calendar.schedule(start_date=buffer_start, end_date=buffer_end)

    return sorted([d.date() for d in schedule.index])


def calculate_trading_day_offset(
    earnings_dates: pd.Series,
    offset: int,
    calendar: MarketCalendar,
) -> pd.Series:
    """
    Compute a trading-day offset from earnings dates.

    Example:
        offset = -4 → four trading days before earnings.
    """

    min_date = earnings_dates.min()
    max_date = earnings_dates.max()

    trading_days = load_trading_days(
        min_date=min_date,
        max_date=max_date,
        calendar=calendar,
    )

    earnings = pd.to_datetime(earnings_dates).dt.normalize()

    trading_days_array = pd.to_datetime(trading_days).to_numpy()

    positions = np.searchsorted(
        trading_days_array,
        earnings.to_numpy(),
        side="left",
    )

    shifted_positions = positions + offset

    shifted_positions = np.clip(
        shifted_positions,
        0,
        len(trading_days_array) - 1,
    )

    return pd.to_datetime(trading_days_array[shifted_positions]).date

def calculate_trading_day_offset_from_anchor(
    anchor_dates: pd.Series,
    offset: int,
    calendar: MarketCalendar,
) -> pd.Series:
    """
    Shift anchor dates by a number of calendar days and map each result
    to the next available trading day.

    Example:
        anchor_date = 2024-02-09
        calendar_day_offset = -30

        2024-02-09 - 30 calendar days = 2024-01-10
        result = first trading day on or after 2024-01-10
    """
    normalized_anchor = pd.to_datetime(anchor_dates).dt.normalize()

    shifted_dates = normalized_anchor + pd.to_timedelta(offset, unit="D")

    min_date = shifted_dates.min().date()
    max_date = shifted_dates.max().date()

    trading_days = load_trading_days(
        min_date=min_date,
        max_date=max_date,
        calendar=calendar
    )

    trading_days_array = pd.to_datetime(trading_days).to_numpy()

    positions = np.searchsorted(
        trading_days_array,
        shifted_dates.to_numpy(),
        side="left",
    )
    positions = np.clip(positions, 0, len(trading_days_array) - 1)

    return pd.to_datetime(trading_days_array[positions]).date