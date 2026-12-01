"""Two-pass Scout -> Redline Reviewer engine for AI SaaS competitor and privacy auditing.

Models why single-pass automated market research fails (trusting landing-page slogans,
unverified vanity numbers, or trailing-punctuation URLs) and enforces a deterministic
second-pass Redline Verification Gate across four data-sovereignty axes:

1. At-Rest Storage Region
2. AI Inference & Speech-Transcription Region (including cloud global-routing drift)
3. Subprocessor Chain Disclosure
4. Zero-Data-Retention (ZDR) & Model-Training Opt-Out

# [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
This sanitized showcase retains only the deterministic 4-axis verification state machine
and minimal illustrative regex patterns. Automated Computer-Use browser interaction
scripts, live cloud-provider endpoint registries, and the full multi-jurisdiction
legal/privacy clause pattern library are withheld as proprietary IP.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from enum import Enum
import re
from typing import Any, Sequence
from urllib.parse import urlparse


class AxisStatus(str, Enum):
    """Verification outcome for an individual data-sovereignty axis."""

    VERIFIED_COMPLIANT = "VERIFIED_COMPLIANT"
    CONTRADICTION_DETECTED = "CONTRADICTION_DETECTED"
    NON_COMPLIANT = "NON_COMPLIANT"
    UNDISCLOSED_PENDING = "UNDISCLOSED_PENDING"
    UNVERIFIED_CITATION = "UNVERIFIED_CITATION"


class OverallComplianceVerdict(str, Enum):
    """Aggregate Pass-2 Redline Reviewer verdict for a vendor dossier."""

    PASS_STRICT_RESIDENCY = "PASS_STRICT_RESIDENCY"
    FAIL_MARKETING_CONTRADICTION = "FAIL_MARKETING_CONTRADICTION"
    FAIL_ROUTING_DRIFT = "FAIL_ROUTING_DRIFT"
    FAIL_CROSS_BORDER_OR_ZDR = "FAIL_CROSS_BORDER_OR_ZDR"
    HOLD_UNDISCLOSED_OR_UNVERIFIED = "HOLD_UNDISCLOSED_OR_UNVERIFIED"


class ClaimStatus(str, Enum):
    """Audit classification for an individual vendor marketing claim."""

    VERIFIED_CITED = "VERIFIED_CITED"
    UNVERIFIED_VENDOR_CLAIM = "UNVERIFIED_VENDOR_CLAIM"
    REJECTED_MISSING_SECTION_QUOTE = "REJECTED_MISSING_SECTION_QUOTE"
    CONTRADICTED_BY_POLICY = "CONTRADICTED_BY_POLICY"


_SECTION_REF_RE = re.compile(
    r"^(?:§\s*\d+(?:\.\d+)*|Section\s+\d+(?:\.\d+)*|Art(?:icle)?\.?\s*\d+(?:\.\d+)*)$",
    re.IGNORECASE,
)

# [MOAT REDACTED / 实机 Computer-Use 采集编排与多辖区法务规则库已抽离]
# Minimal 3-pattern illustrative rule lists below; the full multi-jurisdiction legal
# clause pattern library and live cloud-provider endpoint registry are withheld.
_RESIDENCY_MARKETING_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"100%\s*(?:domestic|local|sovereign)", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z])local-first(?![A-Za-z])", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z])domestic\s+data\s+residency(?![A-Za-z])", re.IGNORECASE),
)

_VANITY_CLAIM_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b\d[\d,]*(?:\+)?\s+(?:enterprises|teams|users)\b",
        re.IGNORECASE,
    ),
    re.compile(r"(?:^|\s)#1(?:\s|$)", re.IGNORECASE),
    re.compile(r"\b99\.9+%\s+accuracy\b", re.IGNORECASE),
)

_TRAILING_PUNCTUATION = ".,;:]>\"'。，；）】"


@dataclass(frozen=True)
class PolicyCitation:
    """Section-level policy evidence required to substantiate compliance claims."""

    section_ref: str
    quote: str
    source_url: str


@dataclass(frozen=True)
class InferenceEndpointConfig:
    """Cloud inference routing configuration audited for global-profile drift."""

    provider_gateway: str
    profile_type: str  # "regional_pinned" | "global_cross_region" | "undisclosed"
    pinned_region: str | None
    zdr_enabled: bool | None
    training_opt_out: bool | None


@dataclass(frozen=True)
class MarketingClaim:
    """A vendor claim captured during Pass-1 Scout collection."""

    claim_text: str
    claim_category: str  # "residency" | "vanity_metric" | "security" | "feature"
    source_surface: str  # e.g., "homepage_hero", "pricing_page", "press_banner"
    citation: PolicyCitation | None = None


@dataclass(frozen=True)
class VendorDossier:
    """Pass-1 Scout output submitted to the Pass-2 Redline Reviewer gate."""

    vendor_id: str
    vendor_name: str
    target_jurisdiction: str
    target_region: str
    incorporation_jurisdiction: str
    homepage_url: str
    privacy_policy_url: str
    at_rest_storage_region: str | None
    at_rest_citation: PolicyCitation | None
    inference_and_speech_region: str | None
    inference_citation: PolicyCitation | None
    subprocessor_disclosed: bool | None
    subprocessor_regions: tuple[str, ...]
    subprocessor_citation: PolicyCitation | None
    zdr_contractual: bool | None
    training_opt_out: bool | None
    zdr_citation: PolicyCitation | None
    inference_gateway: InferenceEndpointConfig | None
    cross_border_support_or_telemetry_transfer: bool = False
    marketing_claims: tuple[MarketingClaim, ...] = ()
    raw_discovered_urls: tuple[str, ...] = ()


@dataclass(frozen=True)
class UrlHygieneItem:
    """Sanitization audit result for a single URL extracted by Pass-1 Scout."""

    raw_url: str
    cleaned_url: str
    was_sanitized: bool
    is_valid: bool
    issue: str | None = None


@dataclass(frozen=True)
class RoutingPitfallReport:
    """Result of auditing a vendor's cloud LLM/speech inference routing profile."""

    has_pitfall: bool
    pitfall_codes: tuple[str, ...]
    details: tuple[str, ...]


