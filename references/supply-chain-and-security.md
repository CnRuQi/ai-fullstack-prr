# Open-Source Licensing, SBOM & Multi-Layer Supply-Chain Security

Reference module for **Layer 2 (Supply Chain & Licensing)** and **Layer 3 (Deep Security Scanning & CI Self-Protection)** of `ai-fullstack-prr`.

---

## 1. Open-Source License Compliance & Commercial Minefields

Open source is **not** free-for-all commercial software. Chinese judicial precedents—Shenzhen Intermediate Court (*Luohe v. Fengling*, 2021) and Guangzhou IP Court (*Luohe v. Wanyou*)—established that GPL v3 is an enforceable copyright license contract with a resolutory condition: failing to satisfy copyleft obligations under GPL Clause 8 automatically terminates the license under China's Civil Code, rendering subsequent distribution copyright infringement (RMB 500,000 damages awarded in *Luohe v. Fengling*).

### Four High-Risk Commercial Dependency Minefields

Inspect **direct dependencies, transitive dependencies, and build flags**:

| Component / Pattern | Trap | Safe Production Remediation |
| :--- | :--- | :--- |
| **FFmpeg compile flags** | Default core is LGPL v2.1+ (allows proprietary dynamic linking `.dll`/`.so` if copyright notices, matching FFmpeg source, and reverse-engineering allowances are preserved). Passing `--enable-gpl` (e.g., for `libx264`/`libx265`) flips the **entire binary** to strong copyleft GPL, infecting even dynamically linked proprietary hosts. | Recompile with `--disable-gpl --disable-nonfree`; verify via `ffmpeg -version`. Use LGPL `OpenH264`, BSD `libvpx`/`libdav1d`, Apache-2.0 `libaom`, or OS hardware codecs. |
| **Infrastructure relicensing wave** | Redis 7.4+ (Mar 2024) switched from BSD to non-OSI RSALv2/SSPLv1; Redis 8 (May 2025) added AGPLv3. Unmodified network clients not reselling managed DB hosting usually avoid copyleft triggers, **but** modification, managed hosting, or strict corporate policies require alternatives. Similarly: Elasticsearch 7.11+ (SSPL/AGPL), Terraform (BSL 1.1), MinIO (AGPLv3 default). | Migrate or evaluate: **Valkey** (Linux Foundation BSD-3-Clause fork of Redis 7.2.4, RESP2/RESP3 compatible, 9.1.x+), **OpenSearch** (Apache-2.0 for ES), **OpenTofu** (MPL-2.0 for Terraform); escalate MinIO modifications or hosted offerings to legal counsel. |
| **`iText` PDF libraries** | `iText` 5+ uses AGPLv3 / commercial dual licensing. AI coding assistants frequently import `iText` by default for PDF export. | Purchase a commercial `iText` license or replace with Apache-2.0 / MIT PDF libraries. |
| **Permissive "zero-attribution" mistake** | Even pure MIT / BSD / Apache-2.0 stacks cannot ship stripped of attribution. Apache-2.0 mandates retaining `LICENSE` and `NOTICE` files; missing attribution fails B2B security due diligence and M&A audits. | Auto-generate and ship a consolidated `THIRD-PARTY-NOTICES` file in release artifacts/about pages. |

### SBOM Generation & Multi-Language License CI Toolchain

Required baseline under **OWASP Top 10:2025 (A03)** and **OWASP ASVS 5.0**:

| Ecosystem / Scope | Recommended Tool | CI Execution & Enforcement |
| :--- | :--- | :--- |
| **Unified SBOM (SPDX / CycloneDX)** | `Syft` / `Trivy` | `syft . -o cyclonedx-json@1.6=sbom.cdx.json` or `trivy repo --format cyclonedx --output sbom.cdx.json .` (archive for audits & feed into vuln scanners). |
| **Node.js / Frontend** | `license-checker` / `Trivy` | Export full license inventory and fail CI on `GPL`, `AGPL`, `SSPL`, or non-approved custom licenses. |
| **Python** | `pip-licenses` / `pip-license-checker` | `pip-licenses --fail-on="GPL;LGPL;AGPL"` (if using `pip-license-checker`, run `pip freeze > requirements-all.txt` first to capture transitive deps). |
| **Rust** | `cargo-deny` | `cargo deny init` to configure `deny.toml` allowlist, then run `cargo deny check licenses` in CI. |
| **Go** | `go-licenses` | `go-licenses check ./...` to block forbidden licenses + `go-licenses save ./...` to bundle required `LICENSE`/`NOTICE` texts. |
| **Enterprise / Polyglot** | `OSS Review Toolkit (ORT)` / `ScanCode Toolkit` / `FOSSA` | ORT provides unified evaluation (outputs metadata, not legal verdicts—requires human legal review); ScanCode inspects embedded file-level license headers; FOSSA suits automated enterprise compliance. |

