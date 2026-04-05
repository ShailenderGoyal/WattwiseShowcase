"""
comment_builder.py — renders developer and manager PR comments as GitHub-flavoured markdown.
"""
from __future__ import annotations

from typing import List, Tuple

from diff_analyser import BlockDiff  # type: ignore
from cost import compute_co2_delta_kg  # type: ignore

# Unique HTML markers to allow finding and editing existing bot comments
DEV_COMMENT_MARKER = "<!-- wattwise-dev-comment -->"
MGR_COMMENT_MARKER = "<!-- wattwise-mgr-comment -->"

TIER_EMOJI = {"Low": "🟢", "Medium": "🟡", "High": "🔴", "Unknown": "⚪"}
CHANGE_EMOJI = {"new": "➕", "modified": "✏️", "removed": "➖"}


def _tier_label(tier: str) -> str:
    return f"{TIER_EMOJI.get(tier, '⚪')} {tier}"


def _fmt_cost(usd: float) -> str:
    """Format a dollar amount with sign."""
    sign = "+" if usd > 0 else ""
    return f"{sign}${usd:.2f}/yr"


def _summarise(diffs: List[BlockDiff]) -> Tuple[int, int, int, float, int]:
    """Return (new_count, improved_count, regressed_count, net_cost_delta, new_high_count)."""
    new_count = sum(1 for d in diffs if d.change_type == "new")
    improved = sum(1 for d in diffs if d.cost_delta < -0.001)
    regressed = sum(1 for d in diffs if d.cost_delta > 0.001)
    net_delta = sum(d.cost_delta for d in diffs)
    new_high = sum(
        1 for d in diffs
        if d.change_type == "new" and d.head and d.head.energy_tier == "High"
    )
    return new_count, improved, regressed, net_delta, new_high


def build_developer_comment(
    diffs: List[BlockDiff],
    pr_author: str,
    require_approval: bool,
    block_on_gate_failure: bool,
    max_new_high_blocks: int,
    regression_threshold_cost: float,
) -> str:
    new_count, improved, regressed, net_delta, new_high = _summarise(diffs)

    gate_triggered = (
        new_high > max_new_high_blocks or net_delta > regression_threshold_cost
    )

    # ── Banner ──────────────────────────────────────────────────────────
    if net_delta < -0.001:
        banner = "🟢 **Energy improvement** — this PR reduces estimated energy cost."
    elif net_delta > 0.001:
        banner = "🔴 **Energy regression** — this PR increases estimated energy cost."
    else:
        banner = "⚪ **No significant energy change** detected in this PR."

    lines: List[str] = [
        DEV_COMMENT_MARKER,
        "## ⚡ WattWise Energy Gate — Developer Report",
        "",
        banner,
        "",
        f"**Net cost delta:** {_fmt_cost(net_delta)} &nbsp;|&nbsp; "
        f"**New blocks:** {new_count} &nbsp;|&nbsp; "
        f"**Improved:** {improved} &nbsp;|&nbsp; "
        f"**Regressed:** {regressed}",
        "",
    ]

    # ── Block diff table ─────────────────────────────────────────────────
    if diffs:
        lines += [
            "### Block-level energy diff",
            "",
            "| File | Block | Line | Before | After | Cost Delta |",
            "|------|-------|------|--------|-------|------------|",
        ]
        for d in sorted(diffs, key=lambda x: (x.file_path, x.start_line)):
            before_tier = _tier_label(d.base.energy_tier) if d.base else "—"
            after_tier = _tier_label(d.head.energy_tier) if d.head else "—"
            delta_str = _fmt_cost(d.cost_delta)
            change_icon = CHANGE_EMOJI.get(d.change_type, "")
            lines.append(
                f"| `{d.file_path}` | {change_icon} `{d.block_type}` "
                f"| {d.start_line} | {before_tier} | {after_tier} | {delta_str} |"
            )
        lines.append("")
    else:
        lines += ["*No block-level changes detected.*", ""]

    # ── Gate status ──────────────────────────────────────────────────────
    if gate_triggered and require_approval:
        lines += [
            "---",
            "### 🚫 Manager approval required",
            "",
        ]
        reasons: List[str] = []
        if new_high > max_new_high_blocks:
            reasons.append(
                f"- **{new_high} new High-energy block(s)** introduced "
                f"(threshold: `max_new_high_blocks: {max_new_high_blocks}` in `.wattwise.yml`)"
            )
        if net_delta > regression_threshold_cost:
            reasons.append(
                f"- **Net cost increase ${net_delta:.2f}/yr** exceeds "
                f"threshold (threshold: `regression_threshold_cost: {regression_threshold_cost}` in `.wattwise.yml`)"
            )
        lines += reasons
        lines += [""]
        if block_on_gate_failure:
            lines += [
                "> ⛔ Merge is **blocked** until an energy manager approves. "
                "They will be notified separately.",
                "",
            ]
    elif not diffs:
        pass  # nothing to report
    else:
        lines += [
            "---",
            "✅ Energy gate **passed** — no manager approval required.",
            "",
        ]

    lines += [
        "---",
        "<sub>Powered by [WattWise](https://github.com/your-org/WattWise) · "
        "Energy estimates use pre-trained ML models on AST features.</sub>",
    ]

    return "\n".join(lines)


