import pandas as pd
from functools import reduce

from .iv import calculate_iv_skew, calculate_iv_kurtosis, calculate_iv_rank
from .volume import calculate_otm_atm_volume_ratio, calculate_volume_rank
from .liquidity import calculate_liquidity
from .gamma import calculate_net_gamma
from .historical_move import calculate_historical_move
from .momentum import calculate_momentum

def calculate_all_variables(
    options: pd.DataFrame,
    stocks: pd.DataFrame,
    ticker: str,
) -> pd.DataFrame:
    """
    Compute all variables used in the final dataset.
    Each variable is calculated independently and then merged
    on the timestamp column.
    """

    dataframes_list = [
        calculate_iv_skew(options),
        calculate_iv_kurtosis(options),
        calculate_otm_atm_volume_ratio(options),
        calculate_liquidity(options),
        calculate_iv_rank(options),
        calculate_volume_rank(options),
        calculate_net_gamma(options, ticker),
        calculate_historical_move(options, stocks),
        calculate_momentum(options, stocks)
    ]

    variables_df = reduce(
        lambda left, right: left.merge(right, on="timestamp", how="left"),
        dataframes_list,
    )

    return variables_df