"""Heterogeneous SaaS free-trial & tiered pricing normalizer.

Normalizes structurally incompatible SaaS monetization schemes into comparable:
- 12-Month Effective Total Cost of Ownership (TCO)
- Trial Friction Score (0-100, using illustrative 10 / 20 / 30 step defaults)
- Review-Before-Write Human-in-the-Loop (HITL) safety gate audit
- Actionable product-iteration recommendations

# [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
This sanitized showcase exposes the normalization schema and illustrative 10 / 20 / 30
step friction defaults. Live Computer-Use pricing-page capture scripts, calibrated
conversion-elasticity scoring weights, and proprietary vendor SKU mappings are withheld.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
import math
from typing import Any, Sequence


class PricingModelType(str, Enum):
    """Supported SaaS pricing archetypes."""

    PER_SEAT_MONTHLY = "PER_SEAT_MONTHLY"
    WEEKLY_CREDIT_PACK = "WEEKLY_CREDIT_PACK"
    SUBSCRIBER_GATED_ADDON = "SUBSCRIBER_GATED_ADDON"
    TIERED_ORG_SITE = "TIERED_ORG_SITE"


@dataclass(frozen=True)
class TrialGateProfile:
    """Self-serve onboarding and HITL safety properties of a SaaS trial."""

    has_free_trial: bool
    trial_days: int
    requires_credit_card: bool
    requires_existing_subscription: bool
    requires_sales_call: bool
    has_hitl_review_before_write: bool
    trial_notes: str = ""


@dataclass(frozen=True)
class VendorPricingPlan:
    """Normalized specification of a synthetic vendor's monetization and trial structure."""

    vendor_id: str
    vendor_name: str
    plan_name: str
    model_type: PricingModelType
    trial_profile: TrialGateProfile
    # Per-seat parameters
    monthly_price_per_seat_usd: float = 0.0
    annual_prepay_discount_pct: float = 0.0
    # Weekly credit-pack parameters
    base_monthly_platform_usd: float = 0.0
    weekly_replenished_credits: int = 0
    topup_pack_credits: int = 0
    topup_pack_price_usd: float = 0.0
    # Subscriber-gated AI add-on parameters
    addon_monthly_per_seat_usd: float = 0.0
    required_core_monthly_usd: float = 0.0
    core_pricing_basis: str = "per_seat"  # "per_seat" | "flat_org"
    # Single-site vs. multi-site org parameters
    single_site_monthly_usd: float = 0.0
    multi_site_base_monthly_usd: float = 0.0
    multi_site_included_sites: int = 1
    extra_site_monthly_usd: float = 0.0


@dataclass(frozen=True)
class UsageScenario:
    """Buyer workload profile used to evaluate 12-month effective TCO apples-to-apples."""

    scenario_name: str
    seats: int
    sites: int
    monthly_ai_credits_needed: int
    billing_cycle_months: int = 12
    annual_prepay: bool = False
    has_existing_core_subscription: bool = False