def build_manager_comment(
    diffs: List[BlockDiff],
    pr_author: str,
    pr_number: int,
    pr_title: str,
    affected_files: List[str],
    aws_rate_kwh: float,
    manager_handles: List[str],
) -> str:
    new_count, improved, regressed, net_delta, new_high = _summarise(diffs)
    co2_delta_kg = compute_co2_delta_kg(net_delta, aws_rate_kwh)

    # Mention each manager
    mentions = " ".join(f"@{m}" for m in manager_handles) if manager_handles else ""

    lines: List[str] = [
        MGR_COMMENT_MARKER,
        "## 🔋 WattWise Energy Gate — Manager Approval Required",
        "",
    ]

    if mentions:
        lines += [f"**Attention:** {mentions}", ""]

    lines += [
        f"PR **#{pr_number}** by @{pr_author} — *{pr_title}*",
        "",
        "### Business Impact Summary",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Annual cost impact | {_fmt_cost(net_delta)} |",
        f"| CO₂ delta | {co2_delta_kg:+.3f} kg/yr |",
        f"| New High-energy blocks | {new_high} |",
        f"| Blocks improved | {improved} |",
        f"| Affected files | {len(affected_files)} |",
        "",
        "**Affected files:**",
    ]
    for f in affected_files:
        lines.append(f"- `{f}`")

    lines += [
        "",
        "---",
        "### How to respond",
        "",
        "Reply to this PR with one of the following commands:",
        "",
        "| Command | Effect |",
        "|---------|--------|",
        "| `/wattwise approve` | Approve — unblocks the merge |",
        "| `/wattwise reject [reason]` | Request changes — keeps merge blocked |",
        "",
        "> Only listed energy managers can approve or reject.",
        "",
        "---",
        "<sub>Powered by [WattWise](https://github.com/your-org/WattWise)</sub>",
    ]

    return "\n".join(lines)


def build_approval_edit(
    original_body: str,
    decision: str,       # "approved" | "rejected"
    decided_by: str,
    reason: str = "",
    timestamp: str = "",
) -> str:
    """Append a decision block to the existing manager comment."""
    if decision == "approved":
        icon = "✅"
        label = "APPROVED"
    else:
        icon = "❌"
        label = "CHANGES REQUESTED"

    decision_block = [
        "",
        "---",
        f"### {icon} Decision: {label}",
        f"**By:** @{decided_by}",
    ]
    if timestamp:
        decision_block.append(f"**At:** {timestamp}")
    if reason:
        decision_block.append(f"**Reason:** {reason}")

    return original_body + "\n" + "\n".join(decision_block)
