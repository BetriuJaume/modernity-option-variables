import pandas as pd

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