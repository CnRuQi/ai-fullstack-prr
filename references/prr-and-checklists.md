# Backward Launch Timeline, 1-Hour PRR Protocol & Tiered Acceptance Matrix

Reference module for **Layer 6 (Launch Gate)** and **`prr` / `audit` checklist generation** of `ai-fullstack-prr`.

---

## 1. Backward Launch Critical-Path Timeline (T-90 Days to T+30 Days)

Schedule long-lead regulatory filings and architectural hardening well before launch week:

| Milestone | Critical-Path Workstream |
| :--- | :--- |
| **T-90 Days** | Submit **CAC AI / Algorithm Filing** (`https://beian.cac.gov.cn`, ~2–3 months lead time) if offering public generative AI/recommendations in China; lock **Dev/Staging/Prod credential isolation** and RPO/RTO targets. |
| **T-60 Days** | Assess/apply for **B2 ICP License** (if commercial info/platform); execute **GDPR DPAs** with cloud/AI processors; design **Expand-Contract** DB migration plan; initiate **EAA / WCAG 2.2 AA** accessibility audit. |
| **T-30 Days** | Submit **MIIT ICP Filing** (5–20 business days); complete full **OSS License / SBOM / Commercial Font / Visual IP** audit; pin all GitHub Actions to 40-char SHAs and enable 5-layer security scanning + Slopsquatting firewall. |
| **T-14 Days** | Run staging **`k6` + `Playwright` baseline load test**; complete **isolated DB backup restore drill** measuring RTO; finalize Top-5 Incident Runbooks; deploy **CSP in `Report-Only`** mode; verify Core Web Vitals & PIPL/GDPR consent banners. |
| **T-7 Days** | Execute **staging release rollback drill**; run external unauthenticated **`curl` + `anon_key` RLS + IDOR/Mass Assignment** probes; freeze non-critical features and resolve all P0 blockers. |
| **T-1 Day** | Consolidate completed PRR checklist, architecture notes, scanner reports, and Runbooks; confirm all P0 blockers are closed. |
| **T-0 (Launch)** | Run lightweight pre-launch review + live rollback/restore drill, then roll out via **Blue-Green or Canary (1%–5% initial)** with Golden Signals monitoring active. |
| **T+30 Days** | Complete **MPS Public Security Filing** (statutory 30-day post-launch deadline in China); review 28-day p75 Core Web Vitals, alert noise, and retire dated PRR waiver conditions / stale feature flags. |

---

## 2. Lightweight Personal / Solo Pre-Launch PRR Protocol

Designed for personal projects and solo/small teams without multi-role responsibility splitting or formal signature ceremonies—focus strictly on high-ROI verification before cutover:

1. **T-1 Day — Consolidate Evidence**: Gather the filled `docs/prr-checklist.md`, scanner outputs, deployment config, and Incident Runbooks in one place.
2. **Audit `FAIL`s, Challenge `N/A`s & Spot-Check `PASS`es**:
   - Resolve or explicitly log every `FAIL` item.
   - Verify **every item marked `N/A`** has a clear technical justification (no casual skips).
   - Spot-check at least **3 `PASS` items** against live evidence (monitoring dashboard, scan output, RLS policy, or HTTP header response).
3. **Execute 1 Live Operational Drill (Mandatory for stateful/prod launches)**:
   - Perform a real action before launch: **either** trigger a staging/static release rollback **or** restore a recent DB backup to an isolated instance, confirming actual elapsed RTO and basic read/write smoke tests.
4. **Log Deferred Conditions**:
   - For any non-P0 item deferred past launch, record a tracked issue ID and target cleanup date in the checklist or issue tracker.

---

## 3. Tiered Pre-Launch Master Acceptance Matrix (`P0` Blocker vs. `P1` Recommended)

