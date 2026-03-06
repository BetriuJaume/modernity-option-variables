# Options Variables Dataset Generator

This project computes a set of **options-derived variables around earnings events for multiple tickers**.  
It processes option and stock data, calculates several metrics (IV skew, IV kurtosis, liquidity, gamma exposure, etc.), and outputs a **final dataset in CSV format**.

---

# Project Structure

```

project/
│
├── main.py
├── helpers.py
├── variable_functions.py
├── requirements.txt
│
├── options/
│   ├── options_data/
│   └── stock_daily/
│
└── results/

```

---

# Required Folder Setup

Before running the project, create the following folders manually:

```

options/options_data
options/stock_daily
results

````

Example command:

```bash
mkdir -p options/options_data
mkdir -p options/stock_daily
mkdir -p results
````

These folders are required because the project expects to read and write files from them.

---

# Data folders

The project expects the **input datasets inside the `options` directory**:

```
options/
│
├── options_data/     # Options parquet files
└── stock_daily/      # Stock CSV files
```

### Example file naming

```
options/options_data/AAPL_options_with_oi.parquet
options/stock_daily/AAPL_full_1day_adjsplitdiv.csv
```

---

# Output

After execution, the script generates the dataset:

```
results/variables_df.csv
```

This file contains the following variables:

* `timestamp`
* `iv_skew`
* `iv_kurtosis`
* `otm/atm`
* `liquidity`
* `iv_event_rank`
* `volume_event_rank`
* `net_gamma`
* `hist_move`
* `ticker`

---

# Environment Setup

## 1. Create Conda Environment

```bash
conda create -n options-env python=3.10
```

Activate the environment:

```bash
conda activate options-env
```

---

## 2. Install Dependencies

Inside the conda environment install the required Python packages using **pip**:

```bash
pip install -r requirements.txt
```

---

# Running the Project

Execute the main script:

```bash
python main.py
```

The script will:

1. Read tickers from the `options/options_data` folder
2. Load the corresponding options and stock datasets
3. Compute the variables
4. Merge all results into a single dataset
5. Save the dataset to:

```
results/variables_df.csv
```

During execution, the console will display the tickers being processed.

Example output:

```
Processing ticker AAPL
Processing ticker MSFT
Processing ticker NVDA
```

If stock data is missing for a ticker, the script will notify it and skip that ticker.

---

# Variables Calculated

| Variable                 | Description                                                                               |
| ------------------------ | ----------------------------------------------------------------------------------------- |
| **IV Skew**              | Relative difference between 25-delta put and call implied volatility normalized by ATM IV |
| **IV Kurtosis**          | Measure of volatility smile curvature using 10-delta options                              |
| **OTM/ATM Volume Ratio** | Ratio of weighted OTM option volume relative to ATM volume                                |
| **Liquidity**            | Relative bid-ask spread for ATM options                                                   |
| **IV Event Rank**        | Relative rank of ATM implied volatility compared to previous earnings events              |
| **Volume Event Rank**    | Relative rank of ATM option volume compared to previous events                            |
| **Net Gamma**            | Net gamma exposure scaled by market capitalization                                        |
| **Historical Move**      | Median historical stock move across the previous five earnings cycles                     |

All variables are calculated **four trading days before earnings announcements**.

---

# Notes

The code suppresses warnings related to:

* `FutureWarning`
* `SettingWithCopyWarning`

### Options data must include fields such as:

* `delta`
* `gamma`
* `volume`
* `implied_vol`
* `open_interest`
* `moneyness`
* `earnings_date`
* `timestamp`

### Stock data must include:

* `date`
* `close`

---

# Requirements

Dependencies are listed in:

```
requirements.txt
```

Typical dependencies include:

* pandas
* numpy
* pandas-market-calendars

```
