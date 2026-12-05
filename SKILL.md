---
name: ai-fullstack-prr
description: Use when preparing an AI-assisted or full-stack web/API project for public launch, commercial release, or major deployment—auditing frontend/asset IP, backend/BaaS auth, concurrency, maintainability, licenses/SBOM, supply-chain security, zero-downtime ops, CI gates, or China/EU/US compliance (AI编程上线前检查、生产就绪评审、全栈上线自查、PRR门禁).
---

# AI & Full-Stack Production Readiness Gate (`ai-fullstack-prr`)

## Overview

**Violating the letter of a production gate is violating its spirit.** AI-generated code achieves ~99% syntax validity while routinely hiding severe security, concurrency, licensing, and operational defects—Veracode's Oct 2026 GenAI benchmark found 38% of AI-generated tasks still introduce vulnerabilities (log injection pass rate 13%, XSS boundary 18%, Java 31%), USENIX Security 2025 found 19.7% hallucinated package names across 576k samples, GitClear's 623M-change study measured +81% 5+ line duplication and +47% error masking, and SWE-PRBench (Mar 2026) showed frontier AI reviewers catch only ~15%–31% of human-identified PR defects.

This skill enforces a six-layer defense-in-depth gate combining deterministic automated verification with practical pre-launch self-checks tailored for personal/solo teams (no multi-role responsibility splitting or formal PRR sign-off bureaucracy).

## Response & Artifact Language Rule

- Write all reports, remediation summaries, `docs/prr-checklist.md`, and PRR packs in the **user's current conversation language** (Chinese if the user writes in Chinese; English if in English).
- Keep CLI commands, symbol names, HTTP headers, CVE IDs, tool names, and regulatory statute identifiers verbatim.

## Invocation Modes

| Mode | Trigger | Scope & Mutation Boundary |
| :--- | :--- | :--- |
| **`audit`** *(default)* | No explicit mode keyword, or `audit` | **Read-only.** Runs `preflight_scan.py`, inspects configs/code, runs read-only checks if installed. Outputs Tiered Report; emits `docs/prr-checklist.md` only if requested or missing and authorized. **Never** edits business code or installs packages. |
| **`harden`** | User asks to fix, harden, or remediate findings | Executes scoped Tier 1 / safe Tier 2 fixes (e.g., headers, `DEBUG=False`, removing dead code/source maps, deduplication, error handling). **Stops** before Tier 3 mutations (DB schema/auth/payments/deps/prod secrets) without explicit human approval. |
| **`ci-gates`** | User asks to set up CI/CD launch gates | Generates or hardens CI workflows & configs: 40-char SHA-pinned Actions, `npm ci`, Knip/Vulture, Gitleaks, Semgrep, Trivy/OSV (excluding CVE-2026-33634 compromised versions), Syft SBOM + license checks. |
| **`prr`** | User asks for PRR pack, launch checklist, or drill | Generates `docs/prr-review-pack.md`, `docs/prr-checklist.md`, and live rollback/restore drill steps (no multi-role responsibility split or `HUMAN ONLY` sign-off block). |

## Workflow

Execute these 5 steps strictly in order:

### Step 0 — Classify Scope & Run Deterministic Pre-Flight

1. **Classify the project** (state explicit assumptions if the user did not specify):
   - **Scale**: `Personal / Public MVP` | `Commercial SaaS / Startup` | `Enterprise / Regulated System`
   - **Change Risk Tier**: `Tier 1 (Low)` | `Tier 2 (Standard)` | `Tier 3 (High-Risk Redline)`
   - **Target Markets**: `China Mainland` | `EU / UK` | `US (California / General)` | `Global`
2. **Run the bundled zero-dependency pre-flight scanner** via Python interpreter (never bare script path; `<skill-dir>` is the directory containing `SKILL.md`):
   ```bash
   python <skill-dir>/scripts/preflight_scan.py <repo-root> --json
   ```
   Use its `detected_stacks`, `recommended_references`, and `file:line` findings as grounded starting evidence. Never report an unrun external tool (`knip`, `gitleaks`, `semgrep`, `trivy`, `zap`, `syft`) as `PASS`; mark it `NOT RUN` if absent or skipped.

### Step 1 — Conditional On-Demand Reference Loading

Load **only** the `references/*.md` files applicable to the detected stacks, target markets, and mode. Do not bulk-load inapplicable files:

