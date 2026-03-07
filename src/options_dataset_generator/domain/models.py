from typing import Final

REQUIRED_OPTIONS_COLUMNS: Final[set[str]] = {
    "timestamp",
    "earnings_date",
    "expiration",
    "right",
    "delta",
    "gamma",
    "volume",
    "implied_vol",
    "open_interest",
    "moneyness",
    "moneyness_pct",
    "bid",
    "ask",
    "strike",
    "underlying_price",
    "market_cap",
}

REQUIRED_STOCK_COLUMNS: Final[set[str]] = {
    "date",
    "close",
}

OUTPUT_COLUMNS: Final[list[str]] = [
    "timestamp",
    "iv_skew",
    "iv_kurtosis",
    "otm_atm_volume_ratio",
    "liquidity",
    "iv_event_rank",
    "volume_event_rank",
    "net_gamma",
    "hist_move",
    "ticker",
]