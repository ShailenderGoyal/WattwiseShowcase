"""
processor.py — data cleaning and transformation pipeline.
Contains Medium-energy blocks: list iteration, grouping, sorting.
"""
import statistics
from collections import defaultdict
from typing import Any


def clean_records(records: list[dict]) -> list[dict]:
    """Drop records with missing required fields and normalise types."""
    required = {"id", "value", "category"}
    cleaned = []
    for rec in records:
        if not required.issubset(rec.keys()):
            continue
        try:
            rec["value"] = float(rec["value"])
            rec["id"] = int(rec["id"])
            cleaned.append(rec)
        except (ValueError, TypeError):
            continue
    return cleaned


def group_by_category(records: list[dict]) -> dict[str, list[dict]]:
    """Group records by the 'category' field."""
    groups: dict[str, list] = defaultdict(list)
    for rec in records:
        groups[rec["category"]].append(rec)
    return dict(groups)


def sort_by_value(records: list[dict], descending: bool = True) -> list[dict]:
    """Sort records by the 'value' field."""
    return sorted(records, key=lambda r: r["value"], reverse=descending)


def compute_category_stats(groups: dict[str, list[dict]]) -> dict[str, dict]:
    """Compute min, max, mean for each category."""
    stats = {}
    for category, recs in groups.items():
        values = [r["value"] for r in recs]
        stats[category] = {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": sum(values) / len(values),
        }
    return stats


def filter_outliers(records: list[dict], z_threshold: float = 2.5) -> list[dict]:
    """Remove records whose value is more than z_threshold standard deviations from mean.
    Uses statistics.mean/stdev from stdlib — lower energy than manual two-pass calc.
    """
    if not records:
        return []
    values = [r["value"] for r in records]
    if len(values) < 2:
        return records
    mean = statistics.mean(values)
    std = statistics.stdev(values)
    if std == 0:
        return records
    return [r for r in records if abs(r["value"] - mean) / std <= z_threshold]


def deduplicate(records: list[dict], key: str = "id") -> list[dict]:
    """Remove duplicate records by key using a dict — O(n) instead of O(n^2)."""
    seen: dict = {}
    for rec in records:
        k = rec.get(key)
        if k not in seen:
            seen[k] = rec
    return list(seen.values())
