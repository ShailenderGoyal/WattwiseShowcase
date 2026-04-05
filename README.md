# WattWise Showcase — Energy-Aware Data Pipeline

A demo Python project showing the **WattWise PR Bot** in action.

WattWise analyses the energy impact of every code change and posts two
PR comments: a block-level diff for developers and a business-impact
summary for energy managers. A GitHub status check blocks the merge if
the regression exceeds configured thresholds.

## Demo PRs in this repo

| PR | Branch | What it shows |
|----|--------|---------------|
| [Regression] | `feature/naive-search` | Introduces O(n²/n³) algorithms → 🔴 High blocks detected → manager approval required |
| [Improvement] | `feature/optimized-pipeline` | Replaces inefficient code → 🟢 net improvement → gate passes automatically |

## Project layout

```
src/
  data_loader.py   # Low energy  — simple I/O helpers
  processor.py     # Medium energy — grouping, sorting, stats
  analytics.py     # Medium energy — aggregation, reporting
tests/
  test_processor.py
```

## WattWise configuration

See [.wattwise.yml](.wattwise.yml) — energy gate thresholds and manager list.

To add yourself as an energy manager, add your GitHub username under `managers:`.
Approve/reject PRs with `/wattwise approve` or `/wattwise reject [reason]`.

## Running the tests locally

```bash
python tests/test_processor.py
```
