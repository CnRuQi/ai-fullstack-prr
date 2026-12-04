# Code Maintainability & Anti-Tautological Testing Standards

Reference module for **Layer 1 (Code Maintainability)** and **Layer 2/4 (Test Validity)** of `ai-fullstack-prr`.

---

## 1. Rebutting the "Comment Every Function" Fallacy

When inheriting thousands of lines of AI-generated code, teams often ask an LLM to batch-generate comments on every function across the repository. Per the Google Style Guide and Clean Code principles, **forced 100% function commenting is an anti-pattern** that creates three compounding failures:

1. **Visual noise**: Restating obvious signatures (`// Sets user name` above `setName(name)`) or translating simple loops degrades code readability.
2. **Comment rot**: Future bugfixes change logic without updating adjacent AI prose, turning stale comments into active debugging traps.
3. **Masking structural decay ("Propagation Tax")**: GitClear's analysis of 623M code changes (2023–2026) shows 5+ line duplicate blocks surged **+81%**, cross-file reuse fell **-35%**, refactored code moves collapsed **-70%**, and maintenance of >12-month-old code dropped **-74%** (from 1.7% to 0.46%). If a billing rule is copy-pasted across 5 files, adding tidy comments to all 5 still guarantees an outage when one copy is missed during a future update.

---

## 2. Four High-Signal Maintainability Rules

### Rule 1 — Comment *Why*, Not *What*
Follow team language conventions (Chinese comments are fine for Chinese-speaking teams; use English for global/open-source repos), and restrict comments to **four high-value anchors**:
1. **Public API & module contracts** (standard JSDoc / TSDoc / Python Docstrings specifying parameters, invariants, error modes, and side effects).
2. **Non-obvious business rules & regulatory constraints** (e.g., tax rounding laws, statutory retention deadlines, anti-fraud thresholds).
3. **Counter-intuitive concurrency, caching, or third-party bug workarounds** (explain *why* a lock, retry, or sleep exists so a future refactor doesn't delete it).
4. **Core architectural decision records (ADRs)** at module boundaries.

- **Action**: Strip boilerplate AI "what" comments and stale `TODO`/`FIXME` placeholders on self-explanatory helpers, getters, and setters.

### Rule 2 — Pay Down AI Duplication & Complexity Debt
- **Python complexity gates**: Enable Ruff cyclomatic complexity (`C901`) and branch count (`PLR0912`) rules.
- **Polyglot duplication audit**: Run SonarQube (or equivalent AST clone detection) to flag 5+ line duplicated blocks across modules.
- **Consolidate critical paths**: Extract duplicated billing, authorization, quota, and state-machine logic into a **Single Source of Truth** before launch.

### Rule 3 — Cross-Language Backend Dead-Code Cleanup
- **Python blind spot**: Ruff's `F401` (unused imports) and `F841` (unused locals) operate **per-file only** and miss uncalled functions, classes, and routes across modules.
- **Mandatory second pass**: Run repo-wide dead-code analysis before launch:
  ```bash
  vulture --min-confidence 80 .
  ```
  *(Maintain an explicit allowlist file for framework decorator routes/CLI hooks, or use `Skylos` / `deadcode`.)*

### Rule 4 — Defeat AI Tautological Testing
ContextQA's engineering analysis highlights a critical failure mode: when an AI writes unit tests directly from code it just generated, it frequently achieves 100% line coverage while producing **tautological tests**—asserting only *"the code does what it currently writes"*, not *"the system satisfies business & safety requirements."*

- **Human-defined test intent**: Humans must specify expected behavior and invariants for all **Tier 2 / Tier 3** modules independently of the implementation.
- **Mandatory negative & boundary matrix**: Explicitly test `null` / `undefined` / empty strings, oversized payloads, negative/zero monetary amounts, duplicate idempotency keys, concurrent double-spends, and illegal state transitions.
- **Non-mocked proof**: Run API contract tests and critical user-journey E2E tests (`Playwright`) against real DB/staging behavior, and confirm every new bugfix/regression test **fails when the fix is reverted**.