| Domain | Check Item | Personal / Public MVP | Commercial SaaS / Startup | Enterprise / Regulated System |
| :--- | :--- | :--- | :--- | :--- |
| **Frontend & Assets** | Run `Knip` to strip dead code & ghost deps; audit heavy CJS & Barrel Files | P1 Recommended | **P0 Blocker** | **P0 Blocker** |
| **Frontend & Assets** | Verify font licensing (no `@font-face`/raster YaHei), strip unused weights & WOFF2 subset | **P0 Blocker** *(anti-demand-letter)* | **P0 Blocker** | **P0 Blocker** |
| **Frontend & Assets** | Remove public `.map` Source Maps (`hidden-source-map` + private Sentry/ARMS upload) | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** |
| **Frontend & Assets** | Audit icons (`iconfont` UGC trap), stock photo portrait/trademark rights & AI image labels | P1 Recommended | **P0 Blocker** | **P0 Blocker** |
| **Frontend & Experience** | Configure HTTP security headers (`nosniff`/`CSP`/`X-Frame-Options`/`HSTS`), strict CORS & remove `noindex` | **P0 Blocker** *(core headers)* | **P0 Blocker** *(incl. CSP Report-Only)* | **P0 Blocker** *(incl. Nonce CSP)* |
| **Frontend & Experience** | Verify Core Web Vitals (`LCP<=2.5s`, `INP<=200ms`, `CLS<=0.1`) & baseline a11y | P1 Recommended | **P0 Blocker** | **P0 Blocker** *(incl. EAA audit)* |
| **Backend & Data** | Remove debug/test routes; disable FastAPI `/docs`, Spring Actuator `*`, GraphQL Introspection, Go `pprof`, Django `DEBUG` | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** |
| **Backend & Data** | External `curl` probe on private endpoints & full BaaS RLS audit (no `USING (true)`, no client `service_role`) | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** |
| **Backend & Data** | Audit payment/quota/inventory TOCTOU races (atomic SQL/locks/idempotency keys) & A10 Fail-Closed exceptions | **P0 if monetized** | **P0 Blocker** | **P0 Blocker** + concurrency load test |
| **Backend & Data** | Rate-limit auth/OTP/signup/AI endpoints + hard Token & billing circuit breakers | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** |
| **Maintainability** | Add *Why* comments on public API contracts & complex rules; strip AI fluff comments & silent `catch` | P1 Recommended | **P0 Blocker** | **P0 Blocker** |
| **Maintainability** | Deduplicate core paths & clean cross-file backend dead code (`Vulture`/`Skylos`); human-verify negative/boundary tests | P1 Recommended | **P0 Blocker** | **P0 Blocker** *(coverage & complexity gates)* |
| **Licensing & Supply Chain** | Scan direct + transitive OSS licenses (block GPL/AGPL/SSPL leaks); audit FFmpeg/`iText`/Redis-Valkey | **P0 if commercial** | **P0 Blocker** + `THIRD-PARTY-NOTICES` | **P0 Blocker** + archived SBOM |
| **Vulns & CI Defense** | Pass secret scan (`Gitleaks` full Git history) + SAST (`Semgrep`) + SCA (`Trivy`/`OSV`) | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** |
| **Vulns & CI Defense** | Slopsquatting defense (publisher check, committed lockfile, `npm ci`, Socket/SafeChain) + staging DAST (`ZAP`/`Nuclei`) | P1 (`npm ci` **P0**) | **P0 Blocker** | **P0 Blocker** + external pentest |
| **Vulns & CI Defense** | CI self-hardening: pin all 3rd-party GitHub Actions to 40-char Commit SHAs; ban unsafe `pull_request_target` | P1 Recommended | **P0 Blocker** | **P0 Blocker** *(ASVS 5.0 L2/L3)* |
| **Ops & Disaster Recovery** | Hard Dev/Prod credential isolation (no agent access to prod DB); redacted JSON logs & error alerting (`Sentry`) | **P0 Blocker** | **P0 Blocker** | **P0 Blocker** *(full OTel + SIEM)* |
| **Ops & Disaster Recovery** | Execute 1 backup restore drill + 1 rollback drill; Expand-Contract migrations; Blue-Green/Canary + Runbooks | Restore check **P0** | **P0 Blocker** | **P0 Blocker** + verified drill record |
| **Compliance (China)** | MIIT ICP Filing (pre-launch), MPS Filing (<=30d post-launch), PIPL consent/deletion, AI labeling & CAC AI Filing | **P0 if public in CN** | **P0 Blocker** *(incl. B2 assessment)* | **P0 Blocker** + dedicated legal review |
| **Compliance (Global)** | GDPR anti-dark-pattern Reject All Cookie banner, CCPA opt-out, EU EAA accessibility, CRA/EU AI Act milestones | **P0 if serving EU/US** | **P0 Blocker** | **P0 Blocker** + SOC 2 / ACR pack |

---

## 4. Checklist Emission Guidelines (`docs/prr-checklist.md`)

When generating `docs/prr-checklist.md` or a `prr` pack:
- Populate only observed statuses: `VERIFIED PASS` (with command + output), `FAIL`, `NOT RUN` (with missing tool/blocker), `MANUAL CHECK` (for external/live items not verifiable locally), or `N/A` (with explicit justification).
- Include exact pre-launch verification commands (e.g., `preflight_scan.py`, `gitleaks`, `curl -I` header probes, rollback/restore drill steps).
- **Do NOT** emit a `Production Readiness Review (PRR) Sign-Off — HUMAN ONLY` section, independent-reviewer/non-author attestation, or formal responsibility-splitting signature slots.
