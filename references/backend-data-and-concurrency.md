# Backend Endpoint Hardening, BaaS Isolation & Concurrency Audit

Reference module for **Layer 4 (API & Data Isolation)** of `ai-fullstack-prr`. Maps directly to **OWASP API Security Top 10:2023 (API1, API3, API4, API9)** and **OWASP Top 10:2025 (A10)**.

---

## 1. Hidden Debug Endpoints & Framework Exposure Matrix

AI-generated backends routinely leave Swagger UIs, profilers, debug flags, and unauthenticated Server Actions exposed in production (e.g., Wiz's July 2025 disclosure on Base44 where exposed Swagger UI leaked undocumented registration/verification endpoints enabling SSO bypass; fixed by Wix within 24h).

Audit every applicable stack before launch:

| Stack / Component | High-Risk Default or Leftover Exposure | Failure Impact | Mandatory Production Hardening |
| :--- | :--- | :--- | :--- |
| **FastAPI (Python)** | `/docs`, `/redoc`, `/openapi.json` exposed by default; `OAuth2PasswordBearer` without strict token verification | Exposes full API topology, parameters & schemas; JWT algorithm confusion (`alg=none`) auth bypass | Set `FastAPI(docs_url=None, redoc_url=None, openapi_url=None)` or gate behind auth; lock JWT decode with explicit `algorithms=["HS256"]` and verify `exp`, `iss`, `aud`. |
| **Spring Boot (Java)** | `management.endpoints.web.exposure.include=*` exposing `/actuator/heapdump`, `/env`, `/mappings`, `/gateway/routes`, `/shutdown` | Heap dump leaks DB passwords & cloud keys from JVM memory; Gateway routes enable RCE; unauthorized shutdown | **Ban `*`.** Isolate dedicated internal management port (e.g., `8081` internal-only); set default exposure to `none`, explicitly expose only `health,info` with `show-details=when-authorized`; verify custom `SecurityFilterChain` covers actuator paths. |
| **GraphQL** | Production Introspection (`__schema`, `__type`) and GraphiQL/Playground enabled | Leaks internal fields/types and assists nested-query DoS or bulk scraping | Set `introspection: false` and `playground: false` on private production APIs; enforce authorization inside service/model resolvers, not by hiding schema. |
| **Go (`net/http`)** | Side-effect import `import _ "net/http/pprof"` auto-registering `/debug/pprof` on global `DefaultServeMux` | Leaks heap/CPU profiles; high-frequency profiling requests cause memory spikes & DoS | Never mount business APIs on `DefaultServeMux`—use a custom `http.NewServeMux()` or router; isolate `pprof` behind `//go:build debug` or loopback admin port. |
| **Django / Flask & Nginx** | `DEBUG = True`, `ALLOWED_HOSTS = ['*']`; Nginx `autoindex on` without blocking `.env`/`.git` | Unhandled exceptions dump source code, SQL & env secrets; public downloads of `.env` leak cloud/payment keys | Set `DEBUG = False`, explicit `ALLOWED_HOSTS`, and run `python manage.py check --deploy`; configure Nginx web root to `public/` only, `autoindex off`, `server_tokens off`, and `location ~ /\. { deny all; }`. |
| **Next.js (App Router)** | Server Actions lacking internal auth (relying only on page/layout checks); sensitive secrets prefixed with `NEXT_PUBLIC_` | Attackers POST directly to Server Action endpoints to tamper with data; DB/API secrets bundled into client JS | Enforce 5-layer defense inside **every** API Route & Server Action: AuthN + Zod schema validation + object-level AuthZ + rate limiting + generic errors; set `poweredByHeader: false`; audit all `NEXT_PUBLIC_*` vars. |

---

## 2. BaaS (Supabase / Firebase) RLS & "Inverted Auth" Verification

Misconfigured BaaS permissions are a leading cause of breaches in AI-built apps. In May 2025, CVE-2025-48757 (Matt Palmer scan of 1,645 Lovable showcase apps) found 170 apps (10.3%) and 303 endpoints reading/writing entire user/transaction tables unauthenticated via the public client `anon_key` because PostgreSQL Row-Level Security (RLS) was missing or miswritten on SQL-created tables. Note that checking "is RLS enabled?" is insufficient—an AI-written `USING (true)` policy leaves data completely exposed. Real-world Feb 2026 incidents included Moltbook (1.5M auth tokens exposed) and a Lovable exam app exposing 18,697 users due to inverted auth logic.

Execute all **3 mandatory verification steps**:

1. **Enable RLS & Enforce Least-Privilege Policies on Every Business Table**:
   - Confirm `ALTER TABLE ... ENABLE ROW LEVEL SECURITY;` on every table (especially SQL-scripted tables).
   - Bind policies strictly to the authenticated user using the subquery wrapper for query-plan caching at scale:
     ```sql
     USING ((SELECT auth.uid()) = user_id)
     ```
   - Reject any `USING (true)` / `WITH CHECK (true)` on sensitive or tenant-owned tables.
   - Confirm **zero** `service_role` keys exist in client code or `NEXT_PUBLIC_*` / `VITE_*` env vars.
   - Because PostgreSQL RLS is row-level (not column-level), split mixed public + sensitive columns (e.g., `username` vs. `billing_email`/`payout_account`) into separate tables or proxy sensitive reads through server-side Edge Functions.
2. **Run Attacker-Perspective Unauthenticated External Probes**:
   - Extract the public `anon_key` from the built client bundle and attempt direct REST queries against every table.
   - Run unauthenticated `curl` against every private endpoint:
     ```bash
     curl -s -o /dev/null -w "%{http_code}" https://yourapp.com/api/private-data
     ```
   - Confirm strict `401`/`403` (or empty result set where appropriate), proving there is no inverted auth ("logged-in denied, anonymous allowed").
3. **Verify Object-Level & Property-Level Authorization (OWASP API1 & API3)**:
   - **IDOR check**: Use User A's valid token to read/mutate User B's resource ID; confirm `403`/`404`.
   - **Mass Assignment check**: Inject privileged fields (`"role": "admin"`, `"payment_status": "paid"`, `"credits": 99999`) into `PATCH`/`PUT` payloads; confirm strict Pydantic/Zod schema rejection of undeclared fields.

---

## 3. Deep AI Backend Logic Bugs: Races, Fail-Open & Scaling Cliff

### A. TOCTOU Race Conditions (CWE-362 / CWE-367)
AI naturally writes single-threaded **Read-Check-Write** logic (query balance → check `>= amount` → update balance). Concurrent requests read stale state before the write commits, causing negative balances, duplicate coupon redemption, or quota bypass. Multi-second LLM/agent execution windows amplify race windows dramatically.

- **Atomic conditional SQL**: Push check + mutation into one statement backed by a DB `CHECK` constraint:
  ```sql
  UPDATE accounts
  SET balance = balance - :amt
  WHERE id = :id AND balance >= :amt;
  -- Plus table constraint: CHECK (balance >= 0)
  ```
- **Multi-step workflows**: Wrap in DB transactions with `SELECT ... FOR UPDATE` row locks or optimistic locking (`version` column).
- **Single-claim resources**: Enforce DB `UNIQUE` constraints (e.g., `(user_id, coupon_id)`).
- **Payments & retries**: Require a client-supplied `Idempotency-Key` on payment/order endpoints so timeout retries never double-charge.
- **Distributed rate limits**: Use atomic Redis Lua scripts rather than read-then-incr.
- **Mutable server singletons**: Audit Node.js / Next.js server modules for shared mutable objects (e.g., a global HTTP client mutated with the current user's `Authorization` header), which leak tokens across concurrent requests.

### B. OWASP A10:2025 Mishandling of Exceptional Conditions
Covers stack-trace leaks (CWE-209), un-rolled-back multi-step writes, unreleased file/upload handles causing DoS, and **Failing Open (CWE-636)**—where an auth/validation exception is caught and silently bypassed.

- Audit every `try/catch` block (GitClear measured +47% error masking in AI-era code); eliminate silent error swallowing.
- **Enforce Fail Closed** on all auth, authorization, rate-limit, and signature checks (exceptions must deny access).
- Wrap multi-step state mutations in atomic DB transactions with explicit rollback.
- Configure a global exception handler returning **only** a sanitized error code and `correlation_id` to clients; write full stack traces strictly to server-side logs.

### C. Frontend–Backend API Contract Drift
Long AI chat sessions frequently cause subtle mismatches (camelCase vs. snake_case, nullability, date formats) missed by loose types.

- Establish a **Single Source of Truth**: generate client types from OpenAPI, share Zod schemas, or use end-to-end typed RPC (`tRPC` / `ts-rest`), and enforce contract tests in CI.

### D. The "5,000-User Scaling Cliff" & Resource Exhaustion (OWASP API4)
*"Works at 50 users, becomes a liability at 5,000 users, explodes at 50,000 users."*

- Enforce hard **pagination limits** (`limit <= 100`), **database indexes** on filter/join/sort keys, and **N+1 ORM query** audits.
- Size **connection pools** intentionally (e.g., Supabase free tier caps around ~20 direct connections; use pooling/PgBouncer).
- Enforce **request body size limits** at the reverse proxy before application parsing (`client_max_body_size` in Nginx) to prevent OOM DoS.
- Apply IP + user rate limits and anti-automation controls on **login, SMS OTP, email, registration, payment, and AI inference** endpoints.
- Run a staging baseline load test (`k6` + `Playwright`) before launch to locate throughput inflection points.