@dataclass(frozen=True)
class AxisEvaluation:
    """Audit result for one of the 4 data-sovereignty axes."""

    axis_name: str
    status: AxisStatus
    disclosed_value: str
    citation_valid: bool
    rationale: str


@dataclass(frozen=True)
class ClaimAuditResult:
    """Audit result for one Pass-1 vendor marketing claim."""

    claim_text: str
    claim_category: str
    status: ClaimStatus
    rationale: str


@dataclass(frozen=True)
class RedlineAuditResult:
    """Complete Pass-2 deterministic Redline Reviewer output for a vendor."""

    vendor_id: str
    vendor_name: str
    target_region: str
    verdict: OverallComplianceVerdict
    axes: tuple[AxisEvaluation, ...]
    contradictions: tuple[str, ...]
    routing_pitfall: RoutingPitfallReport
    claim_audits: tuple[ClaimAuditResult, ...]
    url_hygiene: tuple[UrlHygieneItem, ...]
    required_followups: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the audit result to JSON-friendly primitives."""
        raw = asdict(self)
        raw["verdict"] = self.verdict.value
        for axis in raw["axes"]:
            axis["status"] = AxisStatus(axis["status"]).value
        for claim in raw["claim_audits"]:
            claim["status"] = ClaimStatus(claim["status"]).value
        return raw


def sanitize_url(raw_url: str) -> UrlHygieneItem:
    """Strip accidental trailing prose punctuation and validate HTTP(S) URL syntax."""
    original = raw_url
    cleaned = raw_url.strip()

    while cleaned and cleaned[-1] in _TRAILING_PUNCTUATION:
        cleaned = cleaned[:-1]

    while cleaned.endswith(")") and cleaned.count(")") > cleaned.count("("):
        cleaned = cleaned[:-1]

    was_sanitized = cleaned != original.strip()

    if not cleaned:
        return UrlHygieneItem(
            raw_url=original,
            cleaned_url="",
            was_sanitized=was_sanitized,
            is_valid=False,
            issue="EMPTY_URL",
        )

    parsed = urlparse(cleaned)
    if parsed.scheme not in ("http", "https"):
        return UrlHygieneItem(
            raw_url=original,
            cleaned_url=cleaned,
            was_sanitized=was_sanitized,
            is_valid=False,
            issue=f"UNSUPPORTED_SCHEME:{parsed.scheme or 'missing'}",
        )

    if not parsed.netloc or "." not in parsed.netloc or any(ch.isspace() for ch in cleaned):
        return UrlHygieneItem(
            raw_url=original,
            cleaned_url=cleaned,
            was_sanitized=was_sanitized,
            is_valid=False,
            issue="MALFORMED_HOST_OR_WHITESPACE",
        )

    return UrlHygieneItem(
        raw_url=original,
        cleaned_url=cleaned,
        was_sanitized=was_sanitized,
        is_valid=True,
        issue="TRAILING_PUNCTUATION_STRIPPED" if was_sanitized else None,
    )


def has_valid_section_citation(citation: PolicyCitation | None) -> bool:
    """Return True iff citation has a section reference (§3/§5), verbatim quote, and valid URL."""
    if citation is None:
        return False
    if not _SECTION_REF_RE.match(citation.section_ref.strip()):
        return False
    if len(citation.quote.strip()) < 12:
        return False
    url_check = sanitize_url(citation.source_url)
    return url_check.is_valid


def is_residency_marketing_claim(text: str) -> bool:
    """Detect strong domestic/local/sovereign residency marketing language."""
    return any(pattern.search(text) for pattern in _RESIDENCY_MARKETING_PATTERNS)


def is_vanity_claim(text: str) -> bool:
    """Detect uncited scale/vanity claims that must be quarantined without primary proof."""
    return any(pattern.search(text) for pattern in _VANITY_CLAIM_PATTERNS)


def evaluate_inference_routing(
    gateway: InferenceEndpointConfig | None,
    target_region: str,
) -> RoutingPitfallReport:
    """Audit cloud managed inference profiles for silent cross-region routing drift.

    Cloud managed AI gateways often expose global/cross-region inference profiles by default.
    Even when a buyer's primary cloud account lives in `target_region`, invoking a
    `global_cross_region` profile can route prompts and audio streams across borders unless
    pinned to a regional endpoint with contractual ZDR and training opt-out enabled.
    """
    if gateway is None or gateway.profile_type == "undisclosed":
        return RoutingPitfallReport(
            has_pitfall=False,
            pitfall_codes=("GATEWAY_PROFILE_UNDISCLOSED",),
            details=(
                "Inference gateway profile is undisclosed; vendor must confirm regional endpoint pinning.",
            ),
        )

    codes: list[str] = []
    details: list[str] = []

    if gateway.profile_type == "global_cross_region":
        codes.append("GLOBAL_INFERENCE_PROFILE_ROUTING_DRIFT")
        details.append(
            f"Gateway '{gateway.provider_gateway}' uses a global/cross-region inference profile, "
            f"which can spill prompts outside {target_region} under load balancing."
        )
    elif gateway.profile_type != "regional_pinned":
        codes.append("UNKNOWN_ROUTING_PROFILE")
        details.append(
            f"Unrecognized gateway profile_type '{gateway.profile_type}'; cannot verify regional pinning."
        )

    if gateway.pinned_region != target_region:
        codes.append("PINNED_REGION_MISMATCH")
        details.append(
            f"Gateway pinned_region='{gateway.pinned_region}' does not match required target_region='{target_region}'."
        )

    if gateway.zdr_enabled is not True:
        codes.append("GATEWAY_ZDR_NOT_ENABLED")
        details.append(
            "Regional endpoint lacks confirmed Zero-Data-Retention (ZDR) enforcement at the inference gateway."
        )

    if gateway.training_opt_out is not True:
        codes.append("GATEWAY_TRAINING_OPT_OUT_MISSING")
        details.append(
            "Regional endpoint lacks confirmed opt-out from provider foundation-model training."
        )

    return RoutingPitfallReport(
        has_pitfall=bool(codes),
        pitfall_codes=tuple(codes),
        details=tuple(details),
    )


def audit_vendor_dossier(dossier: VendorDossier) -> RedlineAuditResult:
    """Run the deterministic Pass-2 Redline Reviewer gate over a Pass-1 vendor dossier."""
    contradictions: list[str] = []
    followups: list[str] = []

    # 1. URL hygiene audit across homepage, privacy policy, citations, and scout URLs.
    raw_urls: list[str] = [dossier.homepage_url, dossier.privacy_policy_url]
    for citation in (
        dossier.at_rest_citation,
        dossier.inference_citation,
        dossier.subprocessor_citation,
        dossier.zdr_citation,
    ):
        if citation is not None:
            raw_urls.append(citation.source_url)
    for claim in dossier.marketing_claims:
        if claim.citation is not None:
            raw_urls.append(claim.citation.source_url)
    raw_urls.extend(dossier.raw_discovered_urls)

    seen_raw: set[str] = set()
    url_hygiene_items: list[UrlHygieneItem] = []
    for raw_url in raw_urls:
        if raw_url in seen_raw:
            continue
        seen_raw.add(raw_url)
        item = sanitize_url(raw_url)
        url_hygiene_items.append(item)
        if not item.is_valid:
            followups.append(f"Repair or replace invalid URL '{raw_url}' ({item.issue}).")

    # 2. Identify whether homepage/surface marketing asserts strict domestic/local residency.
    residency_claims = [
        claim
        for claim in dossier.marketing_claims
        if claim.claim_category == "residency" or is_residency_marketing_claim(claim.claim_text)
    ]
    claims_strict_domestic = len(residency_claims) > 0

    # 3. Cloud global-inference-profile routing pitfall check.
    routing_report = evaluate_inference_routing(dossier.inference_gateway, dossier.target_region)
    if routing_report.has_pitfall:
        followups.append(
            "Require vendor architecture confirmation pinning inference to a regional endpoint "
            f"in {dossier.target_region} with ZDR and training opt-out enabled."
        )

    # 4. Evaluate the 4 data-sovereignty axes independently.
    # Axis 1: At-Rest Storage Region
    at_rest_cited = has_valid_section_citation(dossier.at_rest_citation)
    if not dossier.at_rest_storage_region:
        axis_1 = AxisEvaluation(
            axis_name="at_rest_storage_region",
            status=AxisStatus.UNDISCLOSED_PENDING,
            disclosed_value="UNDISCLOSED",
            citation_valid=False,
            rationale="At-rest storage region is silent in policy; classified UNDISCLOSED_PENDING.",
        )
        followups.append("Request written confirmation and policy section for at-rest storage region.")
    elif not at_rest_cited:
        axis_1 = AxisEvaluation(
            axis_name="at_rest_storage_region",
            status=AxisStatus.UNVERIFIED_CITATION,
            disclosed_value=dossier.at_rest_storage_region,
            citation_valid=False,
            rationale="At-rest storage region lacks a valid section-level policy citation (§ref + quote + URL).",
        )
        followups.append("Obtain section-level policy quote (§ref) substantiating at-rest storage region.")
    elif dossier.at_rest_storage_region != dossier.target_region:
        status_1 = AxisStatus.CONTRADICTION_DETECTED if claims_strict_domestic else AxisStatus.NON_COMPLIANT
        if claims_strict_domestic:
            contradictions.append(
                f"Homepage claims domestic/local residency, but Policy {dossier.at_rest_citation.section_ref} "
                f"stores data at rest in '{dossier.at_rest_storage_region}' instead of '{dossier.target_region}'."
            )
        axis_1 = AxisEvaluation(
            axis_name="at_rest_storage_region",
            status=status_1,
            disclosed_value=dossier.at_rest_storage_region,
            citation_valid=True,
            rationale=(
                f"Stored at rest in '{dossier.at_rest_storage_region}', outside required '{dossier.target_region}'."
            ),
        )
    else:
        axis_1 = AxisEvaluation(
            axis_name="at_rest_storage_region",
            status=AxisStatus.VERIFIED_COMPLIANT,
            disclosed_value=dossier.at_rest_storage_region,
            citation_valid=True,
            rationale=f"Verified via {dossier.at_rest_citation.section_ref} in '{dossier.target_region}'.",
        )

    # Axis 2: AI Inference & Speech-Transcription Region
    inference_cited = has_valid_section_citation(dossier.inference_citation)
    if not dossier.inference_and_speech_region:
        axis_2 = AxisEvaluation(
            axis_name="ai_inference_and_speech_region",
            status=AxisStatus.UNDISCLOSED_PENDING,
            disclosed_value="UNDISCLOSED",
            citation_valid=False,
            rationale=(
                "AI inference and speech-transcription region is omitted from policy; "
                "never inferred from at-rest storage region -> UNDISCLOSED_PENDING."
            ),
        )
        followups.append(
            "Request explicit disclosure of LLM inference and speech-to-text processing regions."
        )
    elif not inference_cited:
        axis_2 = AxisEvaluation(
            axis_name="ai_inference_and_speech_region",
            status=AxisStatus.UNVERIFIED_CITATION,
            disclosed_value=dossier.inference_and_speech_region,
            citation_valid=False,
            rationale="Inference/speech region lacks a valid section-level policy citation.",
        )
        followups.append("Obtain section-level policy quote (§ref) for AI inference & speech region.")
    elif dossier.inference_and_speech_region != dossier.target_region:
        status_2 = AxisStatus.CONTRADICTION_DETECTED if claims_strict_domestic else AxisStatus.NON_COMPLIANT
        if claims_strict_domestic:
            contradictions.append(
                f"Homepage claims strict domestic/local residency, but Privacy Policy "
                f"{dossier.inference_citation.section_ref} routes AI inference/speech transcription "
                f"cross-border to '{dossier.inference_and_speech_region}'."
            )
        axis_2 = AxisEvaluation(
            axis_name="ai_inference_and_speech_region",
            status=status_2,
            disclosed_value=dossier.inference_and_speech_region,
            citation_valid=True,
            rationale=(
                f"Cross-border inference/speech in '{dossier.inference_and_speech_region}' "
                f"(target: '{dossier.target_region}')."
            ),
        )
    elif routing_report.has_pitfall:
        status_2 = AxisStatus.CONTRADICTION_DETECTED if claims_strict_domestic else AxisStatus.NON_COMPLIANT
        if claims_strict_domestic:
            contradictions.append(
                "Vendor markets regional residency while relying on an unpinned/global cloud inference profile: "
                + "; ".join(routing_report.pitfall_codes)
            )
        axis_2 = AxisEvaluation(
            axis_name="ai_inference_and_speech_region",
            status=status_2,
            disclosed_value=f"{dossier.inference_and_speech_region} (ROUTING_DRIFT)",
            citation_valid=True,
            rationale="Cloud gateway routing pitfall invalidates strict regional residency claim.",
        )
    else:
        axis_2 = AxisEvaluation(
            axis_name="ai_inference_and_speech_region",
            status=AxisStatus.VERIFIED_COMPLIANT,
            disclosed_value=dossier.inference_and_speech_region,
            citation_valid=True,
            rationale=(
                f"Verified regional inference/speech in '{dossier.target_region}' via "
                f"{dossier.inference_citation.section_ref} with pinned gateway."
            ),
        )

    # Axis 3: Subprocessor Chain Disclosure
    subproc_cited = has_valid_section_citation(dossier.subprocessor_citation)
    foreign_subprocessors = tuple(
        region for region in dossier.subprocessor_regions if region != dossier.target_region
    )
    if dossier.subprocessor_disclosed is None:
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=AxisStatus.UNDISCLOSED_PENDING,
            disclosed_value="UNDISCLOSED",
            citation_valid=False,
            rationale="Subprocessor register is not disclosed; classified UNDISCLOSED_PENDING.",
        )
        followups.append("Request full subprocessor list with legal entity names and processing regions.")
    elif dossier.subprocessor_disclosed is False:
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=AxisStatus.NON_COMPLIANT,
            disclosed_value="WITHHELD",
            citation_valid=subproc_cited,
            rationale="Vendor explicitly withholds subprocessor chain disclosure.",
        )
        followups.append("Escalate opaque subprocessor chain as a procurement redline.")
    elif not subproc_cited:
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=AxisStatus.UNVERIFIED_CITATION,
            disclosed_value=", ".join(dossier.subprocessor_regions) or "DISCLOSED_NO_REGIONS",
            citation_valid=False,
            rationale="Subprocessor disclosure lacks a valid section-level policy citation.",
        )
        followups.append("Obtain cited subprocessor schedule (§ref) with explicit processing regions.")
    elif not dossier.subprocessor_regions:
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=AxisStatus.UNDISCLOSED_PENDING,
            disclosed_value="REGIONS_OMITTED",
            citation_valid=True,
            rationale="Subprocessors named without regional locations; classified UNDISCLOSED_PENDING.",
        )
        followups.append("Request regional breakdown for each listed subprocessor.")
    elif foreign_subprocessors or dossier.cross_border_support_or_telemetry_transfer:
        status_3 = AxisStatus.CONTRADICTION_DETECTED if claims_strict_domestic else AxisStatus.NON_COMPLIANT
        if claims_strict_domestic:
            if dossier.incorporation_jurisdiction != dossier.target_jurisdiction:
                contradictions.append(
                    f"Vendor markets local-first/domestic branding while incorporated overseas in "
                    f"'{dossier.incorporation_jurisdiction}' with cross-border transfers "
                    f"(regions={list(foreign_subprocessors) or ['overseas_support_telemetry']})."
                )
            else:
                contradictions.append(
                    f"Homepage claims domestic residency while subprocessor chain includes foreign regions "
                    f"{list(foreign_subprocessors)} per {dossier.subprocessor_citation.section_ref}."
                )
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=status_3,
            disclosed_value=", ".join(dossier.subprocessor_regions),
            citation_valid=True,
            rationale=(
                f"Cross-border subprocessor/support transfer detected "
                f"(foreign_regions={list(foreign_subprocessors)}, "
                f"overseas_incorp={dossier.incorporation_jurisdiction != dossier.target_jurisdiction})."
            ),
        )
    else:
        axis_3 = AxisEvaluation(
            axis_name="subprocessor_chain_disclosure",
            status=AxisStatus.VERIFIED_COMPLIANT,
            disclosed_value=", ".join(dossier.subprocessor_regions),
            citation_valid=True,
            rationale=f"All disclosed subprocessors remain inside '{dossier.target_region}'.",
        )

    # Axis 4: ZDR & Model-Training Opt-Out
    zdr_cited = has_valid_section_citation(dossier.zdr_citation)
    if dossier.zdr_contractual is None or dossier.training_opt_out is None:
        axis_4 = AxisEvaluation(
            axis_name="zdr_and_model_training_opt_out",
            status=AxisStatus.UNDISCLOSED_PENDING,
            disclosed_value=(
                f"zdr={dossier.zdr_contractual}, training_opt_out={dossier.training_opt_out}"
            ),
            citation_valid=zdr_cited,
            rationale="ZDR or model-training opt-out is silent; classified UNDISCLOSED_PENDING.",
        )
        followups.append("Request written DPA addendum guaranteeing ZDR and zero foundation-model training.")
    elif not dossier.zdr_contractual or not dossier.training_opt_out:
        axis_4 = AxisEvaluation(
            axis_name="zdr_and_model_training_opt_out",
            status=AxisStatus.NON_COMPLIANT,
            disclosed_value=(
                f"zdr={dossier.zdr_contractual}, training_opt_out={dossier.training_opt_out}"
            ),
            citation_valid=zdr_cited,
            rationale="Vendor fails contractual Zero-Data-Retention and/or model-training opt-out.",
        )
        followups.append("Negotiate contractual ZDR & training opt-out before any production data pilot.")
    elif not zdr_cited:
        axis_4 = AxisEvaluation(
            axis_name="zdr_and_model_training_opt_out",
            status=AxisStatus.UNVERIFIED_CITATION,
            disclosed_value="zdr=True, training_opt_out=True",
            citation_valid=False,
            rationale="ZDR/training opt-out asserted without valid section-level policy citation.",
        )
        followups.append("Capture section-level DPA/privacy quote (§ref) confirming ZDR & training opt-out.")
    else:
        axis_4 = AxisEvaluation(
            axis_name="zdr_and_model_training_opt_out",
            status=AxisStatus.VERIFIED_COMPLIANT,
            disclosed_value="zdr=True, training_opt_out=True",
            citation_valid=True,
            rationale=f"Contractual ZDR and training opt-out verified via {dossier.zdr_citation.section_ref}.",
        )

    # Extra overseas incorporation contradiction check when local-first branding is used without disclosure
    if (
        claims_strict_domestic
        and dossier.incorporation_jurisdiction != dossier.target_jurisdiction
        and not any("incorporated overseas" in msg for msg in contradictions)
    ):
        contradictions.append(
            f"Vendor markets local-first/domestic positioning while legally incorporated in "
            f"'{dossier.incorporation_jurisdiction}' (target jurisdiction: '{dossier.target_jurisdiction}')."
        )

    # 5. Audit individual marketing claims (citation hygiene + vanity quarantine + contradictions)
    claim_audits: list[ClaimAuditResult] = []
    for claim in dossier.marketing_claims:
        citation_ok = has_valid_section_citation(claim.citation)
        if claim.claim_category == "vanity_metric" or is_vanity_claim(claim.claim_text):
            if citation_ok:
                claim_audits.append(
                    ClaimAuditResult(
                        claim_text=claim.claim_text,
                        claim_category=claim.claim_category,
                        status=ClaimStatus.VERIFIED_CITED,
                        rationale=f"Supported by primary cited source ({claim.citation.section_ref}).",
                    )
                )
            else:
                claim_audits.append(
                    ClaimAuditResult(
                        claim_text=claim.claim_text,
                        claim_category=claim.claim_category,
                        status=ClaimStatus.UNVERIFIED_VENDOR_CLAIM,
                        rationale=(
                            "Quarantined as UNVERIFIED_VENDOR_CLAIM: unverified scale/vanity metric "
                            "must not enter executive briefs as fact."
                        ),
                    )
                )
        elif (claim.claim_category == "residency" or is_residency_marketing_claim(claim.claim_text)) and contradictions:
            claim_audits.append(
                ClaimAuditResult(
                    claim_text=claim.claim_text,
                    claim_category=claim.claim_category,
                    status=ClaimStatus.CONTRADICTED_BY_POLICY,
                    rationale="Directly contradicted by Pass-2 Privacy Policy / routing / jurisdiction audit.",
                )
            )
        elif not citation_ok:
            claim_audits.append(
                ClaimAuditResult(
                    claim_text=claim.claim_text,
                    claim_category=claim.claim_category,
                    status=ClaimStatus.REJECTED_MISSING_SECTION_QUOTE,
                    rationale="Rejected: lacks a section-level policy quote (§ref + verbatim quote + valid URL).",
                )
            )
        else:
            claim_audits.append(
                ClaimAuditResult(
                    claim_text=claim.claim_text,
                    claim_category=claim.claim_category,
                    status=ClaimStatus.VERIFIED_CITED,
                    rationale=f"Verified against cited policy {claim.citation.section_ref}.",
                )
            )

    axes = (axis_1, axis_2, axis_3, axis_4)
    axis_statuses = {axis.status for axis in axes}

    # 6. Aggregate verdict (strict fail-closed precedence)
    if contradictions or AxisStatus.CONTRADICTION_DETECTED in axis_statuses:
        verdict = OverallComplianceVerdict.FAIL_MARKETING_CONTRADICTION
    elif routing_report.has_pitfall:
        verdict = OverallComplianceVerdict.FAIL_ROUTING_DRIFT
    elif AxisStatus.NON_COMPLIANT in axis_statuses:
        verdict = OverallComplianceVerdict.FAIL_CROSS_BORDER_OR_ZDR
    elif (
        AxisStatus.UNDISCLOSED_PENDING in axis_statuses
        or AxisStatus.UNVERIFIED_CITATION in axis_statuses
    ):
        verdict = OverallComplianceVerdict.HOLD_UNDISCLOSED_OR_UNVERIFIED
    else:
        verdict = OverallComplianceVerdict.PASS_STRICT_RESIDENCY

    return RedlineAuditResult(
        vendor_id=dossier.vendor_id,
        vendor_name=dossier.vendor_name,
        target_region=dossier.target_region,
        verdict=verdict,
        axes=axes,
        contradictions=tuple(contradictions),
        routing_pitfall=routing_report,
        claim_audits=tuple(claim_audits),
        url_hygiene=tuple(url_hygiene_items),
        required_followups=tuple(dict.fromkeys(followups)),
    )


def audit_vendor_batch(dossiers: Sequence[VendorDossier]) -> list[RedlineAuditResult]:
    """Audit a batch of Pass-1 vendor dossiers deterministically."""
    return [audit_vendor_dossier(dossier) for dossier in dossiers]


def format_redline_markdown_table(results: Sequence[RedlineAuditResult]) -> str:
    """Render a compact Markdown audit matrix for executive and legal review."""
    lines = [
        "| Vendor | Verdict | At-Rest | Inference/Speech | Subprocessors | ZDR/Opt-Out | Contradictions |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for res in results:
        a1, a2, a3, a4 = res.axes
        contradiction_flag = str(len(res.contradictions))
        lines.append(
            f"| {res.vendor_name} | `{res.verdict.value}` | `{a1.status.value}` | "
            f"`{a2.status.value}` | `{a3.status.value}` | `{a4.status.value}` | {contradiction_flag} |"
        )
    return "\n".join(lines)


def build_synthetic_vendor_dossiers() -> tuple[VendorDossier, ...]:
    """Return 6 fictional B2B SaaS vendor dossiers exercising every redline failure mode."""
    return (
        VendorDossier(
            vendor_id="vendor-alphanote",
            vendor_name="AlphaNote",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_A",
            homepage_url="https://alphanote.example.com/.",
            privacy_policy_url="https://alphanote.example.com/legal/privacy",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="§3",
                quote="Primary customer workspace databases are stored in Region_APAC_Local data centers.",
                source_url="https://alphanote.example.com/legal/privacy",
            ),
            inference_and_speech_region="Region_US_East",
            inference_citation=PolicyCitation(
                section_ref="§5",
                quote="Audio transcription and generative drafting requests are processed via partners in Region_US_East.",
                source_url="https://alphanote.example.com/legal/privacy",
            ),
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local", "Region_US_East"),
            subprocessor_citation=PolicyCitation(
                section_ref="§6",
                quote="Subprocessors include CloudHost_Local (Region_APAC_Local) and SpeechAI_US (Region_US_East).",
                source_url="https://alphanote.example.com/legal/subprocessors",
            ),
            zdr_contractual=True,
            training_opt_out=True,
            zdr_citation=PolicyCitation(
                section_ref="§7",
                quote="Enterprise API prompts are excluded from model training under a zero-retention agreement.",
                source_url="https://alphanote.example.com/legal/privacy",
            ),
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="SpeechAI_US_Gateway",
                profile_type="regional_pinned",
                pinned_region="Region_US_East",
                zdr_enabled=True,
                training_opt_out=True,
            ),
            marketing_claims=(
                MarketingClaim(
                    claim_text="100% Domestic Data Residency for every workspace.",
                    claim_category="residency",
                    source_surface="homepage_hero",
                    citation=None,
                ),
                MarketingClaim(
                    claim_text="Trusted by 10,000+ enterprises across the region.",
                    claim_category="vanity_metric",
                    source_surface="homepage_social_proof",
                    citation=None,
                ),
            ),
            raw_discovered_urls=(
                "https://alphanote.example.com/security,",
                "https://alphanote.example.com/docs/compliance).",
            ),
        ),
        VendorDossier(
            vendor_id="vendor-betaflow",
            vendor_name="BetaFlow",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_Overseas_B",
            homepage_url="https://betaflow.example.com",
            privacy_policy_url="https://betaflow.example.com/privacy",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="§2",
                quote="Customer files are hosted in Region_APAC_Local object storage buckets.",
                source_url="https://betaflow.example.com/privacy",
            ),
            inference_and_speech_region="Region_APAC_Local",
            inference_citation=PolicyCitation(
                section_ref="§3",
                quote="Drafting models execute inside Region_APAC_Local VPC endpoints.",
                source_url="https://betaflow.example.com/privacy",
            ),
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local", "Region_US_East"),
            subprocessor_citation=PolicyCitation(
                section_ref="§4",
                quote="Parent entity in Jurisdiction_Overseas_B accesses support logs and telemetry in Region_US_East.",
                source_url="https://betaflow.example.com/privacy",
            ),
            zdr_contractual=True,
            training_opt_out=True,
            zdr_citation=PolicyCitation(
                section_ref="§5",
                quote="Zero-data-retention and model training opt-out apply to paid business tiers.",
                source_url="https://betaflow.example.com/privacy",
            ),
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="LocalVPC_Gateway",
                profile_type="regional_pinned",
                pinned_region="Region_APAC_Local",
                zdr_enabled=True,
                training_opt_out=True,
            ),
            cross_border_support_or_telemetry_transfer=True,
            marketing_claims=(
                MarketingClaim(
                    claim_text="Local-First Sovereign Workflow built for domestic compliance.",
                    claim_category="residency",
                    source_surface="homepage_hero",
                    citation=None,
                ),
            ),
        ),
        VendorDossier(
            vendor_id="vendor-gammaworkspace",
            vendor_name="GammaWorkspace",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_A",
            homepage_url="https://gammaworkspace.example.com",
            privacy_policy_url="https://gammaworkspace.example.com/privacy",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="§3",
                quote="All workspace records are stored at rest inside Region_APAC_Local cloud infrastructure.",
                source_url="https://gammaworkspace.example.com/privacy",
            ),
            inference_and_speech_region=None,
            inference_citation=None,
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local",),
            subprocessor_citation=PolicyCitation(
                section_ref="§6",
                quote="Core infrastructure hosting is operated in Region_APAC_Local.",
                source_url="https://gammaworkspace.example.com/privacy",
            ),
            zdr_contractual=None,
            training_opt_out=None,
            zdr_citation=None,
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="Undisclosed_AI_Pipeline",
                profile_type="undisclosed",
                pinned_region=None,
                zdr_enabled=None,
                training_opt_out=None,
            ),
            marketing_claims=(
                MarketingClaim(
                    claim_text="Cloud-hosted workspace with automated AI summaries.",
                    claim_category="feature",
                    source_surface="product_page",
                    citation=PolicyCitation(
                        section_ref="§3",
                        quote="All workspace records are stored at rest inside Region_APAC_Local cloud infrastructure.",
                        source_url="https://gammaworkspace.example.com/privacy",
                    ),
                ),
            ),
        ),
        VendorDossier(
            vendor_id="vendor-deltaassist",
            vendor_name="DeltaAssist",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_A",
            homepage_url="https://deltaassist.example.com",
            privacy_policy_url="https://deltaassist.example.com/privacy",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="§2",
                quote="Customer content is persisted in Region_APAC_Local encrypted storage.",
                source_url="https://deltaassist.example.com/privacy",
            ),
            inference_and_speech_region="Region_APAC_Local",
            inference_citation=PolicyCitation(
                section_ref="§4",
                quote="AI workflows invoke our managed cloud gateway configured in Region_APAC_Local account.",
                source_url="https://deltaassist.example.com/privacy",
            ),
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local",),
            subprocessor_citation=PolicyCitation(
                section_ref="§5",
                quote="Managed cloud provider account is provisioned in Region_APAC_Local.",
                source_url="https://deltaassist.example.com/privacy",
            ),
            zdr_contractual=True,
            training_opt_out=True,
            zdr_citation=PolicyCitation(
                section_ref="§6",
                quote="Customer prompts are not used to train foundation models.",
                source_url="https://deltaassist.example.com/privacy",
            ),
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="CloudProvider_X_ManagedGateway",
                profile_type="global_cross_region",
                pinned_region="Region_APAC_Local",
                zdr_enabled=False,
                training_opt_out=True,
            ),
            marketing_claims=(
                MarketingClaim(
                    claim_text="Enterprise AI assistant built on managed cloud infrastructure.",
                    claim_category="security",
                    source_surface="security_page",
                    citation=PolicyCitation(
                        section_ref="§2",
                        quote="Customer content is persisted in Region_APAC_Local encrypted storage.",
                        source_url="https://deltaassist.example.com/privacy",
                    ),
                ),
            ),
        ),
        VendorDossier(
            vendor_id="vendor-epsiloncopilot",
            vendor_name="EpsilonCopilot",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_A",
            homepage_url="https://epsiloncopilot.example.com",
            privacy_policy_url="https://epsiloncopilot.example.com/legal/privacy",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="§2",
                quote="All production databases and backups remain exclusively in Region_APAC_Local.",
                source_url="https://epsiloncopilot.example.com/legal/privacy",
            ),
            inference_and_speech_region="Region_APAC_Local",
            inference_citation=PolicyCitation(
                section_ref="§4",
                quote="LLM inference and audio transcription execute solely on regional pinned endpoints in Region_APAC_Local.",
                source_url="https://epsiloncopilot.example.com/legal/privacy",
            ),
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local",),
            subprocessor_citation=PolicyCitation(
                section_ref="§6",
                quote="All approved subprocessors operate solely within Region_APAC_Local under signed DPAs.",
                source_url="https://epsiloncopilot.example.com/legal/subprocessors",
            ),
            zdr_contractual=True,
            training_opt_out=True,
            zdr_citation=PolicyCitation(
                section_ref="§7",
                quote="Zero-data-retention is enforced contractually and customer inputs are never used for model training.",
                source_url="https://epsiloncopilot.example.com/legal/dpa",
            ),
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="CloudProvider_X_RegionalPinned",
                profile_type="regional_pinned",
                pinned_region="Region_APAC_Local",
                zdr_enabled=True,
                training_opt_out=True,
            ),
            marketing_claims=(
                MarketingClaim(
                    claim_text="Domestic data residency verified across storage and regional AI inference.",
                    claim_category="residency",
                    source_surface="security_whitepaper",
                    citation=PolicyCitation(
                        section_ref="§4",
                        quote="LLM inference and audio transcription execute solely on regional pinned endpoints in Region_APAC_Local.",
                        source_url="https://epsiloncopilot.example.com/legal/privacy",
                    ),
                ),
            ),
        ),
        VendorDossier(
            vendor_id="vendor-zetaplan",
            vendor_name="ZetaPlan",
            target_jurisdiction="Jurisdiction_A",
            target_region="Region_APAC_Local",
            incorporation_jurisdiction="Jurisdiction_A",
            homepage_url="https://zetaplan.example.com;",
            privacy_policy_url="https://zetaplan.example.com/privacy.",
            at_rest_storage_region="Region_APAC_Local",
            at_rest_citation=PolicyCitation(
                section_ref="FAQ",
                quote="Stored locally.",
                source_url="https://zetaplan.example.com/faq",
            ),
            inference_and_speech_region="Region_APAC_Local",
            inference_citation=None,
            subprocessor_disclosed=True,
            subprocessor_regions=("Region_APAC_Local",),
            subprocessor_citation=PolicyCitation(
                section_ref="§3.1",
                quote="Infrastructure providers are audited annually in Region_APAC_Local.",
                source_url="https://zetaplan.example.com/privacy",
            ),
            zdr_contractual=True,
            training_opt_out=True,
            zdr_citation=PolicyCitation(
                section_ref="§4.2",
                quote="Customer prompts are not retained after response generation or used for training.",
                source_url="https://zetaplan.example.com/privacy",
            ),
            inference_gateway=InferenceEndpointConfig(
                provider_gateway="Regional_Gateway_Z",
                profile_type="regional_pinned",
                pinned_region="Region_APAC_Local",
                zdr_enabled=True,
                training_opt_out=True,
            ),
            marketing_claims=(
                MarketingClaim(
                    claim_text="50,000+ teams rely on ZetaPlan every week.",
                    claim_category="vanity_metric",
                    source_surface="homepage_banner",
                    citation=None,
                ),
                MarketingClaim(
                    claim_text="Bank-grade encryption with instant regional compliance.",
                    claim_category="security",
                    source_surface="pricing_page",
                    citation=None,
                ),
            ),
            raw_discovered_urls=(
                "https://zetaplan.example.com/trust。",
                "ftp://zetaplan.example.com/broken-legacy-policy",
            ),
        ),
    )
