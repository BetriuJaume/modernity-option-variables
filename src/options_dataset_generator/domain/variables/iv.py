import pandas as pd

def calculate_iv_skew(data: pd.DataFrame) -> pd.DataFrame:
    
    data_aux = data.copy()

    data_aux["distance_to_delta"] = 0.0
    data_aux.loc[data_aux["right"] == "PUT", "distance_to_delta"] = (data_aux["delta"]-(-0.25)).abs()
    data_aux.loc[data_aux["right"] == "CALL", "distance_to_delta"] = (data_aux["delta"]-(0.25)).abs()

    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]

    put = four_days_pre_earnings.loc[(four_days_pre_earnings["right"] == "PUT")]
    call = four_days_pre_earnings.loc[(four_days_pre_earnings["right"] == "CALL")]

    put = put.loc[
        put.groupby("timestamp_date")["distance_to_delta"].idxmin()
    ]

    call = call.loc[
        call.groupby("timestamp_date")["distance_to_delta"].idxmin()
    ]

    implied_vol_put_atm = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0) & (four_days_pre_earnings["right"] == "PUT")]
    implied_vol_call_atm = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0) & (four_days_pre_earnings["right"] == "CALL")]

    implied_vol_put_atm = implied_vol_put_atm[["id", "timestamp_date", "implied_vol"]]
    implied_vol_put_atm.columns = ["id_put", "timestamp_date_put", "implied_vol_put"]

    implied_vol_call_atm = implied_vol_call_atm[["id", "timestamp_date", "implied_vol"]]
    implied_vol_call_atm.columns = ["id_call", "timestamp_date_call", "implied_vol_call"]

    implied_vol_atm = implied_vol_call_atm.merge(implied_vol_put_atm, left_on="timestamp_date_call", right_on="timestamp_date_put", how="left")

    implied_vol_atm["implied_vol_atm"] = (implied_vol_atm["implied_vol_call"] + implied_vol_atm["implied_vol_put"]) / 2

    put = put[["id", "timestamp_date", "implied_vol"]]
    put.columns = ["id_put_delta", "timestamp_date_put_delta", "implied_vol_put_delta"]

    call = call[["id", "timestamp_date", "implied_vol"]]
    call.columns = ["id_call_delta", "timestamp_date_call_delta", "implied_vol_call_delta"]

    iv_skew = put.merge(call, left_on="timestamp_date_put_delta", right_on="timestamp_date_call_delta", how="left")
    iv_skew = iv_skew.merge(implied_vol_atm, left_on="timestamp_date_put_delta", right_on="timestamp_date_put")

    iv_skew["iv_skew"] = (iv_skew["implied_vol_put_delta"] - iv_skew["implied_vol_call_delta"]) / iv_skew["implied_vol_atm"]

    iv_skew = iv_skew[["timestamp_date_put_delta", "iv_skew"]]
    iv_skew.columns = ["timestamp", "iv_skew"]

    return iv_skew

