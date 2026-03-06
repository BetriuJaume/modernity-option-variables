import warnings
import pandas as pd

from helpers import get_tickers, get_data
from variable_functions import calculate_variables

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=pd.errors.SettingWithCopyWarning)

def main():

    variables = {}
    tickers = get_tickers("options/options_data")
    for ticker in tickers:
        print(f"Processing ticker {ticker}")
        try:
            options, stocks = get_data("options/options_data", "options/stock_daily", ticker)
        except FileNotFoundError:
            print(f"Missing stock data for ticker {ticker}")
            variables[ticker] = None
        else:
            variables_df = calculate_variables(options, stocks, ticker)
            variables[ticker] = variables_df

    dataset = pd.DataFrame(columns=['timestamp', 'iv_skew', 'iv_kurtosis', 'otm/atm', 'liquidity',
       'iv_event_rank', 'volume_event_rank', 'net_gamma', 'hist_move'])

    for ticker in variables:
        if type(variables[ticker]) == pd.DataFrame:
            variables[ticker]["ticker"] = ticker
            dataset = pd.concat([dataset, variables[ticker]], ignore_index=True)

    dataset.to_csv("results/variables_df.csv")

if __name__ == "__main__":
    main()