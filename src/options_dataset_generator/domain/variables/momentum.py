import pandas as pd
import numpy as np

def calculate_momentum(data: pd.DataFrame, stocks: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate momentum at the pre-earnings observation date.

    Momentum is defined as the stock return between:
    - the close on four_days_pre_earnings
    - the close on one_month_before_pre_earnings

    The one_month_before_pre_earnings column must be created during preprocessing.

    Returns a dataframe with columns:
        - timestamp
        - momentum
    """
    df = data.copy()

    four_days_pre = df.loc[
        df["timestamp_date"] == df["four_days_pre_earnings"]
    ].copy()

    atm_calls = four_days_pre.loc[
        (four_days_pre["moneyness"] == 0) & (four_days_pre["right"] == "CALL")
    ].copy()

    atm_calls = atm_calls.merge(
        stocks.rename(columns={"close": "price_t"}),
        left_on="four_days_pre_earnings",
        right_on="date",
        how="left",
    )
    atm_calls = atm_calls.drop(columns=["date"], errors="ignore")

    atm_calls = atm_calls.merge(
        stocks.rename(
            columns={
                "date": "one_month_before_pre_earnings",
                "close": "price_1m_ago",
            }
        ),
        on="one_month_before_pre_earnings",
        how="left",
    )

    atm_calls["momentum"] = (
        atm_calls["price_t"] - atm_calls["price_1m_ago"]
    ) / atm_calls["price_1m_ago"]

    result = atm_calls[["timestamp_date", "momentum"]].drop_duplicates(
        subset="timestamp_date"
    )
    result.columns = ["timestamp", "momentum"]

    return result