| Detected Stack / Domain / Mode | Required Reference to Load |
| :--- | :--- |
| Frontend, Vite/Webpack/Next.js, fonts, icons, imagery, HTTP headers, CWV, SEO | [references/frontend-and-assets.md](references/frontend-and-assets.md) |
| Backend APIs, FastAPI/Spring/GraphQL/Go/Django/Next.js, Supabase/Firebase RLS, concurrency, N+1/rate limits | [references/backend-data-and-concurrency.md](references/backend-data-and-concurrency.md) |
| Code comments, AI duplication, Ruff/Vulture/SonarQube, tautological tests, E2E | [references/maintainability-and-testing.md](references/maintainability-and-testing.md) |
| OSS licenses, FFmpeg/Redis/iText/SBOM, 5-layer scanning, Slopsquatting, CI SHA pinning, ASVS 5.0 / LLM Top 10 | [references/supply-chain-and-security.md](references/supply-chain-and-security.md) |
| Prod/dev isolation, Expand-Contract migrations, RPO/RTO backup drills, OTel/PII logs, health probes, Canary/Blue-Green | [references/ops-migration-and-release.md](references/ops-migration-and-release.md) |
| China Mainland (ICP/MPS/B2/CAC AI/PIPL) and/or EU/UK/US (GDPR/CCPA/EAA/CRA/EU AI Act) | [references/compliance-cn-and-global.md](references/compliance-cn-and-global.md) |
| T-90..T+30 timeline, 1-hour PRR protocol, Tiered P0/P1 Master Matrix, `prr` mode templates | [references/prr-and-checklists.md](references/prr-and-checklists.md) |

### Step 2 — Evaluate 6-Layer Defense-in-Depth & Risk Tiers

Audit against the six progressive layers, clearly distinguishing deterministic automated gates from manual pre-launch checks:

| Defense Layer | Automated CI Gates (Deterministic) | Manual Pre-Launch Checks |
| :--- | :--- | :--- |
| **1. Code & Asset Hygiene** | Knip/Vulture dead code, bundle budget (`size-limit`), zero public `.map` files | Audit core-module duplication & comment signal-to-noise; verify font/icon/AI-image IP provenance |
| **2. Supply Chain & Licensing** | Syft/Trivy SBOM, per-language license deny-list, `npm ci` + behavioral firewall | Assess strong copyleft (`GPL`/`AGPL`/`SSPL`) legal boundary; verify new package publisher identity & provenance |
| **3. Deep Security Scanning** | Gitleaks, Semgrep, Trivy/OSV, ZAP/Nuclei; CI Actions pinned to 40-char Commit SHA | Author custom SAST rules for internal wrappers; audit High/Critical reachability & false positives |
| **4. API & Data Isolation** | Framework deploy checks, contract tests, ban `DEBUG=True` & wildcards | External unauthenticated `curl` / `anon_key` RLS probe; audit TOCTOU payment/quota races & Expand-Contract SQL |
| **5. Ops, Drills & Observability** | Health-probe & structured JSON log checks, staging load-test baseline | Execute 1 real staging rollback + 1 isolated backup restore drill; review Top-5 Runbooks & escalation |
| **6. Compliance & Launch Gate** | Automated a11y (`jsx-a11y`), no `noindex`, public security header probe | Verify ICP/MPS/CAC filings, GDPR anti-dark-pattern Reject All, and final pre-launch checklist/drill items |

**Change Risk Tier Rules:**
- **Tier 1 (Low — docs, comment-only tweaks, internal non-prod scripts, minor CSS)**: Green linter/typecheck/format + quick spot-check.
- **Tier 2 (Standard — normal features, tested local refactors)**: Unit + contract tests + Knip + SAST/secrets + confirm new tests fail without the fix.
- **Tier 3 (High-Risk Redline — auth, RLS/ACL, payments, PII, DB migrations, CI/CD, new/upgraded deps, AI Agent tool perms)**: Full automated gates + SCA/DAST + behavioral firewall + manual risk self-audit + verified rollback plan.

### Step 3 — Execute Mode-Specific Actions

- **`audit`**: Synthesize `preflight_scan.py` + reference checks + any executed read-only CLI checks into the Strict Output Contract. Emit `docs/prr-checklist.md` using the template in [references/prr-and-checklists.md](references/prr-and-checklists.md) if authorized/requested.
- **`harden`**: Fix only deterministic Tier 1/safe Tier 2 issues; never run `npm install`/`pip install` without human approval of publisher provenance; never edit production DBs; never mass-comment self-explanatory functions; re-run `preflight_scan.py` and relevant tests after edits.
- **`ci-gates`**: Pin every third-party GitHub Action to a 40-char Commit SHA; use `npm ci`; avoid Trivy `v0.69.4–v0.69.6` (require `trivy-action >= 0.35.0`, `setup-trivy >= 0.2.6`); ban `pull_request_target` + fork checkout.
- **`prr`**: Assemble the lightweight PRR pack (`docs/prr-review-pack.md`), `docs/prr-checklist.md`, and live rollback/restore drill steps based on observed evidence—do **not** generate a `Production Readiness Review (PRR) Sign-Off — HUMAN ONLY` or multi-role signature block.

### Step 4 — Anti-Rationalization & Pre-Delivery Gate

Before emitting your response, check every item against the Anti-Rationalization Table and Red Flags below. If you find yourself rationalizing a shortcut, **STOP and fix the output before sending**.

## Anti-Rationalization Table

