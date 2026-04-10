"""
report_generator.py — generates summary reports from processed data.

This module intentionally mixes efficient patterns (Low/Medium energy)
with a few expensive aggregation patterns (Medium/High) to give the
WattWise PR bot a realistic diff to analyse.
"""
from __future__ import annotations

import csv
import io
from typing import Any


def generate_text_report(stats: dict[str, dict], title: str = "Data Report") -> str:
    """Build a formatted text report from category stats. Low energy."""
    lines = [f"=== {title} ===", ""]
    for category, s in sorted(stats.items()):
        lines.append(
            f"  {category:20s}  count={s['count']:>6}  "
            f"mean={s['mean']:>10.4f}  min={s['min']:>10.4f}  max={s['max']:>10.4f}"
        )
    lines.append("")
    lines.append(f"Total categories: {len(stats)}")
    return "\n".join(lines)


def generate_csv_report(records: list[dict], fields: list[str] | None = None) -> str:
    """Serialise records to CSV string. Low energy."""
    if not records:
        return ""
    if fields is None:
        fields = list(records[0].keys())
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue()


def cross_reference_report(
    records_a: list[dict],
    records_b: list[dict],
    key: str = "id",
) -> list[dict]:
    """
    Join two record lists on a key and return matched pairs.
    Naive O(n*m) implementation — WattWise will flag this as High energy.
    """
    results = []
    for a in records_a:
        for b in records_b:
            if a.get(key) == b.get(key):
                merged = {f"a_{k}": v for k, v in a.items()}
                merged.update({f"b_{k}": v for k, v in b.items()})
                results.append(merged)
    return results


def rank_all_pairs(records: list[dict], value_key: str = "value") -> list[tuple]:
    """
    Compute a score for every (i, j) pair and return sorted ranking.
    O(n^2) — intentionally expensive for demo purposes.
    """
    pairs = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            a = records[i].get(value_key, 0)
            b = records[j].get(value_key, 0)
            score = abs(a - b) / (a + b + 1e-9)
            pairs.append((records[i].get("id"), records[j].get("id"), round(score, 6)))
    pairs.sort(key=lambda t: t[2], reverse=True)
    return pairs


def aggregate_nested(groups: dict[str, list[dict]]) -> dict[str, Any]:
    """
    Nested aggregation across groups and sub-groups. Medium energy.
    """
    result: dict[str, Any] = {}
    for group, recs in groups.items():
        sub: dict[str, list] = {}
        for rec in recs:
            cat = rec.get("category", "unknown")
            sub.setdefault(cat, []).append(rec.get("value", 0))
        result[group] = {
            cat: {"n": len(vals), "mean": sum(vals) / len(vals)}
            for cat, vals in sub.items()
        }
    return result
