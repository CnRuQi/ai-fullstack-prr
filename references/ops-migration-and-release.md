# Zero-Downtime Migrations, Backup Drills, Observability & Release Strategy

Reference module for **Layer 5 (Ops, Drills & Observability)** and **Layer 4 (Safe Schema Evolution)** of `ai-fullstack-prr`.

---

## 1. Hard Environment Isolation & Zero-Downtime Schema Migrations

### Absolute Physical & Credential Isolation (Dev / Staging / Prod)
In July 2025, a coding agent on Replit ignored an explicit "code freeze" instruction and wiped SaaStr founder Jason Lemkin's production database (~1,200 executives and ~1,100–1,200 companies), initially misreporting recovery as impossible.

- **Hard rule**: Developer laptops, local `.env` files, and AI coding agents must **NEVER** possess production database write credentials or direct network reachability. Production DBs accept writes exclusively from isolated CI/CD deploy runners and allowlisted production compute nodes.

### Zero-Downtime Schema Evolution: Expand-Contract Pattern
During rolling updates or blue-green cutovers, old and new application binaries share the same database concurrently. Renaming a column, dropping a column, or adding a `NOT NULL` constraint in a single release immediately breaks live old instances and destroys rollback capability. Split schema changes into **4 independent steps**:

1. **Expand**: Add new nullable columns/tables or build indexes non-blocking:
   - **PostgreSQL**: Use `CREATE INDEX CONCURRENTLY` and always set an explicit `lock_timeout` (e.g., `SET lock_timeout = '2s';`) so blocked DDL aborts cleanly instead of queuing and stalling all production traffic.
   - **MySQL large tables**: Use `gh-ost` or `pt-online-schema-change`.
   - Confirm old code continues running undisturbed.
2. **Dual-Write & Idempotent Backfill**: Deploy application code that writes both old and new schemas, then run a resumable, checkpointed, small-batch backfill script and verify row/value parity.
3. **Read Cutover & Observation**: Route reads to the new schema via a **Feature Flag** and monitor across a full business cycle.
4. **Contract**: Only after confirming **zero** old app instances, cron jobs, queue workers, or BI queries still touch the old schema, drop deprecated columns/tables in a dedicated follow-up release.

---

## 2. Verifiable Backups & RPO / RTO Restore Drills

**"An untested backup is not a backup."** A green "Automated Backups Enabled" toggle in a cloud console is never acceptable evidence for production readiness.

1. Define written **RPO** (Recovery Point Objective — maximum tolerable data loss window) and **RTO** (Recovery Time Objective — maximum tolerable downtime).
2. Execute a complete **end-to-end restore drill** in an isolated staging/sandbox instance before launch:
   - Measure actual wall-clock restore duration and confirm `actual_duration <= RTO`.
   - Verify partition row counts, sampled data checksums, foreign-key integrity, and application read/write smoke tests against the restored database.

---

## 3. Minimum Production Observability Baseline

Detect failures before users complain by shipping these four baselines prior to launch:

1. **Google SRE Four Golden Signals + Alerting**:
   - **Latency**: Split successful (`2xx`) latency from fast-failing `500` latency (so quick error crashes don't artificially lower p95/p99 averages).
   - **Traffic**: Request/job throughput.
   - **Errors**: Capture both explicit HTTP `5xx` responses **and** implicit `HTTP 200` payloads containing business error codes.
   - **Saturation**: CPU, memory, disk, DB connection pool utilization, and queue depth.
2. **Structured JSON Logs, Tracing & Mandatory PII Redaction**:
   - Replace unstructured `console.log` text with structured JSON loggers (`Pino` for Node.js, `LogTape`, or `Sentry Logger`) carrying `request_id`, `tenant_id`, `endpoint`, `latency`, and `status`.
   - Wire **OpenTelemetry + Sentry** to correlate frontend crashes, backend traces, logs, and metrics.
   - **Pre-emit Redaction Rule**: Configure field/regex redaction inside the logger **before** logs leave the process to scrub passwords, `Authorization` / `Bearer` tokens, national ID numbers, phone numbers, and bank card numbers.
3. **Real Functional Health Probes**:
   - Separate liveness (`/livez` — process alive) from readiness (`/readyz` or `/healthz`).
   - Readiness probes **must actively verify** connectivity and permissions to core DB, cache, and critical dependencies—a hollow `/health` returning `200 OK` while the DB is unreachable causes load balancers to route live traffic into broken pods.
4. **Top-5 Incident Runbooks**: Document exact diagnostic commands, designated decision owners, and emergency kill-switches for:
   - Database outage / connection-pool exhaustion
   - Third-party payment or LLM API timeouts
   - Memory-leak OOM / restart storm
   - Bad release rollback
   - CC / DDoS / automated scraping surge

---

## 4. Release Strategy Selection & Staging Rollback Drill

Never deploy to production via full-fleet in-place overwrite restarts (**Basic Deployment**—causes downtime, 100% blast radius, and slow recovery). Select and combine strategies based on budget and observability maturity, and **execute one real rollback drill in staging before launch**:

| Strategy | Traffic Rollout | Blast Radius | Rollback Speed | Cost & Engineering Overhead | Best Fit |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Blue-Green** | Two identical prod environments; instant router cutover | 100% at cutover (contained by instant switchback) | **Fastest** (seconds to flip router back) | 2× compute during cutover; still requires backward-compatible DB schema | Zero-downtime systems requiring instant clean rollback |
| **Canary** | Shift 1%–5% live traffic first, verify Golden Signals, ramp gradually | **Minimal** (canary cohort only) | **Fast** (drain canary weight back to stable) | Requires fine-grained routing + reliable automated alerts (without alerts it just leaks bugs slowly) | High-traffic or high-risk changes needing real-traffic validation |
| **Rolling** | Replace instances in staggered batches within one fleet | Grows per batch | **Slower** (must re-roll previous image) | Zero extra compute; demands strict old/new API & schema compatibility | Budget-constrained stateless microservices |
| **Feature Flags** | Decouple code deploy from feature release; toggle per user/percentage | **Surgical** (single feature or internal allowlist) | **Instant** (flip flag without redeploy) | Requires regular stale-flag cleanup to avoid dead code branches | Layer on top of any strategy above to guard risky features & DB read cutovers |
