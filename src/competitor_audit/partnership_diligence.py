"""External R&D, Summit & Institutional Collaboration Risk Evaluator.

Evaluates external collaboration proposals (university joint labs, industry summits,
channel co-marketing alliances, and data pilots) across 5 legal/commercial risk
dimensions and produces structured `PROCEED | PROCEED_WITH_REDLINES | DECLINE`
diligence memos with itemized negotiation redlines:

1. Foreground/Background IP & Publication Scope
2. Explicit/Implicit Non-Compete & Exclusivity Locks
3. Buyer-Channel Overlap
4. Unilateral Withdrawal / Termination Rights
5. Pre-Sandbox Synthetic-Only Data Boundary

# [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
This sanitized showcase demonstrates the 5-dimension diligence structure using simple
illustrative 10 / 20 / 30 step severity weights. Automated contract-clause extraction
pipelines, calibrated deal-risk weights, and the full multi-jurisdiction legal clause
pattern library are withheld as proprietary IP.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum
from typing import Any, Sequence


class CollaborationType(str, Enum):
    """External partnership or institutional collaboration category."""

    UNIVERSITY_JOINT_LAB = "UNIVERSITY_JOINT_LAB"
    INDUSTRY_SUMMIT = "INDUSTRY_SUMMIT"
    CHANNEL_CO_MARKETING = "CHANNEL_CO_MARKETING"
    DATA_PILOT = "DATA_PILOT"


class RiskSeverity(str, Enum):
    """Deterministic risk rating per diligence dimension."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class DiligenceDecision(str, Enum):
    """Executive go/no-go decision output."""

    PROCEED = "PROCEED"
    PROCEED_WITH_REDLINES = "PROCEED_WITH_REDLINES"
    DECLINE = "DECLINE"


@dataclass(frozen=True)
class IpAndPublicationTerms:
    """Dimension 1: Foreground/Background IP & Publication Scope."""

    background_ip_strictly_retained: bool
    foreground_ip_ownership: str  # "sole_company" | "joint_with_commercial_license" | "counterparty_sole" | "ambiguous"
    involves_public_or_academic_publication: bool
    pre_publication_review_days: int
    trade_secret_veto_included: bool


@dataclass(frozen=True)
class ExclusivityTerms:
    """Dimension 2: Explicit/Implicit Non-Compete & Exclusivity Locks."""

    explicit_non_compete: bool
    implicit_vertical_or_geo_exclusivity: bool
    exclusivity_duration_months: int
    most_favored_nation_or_rofr_lock: bool = False


@dataclass(frozen=True)
class ChannelOverlapTerms:
    """Dimension 3: Buyer-Channel Overlap."""

    overlapping_buyer_segment_pct: int  # 0..100
    counterparty_offers_competing_module: bool
    customer_ownership_clearly_delineated: bool


@dataclass(frozen=True)
class TerminationTerms:
    """Dimension 4: Unilateral Withdrawal / Termination Rights."""

    unilateral_convenience_exit: bool
    notice_period_days: int
    post_termination_brand_or_ip_trap: bool


@dataclass(frozen=True)
class PreSandboxDataBoundaryTerms:
    """Dimension 5: Pre-Sandbox Synthetic-Only Data Boundary."""

    synthetic_only_enforced_pre_sandbox: bool
    requests_live_customer_or_pii_before_dpa: bool
    sandbox_network_and_retention_isolated: bool


@dataclass(frozen=True)
class PartnershipProposal:
    """Complete structured input representing an external collaboration proposal."""

    proposal_id: str
    counterparty_name: str
    collaboration_type: CollaborationType
    summary: str
    ip_terms: IpAndPublicationTerms
    exclusivity_terms: ExclusivityTerms
    channel_terms: ChannelOverlapTerms
    termination_terms: TerminationTerms
    data_boundary_terms: PreSandboxDataBoundaryTerms


@dataclass(frozen=True)
class DimensionFinding:
    """Evaluation output for one of the 5 diligence dimensions."""

    dimension_key: str
    dimension_label: str
    severity: RiskSeverity
    is_hard_blocker: bool
    rationale: str
    negotiation_redlines: tuple[str, ...]


