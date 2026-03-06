import pandas as pd
from functools import reduce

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

def calculate_ratio_weighted_volume_otm_atm(data: pd.DataFrame) -> pd.DataFrame:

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

def calculate_liquidity(data: pd.DataFrame) -> pd.DataFrame:
    data_aux = data.copy() 
    
    four_days_pre_earnings = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]
    bid_ask = four_days_pre_earnings[["timestamp_date", "right", "bid", "ask", "moneyness"]]

    bid_ask["mid"] = (bid_ask["bid"] + bid_ask["ask"]) / 2
    bid_ask_atm = bid_ask.loc[bid_ask["moneyness"] == 0]

    aggregated = bid_ask_atm.groupby("timestamp_date")[["bid", "ask", "mid"]].sum()
    aggregated["liquidity"] = (aggregated["ask"] - aggregated["bid"]) / (aggregated["mid"])
    aggregated = aggregated.reset_index()
    aggregated = aggregated[["timestamp_date", "liquidity"]]
    aggregated.columns = ["timestamp", "liquidity"]

    return aggregated

def calculate_iv_rank(data: pd.DataFrame) -> pd.DataFrame:
    data_aux = data.copy()

    four_days_pre_earnings = data.loc[data["timestamp_date"] == data["four_days_pre_earnings"]]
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

def calculate_net_gamma(data: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Calculate Net Gamma Exposure per date.
    GEX = gamma * underlying_price^2 * open_interest
    net_gamma = -(SUM(GEX_call) - SUM(GEX_put)) / market_cap
    """
    data_aux = data.copy()

    four_days_pre = data_aux.loc[data_aux["timestamp_date"] == data_aux["four_days_pre_earnings"]]

    # Group by date + strike and validate exactly one CALL and one PUT per group
    pair_counts = (
        four_days_pre.groupby(["timestamp_date", "strike", "right"])
        .size()
        .reset_index(name="count")
    )
    duplicates = pair_counts.loc[pair_counts["count"] > 1]
    if not duplicates.empty:
        print(f"[ERROR] {ticker}: duplicate call/put found per (date, strike). Manual review needed.")
        print(duplicates.to_string())
        raise ValueError(f"{ticker} has duplicate options per (date, strike, right). Cannot compute GEX.")

    # Pivot to get one row per (date, strike) with CALL and PUT side by side
    calls = four_days_pre.loc[four_days_pre["right"] == "CALL",
        ["timestamp_date", "strike", "gamma", "underlying_price", "open_interest", "market_cap"]
    ].copy()
    puts = four_days_pre.loc[four_days_pre["right"] == "PUT",
        ["timestamp_date", "strike", "gamma", "underlying_price", "open_interest"]
    ].copy()

    calls.columns = ["timestamp_date", "strike", "gamma_call", "underlying_price", "oi_call", "market_cap"]
    puts.columns = ["timestamp_date", "strike", "gamma_put", "underlying_price_put", "oi_put"]

    merged = calls.merge(puts, on=["timestamp_date", "strike"], how="outer")

    # Fill missing side with 0 GEX (missing call or put at a given strike)
    merged["gamma_call"] = merged["gamma_call"].fillna(0)
    merged["oi_call"] = merged["oi_call"].fillna(0)
    merged["gamma_put"] = merged["gamma_put"].fillna(0)
    merged["oi_put"] = merged["oi_put"].fillna(0)

    # Resolve underlying_price and market_cap from whichever side is present
    merged["underlying_price"] = merged["underlying_price"].fillna(merged["underlying_price_put"])
    merged["market_cap"] = merged["market_cap"].ffill()
    merged.drop(columns=["underlying_price_put"], inplace=True)

    # GEX per strike
    merged["gex_call"] = merged["gamma_call"] * (merged["underlying_price"] ** 2) * merged["oi_call"]
    merged["gex_put"]  = merged["gamma_put"]  * (merged["underlying_price"] ** 2) * merged["oi_put"]

    # Aggregate per date
    daily = merged.groupby("timestamp_date").agg(
        gex_call_sum=("gex_call", "sum"),
        gex_put_sum=("gex_put", "sum"),
        market_cap=("market_cap", "first")
    ).reset_index()

    daily["net_gamma"] = -(daily["gex_call_sum"] - daily["gex_put_sum"]) / daily["market_cap"]

    result = daily[["timestamp_date", "net_gamma"]]
    result.columns = ["timestamp", "net_gamma"]
    return result

def calculate_variables(options: pd.DataFrame, stocks: pd.DataFrame, ticker: str) -> pd.DataFrame:
    dataframes_list = [
        calculate_iv_skew(options),
        calculate_iv_kurtosis(options),
        calculate_ratio_weighted_volume_otm_atm(options),
        calculate_liquidity(options),
        calculate_iv_rank(options),
        calculate_volume_rank(options),
        calculate_net_gamma(options, ticker),
        calculate_historical_move(options, stocks)
    ]

    variables_df = reduce(lambda left, right: left.merge(right, on="timestamp", how="left"), dataframes_list)

    return variables_df