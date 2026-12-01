# Competitor Tear-Down, Data-Residency Redline & Partnership Diligence Playbook

# AI SaaS 竞品拆解、跨境数据合规红线与外部合作风控操作手册（中英双语）

> **Scope / 适用范围**：面向 AI SaaS 产品经理、商业化策略与 BD 负责人，提供一套「Agent 高效初筛采集 + 确定性红线门禁（兜底最后一公里幻觉与营销误导风险）」的可复用作业方法论。文中示例均基于本仓库合成测试集（`AlphaNote`..`ZetaPlan` 及虚构机构样本）。

---

## 1. Two-Pass Architecture: `Scout -> Redline Reviewer`

## 一、双通道架构：侦察兵（Scout）→ 红线复核官（Redline Reviewer）

### Why 1-Pass AI Research Fails / 为什么单轮 AI 调研容易踩坑

Single-pass AI research agents collect surface pages far faster than manual review, but routinely fail on last-mile verification—introducing four recurring, high-cost failure modes:

单轮 AI 调研能大幅加快表层信息收集，但在最后一公里核验上容易踩坑；在高合规/高客单价 B2B 场景中，以下四类失误会直接导致错误立项或合规误签：

| Failure Mode / 失效模式 | Typical Example (Synthetic) / 典型合成案例 | Deterministic Pass-2 Redline Gate / 第二道确定性门禁 |
| :--- | :--- | :--- |
| **Homepage-vs-Policy Contradiction**（官网口号与隐私条款背离） | `AlphaNote` 首页宣称 *"100% Domestic Data Residency"*，但隐私条款 `§5` 披露语音转写与 LLM 推理流向 `Region_US_East`。 | 强制对比营销主张与隐私条款原文；触发即标记 `FAIL_MARKETING_CONTRADICTION`，禁止合规放行。 |
| **Silent Field Optimism**（条款沉默被脑补为合规） | `GammaWorkspace` 披露了 `Region_APAC_Local` 静态存储（`§3`），但对 AI 推理地域和 ZDR 只字未提。 | **Fail-Closed 原则**：凡未在隐私/DPA 中明示的字段一律落入 `UNDISCLOSED_PENDING`，严禁根据存储地推定推理地。 |
| **Cloud Global-Inference-Profile Drift**（云端全局推理路由漂移） | `DeltaAssist` 主账号建在 `Region_APAC_Local`，却调用了云厂商默认的 `global_cross_region` 托管推理配置，高峰期流量自动跨区调度。 | 独立校验推理网关配置：非 `regional_pinned`、区域不匹配或缺少 ZDR / 训练退出均标记 `FAIL_ROUTING_DRIFT`。 |
| **URL Corruption & Vanity Numbers**（链接尾标污染与虚标数字） | 抓取链接末尾黏连 `.` / `,` / `)` / `。` 导致死链；未核验的 *"10,000+ enterprises"* 被当成事实写进汇报。 | 自动清洗尾标并校验 URL 合法性；无章节号（`§ref`）引用的主张直接拒绝，规模虚标一律隔离为 `UNVERIFIED_VENDOR_CLAIM`。 |

### Operational Division of Labor / 人机与双通道分工

1. **Pass 1 — Agentic / Computer-Use Scout（极速采集层）**：
   - Collects pricing pages, trial flows, privacy policies, subprocessor lists, and partnership drafts into structured JSON/dataclass dossiers.
   - Allowed to optimize for recall and speed; **never** allowed to issue final compliance or legal sign-off.
2. **Pass 2 — Deterministic Redline Reviewer（确定性红线门禁）**：
   - Runs pure-code policy checks (`redline_gate.py`, `pricing_and_trial_matrix.py`, `partnership_diligence.py`) with zero LLM guesswork.
   - Any missing section quote (`§3`, `§5`), unpinned cloud profile, or silent ZDR term blocks sign-off automatically and generates concrete vendor follow-up questions.

---

## 2. Four-Axis Data-Sovereignty Decomposition

## 二、数据主权四轴拆解框架

Never collapse data residency into a single checkbox (*"Is it hosted locally?"*). Always audit all **four independent axes**:

切勿把“数据合规”简化为一个布尔值（“是否本地部署”），必须将每家厂商拆解到以下**四个独立维度**：

