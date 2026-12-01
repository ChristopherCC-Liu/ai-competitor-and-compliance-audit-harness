> [!NOTE]
> **脱敏展示版（Sanitized Showcase · All Rights Reserved · 非开源仅供招聘与技术审阅）**：个人 AI 产品竞品拆解、四维数据驻留核查与合作风险尽调框架，内置虚构厂商样本（`AlphaNote`..`ZetaPlan`）离线一键复现。
> *Sanitized Showcase (All Rights Reserved — Non-Open-Source, Portfolio & Technical Review Only): Personal framework for AI SaaS competitor tear-downs, 4-axis data-residency redline verification, and partnership diligence, running offline on fictional synthetic vendor fixtures (`AlphaNote`..`ZetaPlan`).*

# AI Competitor & Compliance Audit Harness

A **zero-dependency, pure Python stdlib** methodology and executable audit harness for B2B AI SaaS product strategy, cross-border data-residency verification, heterogeneous pricing normalization, and external partnership legal/commercial due diligence.

## Why This Exists

Single-pass AI research agents collect surface pages far faster than manual review, but routinely fail on last-mile verification that actually governs enterprise procurement and product positioning:

1. **Landing-Page Deception**: Vendors market *"100% Domestic Data Residency"* on their hero banner while Privacy Policy `§5` routes audio transcription and LLM inference across borders.
2. **Cloud Global-Inference-Profile Drift**: Even when a SaaS vendor hosts customer storage in `Region_APAC_Local`, calling a generic multi-region cloud inference profile silently spills prompts outside the target region unless pinned to a regional endpoint with Zero-Data-Retention (ZDR) enabled.
3. **Silent Omissions Treated as Compliance**: When a vendor discloses at-rest cloud storage but stays silent on AI inference regions, 1-pass LLM summaries frequently guess *"compliant"* instead of holding the item as `UNDISCLOSED_PENDING`.
4. **URL & Citation Corruption**: Automated web scouts frequently append trailing punctuation (`.`, `,`, `;`, `)`, `。`) to URLs or pass uncited vanity numbers (`"10,000+ enterprises"`) into executive briefs as verified fact.
5. **Apples-to-Oranges Monetization & Partnership Traps**: Comparing per-seat monthly plans against weekly credit top-ups or subscriber-gated AI add-ons—or signing university/channel collaborations without pre-sandbox synthetic-only boundaries—causes avoidable commercial and legal rework.

This repository packages a **Two-Pass (`Scout -> Redline Reviewer`)** architecture that keeps the speed of automated collection while enforcing deterministic, fail-closed verification gates.

```
Pass 1: Agentic / Computer-Use Scout (fast surface-page collection)
   ├── Collects landing pages, pricing tiers, privacy policies, partnership drafts
   └── Produces structured VendorDossier / VendorPricingPlan / PartnershipProposal
                         │
                         ▼
Pass 2: Deterministic Redline Reviewer (zero-dependency Python gates)
   ├── redline_gate.py             -> 4-Axis Sovereignty + Routing Drift + URL/Citation Hygiene
   ├── pricing_and_trial_matrix.py -> 12m Effective TCO + Trial Friction (0-100) + HITL Safety
   └── partnership_diligence.py    -> 5-Dimension Risk Score + PROCEED / REDLINES / DECLINE Memo
```

## Core Modules

| Module | Capability | Key Outputs |
| :--- | :--- | :--- |
| [`src/competitor_audit/redline_gate.py`](src/competitor_audit/redline_gate.py) | 4-axis data-sovereignty decomposition (At-Rest, AI Inference/Speech, Subprocessors, ZDR/Opt-Out), homepage-vs-policy contradiction detector, cloud global-profile routing pitfall check, section-level citation (`§3`/`§5`) & URL sanitizer, vanity-metric quarantine | `RedlineAuditResult`, Markdown compliance matrix, itemized follow-ups |
| [`src/competitor_audit/pricing_and_trial_matrix.py`](src/competitor_audit/pricing_and_trial_matrix.py) | Normalizes `PER_SEAT_MONTHLY`, `WEEKLY_CREDIT_PACK`, `SUBSCRIBER_GATED_ADDON`, and `TIERED_ORG_SITE` into apples-to-apples 12-month effective TCO, transparent 0–100 Trial Friction Score, HITL review-before-write audit, and PM iteration recommendations | `NormalizedPricingAssessment`, Markdown comparison table |
| [`src/competitor_audit/partnership_diligence.py`](src/competitor_audit/partnership_diligence.py) | Evaluates university joint labs, industry summits, and channel co-marketing proposals across 5 legal/commercial dimensions (IP/Publication, Non-Compete/Exclusivity, Buyer-Channel Overlap, Unilateral Termination, Pre-Sandbox Synthetic-Only Data Boundary) | `PartnershipDiligenceMemo` (`PROCEED` / `PROCEED_WITH_REDLINES` / `DECLINE`) + itemized redlines |
| [`COMPETITOR_AND_COMPLIANCE_PLAYBOOK.md`](COMPETITOR_AND_COMPLIANCE_PLAYBOOK.md) | Bilingual (CN/EN) Product & BD Methodology Playbook explaining the Scout-to-Redline workflow, redline clauses, and executive decision trees | Operational SOP & checklists |

