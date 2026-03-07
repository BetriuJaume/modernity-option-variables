from pathlib import Path

import pandas as pd

from options_dataset_generator.infrastructure.paths import ensure_directory_exists


def save_dataset(
    df: pd.DataFrame,
    output_path: Path,
    index: bool = False,
) -> None:
    """
    Save the final dataset to CSV, ensuring the parent directory exists.
    """
    ensure_directory_exists(output_path.parent)
    df.to_csv(output_path, index=index)