1. **Axis 1 — At-Rest Storage Region（静态数据存储地域）**
   - Where databases, uploaded files, backups, and audit logs live at rest.
   - *Trap*: Vendors routinely highlight Axis 1 in bold on the homepage while hiding Axes 2–4 in footnotes.
2. **Axis 2 — AI Inference & Speech-Transcription Region（AI 推理与语音转写地域）**
   - Where live prompts, documents, and audio streams are processed by LLM and ASR APIs.
   - *Cloud Pitfall*: Managed AI gateways frequently default to **global/cross-region inference profiles** for throughput failover. Strict regional residency requires **regional pinned endpoints** (`profile_type="regional_pinned"`) inside `target_region`, plus gateway-level ZDR.
3. **Axis 3 — Subprocessor Chain & Legal Incorporation（子处理商链路与主体注册地）**
   - Full list of downstream cloud, analytics, support, and AI subprocessors with explicit processing regions.
   - *Trap (`BetaFlow` pattern)*: Local-first branding paired with overseas incorporation (`Jurisdiction_Overseas_B`) and cross-border support/telemetry access (`§4`) creates legal transfer exposure even when primary storage sits locally.
4. **Axis 4 — Zero-Data-Retention (ZDR) & Model-Training Opt-Out（零数据留存与模型训练退出）**
   - Contractual guarantee (DPA / Enterprise Terms) that prompts and outputs are neither retained past response generation nor used to train foundation models.
   - *Rule*: Marketing FAQ assurances are insufficient; require section-level legal quotes (`§ref` + verbatim quote + clean URL).

### Citation & URL Hygiene Checklist / 引用与链接洁净度红线

- **Section-Level Quote Mandatory**: Every compliance assertion must cite a specific section (`§3`, `§5.2`, `Section 4`, `Article 6`) plus a verbatim quote and a validated `http(s)` URL. Vague citations (`"FAQ"`, `"homepage"`) are rejected as `UNVERIFIED_CITATION`.
- **Trailing Punctuation Sanitization**: Strip prose punctuation (`.`, `,`, `;`, `]`, `>`, `。`, `，`, `；`, unbalanced `)`) accidentally concatenated during scraping; flag non-HTTP(S) or malformed URLs for manual repair.
- **Vanity Metric Quarantine**: Uncited adoption claims (`"10,000+ enterprises"`, `"50,000+ teams"`, `"#1 platform"`, `"99.99% accuracy"`) are automatically quarantined as `UNVERIFIED_VENDOR_CLAIM` and barred from executive battlecards.

---

## 3. Heterogeneous SaaS Pricing & Trial Friction Normalization

## 三、异构 SaaS 免费试用与定价口径归一化

Competitors intentionally price across incompatible units to obscure true annual spend. Before recommending product packaging or price moves, normalize every competitor onto a single **Usage Scenario** (`seats`, `sites`, `monthly_ai_credits_needed`, `billing_cycle_months=12`, `has_existing_core_subscription`):

| Pricing Archetype / 定价模型 | Normalization Formula / 归一化口径 | Common Hidden Cost / 常见隐性成本 |
| :--- | :--- | :--- |
| `PER_SEAT_MONTHLY`（按席位月付） | `seats × $/seat/mo × 12 × (1 - annual_discount)` | Seat sprawl when occasional reviewers need read/approve seats. |
| `WEEKLY_CREDIT_PACK`（周重置点数包 + 增购包） | `base_fee × 12 + ceil(max(0, annual_needed - weekly_credits × 52) / pack_size) × pack_price` | Unused weekly credits expire; bursty workloads trigger expensive overage packs (>25% of TCO). |
| `SUBSCRIBER_GATED_ADDON`（主产品订阅绑定 AI 附加包） | `addon_fee × seats × 12 + (0 if existing_subscriber else core_platform_cost)` | Greenfield buyers pay full core platform switching cost just to unlock the AI add-on. |
| `TIERED_ORG_SITE`（单站点 vs 多站点机构阶梯） | `single_site × 12` (if `sites == 1`), else `(multi_base + extra_sites × extra_fee) × 12` | Sharp cliff when expanding from 1 site to 2–5 sites. |

