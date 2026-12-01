#!/usr/bin/env python3
"""End-to-end showcase runner for the AI Competitor & Compliance Audit Harness.

Runs all three deterministic Pass-2 engines over the built-in synthetic fixtures
(`AlphaNote`..`ZetaPlan` and 3 fictional external collaboration proposals) using
pure Python stdlib with zero external dependencies.

Usage:
    python3 examples/run_audit_demo.py
    python3 examples/run_audit_demo.py --json-out /tmp/demo_audit_report.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from competitor_audit import (  # noqa: E402
    UsageScenario,
    audit_vendor_batch,
    build_synthetic_partnership_proposals,
    build_synthetic_pricing_catalog,
    build_synthetic_vendor_dossiers,
    compare_pricing_catalog,
    evaluate_partnership_batch,
    format_pricing_markdown_table,
    format_redline_markdown_table,
    render_diligence_memo,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full synthetic competitor, pricing, and partnership audit demo.")
    parser.add_argument(
        "--json-out",
        type=Path,
        default=None,
        help="Optional path to write full structured JSON audit report.",
    )
    args = parser.parse_args()

    # 1. Pass-2 Data-Residency & Citation Redline Gate
    redline_results = audit_vendor_batch(build_synthetic_vendor_dossiers())
    print("=" * 88)
    print("1. TWO-PASS COMPETITOR & 4-AXIS DATA-RESIDENCY REDLINE AUDIT")
    print("=" * 88)
    print(format_redline_markdown_table(redline_results))
    print()
    for res in redline_results:
        if res.contradictions or res.routing_pitfall.has_pitfall or any(
            c.status.value != "VERIFIED_CITED" for c in res.claim_audits
        ):
            print(f"- {res.vendor_name} [{res.verdict.value}]:")
            for msg in res.contradictions:
                print(f"    * Contradiction: {msg}")
            if res.routing_pitfall.has_pitfall:
                print(f"    * Routing Pitfall: {', '.join(res.routing_pitfall.pitfall_codes)}")
            for claim in res.claim_audits:
                if claim.status.value != "VERIFIED_CITED":
                    print(f"    * Claim [{claim.status.value}]: {claim.claim_text}")
            for url_item in res.url_hygiene:
                if url_item.was_sanitized or not url_item.is_valid:
                    print(
                        f"    * URL Hygiene ({url_item.issue}): '{url_item.raw_url}' -> '{url_item.cleaned_url}'"
                    )

    # 2. Heterogeneous SaaS Pricing & Trial Friction Normalization
    scenario = UsageScenario(
        scenario_name="Mid_Market_3Site_12Seat_Standard",
        seats=12,
        sites=3,
        monthly_ai_credits_needed=2200,
        billing_cycle_months=12,
        annual_prepay=False,
        has_existing_core_subscription=False,
    )
    pricing_results = compare_pricing_catalog(build_synthetic_pricing_catalog(), scenario)
    print()
    print("=" * 88)
    print(
        f"2. HETEROGENEOUS SAAS 12-MONTH TCO & TRIAL FRICTION MATRIX "
        f"({scenario.seats} seats, {scenario.sites} sites, {scenario.monthly_ai_credits_needed} credits/mo)"
    )
    print("=" * 88)
    print(format_pricing_markdown_table(pricing_results))
    print()
    for item in pricing_results:
        print(f"- {item.vendor_name}: {item.math_notes}")
        print(f"    * Top PM Iteration Action: {item.product_recommendations[0]}")

    # 3. External Partnership & Institutional Risk Diligence
    memos = evaluate_partnership_batch(build_synthetic_partnership_proposals())
    print()
    print("=" * 88)
    print("3. EXTERNAL R&D, SUMMIT & INSTITUTIONAL PARTNERSHIP DILIGENCE")
    print("=" * 88)
    for memo in memos:
        print(render_diligence_memo(memo))
        print()

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        report = {
            "redline_audit": [r.to_dict() for r in redline_results],
            "pricing_and_trial_matrix": [p.to_dict() for p in pricing_results],
            "partnership_diligence": [m.to_dict() for m in memos],
        }
        args.json_out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote structured JSON report to {args.json_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
