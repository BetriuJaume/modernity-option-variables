import pandas as pd

def calculate_volume_rank(data: pd.DataFrame) -> pd.DataFrame:
    data_aux = data.copy()

    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]
    four_days_pre_earnings = four_days_pre_earnings[["volume", "right", "timestamp_date", "moneyness", "earnings_date"]]

    atm = four_days_pre_earnings.loc[four_days_pre_earnings["moneyness"] == 0]
    atm_grouped = (
        atm.groupby("timestamp_date", as_index=False)
        .agg({
            "earnings_date": "first",
            "volume": "mean"
        })
    )

    atm_grouped = atm_grouped.sort_values("timestamp_date")
    atm_grouped["volume-1"] = atm_grouped["volume"].shift(1)
    atm_grouped["volume-2"] = atm_grouped["volume"].shift(2)
    atm_grouped["volume-3"] = atm_grouped["volume"].shift(3)
    atm_grouped["volume-4"] = atm_grouped["volume"].shift(4)

    atm_grouped["vol_max"] = atm_grouped[["volume", "volume-1", "volume-2", "volume-3", "volume-4"]].max(axis=1, skipna=False)
    atm_grouped["vol_min"] = atm_grouped[["volume", "volume-1", "volume-2", "volume-3", "volume-4"]].min(axis=1, skipna=False)

    atm_grouped["volume_event_rank"] = (atm_grouped["volume"] - atm_grouped["vol_min"]) / (atm_grouped["vol_max"] - atm_grouped["vol_min"])

    atm_grouped = atm_grouped[["timestamp_date", "volume_event_rank"]]
    atm_grouped.columns = ["timestamp", "volume_event_rank"]

    return atm_grouped

def calculate_otm_atm_volume_ratio(data: pd.DataFrame) -> pd.DataFrame:

    data_aux = data.copy()

    four_days_pre_earnings = data_aux.loc[data["timestamp_date"] == data_aux["four_days_pre_earnings"]]
    no_moneyness = four_days_pre_earnings.loc[four_days_pre_earnings["moneyness"] == -1]

    no_moneyness["v*m"] = no_moneyness["volume"] * (-no_moneyness["moneyness_pct"])
    no_moneyness = no_moneyness[["v*m", "volume", "moneyness", "moneyness_pct", "timestamp_date"]]

    no_moneyness["daily_otm_weighted_volume"] = no_moneyness.groupby("timestamp_date")["v*m"].transform("sum")
    
    moneyness_0 = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0)]
    moneyness_0["daily_atm_volume"] = moneyness_0.groupby("timestamp_date")["volume"].transform("sum")

    moneyness_0 = moneyness_0[["timestamp_date", "daily_atm_volume"]]

    no_moneyness = no_moneyness.merge(moneyness_0, left_on = "timestamp_date", right_on = "timestamp_date", how="left")
    no_moneyness["otm/atm"] = no_moneyness["daily_otm_weighted_volume"] / no_moneyness["daily_atm_volume"]

    no_moneyness = no_moneyness[["timestamp_date", "otm/atm"]]
    no_moneyness = no_moneyness.drop_duplicates(subset="timestamp_date")

    no_moneyness.columns = ["timestamp", "otm/atm"]

    return no_moneyness