## Synthetic Benchmark Fixtures (`AlphaNote` .. `ZetaPlan`)

| Synthetic Vendor | Designed Audit Scenario | Expected Pass-2 Verdict |
| :--- | :--- | :--- |
| `AlphaNote` | Markets *"100% Domestic Data Residency"* + uncited `"10,000+ enterprises"`, while Policy `§5` routes speech/LLM inference to `Region_US_East` + trailing-punctuation URLs | `FAIL_MARKETING_CONTRADICTION` |
| `BetaFlow` | Markets *"Local-First Sovereign Workflow"* while incorporated in `Jurisdiction_Overseas_B` with cross-border support/telemetry transfers (`§4`) | `FAIL_MARKETING_CONTRADICTION` |
| `GammaWorkspace` | Discloses `Region_APAC_Local` storage (`§3`), stays silent on AI inference region and ZDR | `HOLD_UNDISCLOSED_OR_UNVERIFIED` (`UNDISCLOSED_PENDING`, never guessed compliant) |
| `DeltaAssist` | Stores in `Region_APAC_Local`, invokes a cloud `global_cross_region` managed inference profile without ZDR | `FAIL_ROUTING_DRIFT` |
| `EpsilonCopilot` | Full 4-axis compliance in `Region_APAC_Local` with regional pinned gateway, contractual ZDR + training opt-out, and section-level citations | `PASS_STRICT_RESIDENCY` |
| `ZetaPlan` | Missing section-level citations (`FAQ` without `§ref`), corrupted `ftp://` & trailing-punctuation URLs, uncited `"50,000+ teams"` vanity claim | `HOLD_UNDISCLOSED_OR_UNVERIFIED` |

## Quickstart (Zero `pip install` Needed)

Requires Python 3.10+ (pure stdlib only).

```bash
# Run the full end-to-end showcase demo (Markdown tables + itemized redlines)
python3 examples/run_audit_demo.py

# Or invoke the CLI directly via PYTHONPATH=src
PYTHONPATH=src python3 -m competitor_audit all --seats 15 --sites 3 --credits 2500

# Run individual modules with JSON output for downstream pipelines
PYTHONPATH=src python3 -m competitor_audit redline --format json
PYTHONPATH=src python3 -m competitor_audit pricing --seats 20 --sites 4 --annual-prepay
PYTHONPATH=src python3 -m competitor_audit partnership --format markdown

# Optional: editable install to register the `competitor-audit` console command
pip install --no-deps -e .
competitor-audit all
```

## Running the Test Suite

100% stdlib `unittest` (also compatible with `pytest` if installed):

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Repository Structure

```text
ai-competitor-and-compliance-audit-harness/
├── README.md
├── COMPETITOR_AND_COMPLIANCE_PLAYBOOK.md
├── LICENSE
├── pyproject.toml
├── .gitignore
├── src/
│   └── competitor_audit/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       ├── redline_gate.py
│       ├── pricing_and_trial_matrix.py
│       └── partnership_diligence.py
├── examples/
│   └── run_audit_demo.py
└── tests/
    └── test_competitor_audit.py
```

## 专有逻辑与护城河脱敏说明 / Proprietary Moat & Redaction Scope

| Scope / 边界 | Demonstrated in This Showcase / 本仓库公开演示内容 | Withheld Proprietary Moat / 已抽离的专有核心资产 |
| :--- | :--- | :--- |
| **Pass-1 Collection** | Structured `VendorDossier`, `VendorPricingPlan`, and `PartnershipProposal` schemas on synthetic fixtures (`AlphaNote`..`ZetaPlan`) | Automated Computer-Use browser interaction & session orchestration scripts, anti-bot crawl scheduling, and live vendor URL trackers |
| **Pass-2 Redline Rules** | Deterministic 4-axis verification state machine, cloud global-profile drift check, URL hygiene sanitizer, and minimal illustrative 3-pattern regex rules | Live cloud-provider regional endpoint registry, full multi-jurisdiction legal/privacy clause pattern library, and automated DPA clause extractors |
| **Scoring & Diligence** | 12-month effective TCO normalization math, 5-dimension partnership diligence structure, and simple illustrative `10 / 20 / 30` step default weights | Calibrated PLG trial-friction conversion weights, historical deal-risk weights, and internal enterprise negotiation playbooks |

## License & Usage Notice

**All Rights Reserved (Non-Open-Source)** — see [LICENSE](LICENSE). Provided strictly for recruitment evaluation, technical interview inspection, and local verification on synthetic fixtures.
