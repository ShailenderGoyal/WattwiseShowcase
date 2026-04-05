"""
search.py — record search and deduplication utilities.

NOTE: This is an intentionally naive first-pass implementation using
brute-force algorithms. WattWise will flag these as High-energy blocks.
"""


def find_duplicates(records: list[dict], key: str = "id") -> list[dict]:
    """
    Find all duplicate records by comparing every pair.
    O(n^2) — naive brute force, flagged High by WattWise.
    """
    duplicates = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            if records[i].get(key) == records[j].get(key):
                if records[i] not in duplicates:
                    duplicates.append(records[i])
                if records[j] not in duplicates:
                    duplicates.append(records[j])
    return duplicates


def find_correlated_triples(values: list[float], tolerance: float = 0.01) -> list[tuple]:
    """
    Find all triples (a, b, c) where a + b ≈ c.
    O(n^3) — extremely expensive, will be flagged High.
    """
    results = []
    n = len(values)
    for i in range(n):
        for j in range(n):
            for k in range(n):
                if i != j and j != k and i != k:
                    if abs(values[i] + values[j] - values[k]) <= tolerance:
                        results.append((values[i], values[j], values[k]))
    return results


def naive_sort_records(records: list[dict], key: str = "value") -> list[dict]:
    """
    Bubble sort implementation — O(n^2).
    Built-in sorted() should be used instead.
    """
    data = list(records)
    n = len(data)
    for i in range(n):
        for j in range(0, n - i - 1):
            if data[j].get(key, 0) > data[j + 1].get(key, 0):
                data[j], data[j + 1] = data[j + 1], data[j]
    return data


def cross_join_filter(
    left: list[dict],
    right: list[dict],
    predicate,
) -> list[tuple]:
    """
    Nested-loop join — O(n*m). Use indexed lookup for large datasets.
    """
    results = []
    for l_rec in left:
        for r_rec in right:
            if predicate(l_rec, r_rec):
                results.append((l_rec, r_rec))
    return results
