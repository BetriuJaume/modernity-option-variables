from pathlib import Path


def get_project_root() -> Path:
    """
    Return the project root directory.

    Assumes this file lives in:
    src/options_dataset_generator/infrastructure/
    """
    return Path(__file__).resolve().parents[3]


def get_config_path(config_name: str = "default.yml") -> Path:
    """
    Return the path to a config file inside the configs directory.
    """
    root = get_project_root()
    return root / "configs" / config_name


def ensure_directory_exists(path: Path) -> None:
    """
    Create the directory if it does not exist.
    """
    path.mkdir(parents=True, exist_ok=True)