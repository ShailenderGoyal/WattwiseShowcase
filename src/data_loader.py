"""
data_loader.py — simple CSV/JSON data loading utilities.
These are low-complexity helpers; expect Low energy tier from WattWise.
"""
import csv
import json
import os
from typing import Any


def load_csv(filepath: str) -> list[dict]:
    """Read a CSV file and return rows as a list of dicts."""
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_json(filepath: str) -> Any:
    """Read a JSON file."""
    with open(filepath, encoding="utf-8") as f:
        return json.load(f)


def save_json(data: Any, filepath: str) -> None:
    """Write data to a JSON file."""
    os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def normalise_record(record: dict) -> dict:
    """Strip whitespace from all string values in a record."""
    return {k: v.strip() if isinstance(v, str) else v for k, v in record.items()}
