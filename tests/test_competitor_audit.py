"""Comprehensive stdlib unittest suite for the Competitor & Compliance Audit Harness."""

from __future__ import annotations

from contextlib import redirect_stdout
import io
import json
import unittest

from competitor_audit import (
    AxisStatus,
    ChannelOverlapTerms,
    ClaimStatus,
    CollaborationType,
    DiligenceDecision,
    ExclusivityTerms,
    InferenceEndpointConfig,
    IpAndPublicationTerms,
    MarketingClaim,
    OverallComplianceVerdict,
    PartnershipProposal,
    PolicyCitation,
    PreSandboxDataBoundaryTerms,
    PricingModelType,
    RiskSeverity,
    TerminationTerms,
    TrialGateProfile,
    UsageScenario,
    VendorDossier,
    VendorPricingPlan,
    audit_vendor_batch,
    audit_vendor_dossier,
    build_synthetic_partnership_proposals,
    build_synthetic_pricing_catalog,
    build_synthetic_vendor_dossiers,
    compare_pricing_catalog,
    compute_trial_friction,
    evaluate_inference_routing,
    evaluate_partnership_batch,
    evaluate_partnership_proposal,
    format_pricing_markdown_table,
    format_redline_markdown_table,
    has_valid_section_citation,
    is_vanity_claim,
    normalize_vendor_pricing,
    render_diligence_memo,
    sanitize_url,
)
from competitor_audit import cli


