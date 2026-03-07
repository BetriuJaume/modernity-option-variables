# Options Variables Dataset Generator

This project computes a set of **options-derived variables around earnings events for multiple tickers**.  
It processes options and stock datasets, calculates several financial metrics (IV skew, IV kurtosis, liquidity, gamma exposure, momentum, etc.), and produces a **single dataset containing all variables per earnings event**.

The final dataset is saved as a CSV file and can be used for **quantitative research, modeling, or backtesting strategies around earnings events**.

---

# Project Architecture

The repository follows a **layered architecture** to separate responsibilities:

```

src/options_dataset_generator
│
├── main.py                 # CLI entrypoint
├── config.py               # Configuration loader
│
├── application/
│   └── pipeline.py         # Orchestrates the workflow
│
├── domain/
│   ├── models.py           # Dataset schema definitions
│   └── variables/
│       ├── **init**.py     # Variable computation interface
│       ├── iv.py           # IV skew, IV kurtosis, IV rank
│       ├── volume.py       # OTM/ATM volume ratio, volume rank
│       ├── liquidity.py    # Bid–ask liquidity metric
│       ├── gamma.py        # Net gamma exposure
│       ├── historical_move.py
│       └── momentum.py     # Pre-earnings price momentum
│
├── infrastructure/
│   ├── calendar.py         # Trading-day calendar utilities
│   ├── loaders.py          # Data loading and preprocessing
│   ├── writers.py          # Dataset writing utilities
│   └── paths.py            # Filesystem path helpers
│
└── utils/
└── dates.py            # Generic date helpers

```

This architecture keeps responsibilities clearly separated:

| Layer | Responsibility |
|------|------|
| **main** | CLI entrypoint |
| **application** | Workflow orchestration |
| **domain** | Financial logic and variable computation |
| **infrastructure** | IO, calendars, filesystem |
| **utils** | Small reusable helpers |

---

# Folder Structure

```

project/
│
├── configs/
│   └── default.yml
│
├── data/
│   ├── raw/
│   │   ├── options_data/
│   │   └── stock_daily/
│   │
│   └── processed/
│       └── variables_df.csv
│
├── scripts/
│   └── run_pipeline.sh
│
├── src/
│   └── options_dataset_generator/
│
├── tests/
│
├── requirements.txt
└── README.md

```

---

# Input Data

The pipeline expects two datasets:

### Options data

Stored in:

```

data/raw/options_data

```

Example filename:

```

AAPL_options_with_oi.parquet

```

Expected columns include:

| Column | Description |
|------|------|
| `timestamp` | Option snapshot timestamp |
| `earnings_date` | Earnings announcement date |
| `expiration` | Option expiration |
| `right` | CALL or PUT |
| `delta` | Option delta |
| `gamma` | Option gamma |
| `volume` | Trading volume |
| `implied_vol` | Implied volatility |
| `open_interest` | Open interest |
| `moneyness` | ATM / OTM indicator |
| `moneyness_pct` | Relative strike distance |
| `bid` | Bid price |
| `ask` | Ask price |
| `strike` | Strike price |
| `underlying_price` | Underlying stock price |
| `market_cap` | Company market capitalization |

---

### Stock data

Stored in:

```

data/raw/stock_daily

```

Example filename:

```

AAPL_full_1day_adjsplitdiv.csv

```

Expected columns:

| Column | Description |
|------|------|
| `date` | Trading date |
| `close` | Adjusted closing price |

---

# Output Dataset

After execution the pipeline produces:

```

data/processed/variables_df.csv

```

Output columns:

| Variable | Description |
|------|------|
| `timestamp` | Four trading days before earnings |
| `iv_skew` | Relative difference between 25-delta put and call IV |
| `iv_kurtosis` | Volatility smile curvature using 10-delta options |
| `otm_atm_volume_ratio` | Weighted OTM option volume relative to ATM volume |
| `liquidity` | Relative bid–ask spread for ATM options |
| `iv_event_rank` | Rank of ATM IV vs previous earnings events |
| `volume_event_rank` | Rank of ATM option volume vs previous events |
| `net_gamma` | Net gamma exposure scaled by market cap |
| `hist_move` | Median stock move over previous earnings cycles |
| `momentum` | Stock return from approximately 30 calendar days before the pre-earnings observation date to the observation date |
| `ticker` | Stock ticker |

All variables are calculated **four trading days before earnings announcements**.

---

# Configuration

The pipeline uses a YAML configuration file:

```

configs/default.yml

````

Example:

```yaml
paths:
  options_dir: data/raw/options_data
  stocks_dir: data/raw/stock_daily
  output_file: data/processed/variables_df.csv
````

---

# Environment Setup

## 1. Create a Conda environment

```bash
conda create -n options-env python=3.10
conda activate options-env
```

---

## 2. Install dependencies

```bash
pip install -r requirements.txt
```

Typical dependencies include:

* pandas
* numpy
* pandas-market-calendars
* pyyaml
* pyarrow

---

# Running the Pipeline

### Option 1 — Direct Python execution

```bash
PYTHONPATH=src python -m options_dataset_generator.main
```

---

### Option 2 — Using the provided script

```bash
./scripts/run_pipeline.sh
```

---

# Execution Flow

The pipeline performs the following steps:

1. Discover tickers from the options data directory
2. Load options and stock datasets
3. Preprocess timestamps and trading-day offsets
4. Compute variables for each ticker
5. Merge all variable datasets
6. Save the final dataset

---

# Variables Overview

## IV Skew

Measures the relative difference between **25-delta put IV and call IV** normalized by ATM IV.

Indicates the market's **downside vs upside volatility pricing**.

---

## IV Kurtosis

Measures **smile curvature** using 10-delta options.

Captures the **tail heaviness of the volatility surface**.

---

## OTM / ATM Volume Ratio

Weighted OTM option volume relative to ATM volume.

Used to detect **tail hedging demand** or speculative activity.

---

## Liquidity

Relative bid–ask spread of ATM options.

Proxy for **market liquidity conditions**.

---

## IV Event Rank

Ranks current ATM implied volatility relative to the previous **five earnings events**.

Shows whether the market is pricing an **unusually high or low move**.

---

## Volume Event Rank

Ranks ATM option volume relative to previous earnings cycles.

Used to detect **unusual options activity**.

---

## Net Gamma

Net gamma exposure of the options surface:

```
GEX = gamma × underlying_price² × open_interest
```

Net gamma:

```
-(GEX_calls − GEX_puts) / market_cap
```

Represents dealer **gamma positioning around earnings**.

---

## Historical Move

Median stock return from **four days before earnings until option expiration** over the previous five earnings cycles.

Serves as a **historical realized move benchmark**.

---

## Momentum

Pre-earnings price momentum measured approximately one month before the observation date.

The variable is defined as the stock return between:

* the close on the **pre-earnings observation date** (four trading days before earnings)
* the close on the **first trading day corresponding to approximately 30 calendar days earlier**

Momentum formula:

```
(price_t − price_1m_ago) / price_1m_ago
```

This variable captures the **recent trend of the underlying stock prior to the earnings event**.

---

# Development Notes

Key design principles:

* modular architecture
* separation of concerns
* reusable domain logic
* configuration-driven pipeline

---

# Future Improvements

Potential enhancements:

* dataset validation layer
* unit tests for variable calculations
* parquet output support
* parallel ticker processing
* experiment tracking for research workflows

---

# License

Internal research use.


