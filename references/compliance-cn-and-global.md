# Launch Legal Compliance: Dual-Track China Mainland & Global Checklist (2026)

Reference module for **Layer 6 (Regulatory & Legal Compliance)** of `ai-fullstack-prr`. Regulatory review cycles take weeks to months—never defer compliance checks to launch week.

---

## Track A — China Mainland Launch Compliance (2026 Active Framework)

Applies to websites, apps, mini-programs, and generative AI services accessible to the public using Mainland China infrastructure or operating domestically.

| Regulatory Obligation | Applicability & Entity Rules | Statutory Timeline / Lead Time | Practical Pitfalls & Mandatory Deliverables |
| :--- | :--- | :--- | :--- |
| **MIIT ICP Filing** (`工信部 ICP 备案`) | All websites, apps, and mini-programs hosted on Mainland China servers (free registration). | **5–20 business days** *(must complete BEFORE public launch)*. | Domain real-name holder, filing entity, and cloud account real-name must match 100%. Site must remain closed/blank during review (never launch unfiled). Display filing number in footer linked to MIIT query portal. |
| **MPS Public Security Filing** (`公安联网备案`) | All websites and mobile apps operating in Mainland China (separate second statutory duty). | Submit **within 30 days after launch** (~3–7 business days review). | Since Sept 2025, cloud providers (e.g., Alibaba Cloud) support 1-click sync via ICP data code. Note: Hong Kong/overseas servers skip ICP filing **but** cannot obtain MPS filing, hindering domestic commercialization. |
| **B2 ICP Telecom License** (`增值电信业务经营许可证 B2`) | Commercial internet info services: paid content/SaaS info fees, ad monetization, transaction matchmaking. | Plan months ahead per provincial Communications Administration cycle. | Pure showcase/informational non-commercial sites need ICP Filing only; revenue-generating information/platform models require B2 licensing. |
| **CAC Unified AI & Algorithm Filing** (`网信办 AI/算法统一备案`) | Public-facing generative AI or algorithmic recommendation with public-opinion or social-mobilization attributes—**INCLUDING apps wrapping third-party LLM APIs**. Must be a **Mainland registered company** (sole proprietors ineligible). | **~2–3 months** (initial provincial review 10–15 business days + CAC central review). | Mandatory unified portal **`https://beian.cac.gov.cn`** launched **Nov 9, 2026** (legacy systems retired). Major Chinese app stores reject listings without a valid filing number; display the filing number prominently. |
| **PIPL Privacy, AI Synthesis Labeling & Minor Protection** | All domestic apps/mini-programs/sites collecting personal data, plus AI-generated content or anthropomorphic interactive AI. | **Full verification pre-launch** (continuous 2026 enforcement sweeps). | First-launch privacy consent modal **must block** device fingerprinting and tracking SDK init until affirmative consent; disclose every 3rd-party SDK separately with individual consent; provide self-service online account deletion with timely erasure/anonymization. Add explicit visible AI marks per **Sept 2025 *AI Synthetic Content Labeling Measures***; ship minor mode + anti-addiction kill-switch for companion/anthropomorphic AI. |

---

## Track B — Global / EU / UK / US Launch Compliance (2026 Active Framework)

Applies extraterritorially based on **user location**, regardless of where the engineering team is incorporated.

### 1. GDPR & ePrivacy (EU / UK)
- **Zero pre-consent non-essential cookies**: Analytics, ad pixels, and personalization cookies/trackers MUST NOT write or fire before explicit opt-in. Verify manually in an incognito browser with DevTools Network/Application cleared.
- **Anti-Dark-Pattern Enforcement (2025–2026 priority)**:
  - Layer 1 of the Consent Banner **must** include a **"Reject All"** button with equal visual prominence and the same 1-click effort as "Accept All".
  - **Forbidden**: pre-checked non-essential boxes, burying "Reject" inside layer 2 settings, or blocking basic site access for users who decline tracking.
  - Most EU DPAs recommend re-prompting consent every **12 months** and retaining verifiable consent audit logs.
  - Integrate **Google Consent Mode v2** if running Google Ads in EEA/UK.
- **Data Governance**: Execute Data Processing Agreements (**DPAs**) with all cloud/API sub-processors and implement self-service or SLA-backed data export and erasure workflows (fines up to **€20M or 4% of global annual turnover**).

### 2. CCPA / CPRA (California, USA)
- If statutory California consumer thresholds apply, display a prominent **"Do Not Sell or Share My Personal Information"** opt-out link, fulfill access/deletion/opt-out requests within **45 days**, and note CPRA eliminated the automatic 30-day cure period (immediate fines up to **$7,500 per intentional violation**).

### 3. European Accessibility Act — EAA (Enforced June 28, 2025)
- **Immediate zero-grace-period enforcement** for all new B2C digital products/services, e-commerce, e-books, consumer SaaS, and B2C-serving SaaS launched after **June 28, 2025** (service exemption applies only to micro-enterprises with `<10` staff AND `<=€2M` annual turnover/balance sheet; pre-existing products face a **June 28, 2030** deadline).
- **Technical Standard**: **EN 301 549** (aligning Web UI to **WCAG 2.1 / 2.2 AA**):
  - Full keyboard navigation + high-contrast visible `:focus-visible` outlines.
  - Sufficient color contrast (`>=4.5:1` body text, `>=3:1` large text/UI).
  - Meaningful `alt` text on informative images; labeled form inputs + non-color-only error states; captions on video.
  - Respect `prefers-reduced-motion`; publish a public **Accessibility Statement**.
  - **Scope reminder**: Applies equally to **exported PDF reports, mobile views, and help documentation**.

### 4. EU Cyber Resilience Act (CRA) & EU AI Act — 2026 Deadlines
- **EU CRA Article 14 (Effective Sept 11, 2026)**: Mandatory reporting to ENISA/CSIRTs of **actively exploited vulnerabilities and severe security incidents** affecting downloadable software/digital products sold or distributed in the EU (penalties up to **€15M or 2.5% of global turnover**).
- **EU AI Act (Amended by Regulation 2026/1744 — Effective Dec 2, 2026)**: New prohibitions and content-marking obligations for existing generative AI systems enter into force.
