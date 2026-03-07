from dataclasses import dataclass
from pathlib import Path
from typing import List
import yaml

@dataclass(frozen=True)
class PathsConfig:
    options_dir: Path
    stocks_dir: Path
    output_file: Path

@dataclass(frozen=True)
class PipelineConfig:
  file_pattern_options: str
  file_pattern_stocks: str

@dataclass(frozen=True)
class AppConfig:
    paths: PathsConfig
    pipeline: PipelineConfig

def load_config(config_path: Path) -> AppConfig:
    """Load YAML configuration and convert it into typed config objects."""

    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)

    paths = PathsConfig(
        options_dir=Path(raw["paths"]["options_dir"]),
        stocks_dir=Path(raw["paths"]["stocks_dir"]),
        output_file=Path(raw["paths"]["output_file"]),
    )

    pipeline = PipelineConfig(
        file_pattern_options = raw["pipeline"]["file_pattern_options"],
        file_pattern_stocks = raw["pipeline"]["file_pattern_stocks"]
    )

    return AppConfig(
        paths=paths,
        pipeline=pipeline
    )