import json
import os
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def load_json_export(environment_variable: str) -> list[dict]:
    """Read an optional JSON export path configured in the environment."""
    configured_path = os.getenv(environment_variable)
    if not configured_path:
        return []

    path = Path(configured_path).expanduser()
    if not path.is_absolute():
        path = REPOSITORY_ROOT / path

    if not path.is_file():
        raise FileNotFoundError(f"{environment_variable} points to a missing file: {path}")

    with path.open("r", encoding="utf-8") as export_file:
        records = json.load(export_file)

    if not isinstance(records, list):
        raise ValueError(f"{path} must contain a JSON array of records.")
    return records
