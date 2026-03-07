import pandas as pd
from typing import List

from options_dataset_generator.config import AppConfig
from options_dataset_generator.infrastructure.loaders import (
    discover_tickers,
    load_options_data,
    load_stock_data,
    preprocess_options_data,
    preprocess_stocks_data
)
from options_dataset_generator.infrastructure.writers import save_dataset
from options_dataset_generator.domain.variables import calculate_all_variables


def run_pipeline(config: AppConfig) -> pd.DataFrame:
    """
    Main orchestration pipeline.

    Steps:
    1. Discover tickers from the options directory
    2. Load options and stock data
    3. Compute all variables
    4. Merge ticker datasets
    5. Save final dataset
    """

    tickers = discover_tickers(config.paths.options_dir)
    print("Found %s tickers", len(tickers))

    results: List[pd.DataFrame] = []

    for ticker in tickers:
        print(f"Processing ticker {ticker}")

        try:
            options = load_options_data(
                config.paths.options_dir,
                ticker,
                config.pipeline.file_pattern_options,
            )

            stocks = load_stock_data(
                config.paths.stocks_dir,
                ticker,
                config.pipeline.file_pattern_stocks,
            )

            options = preprocess_options_data(options)
            stocks = preprocess_stocks_data(stocks)

        except FileNotFoundError:
            print(f"Missing stock data for ticker {ticker}")
            continue

        variables_df = calculate_all_variables(options, stocks, ticker)

        variables_df["ticker"] = ticker
        results.append(variables_df)

    if not results:
        print("No datasets were generated")
        final_dataset = pd.DataFrame()
    else:
        final_dataset = pd.concat(results, ignore_index=True)

    save_dataset(
        final_dataset,
        config.paths.output_file,
        index=False
    )

    print("Dataset saved to {config.paths.output_file}")

    return final_dataset