import pandas as pd

def calculate_historical_move(data: pd.DataFrame, stocks: pd.DataFrame) -> pd.DataFrame:
    data_aux = data.copy()

    data_aux["expiration"] = pd.to_datetime(data_aux["expiration"]).dt.date
    data_aux = data_aux.rename(columns={"close": "close_three_days_before_earnings"})

    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]
    four_days_pre_earnings_atm_calls = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0) & (four_days_pre_earnings["right"] == "CALL")]
    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls.rename(columns={"close": "close_option"})

    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls.merge(stocks, left_on="four_days_pre_earnings", right_on="date", how="left")
    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls[["timestamp_date", "close", "earnings_date", "expiration", "four_days_pre_earnings"]]
    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls.rename(columns={"close": "close_four_days_before_earnings"})

    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls.merge(stocks, left_on="expiration", right_on="date", how="left")
    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls.rename(columns={"close": "close_expiration"})

    four_days_pre_earnings_atm_calls["R%"] = (four_days_pre_earnings_atm_calls["close_expiration"] - four_days_pre_earnings_atm_calls["close_four_days_before_earnings"]) / four_days_pre_earnings_atm_calls["close_four_days_before_earnings"]
    four_days_pre_earnings_atm_calls["R%-1"] = four_days_pre_earnings_atm_calls["R%"].shift(1)
    four_days_pre_earnings_atm_calls["R%-2"] = four_days_pre_earnings_atm_calls["R%"].shift(2)
    four_days_pre_earnings_atm_calls["R%-3"] = four_days_pre_earnings_atm_calls["R%"].shift(3)
    four_days_pre_earnings_atm_calls["R%-4"] = four_days_pre_earnings_atm_calls["R%"].shift(4)
    four_days_pre_earnings_atm_calls["R%-5"] = four_days_pre_earnings_atm_calls["R%"].shift(5)

    four_days_pre_earnings_atm_calls["hist_move"] = four_days_pre_earnings_atm_calls[["R%-1", "R%-2", "R%-3", "R%-4", "R%-5"]].median(axis=1, skipna=False)

    four_days_pre_earnings_atm_calls = four_days_pre_earnings_atm_calls[["timestamp_date", "hist_move"]]
    four_days_pre_earnings_atm_calls.columns = ["timestamp", "hist_move"]

    return four_days_pre_earnings_atm_calls