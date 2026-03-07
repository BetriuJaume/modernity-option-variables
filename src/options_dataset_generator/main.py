import warnings
import pandas as pd
from pathlib import Path

from options_dataset_generator.config import load_config
from options_dataset_generator.application.pipeline import run_pipeline

# Suppress warnings globally
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=pd.errors.SettingWithCopyWarning)

def main() -> None:
    """CLI entrypoint for the options variables dataset generator."""

    config_path = Path("configs/default.yml")
    print(f"Using config file: {config_path}")
    config = load_config(config_path)

    run_pipeline(config)
    print("Pipeline finished successfully")

if __name__ == "__main__":
    main()