---

## 2. Five-Layer Vulnerability Scanning Matrix

**A single scanner is never a security strategy.** A 2026 benchmark of 17 scanners (`aiopsone.com`) on an app containing both SQLi and reflected XSS proved **no free scanner caught both**: Semgrep caught XSS but missed `sql.js` SQLi; OWASP ZAP caught SQLi but missed XSS; only paid Snyk Code caught both. Meanwhile, identical container bytecode yielded 836, 3,995, and 7,696 raw CVEs across different scanners. Always record **tool name + scan date** and gate on **actionable High/Critical findings** across all 5 layers:

| Scan Layer | Detection Target | Recommended Tools | Blind Spots & Required Pairing |
| :--- | :--- | :--- | :--- |
| **1. Secrets & Credentials** | API keys, private keys, DB passwords, JWT secrets in working tree **and full Git history** | `Gitleaks` (fast offline pre-commit/CI) + `TruffleHog` (deep history + live verification) + GitHub Secret Scanning | Deleted commits still leak in Git history; high-entropy regex misses weak literals like `password="hunter2"` (pair with SAST). **Rotate leaked keys immediately**—rewriting history alone is insufficient. |
| **2. SAST (Static Analysis)** | Source-level injection, XSS, hardcoded secrets, unsafe deserialization, privacy data flows | `Semgrep` (AST rules, fast on PRs), `SonarQube CE`, `CodeQL`, `Bandit` (Python), `Bearer` (dataflow) | Default rules miss custom internal auth/DB wrappers (author custom YAML Semgrep rules). Cannot detect runtime misconfigs or IDOR logic. |
| **3. SCA & IaC** | Known CVEs in direct/transitive deps, container base images, Terraform/K8s/Dockerfile misconfigs | `Trivy`, `OSV-Scanner`, `Grype`, `Checkov` (IaC) + `Dependabot` | Checks **known CVEs only**. In benchmarks, Trivy missed IAM wildcard checks—pair with `Checkov`. **Avoid** archived/frozen tools (`tfsec`, `Terrascan`). |
| **4. Behavioral Supply-Chain Firewall** | Zero-day malicious packages, `postinstall` env/exfil scripts, obfuscated payloads, typosquatting & Slopsquatting | `Socket.dev` (`alias npm="socket npm"`), `Aikido SafeChain` | Closes the window before newly published malware receives a CVE. Handle automated false-positive retractions via OSV `withdrawn` status (e.g., May 2026 retraction of 157 advisories incl. FastAPI `0.136.3`). |
| **5. DAST (Dynamic Testing)** | Live black-box attack surface: SQLi, DOM XSS, auth bypass, SSRF, security headers, leaked debug routes | `OWASP ZAP` (PR Baseline passive + authenticated staging Active) + `Nuclei` | **Must** supply real OpenAPI specs and authenticated test sessions; scanning only public homepages produces false "0 alerts" confidence. |

---

## 3. Defending Against AI Hallucination Hijacking (Slopsquatting)

USENIX Security 2025 (Spracklen et al.) audited 576k Python/JS samples across 16 LLMs and found **19.7% of recommended packages do not exist** (>=5.2% commercial, 21.7% open-source; 205,474 fabricated names), with **43% repeating consistently** across 10 runs of 500 prompts (58% repeating more than once). CSA (Apr 2026) noted >33% hallucination rates in some CodeLlama setups. Real attacks already exploit this: attackers squatted `unused-imports` (LLM hallucination of `eslint-plugin-unused-imports`, now security-frozen on npm) and `huggingface-cli` (>30,000 downloads in 3 months).

