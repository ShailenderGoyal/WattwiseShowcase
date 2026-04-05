"""
analytics.py — aggregation and reporting.
Mix of Medium-energy functions; kept efficient to stay in the green zone.
"""
from typing import Any


def top_n(records: list[dict], n: int = 10) -> list[dict]:
    """Return the top-n records by value using a partial sort."""
    return sorted(records, key=lambda r: r["value"], reverse=True)[:n]


def category_share(stats: dict[str, dict]) -> dict[str, float]:
    """Return each category's share of total record count (0-1)."""
    total = sum(s["count"] for s in stats.values())
    if total == 0:
        return {}
    return {cat: s["count"] / total for cat, s in stats.items()}


def build_report(stats: dict[str, dict], shares: dict[str, float]) -> list[dict]:
    """Combine stats and shares into a flat report list, sorted by count desc."""
    report = []
    for cat, s in stats.items():
        report.append({
            "category": cat,
            "count": s["count"],
            "mean": round(s["mean"], 4),
            "min": s["min"],
            "max": s["max"],
            "share_pct": round(shares.get(cat, 0) * 100, 2),
        })
    return sorted(report, key=lambda r: r["count"], reverse=True)


def summarise(records: list[dict]) -> dict[str, Any]:
    """High-level one-shot summary of a record set."""
    if not records:
        return {"total": 0}
    values = [r["value"] for r in records]
    return {
        "total": len(records),
        "sum": round(sum(values), 4),
        "mean": round(sum(values) / len(values), 4),
        "min": min(values),
        "max": max(values),
    }