class TestRedlineGate(unittest.TestCase):
    """Tests for Pass-2 4-axis data-sovereignty, routing drift, and citation hygiene."""

    def setUp(self) -> None:
        self.dossiers = {d.vendor_name: d for d in build_synthetic_vendor_dossiers()}

    def test_alphanote_catches_homepage_vs_policy_contradiction_and_vanity_claim(self) -> None:
        result = audit_vendor_dossier(self.dossiers["AlphaNote"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.FAIL_MARKETING_CONTRADICTION)
        axes_by_name = {a.axis_name: a for a in result.axes}
        self.assertEqual(axes_by_name["at_rest_storage_region"].status, AxisStatus.VERIFIED_COMPLIANT)
        self.assertEqual(
            axes_by_name["ai_inference_and_speech_region"].status,
            AxisStatus.CONTRADICTION_DETECTED,
        )
        self.assertTrue(any("§5" in msg and "Region_US_East" in msg for msg in result.contradictions))

        claims = {c.claim_text: c for c in result.claim_audits}
        self.assertEqual(
            claims["Trusted by 10,000+ enterprises across the region."].status,
            ClaimStatus.UNVERIFIED_VENDOR_CLAIM,
        )
        self.assertEqual(
            claims["100% Domestic Data Residency for every workspace."].status,
            ClaimStatus.CONTRADICTED_BY_POLICY,
        )

        # Trailing punctuation on homepage and scouted URLs is cleaned
        cleaned_map = {item.raw_url: item for item in result.url_hygiene}
        self.assertEqual(
            cleaned_map["https://alphanote.example.com/."].cleaned_url,
            "https://alphanote.example.com/",
        )
        self.assertEqual(
            cleaned_map["https://alphanote.example.com/docs/compliance)."].cleaned_url,
            "https://alphanote.example.com/docs/compliance",
        )

    def test_betaflow_catches_local_first_vs_overseas_incorporation_transfer(self) -> None:
        result = audit_vendor_dossier(self.dossiers["BetaFlow"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.FAIL_MARKETING_CONTRADICTION)
        axes_by_name = {a.axis_name: a for a in result.axes}
        self.assertEqual(
            axes_by_name["subprocessor_chain_disclosure"].status,
            AxisStatus.CONTRADICTION_DETECTED,
        )
        self.assertTrue(
            any("Jurisdiction_Overseas_B" in msg for msg in result.contradictions),
            f"Expected overseas incorporation contradiction, got: {result.contradictions}",
        )

    def test_gammaworkspace_silent_inference_is_undisclosed_pending_never_compliant(self) -> None:
        result = audit_vendor_dossier(self.dossiers["GammaWorkspace"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.HOLD_UNDISCLOSED_OR_UNVERIFIED)
        axes_by_name = {a.axis_name: a for a in result.axes}
        self.assertEqual(axes_by_name["at_rest_storage_region"].status, AxisStatus.VERIFIED_COMPLIANT)
        self.assertEqual(
            axes_by_name["ai_inference_and_speech_region"].status,
            AxisStatus.UNDISCLOSED_PENDING,
        )
        self.assertEqual(
            axes_by_name["zdr_and_model_training_opt_out"].status,
            AxisStatus.UNDISCLOSED_PENDING,
        )

    def test_deltaassist_catches_cloud_global_inference_profile_routing_pitfall(self) -> None:
        result = audit_vendor_dossier(self.dossiers["DeltaAssist"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.FAIL_ROUTING_DRIFT)
        self.assertTrue(result.routing_pitfall.has_pitfall)
        self.assertIn("GLOBAL_INFERENCE_PROFILE_ROUTING_DRIFT", result.routing_pitfall.pitfall_codes)
        self.assertIn("GATEWAY_ZDR_NOT_ENABLED", result.routing_pitfall.pitfall_codes)

    def test_epsiloncopilot_passes_strict_4_axis_residency(self) -> None:
        result = audit_vendor_dossier(self.dossiers["EpsilonCopilot"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.PASS_STRICT_RESIDENCY)
        self.assertEqual(result.contradictions, ())
        self.assertFalse(result.routing_pitfall.has_pitfall)
        self.assertTrue(all(axis.status == AxisStatus.VERIFIED_COMPLIANT for axis in result.axes))
        self.assertEqual(result.required_followups, ())

    def test_zetaplan_enforces_section_citation_and_url_hygiene(self) -> None:
        result = audit_vendor_dossier(self.dossiers["ZetaPlan"])
        self.assertEqual(result.verdict, OverallComplianceVerdict.HOLD_UNDISCLOSED_OR_UNVERIFIED)
        axes_by_name = {a.axis_name: a for a in result.axes}
        self.assertEqual(axes_by_name["at_rest_storage_region"].status, AxisStatus.UNVERIFIED_CITATION)
        self.assertEqual(
            axes_by_name["ai_inference_and_speech_region"].status,
            AxisStatus.UNVERIFIED_CITATION,
        )

        url_map = {item.raw_url: item for item in result.url_hygiene}
        self.assertFalse(url_map["ftp://zetaplan.example.com/broken-legacy-policy"].is_valid)
        self.assertTrue(url_map["https://zetaplan.example.com/trust。"].was_sanitized)
        self.assertEqual(
            url_map["https://zetaplan.example.com/trust。"].cleaned_url,
            "https://zetaplan.example.com/trust",
        )

        claims = {c.claim_text: c for c in result.claim_audits}
        self.assertEqual(
            claims["50,000+ teams rely on ZetaPlan every week."].status,
            ClaimStatus.UNVERIFIED_VENDOR_CLAIM,
        )
        self.assertEqual(
            claims["Bank-grade encryption with instant regional compliance."].status,
            ClaimStatus.REJECTED_MISSING_SECTION_QUOTE,
        )

    def test_sanitize_url_preserves_balanced_parens_and_rejects_bad_inputs(self) -> None:
        balanced = sanitize_url("https://docs.example.com/Policy_(2026)")
        self.assertTrue(balanced.is_valid)
        self.assertFalse(balanced.was_sanitized)
        self.assertEqual(balanced.cleaned_url, "https://docs.example.com/Policy_(2026)")

        trailing = sanitize_url("https://docs.example.com/Policy_(2026)).")
        self.assertTrue(trailing.is_valid)
        self.assertTrue(trailing.was_sanitized)
        self.assertEqual(trailing.cleaned_url, "https://docs.example.com/Policy_(2026)")

        empty = sanitize_url("   ")
        self.assertFalse(empty.is_valid)
        self.assertEqual(empty.issue, "EMPTY_URL")

        spaced = sanitize_url("https://docs.example.com/has space")
        self.assertFalse(spaced.is_valid)

    def test_section_citation_validator_and_vanity_detector_boundaries(self) -> None:
        good = PolicyCitation(
            section_ref="Section 5.2",
            quote="All prompts are processed solely within Region_APAC_Local.",
            source_url="https://vendor.example.com/privacy",
        )
        self.assertTrue(has_valid_section_citation(good))

        bad_short = PolicyCitation(
            section_ref="§5",
            quote="Local.",
            source_url="https://vendor.example.com/privacy",
        )
        self.assertFalse(has_valid_section_citation(bad_short))
        self.assertFalse(has_valid_section_citation(None))

        self.assertTrue(is_vanity_claim("Trusted by 10,000+ enterprises worldwide"))
        self.assertTrue(is_vanity_claim("Ranked #1 AI workspace"))
        self.assertTrue(is_vanity_claim("Delivers 99.99% accuracy on drafts"))
        self.assertFalse(is_vanity_claim("Supports regional encrypted object storage."))

    def test_evaluate_inference_routing_checks_region_mismatch_and_opt_out(self) -> None:
        mismatched = InferenceEndpointConfig(
            provider_gateway="ManagedGateway_A",
            profile_type="regional_pinned",
            pinned_region="Region_EU_Central",
            zdr_enabled=True,
            training_opt_out=False,
        )
        report = evaluate_inference_routing(mismatched, "Region_APAC_Local")
        self.assertTrue(report.has_pitfall)
        self.assertIn("PINNED_REGION_MISMATCH", report.pitfall_codes)
        self.assertIn("GATEWAY_TRAINING_OPT_OUT_MISSING", report.pitfall_codes)

    def test_batch_audit_markdown_and_json_serialization(self) -> None:
        results = audit_vendor_batch(build_synthetic_vendor_dossiers())
        self.assertEqual(len(results), 6)
        md = format_redline_markdown_table(results)
        self.assertIn("| AlphaNote | `FAIL_MARKETING_CONTRADICTION` |", md)
        self.assertIn("| EpsilonCopilot | `PASS_STRICT_RESIDENCY` |", md)
        # Ensure JSON serialization succeeds without custom encoder
        encoded = json.dumps([r.to_dict() for r in results])
        self.assertIn("PASS_STRICT_RESIDENCY", encoded)


class TestPricingAndTrialMatrix(unittest.TestCase):
    """Tests for heterogeneous SaaS TCO normalization and trial friction scoring."""

    def setUp(self) -> None:
        self.plans = {p.vendor_name: p for p in build_synthetic_pricing_catalog()}

    def test_per_seat_monthly_tco_with_and_without_annual_discount(self) -> None:
        scenario_std = UsageScenario("std", seats=10, sites=1, monthly_ai_credits_needed=1000)
        res_std = normalize_vendor_pricing(self.plans["AlphaNote"], scenario_std)
        # 10 seats * $29 * 12 = $3,480.00
        self.assertAlmostEqual(res_std.total_effective_tco_usd, 3480.00)
        self.assertAlmostEqual(res_std.effective_monthly_per_seat_usd, 29.00)
        self.assertTrue(res_std.hitl_safety_gap)

        scenario_disc = UsageScenario(
            "disc", seats=10, sites=1, monthly_ai_credits_needed=1000, annual_prepay=True
        )
        res_disc = normalize_vendor_pricing(self.plans["AlphaNote"], scenario_disc)
        # 15% discount -> $2,958.00
        self.assertAlmostEqual(res_disc.total_effective_tco_usd, 2958.00)

    def test_weekly_credit_pack_topup_math_and_overage_recommendation(self) -> None:
        # BetaFlow: $99/mo base ($1,188/yr), 250 credits/wk * 52 = 13,000 credits/yr.
        # Need 2,200/mo * 12 = 26,400 credits -> shortfall 13,400 -> ceil(13400/500) = 27 packs * $45 = $1,215
        scenario = UsageScenario("heavy", seats=8, sites=1, monthly_ai_credits_needed=2200)
        res = normalize_vendor_pricing(self.plans["BetaFlow"], scenario)
        self.assertEqual(res.topup_packs_required, 27)
        self.assertAlmostEqual(res.base_platform_cost_usd, 1188.00)
        self.assertAlmostEqual(res.variable_addon_or_topup_cost_usd, 1215.00)
        self.assertAlmostEqual(res.total_effective_tco_usd, 2403.00)
        # Top-ups exceed 25% of TCO -> triggers pooled org credits recommendation
        self.assertTrue(any("exceed 25%" in rec for rec in res.product_recommendations))

    def test_weekly_credit_pack_zero_shortfall_requires_zero_topups(self) -> None:
        scenario_light = UsageScenario("light", seats=5, sites=1, monthly_ai_credits_needed=800)
        res = normalize_vendor_pricing(self.plans["BetaFlow"], scenario_light)
        self.assertEqual(res.topup_packs_required, 0)
        self.assertAlmostEqual(res.variable_addon_or_topup_cost_usd, 0.0)
        self.assertAlmostEqual(res.total_effective_tco_usd, 1188.00)

    def test_subscriber_gated_addon_includes_core_cost_for_greenfield_buyers(self) -> None:
        # GammaWorkspace: $18/seat AI addon + $35/seat mandatory core if not existing subscriber
        greenfield = UsageScenario(
            "greenfield",
            seats=10,
            sites=1,
            monthly_ai_credits_needed=1000,
            has_existing_core_subscription=False,
        )
        res_greenfield = normalize_vendor_pricing(self.plans["GammaWorkspace"], greenfield)
        # Base: 10*35*12 = 4200; Addon: 10*18*12 = 2160; Total: 6360
        self.assertAlmostEqual(res_greenfield.base_platform_cost_usd, 4200.00)
        self.assertAlmostEqual(res_greenfield.variable_addon_or_topup_cost_usd, 2160.00)
        self.assertAlmostEqual(res_greenfield.total_effective_tco_usd, 6360.00)

        existing = UsageScenario(
            "existing",
            seats=10,
            sites=1,
            monthly_ai_credits_needed=1000,
            has_existing_core_subscription=True,
        )
        res_existing = normalize_vendor_pricing(self.plans["GammaWorkspace"], existing)
        self.assertAlmostEqual(res_existing.base_platform_cost_usd, 0.00)
        self.assertAlmostEqual(res_existing.total_effective_tco_usd, 2160.00)

    def test_tiered_org_site_single_vs_multi_site_scaling(self) -> None:
        # DeltaAssist: single_site $240/mo; multi_site_base $450/mo (incl 2 sites) + $160/extra site
        one_site = UsageScenario("one", seats=10, sites=1, monthly_ai_credits_needed=500)
        res_one = normalize_vendor_pricing(self.plans["DeltaAssist"], one_site)
        self.assertAlmostEqual(res_one.total_effective_tco_usd, 2880.00)

        four_sites = UsageScenario("four", seats=20, sites=4, monthly_ai_credits_needed=500)
        res_four = normalize_vendor_pricing(self.plans["DeltaAssist"], four_sites)
        # Base: 450*12 = 5400; Extra (4-2=2): 2*160*12 = 3840; Total: 9240
        self.assertAlmostEqual(res_four.base_platform_cost_usd, 5400.00)
        self.assertAlmostEqual(res_four.variable_addon_or_topup_cost_usd, 3840.00)
        self.assertAlmostEqual(res_four.total_effective_tco_usd, 9240.00)

    def test_trial_friction_score_rubric_and_cap(self) -> None:
        # EpsilonCopilot: 14d, no CC, no subscriber lock, no sales call, HITL safe -> 0
        s_eps, band_eps, _ = compute_trial_friction(self.plans["EpsilonCopilot"].trial_profile)
        self.assertEqual(s_eps, 0)
        self.assertEqual(band_eps, "LOW_FRICTION_PLG")

        # AlphaNote: 14d (0) + CC (20) + missing HITL (10) = 30
        s_alpha, band_alpha, breakdown_alpha = compute_trial_friction(
            self.plans["AlphaNote"].trial_profile
        )
        self.assertEqual(s_alpha, 30)
        self.assertEqual(band_alpha, "MODERATE_FRICTION")
        self.assertEqual(breakdown_alpha["credit_card_gate"], 20)
        self.assertEqual(breakdown_alpha["missing_hitl_review_before_write_gate"], 10)

        # Extreme worst-case caps cleanly at 100
        worst = TrialGateProfile(
            has_free_trial=False,
            trial_days=0,
            requires_credit_card=True,
            requires_existing_subscription=True,
            requires_sales_call=True,
            has_hitl_review_before_write=False,
        )
        s_worst, band_worst, _ = compute_trial_friction(worst)
        self.assertEqual(s_worst, 100)
        self.assertEqual(band_worst, "SEVERE_LOCK_IN_FRICTION")

    def test_invalid_usage_scenario_raises_value_error(self) -> None:
        bad = UsageScenario("bad", seats=0, sites=1, monthly_ai_credits_needed=100)
        with self.assertRaises(ValueError):
            normalize_vendor_pricing(self.plans["AlphaNote"], bad)

    def test_compare_pricing_catalog_sorts_by_lowest_tco_and_renders_markdown(self) -> None:
        scenario = UsageScenario("bench", seats=12, sites=3, monthly_ai_credits_needed=2200)
        ranked = compare_pricing_catalog(build_synthetic_pricing_catalog(), scenario)
        tcos = [item.total_effective_tco_usd for item in ranked]
        self.assertEqual(tcos, sorted(tcos))
        md = format_pricing_markdown_table(ranked)
        self.assertIn("12m Effective TCO (USD)", md)
        self.assertIn("EpsilonCopilot", md)


class TestPartnershipDiligence(unittest.TestCase):
    """Tests for 5-dimension external collaboration risk evaluation."""

    def setUp(self) -> None:
        self.proposals = {p.proposal_id: p for p in build_synthetic_partnership_proposals()}

    def test_university_lab_returns_proceed_with_redlines(self) -> None:
        memo = evaluate_partnership_proposal(self.proposals["prop-horizon-lab"])
        self.assertEqual(memo.decision, DiligenceDecision.PROCEED_WITH_REDLINES)
        findings = {f.dimension_key: f for f in memo.findings}
        self.assertEqual(findings["foreground_background_ip"].severity, RiskSeverity.HIGH)
        self.assertEqual(findings["data_boundary_pre_sandbox"].severity, RiskSeverity.HIGH)
        self.assertTrue(any("30-day pre-publication" in r for r in memo.itemized_redlines))
        self.assertTrue(any("Pre-Sandbox Synthetic-Only" in r for r in memo.itemized_redlines))

    def test_industry_summit_clean_terms_return_proceed(self) -> None:
        memo = evaluate_partnership_proposal(self.proposals["prop-apex-summit"])
        self.assertEqual(memo.decision, DiligenceDecision.PROCEED)
        self.assertEqual(memo.risk_score, 0)
        self.assertEqual(memo.itemized_redlines, ())
        self.assertTrue(all(f.severity == RiskSeverity.LOW for f in memo.findings))

    def test_meridian_reseller_multiple_blockers_return_decline(self) -> None:
        memo = evaluate_partnership_proposal(self.proposals["prop-meridian-reseller"])
        self.assertEqual(memo.decision, DiligenceDecision.DECLINE)
        findings = {f.dimension_key: f for f in memo.findings}
        self.assertEqual(findings["exclusivity_and_non_compete"].severity, RiskSeverity.CRITICAL)
        self.assertEqual(findings["buyer_channel_overlap"].severity, RiskSeverity.CRITICAL)
        self.assertEqual(findings["termination_and_withdrawal"].severity, RiskSeverity.CRITICAL)
        self.assertEqual(findings["data_boundary_pre_sandbox"].severity, RiskSeverity.CRITICAL)
        self.assertGreaterEqual(len(memo.itemized_redlines), 6)

    def test_structural_background_ip_loss_alone_triggers_decline(self) -> None:
        clean = self.proposals["prop-apex-summit"]
        bad_ip = PartnershipProposal(
            proposal_id="prop-ip-grab",
            counterparty_name="Synthetic IP Grabber Corp",
            collaboration_type=CollaborationType.DATA_PILOT,
            summary="Pilot attempting to co-own pre-existing background models.",
            ip_terms=IpAndPublicationTerms(
                background_ip_strictly_retained=False,
                foreground_ip_ownership="sole_company",
                involves_public_or_academic_publication=False,
                pre_publication_review_days=30,
                trade_secret_veto_included=True,
            ),
            exclusivity_terms=clean.exclusivity_terms,
            channel_terms=clean.channel_terms,
            termination_terms=clean.termination_terms,
            data_boundary_terms=clean.data_boundary_terms,
        )
        memo = evaluate_partnership_proposal(bad_ip)
        self.assertEqual(memo.decision, DiligenceDecision.DECLINE)

    def test_explicit_non_compete_alone_triggers_decline(self) -> None:
        clean = self.proposals["prop-apex-summit"]
        non_compete = PartnershipProposal(
            proposal_id="prop-non-compete",
            counterparty_name="Synthetic Exclusive Inc",
            collaboration_type=CollaborationType.CHANNEL_CO_MARKETING,
            summary="Co-marketing draft containing explicit non-compete covenant.",
            ip_terms=clean.ip_terms,
            exclusivity_terms=ExclusivityTerms(
                explicit_non_compete=True,
                implicit_vertical_or_geo_exclusivity=False,
                exclusivity_duration_months=12,
            ),
            channel_terms=clean.channel_terms,
            termination_terms=clean.termination_terms,
            data_boundary_terms=clean.data_boundary_terms,
        )
        memo = evaluate_partnership_proposal(non_compete)
        self.assertEqual(memo.decision, DiligenceDecision.DECLINE)

    def test_invalid_channel_overlap_pct_raises_value_error(self) -> None:
        clean = self.proposals["prop-apex-summit"]
        bad_pct = PartnershipProposal(
            proposal_id="prop-bad-pct",
            counterparty_name="Invalid Pct Org",
            collaboration_type=CollaborationType.INDUSTRY_SUMMIT,
            summary="Invalid overlap pct test.",
            ip_terms=clean.ip_terms,
            exclusivity_terms=clean.exclusivity_terms,
            channel_terms=ChannelOverlapTerms(
                overlapping_buyer_segment_pct=150,
                counterparty_offers_competing_module=False,
                customer_ownership_clearly_delineated=True,
            ),
            termination_terms=clean.termination_terms,
            data_boundary_terms=clean.data_boundary_terms,
        )
        with self.assertRaises(ValueError):
            evaluate_partnership_proposal(bad_pct)

    def test_render_diligence_memo_and_batch_json_serialization(self) -> None:
        memos = evaluate_partnership_batch(build_synthetic_partnership_proposals())
        self.assertEqual(len(memos), 3)
        rendered = render_diligence_memo(memos[0])
        self.assertIn("PROCEED_WITH_REDLINES", rendered)
        self.assertIn("Itemized Negotiation Redlines", rendered)
        encoded = json.dumps([m.to_dict() for m in memos])
        self.assertIn("Meridian Enterprise Reseller Alliance", encoded)


class TestCliInterface(unittest.TestCase):
    """End-to-end smoke tests for the pure-stdlib CLI."""

    def test_cli_all_json_output_is_valid_and_complete(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli.main(["all", "--format", "json", "--seats", "10", "--sites", "2"])
        self.assertEqual(code, 0)
        parsed = json.loads(buf.getvalue())
        self.assertEqual(len(parsed["redline_audit"]), 6)
        self.assertEqual(len(parsed["pricing_and_trial_matrix"]), 6)
        self.assertEqual(len(parsed["partnership_diligence"]), 3)

    def test_cli_markdown_subcommands_execute_cleanly(self) -> None:
        for argv in (
            ["redline"],
            ["pricing", "--seats", "15", "--sites", "3", "--annual-prepay"],
            ["partnership"],
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = cli.main(argv)
            self.assertEqual(code, 0)
            self.assertGreater(len(buf.getvalue().strip()), 80)


if __name__ == "__main__":
    unittest.main()