@dataclass(frozen=True)
class PartnershipDiligenceMemo:
    """Structured legal/commercial risk diligence memo."""

    proposal_id: str
    counterparty_name: str
    collaboration_type: CollaborationType
    decision: DiligenceDecision
    risk_score: int
    findings: tuple[DimensionFinding, ...]
    itemized_redlines: tuple[str, ...]
    executive_summary: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize memo into JSON-friendly primitives."""
        raw = asdict(self)
        raw["collaboration_type"] = self.collaboration_type.value
        raw["decision"] = self.decision.value
        for finding in raw["findings"]:
            finding["severity"] = RiskSeverity(finding["severity"]).value
        return raw


# [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
# Illustrative 10 / 20 / 30 step severity defaults only; calibrated commercial deal-risk
# weights and full multi-jurisdiction legal clause pattern libraries are withheld.
_SEVERITY_WEIGHT: dict[RiskSeverity, int] = {
    RiskSeverity.LOW: 0,
    RiskSeverity.MEDIUM: 10,
    RiskSeverity.HIGH: 20,
    RiskSeverity.CRITICAL: 30,
}


def _evaluate_ip_dimension(terms: IpAndPublicationTerms) -> DimensionFinding:
    redlines: list[str] = []
    reasons: list[str] = []
    severity = RiskSeverity.LOW
    hard_blocker = False

    if not terms.background_ip_strictly_retained:
        severity = RiskSeverity.CRITICAL
        hard_blocker = True
        reasons.append("Background IP ownership is not strictly preserved for each party.")
        redlines.append(
            "Insert explicit clause confirming all pre-existing Background IP (models, prompts, "
            "codebases, datasets) remains the sole property of its originating party."
        )

    if terms.foreground_ip_ownership == "counterparty_sole":
        severity = RiskSeverity.CRITICAL
        hard_blocker = True
        reasons.append("Counterparty claims sole ownership over jointly developed Foreground IP.")
        redlines.append(
            "Replace counterparty-sole Foreground IP assignment with company-owned or unrestricted "
            "perpetual commercial license for all productized derivatives."
        )
    elif terms.foreground_ip_ownership == "ambiguous":
        if severity != RiskSeverity.CRITICAL:
            severity = RiskSeverity.HIGH
        reasons.append("Foreground IP ownership is silent or ambiguous.")
        redlines.append(
            "Define Foreground IP schedule explicitly separating joint/partner deliverables from core commercial product IP."
        )
    elif terms.foreground_ip_ownership not in ("sole_company", "joint_with_commercial_license"):
        if severity != RiskSeverity.CRITICAL:
            severity = RiskSeverity.HIGH
        reasons.append(f"Unrecognized foreground IP regime '{terms.foreground_ip_ownership}'.")
        redlines.append("Clarify foreground IP ownership and commercial licensing rights in writing.")

    if terms.involves_public_or_academic_publication:
        if terms.pre_publication_review_days < 30:
            if severity == RiskSeverity.LOW:
                severity = RiskSeverity.MEDIUM
            reasons.append(
                f"Pre-publication review window ({terms.pre_publication_review_days} days) is under the 30-day minimum."
            )
            redlines.append(
                "Add a mandatory 30-day pre-publication review window for all papers, decks, and benchmarks."
            )
        if not terms.trade_secret_veto_included:
            if severity in (RiskSeverity.LOW, RiskSeverity.MEDIUM):
                severity = RiskSeverity.HIGH
            reasons.append("Missing trade-secret redaction/veto right prior to publication.")
            redlines.append(
                "Reserve unilateral right to redact confidential architecture, weights, and trade secrets prior to release."
            )

    if not reasons:
        reasons.append("Background/Foreground IP boundaries and publication controls are clean.")

    return DimensionFinding(
        dimension_key="foreground_background_ip",
        dimension_label="1. Foreground/Background IP & Publication Scope",
        severity=severity,
        is_hard_blocker=hard_blocker,
        rationale=" ".join(reasons),
        negotiation_redlines=tuple(redlines),
    )


def _evaluate_exclusivity_dimension(terms: ExclusivityTerms) -> DimensionFinding:
    redlines: list[str] = []
    reasons: list[str] = []
    severity = RiskSeverity.LOW
    hard_blocker = False

    if terms.explicit_non_compete:
        severity = RiskSeverity.CRITICAL
        hard_blocker = True
        reasons.append("Proposal embeds an explicit non-compete restriction.")
        redlines.append(
            "Strike all explicit non-compete covenants; limit restrictions solely to NDA confidentiality."
        )

    if terms.implicit_vertical_or_geo_exclusivity:
        if terms.exclusivity_duration_months >= 12:
            severity = RiskSeverity.CRITICAL
            hard_blocker = True
            reasons.append(
                f"Implicit vertical/geographic exclusivity lock lasting {terms.exclusivity_duration_months} months."
            )
        elif severity != RiskSeverity.CRITICAL:
            severity = RiskSeverity.HIGH
            reasons.append(
                f"Short-term implicit exclusivity ({terms.exclusivity_duration_months} months) constrains GTM optionality."
            )
        redlines.append(
            "Make collaboration strictly non-exclusive across all verticals, geographies, and channel partners."
        )

    if terms.most_favored_nation_or_rofr_lock:
        if severity == RiskSeverity.LOW:
            severity = RiskSeverity.MEDIUM
        reasons.append("Includes MFN pricing or Right-of-First-Refusal (ROFR) lock.")
        redlines.append("Remove MFN and ROFR clauses to preserve independent pricing and fundraising flexibility.")

    if not reasons:
        reasons.append("No explicit non-compete, implicit exclusivity, or MFN/ROFR lock detected.")

    return DimensionFinding(
        dimension_key="exclusivity_and_non_compete",
        dimension_label="2. Explicit/Implicit Non-Compete & Exclusivity Locks",
        severity=severity,
        is_hard_blocker=hard_blocker,
        rationale=" ".join(reasons),
        negotiation_redlines=tuple(redlines),
    )


def _evaluate_channel_overlap_dimension(terms: ChannelOverlapTerms) -> DimensionFinding:
    if not (0 <= terms.overlapping_buyer_segment_pct <= 100):
        raise ValueError("overlapping_buyer_segment_pct must be between 0 and 100")

    redlines: list[str] = []
    reasons: list[str] = []
    severity = RiskSeverity.LOW
    hard_blocker = False

    if terms.counterparty_offers_competing_module and terms.overlapping_buyer_segment_pct >= 50:
        severity = RiskSeverity.CRITICAL
        hard_blocker = not terms.customer_ownership_clearly_delineated
        reasons.append(
            f"High buyer-channel overlap ({terms.overlapping_buyer_segment_pct}%) with a counterparty "
            "offering a directly competing module."
        )
        redlines.append(
            "Establish clean lead-attribution firewall and prohibit counterparty from bundling competing "
            "AI modules inside co-marketed accounts."
        )
    elif terms.overlapping_buyer_segment_pct >= 40 or terms.counterparty_offers_competing_module:
        severity = RiskSeverity.HIGH if terms.counterparty_offers_competing_module else RiskSeverity.MEDIUM
        reasons.append(
            f"Moderate buyer-channel overlap ({terms.overlapping_buyer_segment_pct}%; "
            f"competing_module={terms.counterparty_offers_competing_module})."
        )
        redlines.append(
            "Document non-solicitation of introduced prospects and clear CRM attribution rules."
        )

    if not terms.customer_ownership_clearly_delineated:
        if severity == RiskSeverity.LOW:
            severity = RiskSeverity.MEDIUM
        elif severity == RiskSeverity.MEDIUM:
            severity = RiskSeverity.HIGH
        reasons.append("Customer contract and billing ownership is not explicitly delineated.")
        redlines.append(
            "Specify that end-customer subscriptions, billing relationships, and workspace data belong solely to the product vendor."
        )

    if not reasons:
        reasons.append(
            f"Buyer-channel overlap is low ({terms.overlapping_buyer_segment_pct}%) with clear customer ownership."
        )

    return DimensionFinding(
        dimension_key="buyer_channel_overlap",
        dimension_label="3. Buyer-Channel Overlap",
        severity=severity,
        is_hard_blocker=hard_blocker,
        rationale=" ".join(reasons),
        negotiation_redlines=tuple(redlines),
    )


def _evaluate_termination_dimension(terms: TerminationTerms) -> DimensionFinding:
    redlines: list[str] = []
    reasons: list[str] = []
    severity = RiskSeverity.LOW
    hard_blocker = False

    if not terms.unilateral_convenience_exit:
        severity = RiskSeverity.HIGH
        reasons.append("No unilateral termination-for-convenience right exists.")
        redlines.append(
            "Add mutual termination-for-convenience with <= 30 days written notice and zero exit penalty."
        )
    elif terms.notice_period_days > 45:
        severity = RiskSeverity.MEDIUM
        reasons.append(f"Withdrawal notice period ({terms.notice_period_days} days) is overly long.")
        redlines.append("Shorten unilateral withdrawal notice period to <= 30 days.")

    if terms.post_termination_brand_or_ip_trap:
        severity = RiskSeverity.CRITICAL if not terms.unilateral_convenience_exit else RiskSeverity.HIGH
        if severity == RiskSeverity.CRITICAL:
            hard_blocker = True
        reasons.append("Post-termination survival clauses retain perpetual brand/logo or IP usage rights.")
        redlines.append(
            "Terminate all logo, co-branding, and pilot API licenses immediately upon withdrawal or expiry."
        )

    if not reasons:
        reasons.append(
            f"Clean unilateral exit right ({terms.notice_period_days}-day notice) with no survival traps."
        )

    return DimensionFinding(
        dimension_key="termination_and_withdrawal",
        dimension_label="4. Unilateral Withdrawal / Termination Rights",
        severity=severity,
        is_hard_blocker=hard_blocker,
        rationale=" ".join(reasons),
        negotiation_redlines=tuple(redlines),
    )


def _evaluate_data_boundary_dimension(terms: PreSandboxDataBoundaryTerms) -> DimensionFinding:
    redlines: list[str] = []
    reasons: list[str] = []
    severity = RiskSeverity.LOW
    hard_blocker = False

    if terms.requests_live_customer_or_pii_before_dpa:
        severity = RiskSeverity.CRITICAL
        hard_blocker = True
        reasons.append("Counterparty requests live customer data or PII prior to executed DPA and sandbox sign-off.")
        redlines.append(
            "Hard-gate all pre-sandbox work strictly to synthetic fixtures; forbid live customer/PII transfers "
            "until security review and executed DPA are completed."
        )

    if not terms.synthetic_only_enforced_pre_sandbox:
        if severity != RiskSeverity.CRITICAL:
            severity = RiskSeverity.HIGH
        reasons.append("Agreement does not explicitly enforce synthetic-only data during pre-sandbox scoping.")
        redlines.append(
            "Insert explicit 'Pre-Sandbox Synthetic-Only Data Boundary' exhibit prohibiting real user records."
        )

    if not terms.sandbox_network_and_retention_isolated:
        if severity == RiskSeverity.LOW:
            severity = RiskSeverity.MEDIUM
        reasons.append("Sandbox environment lacks explicit isolation and post-pilot deletion SLA.")
        redlines.append(
            "Require isolated sandbox tenant with contractual 14-day data destruction certificate post-pilot."
        )

    if not reasons:
        reasons.append("Pre-sandbox synthetic-only boundary and isolated disposal controls are enforced.")

    return DimensionFinding(
        dimension_key="data_boundary_pre_sandbox",
        dimension_label="5. Pre-Sandbox Synthetic-Only Data Boundary",
        severity=severity,
        is_hard_blocker=hard_blocker,
        rationale=" ".join(reasons),
        negotiation_redlines=tuple(redlines),
    )


def evaluate_partnership_proposal(proposal: PartnershipProposal) -> PartnershipDiligenceMemo:
    """Evaluate an external collaboration proposal across all 5 legal/commercial risk dimensions."""
    findings = (
        _evaluate_ip_dimension(proposal.ip_terms),
        _evaluate_exclusivity_dimension(proposal.exclusivity_terms),
        _evaluate_channel_overlap_dimension(proposal.channel_terms),
        _evaluate_termination_dimension(proposal.termination_terms),
        _evaluate_data_boundary_dimension(proposal.data_boundary_terms),
    )

    risk_score = min(100, sum(_SEVERITY_WEIGHT[f.severity] for f in findings))
    hard_blockers = [f for f in findings if f.is_hard_blocker]
    critical_findings = [f for f in findings if f.severity == RiskSeverity.CRITICAL]
    non_low_findings = [f for f in findings if f.severity != RiskSeverity.LOW]

    all_redlines: list[str] = []
    for finding in findings:
        for redline in finding.negotiation_redlines:
            if redline not in all_redlines:
                all_redlines.append(redline)

    # Decision rule:
    # - DECLINE if >= 2 hard blockers OR >= 2 CRITICAL dimensions OR a structural IP/non-compete hard blocker
    # - PROCEED_WITH_REDLINES if any non-LOW finding (including a single fixable blocker) requires contract edits
    # - PROCEED if all 5 dimensions are LOW risk
    structural_blocker_keys = {"foreground_background_ip", "exclusivity_and_non_compete"}
    has_structural_hard_blocker = any(f.dimension_key in structural_blocker_keys for f in hard_blockers)

    if len(hard_blockers) >= 2 or len(critical_findings) >= 2 or has_structural_hard_blocker:
        decision = DiligenceDecision.DECLINE
        summary = (
            f"DECLINE '{proposal.counterparty_name}' ({proposal.collaboration_type.value}): "
            f"{len(critical_findings)} CRITICAL risk dimension(s) and {len(hard_blockers)} hard blocker(s) "
            f"(risk score {risk_score}/100). Do not sign without complete structural rewrite."
        )
    elif non_low_findings:
        decision = DiligenceDecision.PROCEED_WITH_REDLINES
        summary = (
            f"PROCEED_WITH_REDLINES for '{proposal.counterparty_name}' ({proposal.collaboration_type.value}): "
            f"{len(non_low_findings)} dimension(s) require {len(all_redlines)} itemized legal/commercial redline(s) "
            f"(risk score {risk_score}/100) prior to execution."
        )
    else:
        decision = DiligenceDecision.PROCEED
        summary = (
            f"PROCEED with '{proposal.counterparty_name}' ({proposal.collaboration_type.value}): "
            f"all 5 diligence dimensions rated LOW risk (risk score {risk_score}/100)."
        )

    return PartnershipDiligenceMemo(
        proposal_id=proposal.proposal_id,
        counterparty_name=proposal.counterparty_name,
        collaboration_type=proposal.collaboration_type,
        decision=decision,
        risk_score=risk_score,
        findings=findings,
        itemized_redlines=tuple(all_redlines),
        executive_summary=summary,
    )


def render_diligence_memo(memo: PartnershipDiligenceMemo) -> str:
    """Format a partnership diligence memo as clean Markdown."""
    lines = [
        f"### Partnership Diligence Memo: {memo.counterparty_name}",
        f"- **Proposal ID**: `{memo.proposal_id}`",
        f"- **Type**: `{memo.collaboration_type.value}`",
        f"- **Decision**: **`{memo.decision.value}`** (Risk Score: `{memo.risk_score}/100`)",
        f"- **Executive Summary**: {memo.executive_summary}",
        "",
        "| Dimension | Severity | Hard Blocker | Rationale |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for f in memo.findings:
        blocker_text = "YES" if f.is_hard_blocker else "No"
        lines.append(f"| {f.dimension_label} | `{f.severity.value}` | {blocker_text} | {f.rationale} |")

    if memo.itemized_redlines:
        lines.append("")
        lines.append("**Itemized Negotiation Redlines:**")
        for idx, redline in enumerate(memo.itemized_redlines, start=1):
            lines.append(f"{idx}. {redline}")
    return "\n".join(lines)


def evaluate_partnership_batch(
    proposals: Sequence[PartnershipProposal],
) -> list[PartnershipDiligenceMemo]:
    """Evaluate a batch of external collaboration proposals."""
    return [evaluate_partnership_proposal(p) for p in proposals]


def build_synthetic_partnership_proposals() -> tuple[PartnershipProposal, ...]:
    """Return 3 fictional collaboration proposals covering PROCEED, PROCEED_WITH_REDLINES, and DECLINE."""
    return (
        PartnershipProposal(
            proposal_id="prop-horizon-lab",
            counterparty_name="Horizon University Applied AI Lab",
            collaboration_type=CollaborationType.UNIVERSITY_JOINT_LAB,
            summary="6-month joint evaluation study on domain-specific LLM evaluation benchmarks.",
            ip_terms=IpAndPublicationTerms(
                background_ip_strictly_retained=True,
                foreground_ip_ownership="joint_with_commercial_license",
                involves_public_or_academic_publication=True,
                pre_publication_review_days=14,
                trade_secret_veto_included=False,
            ),
            exclusivity_terms=ExclusivityTerms(
                explicit_non_compete=False,
                implicit_vertical_or_geo_exclusivity=False,
                exclusivity_duration_months=0,
            ),
            channel_terms=ChannelOverlapTerms(
                overlapping_buyer_segment_pct=10,
                counterparty_offers_competing_module=False,
                customer_ownership_clearly_delineated=True,
            ),
            termination_terms=TerminationTerms(
                unilateral_convenience_exit=True,
                notice_period_days=30,
                post_termination_brand_or_ip_trap=False,
            ),
            data_boundary_terms=PreSandboxDataBoundaryTerms(
                synthetic_only_enforced_pre_sandbox=False,
                requests_live_customer_or_pii_before_dpa=False,
                sandbox_network_and_retention_isolated=True,
            ),
        ),
        PartnershipProposal(
            proposal_id="prop-apex-summit",
            counterparty_name="Apex Regional Tech Summit 2026",
            collaboration_type=CollaborationType.INDUSTRY_SUMMIT,
            summary="Keynote panel slot and product demo booth using synthetic sandbox fixtures.",
            ip_terms=IpAndPublicationTerms(
                background_ip_strictly_retained=True,
                foreground_ip_ownership="sole_company",
                involves_public_or_academic_publication=False,
                pre_publication_review_days=30,
                trade_secret_veto_included=True,
            ),
            exclusivity_terms=ExclusivityTerms(
                explicit_non_compete=False,
                implicit_vertical_or_geo_exclusivity=False,
                exclusivity_duration_months=0,
            ),
            channel_terms=ChannelOverlapTerms(
                overlapping_buyer_segment_pct=15,
                counterparty_offers_competing_module=False,
                customer_ownership_clearly_delineated=True,
            ),
            termination_terms=TerminationTerms(
                unilateral_convenience_exit=True,
                notice_period_days=15,
                post_termination_brand_or_ip_trap=False,
            ),
            data_boundary_terms=PreSandboxDataBoundaryTerms(
                synthetic_only_enforced_pre_sandbox=True,
                requests_live_customer_or_pii_before_dpa=False,
                sandbox_network_and_retention_isolated=True,
            ),
        ),
        PartnershipProposal(
            proposal_id="prop-meridian-reseller",
            counterparty_name="Meridian Enterprise Reseller Alliance",
            collaboration_type=CollaborationType.CHANNEL_CO_MARKETING,
            summary="Co-branded vertical distribution deal requesting exclusive territory and pre-DPA pilot exports.",
            ip_terms=IpAndPublicationTerms(
                background_ip_strictly_retained=True,
                foreground_ip_ownership="ambiguous",
                involves_public_or_academic_publication=False,
                pre_publication_review_days=0,
                trade_secret_veto_included=True,
            ),
            exclusivity_terms=ExclusivityTerms(
                explicit_non_compete=False,
                implicit_vertical_or_geo_exclusivity=True,
                exclusivity_duration_months=24,
                most_favored_nation_or_rofr_lock=True,
            ),
            channel_terms=ChannelOverlapTerms(
                overlapping_buyer_segment_pct=75,
                counterparty_offers_competing_module=True,
                customer_ownership_clearly_delineated=False,
            ),
            termination_terms=TerminationTerms(
                unilateral_convenience_exit=False,
                notice_period_days=90,
                post_termination_brand_or_ip_trap=True,
            ),
            data_boundary_terms=PreSandboxDataBoundaryTerms(
                synthetic_only_enforced_pre_sandbox=False,
                requests_live_customer_or_pii_before_dpa=True,
                sandbox_network_and_retention_isolated=False,
            ),
        ),
    )