def calculate_iv_kurtosis(data: pd.DataFrame) -> pd.DataFrame:

    data_aux = data.copy()

    data_aux["distance_to_delta_01"] = 0.0
    data_aux.loc[data_aux["right"] == "PUT", "distance_to_delta_01"] = (data_aux["delta"]-(-0.1)).abs()
    data_aux.loc[data_aux["right"] == "CALL", "distance_to_delta_01"] = (data_aux["delta"]-(0.1)).abs()

    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]

    put = four_days_pre_earnings.loc[(four_days_pre_earnings["right"] == "PUT")]
    call = four_days_pre_earnings.loc[(four_days_pre_earnings["right"] == "CALL")]

    put = put.loc[
        put.groupby("timestamp_date")["distance_to_delta_01"].idxmin()
    ]

    call = call.loc[
        call.groupby("timestamp_date")["distance_to_delta_01"].idxmin()
    ]

    implied_vol_put_atm = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0) & (four_days_pre_earnings["right"] == "PUT")]
    implied_vol_call_atm = four_days_pre_earnings.loc[(four_days_pre_earnings["moneyness"] == 0) & (four_days_pre_earnings["right"] == "CALL")]

    implied_vol_put_atm = implied_vol_put_atm[["id", "timestamp_date", "implied_vol"]]
    implied_vol_put_atm.columns = ["id_put", "timestamp_date_put", "implied_vol_put"]

    implied_vol_call_atm = implied_vol_call_atm[["id", "timestamp_date", "implied_vol"]]
    implied_vol_call_atm.columns = ["id_call", "timestamp_date_call", "implied_vol_call"]

    implied_vol_atm = implied_vol_call_atm.merge(implied_vol_put_atm, left_on="timestamp_date_call", right_on="timestamp_date_put", how="left")

    implied_vol_atm["implied_vol_atm"] = (implied_vol_atm["implied_vol_call"] + implied_vol_atm["implied_vol_put"]) / 2

    put = put[["id", "timestamp_date", "implied_vol"]]
    put.columns = ["id_put_delta", "timestamp_date_put_delta", "implied_vol_put_delta"]

    call = call[["id", "timestamp_date", "implied_vol"]]
    call.columns = ["id_call_delta", "timestamp_date_call_delta", "implied_vol_call_delta"]

    iv_kurtosis = put.merge(call, left_on="timestamp_date_put_delta", right_on="timestamp_date_call_delta", how="left")
    iv_kurtosis = iv_kurtosis.merge(implied_vol_atm, left_on="timestamp_date_put_delta", right_on="timestamp_date_put")

    iv_kurtosis["iv_kurtosis"] = ((iv_kurtosis["implied_vol_put_delta"] - iv_kurtosis["implied_vol_call_delta"]) / (2 * iv_kurtosis["implied_vol_atm"])) -1

    iv_kurtosis = iv_kurtosis[["timestamp_date_put_delta", "iv_kurtosis"]]
    iv_kurtosis.columns = ["timestamp", "iv_kurtosis"]

    return iv_kurtosis

def calculate_iv_rank(data: pd.DataFrame) -> pd.DataFrame:
    data_aux = data.copy()

    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]
    four_days_pre_earnings = four_days_pre_earnings[["implied_vol", "right", "timestamp_date", "moneyness", "earnings_date"]]

    atm = four_days_pre_earnings.loc[four_days_pre_earnings["moneyness"] == 0]
    atm_grouped = (
        atm.groupby("timestamp_date", as_index=False)
        .agg({
            "earnings_date": "first",
            "implied_vol": "mean"
        })
    )

    atm_grouped = atm_grouped.sort_values("timestamp_date")
    atm_grouped["implied_vol-1"] = atm_grouped["implied_vol"].shift(1)
    atm_grouped["implied_vol-2"] = atm_grouped["implied_vol"].shift(2)
    atm_grouped["implied_vol-3"] = atm_grouped["implied_vol"].shift(3)
    atm_grouped["implied_vol-4"] = atm_grouped["implied_vol"].shift(4)

    atm_grouped["iv_max"] = atm_grouped[["implied_vol", "implied_vol-1", "implied_vol-2", "implied_vol-3", "implied_vol-4"]].max(axis=1, skipna=False)
    atm_grouped["iv_min"] = atm_grouped[["implied_vol", "implied_vol-1", "implied_vol-2", "implied_vol-3", "implied_vol-4"]].min(axis=1, skipna=False)

    atm_grouped["iv_event_rank"] = (atm_grouped["implied_vol"] - atm_grouped["iv_min"]) / (atm_grouped["iv_max"] - atm_grouped["iv_min"])

    atm_grouped = atm_grouped[["timestamp_date", "iv_event_rank"]]
    atm_grouped.columns = ["timestamp", "iv_event_rank"]

    return atm_grouped