@dataclass(frozen=True)
class NormalizedPricingAssessment:
    """Comparable TCO, trial friction breakdown, and PM iteration guidance for one vendor."""

    vendor_id: str
    vendor_name: str
    plan_name: str
    model_type: PricingModelType
    billing_cycle_months: int
    base_platform_cost_usd: float
    variable_addon_or_topup_cost_usd: float
    total_effective_tco_usd: float
    effective_monthly_per_seat_usd: float
    effective_monthly_per_site_usd: float
    topup_packs_required: int
    trial_friction_score: int
    trial_friction_band: str
    friction_breakdown: dict[str, int]
    hitl_safety_gap: bool
    math_notes: str
    product_recommendations: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize assessment to JSON-friendly primitives."""
        raw = asdict(self)
        raw["model_type"] = self.model_type.value
        return raw


def _validate_scenario(scenario: UsageScenario) -> None:
    if scenario.seats < 1:
        raise ValueError("UsageScenario.seats must be >= 1")
    if scenario.sites < 1:
        raise ValueError("UsageScenario.sites must be >= 1")
    if scenario.monthly_ai_credits_needed < 0:
        raise ValueError("UsageScenario.monthly_ai_credits_needed must be >= 0")
    if scenario.billing_cycle_months < 1:
        raise ValueError("UsageScenario.billing_cycle_months must be >= 1")


def compute_trial_friction(profile: TrialGateProfile) -> tuple[int, str, dict[str, int]]:
    """Compute a 0-100 Trial Friction Score using illustrative 10 / 20 / 30 step defaults.

    # [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
    Calibrated PLG funnel-drop weights and automated Computer-Use trial-flow capture
    scripts are withheld; simple 10 / 20 / 30 step defaults are shown for structure.
    """
    breakdown: dict[str, int] = {}

    if not profile.has_free_trial:
        breakdown["no_free_trial"] = 30
    else:
        if profile.trial_days < 7:
            breakdown["short_trial_under_7d"] = 10
        elif profile.trial_days < 14:
            breakdown["short_trial_7_to_13d"] = 10
        else:
            breakdown["trial_duration_adequate"] = 0

    if profile.requires_credit_card:
        breakdown["credit_card_gate"] = 20

    if profile.requires_existing_subscription:
        breakdown["existing_subscriber_lock_gate"] = 20

    if profile.requires_sales_call:
        breakdown["sales_call_provisioning_gate"] = 20

    if not profile.has_hitl_review_before_write:
        breakdown["missing_hitl_review_before_write_gate"] = 10

    raw_score = sum(breakdown.values())
    score = min(100, raw_score)

    if score <= 15:
        band = "LOW_FRICTION_PLG"
    elif score <= 40:
        band = "MODERATE_FRICTION"
    elif score <= 65:
        band = "HIGH_FRICTION"
    else:
        band = "SEVERE_LOCK_IN_FRICTION"

    return score, band, breakdown


def normalize_vendor_pricing(
    plan: VendorPricingPlan,
    scenario: UsageScenario,
) -> NormalizedPricingAssessment:
    """Normalize a heterogeneous vendor plan against a buyer `UsageScenario`."""
    _validate_scenario(scenario)
    months = scenario.billing_cycle_months
    discount_factor = (
        1.0 - (plan.annual_prepay_discount_pct / 100.0)
        if scenario.annual_prepay and plan.annual_prepay_discount_pct > 0
        else 1.0
    )

    base_cost = 0.0
    variable_cost = 0.0
    topup_packs = 0
    math_notes = ""

    if plan.model_type == PricingModelType.PER_SEAT_MONTHLY:
        base_cost = plan.monthly_price_per_seat_usd * scenario.seats * months * discount_factor
        math_notes = (
            f"{scenario.seats} seats x ${plan.monthly_price_per_seat_usd:.2f}/mo x {months} mo"
            + (f" x (1 - {plan.annual_prepay_discount_pct:.0f}% annual discount)" if discount_factor < 1.0 else "")
        )

    elif plan.model_type == PricingModelType.WEEKLY_CREDIT_PACK:
        base_cost = plan.base_monthly_platform_usd * months * discount_factor
        weeks_in_horizon = 52.0 * (months / 12.0)
        included_credits = int(math.floor(plan.weekly_replenished_credits * weeks_in_horizon))
        total_credits_needed = scenario.monthly_ai_credits_needed * months
        shortfall = max(0, total_credits_needed - included_credits)
        if shortfall > 0:
            if plan.topup_pack_credits <= 0:
                raise ValueError(
                    f"Plan '{plan.vendor_name}' has credit shortfall ({shortfall}) but topup_pack_credits <= 0."
                )
            topup_packs = math.ceil(shortfall / plan.topup_pack_credits)
            variable_cost = topup_packs * plan.topup_pack_price_usd
        math_notes = (
            f"Base ${plan.base_monthly_platform_usd:.2f}/mo x {months} mo; "
            f"needed {total_credits_needed} credits vs {included_credits} replenished "
            f"({plan.weekly_replenished_credits}/wk x {weeks_in_horizon:.1f} wk) -> "
            f"{topup_packs} top-up packs x ${plan.topup_pack_price_usd:.2f}"
        )

    elif plan.model_type == PricingModelType.SUBSCRIBER_GATED_ADDON:
        if not scenario.has_existing_core_subscription:
            if plan.core_pricing_basis == "per_seat":
                base_cost = plan.required_core_monthly_usd * scenario.seats * months * discount_factor
            elif plan.core_pricing_basis == "flat_org":
                base_cost = plan.required_core_monthly_usd * scenario.sites * months * discount_factor
            else:
                raise ValueError(f"Unsupported core_pricing_basis: {plan.core_pricing_basis}")
        variable_cost = plan.addon_monthly_per_seat_usd * scenario.seats * months * discount_factor
        core_desc = (
            "existing core subscription waived ($0 incremental)"
            if scenario.has_existing_core_subscription
            else f"mandatory core platform (${base_cost:.2f})"
        )
        math_notes = (
            f"AI add-on {scenario.seats} seats x ${plan.addon_monthly_per_seat_usd:.2f}/mo x {months} mo + {core_desc}"
        )

    elif plan.model_type == PricingModelType.TIERED_ORG_SITE:
        if scenario.sites <= 1:
            base_cost = plan.single_site_monthly_usd * months * discount_factor
            math_notes = f"Single-site flat fee ${plan.single_site_monthly_usd:.2f}/mo x {months} mo"
        else:
            extra_sites = max(0, scenario.sites - plan.multi_site_included_sites)
            base_cost = plan.multi_site_base_monthly_usd * months * discount_factor
            variable_cost = extra_sites * plan.extra_site_monthly_usd * months * discount_factor
            math_notes = (
                f"Multi-site base ${plan.multi_site_base_monthly_usd:.2f}/mo "
                f"(incl. {plan.multi_site_included_sites} sites) + {extra_sites} extra sites "
                f"x ${plan.extra_site_monthly_usd:.2f}/mo x {months} mo"
            )
    else:
        raise ValueError(f"Unsupported PricingModelType: {plan.model_type}")

    total_tco = round(base_cost + variable_cost, 2)
    base_cost_r = round(base_cost, 2)
    variable_cost_r = round(variable_cost, 2)
    eff_monthly_per_seat = round(total_tco / (months * scenario.seats), 2)
    eff_monthly_per_site = round(total_tco / (months * scenario.sites), 2)

    friction_score, friction_band, friction_breakdown = compute_trial_friction(plan.trial_profile)
    hitl_gap = not plan.trial_profile.has_hitl_review_before_write

    recommendations: list[str] = []
    if plan.trial_profile.requires_credit_card:
        recommendations.append(
            "Remove upfront credit-card gate on free trial to increase self-serve evaluator activation."
        )
    if plan.trial_profile.requires_existing_subscription:
        recommendations.append(
            "Decouple standalone AI sandbox trial from core platform subscription lock to capture greenfield buyers."
        )
    if not plan.trial_profile.has_free_trial or plan.trial_profile.requires_sales_call:
        recommendations.append(
            "Ship an instant synthetic-data sandbox so teams can test output quality before booking a sales call."
        )
    if hitl_gap:
        recommendations.append(
            "Add a mandatory review-before-write HITL confirmation diff so AI drafts never overwrite live records silently."
        )
    if (
        plan.model_type == PricingModelType.WEEKLY_CREDIT_PACK
        and total_tco > 0
        and (variable_cost_r / total_tco) >= 0.25
    ):
        recommendations.append(
            "Overage credit top-ups exceed 25% of effective TCO; introduce pooled monthly org credits to reduce budget anxiety."
        )
    if (
        plan.model_type == PricingModelType.TIERED_ORG_SITE
        and scenario.sites > plan.multi_site_included_sites
    ):
        recommendations.append(
            "Offer volume step-downs on extra-site fees to remain competitive in multi-site enterprise rollouts."
        )
    if not recommendations:
        recommendations.append(
            "Maintain low-friction PLG onboarding and highlight predictable 12-month TCO in competitive battlecards."
        )

    return NormalizedPricingAssessment(
        vendor_id=plan.vendor_id,
        vendor_name=plan.vendor_name,
        plan_name=plan.plan_name,
        model_type=plan.model_type,
        billing_cycle_months=months,
        base_platform_cost_usd=base_cost_r,
        variable_addon_or_topup_cost_usd=variable_cost_r,
        total_effective_tco_usd=total_tco,
        effective_monthly_per_seat_usd=eff_monthly_per_seat,
        effective_monthly_per_site_usd=eff_monthly_per_site,
        topup_packs_required=topup_packs,
        trial_friction_score=friction_score,
        trial_friction_band=friction_band,
        friction_breakdown=friction_breakdown,
        hitl_safety_gap=hitl_gap,
        math_notes=math_notes,
        product_recommendations=tuple(recommendations),
    )


def compare_pricing_catalog(
    plans: Sequence[VendorPricingPlan],
    scenario: UsageScenario,
) -> list[NormalizedPricingAssessment]:
    """Evaluate all vendor plans against the same scenario, sorted by lowest effective TCO."""
    assessments = [normalize_vendor_pricing(plan, scenario) for plan in plans]
    return sorted(assessments, key=lambda item: (item.total_effective_tco_usd, item.trial_friction_score))


def format_pricing_markdown_table(assessments: Sequence[NormalizedPricingAssessment]) -> str:
    """Render a normalized 12-month TCO and Trial Friction comparison table."""
    lines = [
        "| Vendor | Pricing Archetype | 12m Effective TCO (USD) | Eff. $/Seat/Mo | Trial Friction | HITL Safe? |",
        "| :--- | :--- | ---: | ---: | :--- | :--- |",
    ]
    for item in assessments:
        hitl_label = "YES" if not item.hitl_safety_gap else "NO (Gap)"
        lines.append(
            f"| {item.vendor_name} ({item.plan_name}) | `{item.model_type.value}` | "
            f"${item.total_effective_tco_usd:,.2f} | ${item.effective_monthly_per_seat_usd:,.2f} | "
            f"{item.trial_friction_score}/100 (`{item.trial_friction_band}`) | {hitl_label} |"
        )
    return "\n".join(lines)


def build_synthetic_pricing_catalog() -> tuple[VendorPricingPlan, ...]:
    """Return 6 fictional SaaS pricing plans spanning all 4 heterogeneous monetization archetypes."""
    return (
        VendorPricingPlan(
            vendor_id="vendor-alphanote",
            vendor_name="AlphaNote",
            plan_name="Pro Seat",
            model_type=PricingModelType.PER_SEAT_MONTHLY,
            monthly_price_per_seat_usd=29.0,
            annual_prepay_discount_pct=15.0,
            trial_profile=TrialGateProfile(
                has_free_trial=True,
                trial_days=14,
                requires_credit_card=True,
                requires_existing_subscription=False,
                requires_sales_call=False,
                has_hitl_review_before_write=False,
                trial_notes="14-day trial gated by credit card; auto-publishes notes without review diff.",
            ),
        ),
        VendorPricingPlan(
            vendor_id="vendor-betaflow",
            vendor_name="BetaFlow",
            plan_name="Credit Flex",
            model_type=PricingModelType.WEEKLY_CREDIT_PACK,
            base_monthly_platform_usd=99.0,
            weekly_replenished_credits=250,
            topup_pack_credits=500,
            topup_pack_price_usd=45.0,
            annual_prepay_discount_pct=10.0,
            trial_profile=TrialGateProfile(
                has_free_trial=True,
                trial_days=7,
                requires_credit_card=False,
                requires_existing_subscription=False,
                requires_sales_call=False,
                has_hitl_review_before_write=True,
                trial_notes="7-day no-CC trial with weekly credit cap and review-before-write modal.",
            ),
        ),
        VendorPricingPlan(
            vendor_id="vendor-gammaworkspace",
            vendor_name="GammaWorkspace",
            plan_name="Suite AI Add-On",
            model_type=PricingModelType.SUBSCRIBER_GATED_ADDON,
            addon_monthly_per_seat_usd=18.0,
            required_core_monthly_usd=35.0,
            core_pricing_basis="per_seat",
            annual_prepay_discount_pct=10.0,
            trial_profile=TrialGateProfile(
                has_free_trial=True,
                trial_days=14,
                requires_credit_card=False,
                requires_existing_subscription=True,
                requires_sales_call=False,
                has_hitl_review_before_write=True,
                trial_notes="AI trial unlocked only for paid GammaWorkspace core subscribers.",
            ),
        ),
        VendorPricingPlan(
            vendor_id="vendor-deltaassist",
            vendor_name="DeltaAssist",
            plan_name="Org Site Tier",
            model_type=PricingModelType.TIERED_ORG_SITE,
            single_site_monthly_usd=240.0,
            multi_site_base_monthly_usd=450.0,
            multi_site_included_sites=2,
            extra_site_monthly_usd=160.0,
            annual_prepay_discount_pct=12.0,
            trial_profile=TrialGateProfile(
                has_free_trial=False,
                trial_days=0,
                requires_credit_card=False,
                requires_existing_subscription=False,
                requires_sales_call=True,
                has_hitl_review_before_write=False,
                trial_notes="Sales-assisted pilot only; batch API sync writes directly without preview.",
            ),
        ),
        VendorPricingPlan(
            vendor_id="vendor-epsiloncopilot",
            vendor_name="EpsilonCopilot",
            plan_name="Sovereign Team",
            model_type=PricingModelType.PER_SEAT_MONTHLY,
            monthly_price_per_seat_usd=34.0,
            annual_prepay_discount_pct=15.0,
            trial_profile=TrialGateProfile(
                has_free_trial=True,
                trial_days=14,
                requires_credit_card=False,
                requires_existing_subscription=False,
                requires_sales_call=False,
                has_hitl_review_before_write=True,
                trial_notes="14-day cardless trial with mandatory human-in-the-loop review-before-write.",
            ),
        ),
        VendorPricingPlan(
            vendor_id="vendor-zetaplan",
            vendor_name="ZetaPlan",
            plan_name="Campus Multi-Site",
            model_type=PricingModelType.TIERED_ORG_SITE,
            single_site_monthly_usd=180.0,
            multi_site_base_monthly_usd=360.0,
            multi_site_included_sites=3,
            extra_site_monthly_usd=110.0,
            annual_prepay_discount_pct=10.0,
            trial_profile=TrialGateProfile(
                has_free_trial=True,
                trial_days=5,
                requires_credit_card=True,
                requires_existing_subscription=False,
                requires_sales_call=False,
                has_hitl_review_before_write=True,
                trial_notes="Short 5-day card-gated trial; explicit approval step before publishing.",
            ),
        ),
    )
