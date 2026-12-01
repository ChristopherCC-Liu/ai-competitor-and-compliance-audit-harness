"""Zero-dependency CLI entrypoint for the Competitor & Compliance Audit Harness."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Sequence

from competitor_audit.partnership_diligence import (
    build_synthetic_partnership_proposals,
    evaluate_partnership_batch,
    render_diligence_memo,
)
from competitor_audit.pricing_and_trial_matrix import (
    UsageScenario,
    build_synthetic_pricing_catalog,
    compare_pricing_catalog,
    format_pricing_markdown_table,
)
from competitor_audit.redline_gate import (
    audit_vendor_batch,
    build_synthetic_vendor_dossiers,
    format_redline_markdown_table,
)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="competitor-audit",
        description=(
            "Deterministic two-pass AI SaaS competitor, 4-axis data-residency redline, "
            "pricing normalization, and external partnership risk diligence CLI."
        ),
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="all",
        choices=("redline", "pricing", "partnership", "all"),
        help="Audit module to execute (default: all).",
    )
    parser.add_argument(
        "--format",
        dest="output_format",
        default="markdown",
        choices=("markdown", "json"),
        help="Output format (default: markdown).",
    )
    parser.add_argument("--seats", type=int, default=12, help="Buyer seat count for pricing TCO (default: 12).")
    parser.add_argument("--sites", type=int, default=3, help="Buyer org site count for pricing TCO (default: 3).")
    parser.add_argument(
        "--credits",
        type=int,
        default=2200,
        help="Monthly AI credits consumed for credit-pack normalization (default: 2200).",
    )
    parser.add_argument(
        "--annual-prepay",
        action="store_true",
        help="Apply annual prepay discounts where offered.",
    )
    parser.add_argument(
        "--existing-subscriber",
        action="store_true",
        help="Assume buyer already pays for core platform on subscriber-gated AI add-ons.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Execute CLI subcommands and print Markdown or JSON output to stdout."""
    args = _build_parser().parse_args(argv)

    scenario = UsageScenario(
        scenario_name="CLI_Benchmark_Scenario",
        seats=args.seats,
        sites=args.sites,
        monthly_ai_credits_needed=args.credits,
        billing_cycle_months=12,
        annual_prepay=args.annual_prepay,
        has_existing_core_subscription=args.existing_subscriber,
    )

    payload: dict[str, object] = {}
    markdown_sections: list[str] = []

    if args.command in ("redline", "all"):
        redline_results = audit_vendor_batch(build_synthetic_vendor_dossiers())
        payload["redline_audit"] = [item.to_dict() for item in redline_results]
        markdown_sections.append("## 1. Pass-2 Data-Residency & Citation Redline Audit\n")
        markdown_sections.append(format_redline_markdown_table(redline_results))

    if args.command in ("pricing", "all"):
        pricing_results = compare_pricing_catalog(build_synthetic_pricing_catalog(), scenario)
        payload["pricing_and_trial_matrix"] = [item.to_dict() for item in pricing_results]
        markdown_sections.append(
            f"\n## 2. Heterogeneous SaaS 12-Month TCO & Trial Friction Matrix "
            f"({scenario.seats} seats, {scenario.sites} sites, {scenario.monthly_ai_credits_needed} credits/mo)\n"
        )
        markdown_sections.append(format_pricing_markdown_table(pricing_results))

    if args.command in ("partnership", "all"):
        memos = evaluate_partnership_batch(build_synthetic_partnership_proposals())
        payload["partnership_diligence"] = [memo.to_dict() for memo in memos]
        markdown_sections.append("\n## 3. External Partnership & Institutional Diligence Memos\n")
        markdown_sections.append("\n\n".join(render_diligence_memo(memo) for memo in memos))

    if args.output_format == "json":
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print("\n".join(markdown_sections))

    return 0


if __name__ == "__main__":
    sys.exit(main())