**Why naive checks fail**: Asking the AI *"is this package real?"* or merely checking whether the package exists and has downloads is useless—attackers intentionally publish the hallucinated package and inflate its download counts.

**Enforce all 4 mandatory Slopsquatting controls**:
1. **Verify publisher identity & provenance**: Inspect maintainer accounts, package registration age, linked source repo, and npm provenance attestations. Treat newly registered packages claiming to be official plugins as P0 red flags.
2. **Ban unsupervised agent package installs**: Treat `npm install`, `pip install`, and `npx` as privileged operations; forbid autonomous coding agents from installing unreviewed public packages in bypass mode.
3. **Lock hashes & reproducible installs**: Commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `poetry.lock`) and review every lockfile diff in PRs. Enforce `npm ci` (never `npm install`) in CI; use Python `--require-hashes` and private/allowlisted artifact registries where feasible.
4. **Enforce pre-install behavioral firewalls**: Run `Socket.dev` or `Aikido SafeChain` locally and in CI to block suspicious `postinstall` network exfiltration or filesystem scanning before installation completes.

---

## 4. Hardening Scanners, CI/CD Pipelines & Dual Security Benchmarks

### Protect Your Scanners & CI Runners (CVE-2026-33634 Lesson)
On Mar 19, 2026, TeamPCP compromised the widely trusted **Trivy** ecosystem (`CVE-2026-33634`, CVSS v3.1 `8.8`, CVSS v4.0 `9.4`, CISA KEV) via `pull_request_target` and non-atomic credential rotation—injecting credential-stealing malware into Trivy `v0.69.4` and force-pushing 76 mutable tags of `aquasecurity/trivy-action` (`v0.0.1–v0.34.2`) plus `setup-trivy`, exfiltrating runner cloud/SSH/DB secrets (creating public `tpcp-docs` repos as fallback). LiteLLM (`1.82.7`/`1.82.8`) and Checkmarx KICS were also impacted in the same wave.

**Mandatory CI/CD Supply-Chain Rules**:
1. **Pin every third-party GitHub Action to its full 40-char immutable Commit SHA** (`uses: owner/repo@<40-hex-sha> # vX.Y.Z`). Never reference mutable `@v1`, `@v0.30.0`, or `@main`. For Trivy, strictly avoid `v0.69.4–v0.69.6` and require `trivy-action >= 0.35.0` and `setup-trivy >= 0.2.6` (SHA-pinned).
2. **Block privilege-escalation triggers**: Never combine `pull_request_target` with checking out untrusted fork PR code (upgrade to `actions/checkout` v7 which blocks this Pwn Request pattern by default); verify upstream trust on `workflow_run`.
3. **Pin container base images to SHA256 digests** (`FROM node:22-alpine@sha256:...`), never floating `:latest` tags.

### Dual Verification Benchmarks (OWASP ASVS 5.0 & LLM Top 10:2025)
- **Web/API Baseline — OWASP ASVS 5.0.0** (May 2025, 17 chapters, ~350 verifiable controls; intentionally leaves AI-specific controls to AISVS): Target **Level 1** minimum for public web apps and **Level 2** for sensitive/commercial/payment systems.
- **AI / RAG / Agent Baseline — OWASP Top 10 for LLM Applications 2025**:
  - **LLM01 (Prompt Injection)**: Isolate untrusted external text/web/document content from system instructions.
  - **LLM02 & LLM08 (Sensitive Info Disclosure / Vector & Embedding Weaknesses)**: Enforce tenant/document-level ACL filtering **inside** RAG retrieval queries.
  - **LLM05 (Improper Output Handling)**: Treat all LLM output as untrusted input—apply strict schema validation, parameterized SQL, HTML sanitization, and ban raw Shell/eval execution.
  - **LLM06 & LLM07 (Excessive Agency / System Prompt Leakage)**: Enforce least-privilege tool permissions and authorization in **application code**, never inside the System Prompt.
  - **LLM10 (Unbounded Consumption)**: Enforce per-user/per-session token quotas, maximum agent recursion step caps, hard provider billing caps, and an emergency circuit-breaker kill-switch.