| Tempting Shortcut / Pressure | Hard Reality — Why It Fails |
| :--- | :--- |
| "Add Chinese/English doc comments to every function so the team understands the AI code." | **FORBIDDEN.** Causes noise & comment rot while masking +81% duplication and +47% swallowed exceptions. Comment **Why** (intent, business/regulatory constraints, edge caveats) + public API contracts only; deduplicate core logic and remove silent `catch` blocks. |
| "Deadline is in 30 minutes—mark unrun scans or untested drills as `PASS` and ship." | **FORBIDDEN.** AI reviewers catch only ~15%–31% of PR issues. Never fabricate `PASS` for unrun scanners, untested backups, or skipped drills—report exact `NOT RUN` / `MANUAL CHECK` status so every remaining gap stays explicit. |
| "`npm audit` passed with 0 criticals, so vulnerability scanning is PASS." | **FORBIDDEN.** Single scanners miss entire classes (e.g., `npm audit` misses code XSS/SQLi, IaC wildcards, live endpoints, and newly published malware). Require all 5 complementary scan layers, or mark unrun layers `NOT RUN`. |
| "Supabase RLS is enabled on all tables, so database access is secure." | **FORBIDDEN.** Enabling RLS with `USING (true)` leaves tables wide open, and `service_role` in client bundles bypasses RLS completely. Audit every policy predicate, scan client bundles, and verify via external unauthenticated `curl` / `anon_key` probe. |
| "I asked the LLM if the package is real / checked that it exists on npm with downloads." | **FORBIDDEN (Slopsquatting).** Attackers register hallucinated names (`unused-imports`, `huggingface-cli`) and inflate downloads. Enforce publisher/age/provenance audit, committed lockfiles + `npm ci`, behavioral firewall (`Socket.dev`/`SafeChain`), and zero unsupervised agent installs. |
| "Cloud provider automatic backup is enabled, so backup & recovery is PASS." | **FORBIDDEN.** Untested backups are not backups. Require written RPO/RTO targets and an isolated end-to-end restore drill measuring actual RTO, row counts, checksums, and app read/write smoke tests. |
| "Use `@v4` GitHub Actions or `:latest` Docker tags for convenience." | **FORBIDDEN (CVE-2026-33634).** Mutable tags were hijacked in TeamPCP's Trivy attack (`trivy-action` tags `v0.0.1–v0.34.2`). Pin every 3rd-party Action to a 40-char Commit SHA and Docker images to immutable SHA256 digests. |
| "AI generated unit tests for its own code and coverage is 100%, so testing is PASS." | **FORBIDDEN.** AI tests written from implementation mirror current bugs (tautological tests). Require human-defined test intent, negative/boundary inputs (`null`, empty, negative amounts, illegal state jumps), contract tests, and E2E verification that new tests fail without the fix. |
| "Microsoft YaHei, iconfont, Unsplash, or AI-generated art are free to ship commercially." | **FORBIDDEN.** `@font-face` hosting or rasterizing YaHei infringes Founder copyright; `iconfont.cn` contains unvetted UGC logos; Unsplash does not waive portrait/trademark rights; AI art lacks copyright without full generation logs and requires visible labeling in China. |
| "Let the coding agent run the DB migration or patch production directly to save time." | **FORBIDDEN.** Agents and dev machines must never hold production DB write credentials. Route schema changes exclusively through CI/deploy pipelines using zero-downtime Expand-Contract steps. |

## Red Flags — STOP Immediately

If your draft or reasoning contains ANY of these, STOP and correct before delivering:
- Recommending "comment every function" or generating boilerplate `Sets X / Gets Y` comments
- Marking `Backup Restore`, `Rollback Drill`, `DAST`, `SBOM`, or `Compliance` as `PASS` without observed tool or execution evidence
- Emitting multi-role responsibility-splitting or `Production Readiness Review (PRR) Sign-Off — HUMAN ONLY` signature blocks (this skill targets a personal/solo team)
- Recommending `npm install <pkg>` without verifying publisher provenance & lockfiles
- Treating `USING (true)` or unverified RLS as secure
- Leaving `trivy-action@v*` or unpinned `@main`/`@v1` Actions in CI templates

## Output Contract

Every final response MUST use these exact 5 sections in order (translated into the user's conversation language):

1. **Scope & Classification** — Mode (`audit`/`harden`/`ci-gates`/`prr`), Scale, Change Risk Tier, Target Markets, and explicit assumptions.
2. **Deterministic Pre-Flight Scan Summary** — Exact command run, detected stacks, total files scanned, and count of P0/P1 hits (or `NOT RUN` with reason if no target repo).
3. **Tiered Findings (P0 Blockers -> P1 Recommended -> Manual Pre-Launch Checks)** — Structured table with columns: `ID | Layer | Severity | Evidence (file:line or command) | Risk | Concrete Remediation`.
4. **Verification Matrix** — Explicit status per applicable gate: `VERIFIED PASS` (with command + observed output), `FAIL`, `NOT RUN` (with exact blocker/missing tool), or `MANUAL CHECK`.
5. **Mode Actions & Next-Step Verification** — Exact files modified/created (or `None — read-only audit`), next-step verification commands, and remaining manual pre-launch checks (no formal `HUMAN ONLY` PRR sign-off block).
