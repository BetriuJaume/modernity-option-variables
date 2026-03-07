import pandas as pd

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