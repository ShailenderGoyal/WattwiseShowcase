"""Basic tests for the data processing pipeline."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.processor import clean_records, group_by_category, compute_category_stats, filter_outliers
from src.analytics import summarise, top_n

SAMPLE = [
    {"id": "1", "value": "10.5", "category": "A"},
    {"id": "2", "value": "3.2",  "category": "B"},
    {"id": "3", "value": "7.8",  "category": "A"},
    {"id": "4", "value": "99.0", "category": "B"},  # outlier
    {"id": "5", "value": "bad",  "category": "A"},  # invalid — should be dropped
    {"id": "6", "value": "6.1",  "category": "C"},
]


def test_clean_drops_invalid():
    cleaned = clean_records(SAMPLE)
    assert len(cleaned) == 5  # "bad" value dropped
    assert all(isinstance(r["value"], float) for r in cleaned)


def test_group_by_category():
    cleaned = clean_records(SAMPLE)
    groups = group_by_category(cleaned)
    assert set(groups.keys()) == {"A", "B", "C"}
    assert len(groups["A"]) == 2


def test_compute_stats():
    cleaned = clean_records(SAMPLE)
    groups = group_by_category(cleaned)
    stats = compute_category_stats(groups)
    assert stats["A"]["count"] == 2
    assert stats["A"]["mean"] == (10.5 + 7.8) / 2


def test_filter_outliers():
    cleaned = clean_records(SAMPLE)
    filtered = filter_outliers(cleaned, z_threshold=1.5)
    # 99.0 should be removed as an outlier
    values = [r["value"] for r in filtered]
    assert 99.0 not in values


def test_summarise():
    cleaned = clean_records(SAMPLE)
    s = summarise(cleaned)
    assert s["total"] == 5
    assert s["min"] == 3.2


def test_top_n():
    cleaned = clean_records(SAMPLE)
    top = top_n(cleaned, n=2)
    assert len(top) == 2
    assert top[0]["value"] == 99.0


if __name__ == "__main__":
    test_clean_drops_invalid()
    test_group_by_category()
    test_compute_stats()
    test_filter_outliers()
    test_summarise()
    test_top_n()
    print("All tests passed.")