### Trial Friction Score (0–100, Illustrative `10 / 20 / 30` Step Defaults) / 试用摩擦度评分（示例阶梯权重）

> *Note / 说明*：以下采用 `10 / 20 / 30` 阶梯示例权重演示评分结构；实机 Computer-Use 试用流自动抓取脚本与经业务校准的转化摩擦权重已作为专有资产脱敏抽离。

- **No self-serve free trial**: `+30`
- **Existing-subscriber lock gate**: `+20`
- **Credit card required upfront**: `+20`
- **Sales-call / manual provisioning gate**: `+20`
- **Short trial window (`< 14 days`)**: `+10` (`>= 14 days`: `0`)
- **Missing HITL Review-Before-Write Safety Gate**: `+10` (regulated B2B teams hesitate to trial AI tools that write or publish directly into live workspaces without a human diff/approval step).

**Product Iteration Heuristic / 产品迭代决策启发**：
- If top competitors score `>= 40` on Trial Friction (credit-card gates, subscriber locks, or missing HITL previews), shipping a **14-day cardless synthetic-data trial with mandatory Review-Before-Write HITL confirmation** becomes a high-ROI PLG wedge—even without undercutting headline price.

---

## 4. External R&D, Summit & Institutional Partnership Diligence

## 四、外部产学研、行业峰会与渠道合作风控研判

Before committing engineering time, brand co-marketing, or pilot data to an external university lab, industry summit, or reseller alliance, run every draft MOU/invitation through the **5-Dimension Risk Matrix**:

| # | Dimension / 研判维度 | Hard-Blocker Redlines / 一票否决红线 | Standard Negotiation Redline / 标准修改条款 |
| :--- | :--- | :--- | :--- |
| **1** | **Foreground/Background IP & Publication Scope**（前后景知识产权与发表审查） | Background IP ownership blurred; counterparty claims sole ownership of Foreground IP. | Strictly retain all Background IP; ensure unrestricted commercial license to Foreground IP; mandate **30-day pre-publication review** + **trade-secret redaction veto**. |
| **2** | **Explicit/Implicit Non-Compete & Exclusivity Locks**（显性/隐性竞业与排他锁） | Explicit non-compete; vertical/geographic exclusivity `>= 12 months`. | Strike non-compete and MFN/ROFR; keep all collaborations strictly **non-exclusive**. |
| **3** | **Buyer-Channel Overlap**（买方渠道重叠与客户归属） | High segment overlap (`>= 50%`) + counterparty ships a competing module + unclear customer ownership. | Document CRM lead-attribution firewall; end-customer subscriptions and billing remain solely with product vendor. |
| **4** | **Unilateral Withdrawal / Termination Rights**（单方退出与终止后遗留陷阱） | No convenience exit paired with perpetual post-termination brand/IP survival traps. | Require mutual **termination-for-convenience (`<= 30 days` notice, zero penalty)**; revoke logo/API rights immediately on exit. |
| **5** | **Pre-Sandbox Synthetic-Only Data Boundary**（沙箱前纯合成数据边界） | Demands live customer data or PII prior to executed DPA and isolated sandbox sign-off. | Enforce **Pre-Sandbox Synthetic-Only Data Exhibit**; require isolated sandbox tenant + 14-day post-pilot data destruction certificate. |

### Go / No-Go Decision Rule / 决策门禁规则

- **`PROCEED`**: All 5 dimensions rated `LOW` risk. Ready for standard legal execution.
- **`PROCEED_WITH_REDLINES`**: No structural IP/exclusivity blocker and `< 2` critical blockers, but `>= 1` `MEDIUM`/`HIGH` (or single fixable) gap exists. Issue the itemized redline list before any kickoff call.
- **`DECLINE`**: Any structural Background-IP/Non-Compete hard blocker, OR `>= 2` `CRITICAL` dimensions / hard blockers. Walk away unless counterparty agrees to a full structural rewrite.

---

## 5. Verification & Audit Discipline / 核验与审计纪律

- Re-run `PYTHONPATH=src python3 -m unittest discover -s tests -v` after any rubric weight or regex update.
- Keep synthetic fixtures 100% decoupled from real customer records or confidential vendor NDAs.
- Never allow Pass-1 agent text summaries to overwrite Pass-2 deterministic verdicts.
