# PRAF-Core v1.1 — 45 Production Readiness Checks

Prioritized catalog of 45 high-impact launch-blocker checks across 11 domains for AI-generated and full-stack applications.

**Rule:** `Not Tested != Passed`. Mark any check that could not be verified from repository evidence as `NOT ASSESSED`.

## SEC — Application Security (8 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `SEC-001` | Hardcoded credentials in source code | AUTO | **Critical** | Scan source and config files for passwords, DB connection strings, or bearer tokens. | Remove credentials, rotate immediately, and inject via environment variables or a secret manager. |
| `SEC-002` | Exposed API keys or client-side service-role keys | AUTO | **Critical** | Check NEXT_PUBLIC_*, VITE_*, and frontend bundles for privileged keys (e.g., SUPABASE_SERVICE_ROLE_KEY, OpenAI/Stripe secret keys). | Move privileged SDK calls strictly to server-side routes/actions using private env vars. |
| `SEC-003` | Private keys or certificates committed to repository | AUTO | **Critical** | Search for PEM headers (BEGIN RSA/EC/OPENSSH PRIVATE KEY), .pem, .key, or .p12 files. | Revoke keys, scrub from Git history, and store in cloud secret vaults. |
| `SEC-004` | Sensitive environment files (.env) committed | AUTO | **High** | Check repository tree and .gitignore for .env, .env.local, or .env.production files. | Add .env* to .gitignore, keep only .env.example with placeholders, and rotate exposed secrets. |
| `SEC-005` | SQL injection patterns in database queries | AUTO + SEMI | **Critical** | Search for string interpolation, f-strings, or template literals inside raw SQL execute/query calls. | Use parameterized queries or ORM bound parameters exclusively. |
| `SEC-006` | Cross-site scripting (XSS) / unsanitized HTML rendering | AUTO + SEMI | **High** | Inspect dangerouslySetInnerHTML, innerHTML, v-html, or unescaped template rendering of user/LLM output. | Sanitize HTML with DOMPurify or render plain text/safe Markdown components. |
| `SEC-015` | Known Critical/High vulnerabilities in dependencies | AUTO | **High** | Review package-lock.json, pnpm-lock.yaml, requirements.txt, or poetry.lock against known CVEs (npm audit / pip-audit / Trivy). | Upgrade vulnerable packages to patched versions and lock dependency versions. |
| `SEC-018` | Unsafe CORS configuration (wildcard with credentials) | AUTO + RUNTIME | **High** | Inspect CORSMiddleware / cors() for allow_origins=['*'] combined with allow_credentials=True or reflected arbitrary Origins. | Restrict allowed origins to an explicit allowlist of trusted production domains. |

## IAM — Identity & Access Management (6 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `IAM-001` | Missing authentication on protected routes or Server Actions | SEMI + RUNTIME | **Critical** | Audit all API routes, Next.js Server Actions, and FastAPI routers to verify every non-public route validates an authenticated session. | Enforce authentication middleware or explicit session checks at the top of every protected handler. |
| `IAM-002` | Missing server-side role/permission authorization | SEMI + MANUAL | **Critical** | Verify admin, billing, and destructive endpoints check user roles/permissions on the server, not just authentication. | Enforce server-side RBAC/ABAC checks before executing privileged operations. |
| `IAM-003` | Broken Object-Level Authorization (BOLA / IDOR) | RUNTIME + MANUAL | **Critical** | Check resource endpoints (e.g., /api/items/[id]) to confirm DB queries scope by session user_id or org_id. | Always filter record reads, updates, and deletes by the authenticated owner/tenant ID on the server. |
| `IAM-006` | Insecure session or cookie configuration | SEMI + RUNTIME | **High** | Check session/auth cookies for HttpOnly, Secure, SameSite=Lax/Strict, and reasonable expiration. | Set HttpOnly, Secure, and SameSite flags on all auth cookies and enforce server-side session expiry. |
| `IAM-012` | Improper multi-tenant isolation | RUNTIME + MANUAL | **Critical** | Verify organization/workspace IDs are derived from verified session/membership records, never trusted blindly from request body/query params. | Derive tenant context from authenticated membership lookups and enforce tenant scoping in every query. |
| `IAM-013` | Client-side-only access enforcement | SEMI | **Critical** | Check whether restricted features are only hidden via frontend UI conditionals without matching backend API guards. | Duplicate and enforce all access rules in backend API routes, Server Actions, and database policies. |

## DB — Database Security (5 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DB-001` | Database publicly exposed or overly broad network access | SEMI + MANUAL | **Critical** | Inspect IaC/Docker Compose/cloud configs for database ports bound to 0.0.0.0/0 without TLS or IP allowlists. | Restrict database access to private VPC/VNet subnets or explicit allowlists with enforced TLS. |
| `DB-003` | Missing Row-Level Security (RLS) on user/tenant tables | SEMI + MANUAL | **Critical** | Inspect SQL schemas and Supabase migrations to confirm ENABLE ROW LEVEL SECURITY is set on all user-accessible tables. | Enable RLS on every user/tenant table and define explicit SELECT/INSERT/UPDATE/DELETE policies. |
| `DB-004` | Overly permissive RLS policies (USING true / WITH CHECK true) | SEMI + MANUAL | **Critical** | Search SQL migration files for blanket CREATE POLICY ... USING (true) or WITH CHECK (true) on sensitive tables. | Replace blanket true predicates with strict ownership checks (e.g., auth.uid() = user_id). |
| `DB-008` | Unsafe dynamic SQL construction or unvalidated ORDER BY/identifiers | AUTO + SEMI | **High** | Check dynamic table/column names, ORDER BY clauses, and raw query builders for user-controlled input. | Validate dynamic identifiers against strict allowlists and parameterize all values. |
| `DB-013` | Missing versioned database migration strategy | AUTO + MANUAL | **Medium** | Check for versioned migrations (Prisma, Drizzle, Alembic, Supabase migrations) instead of ad-hoc manual DDL. | Adopt versioned, repeatable migrations with tested rollback paths. |

## API — API Security (5 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `API-001` | Unprotected internal, debug, or admin API endpoints | SEMI + RUNTIME | **Critical** | Check for exposed /admin, /debug, /metrics, /docs (Swagger in prod), or test endpoints without auth. | Disable debug/test routes in production and gate docs/admin routes behind strong authentication. |
| `API-003` | Missing strict server-side input validation | AUTO + SEMI | **High** | Verify request bodies, query params, and path params are validated via schemas (Zod, Pydantic, Valibot) before use. | Validate and coerce all untrusted inputs with strict schemas and reject unknown/malformed payloads with HTTP 400/422. |
| `API-004` | Excessive data exposure in API responses | SEMI + RUNTIME | **High** | Check whether API handlers return raw ORM/DB objects (leaking password hashes, internal tokens, or PII fields). | Use explicit response DTOs/serializers or selective column projections. |
| `API-005` | Missing rate limiting on auth and expensive endpoints | AUTO + RUNTIME | **High** | Check login, signup, password reset, and LLM/AI endpoints for per-IP/per-user rate limits. | Enforce rate limiting (e.g., Upstash/Redis, SlowAPI, reverse proxy) on auth and high-cost routes. |
| `API-011` | Missing or insecure webhook signature validation | SEMI + MANUAL | **High** | Inspect Stripe, Clerk, GitHub, or third-party webhook handlers for cryptographic signature verification on raw payloads. | Verify HMAC/provider signatures using constant-time comparison before processing any webhook event. |

## AI — AI / LLM & Agentic Safety (6 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AI-001` | Prompt injection & unseparated untrusted user input | SEMI + MANUAL | **Critical** | Inspect LLM prompt construction for raw user/document text concatenated directly into system instructions. | Strictly separate system and user roles, delimit untrusted context, and never rely solely on prompt instructions for authorization. |
| `AI-002` | Missing LLM token limits (max_tokens) and spend caps | AUTO + SEMI | **High** | Inspect OpenAI/Anthropic/Gemini SDK calls for explicit max_tokens/max_completion_tokens and input length caps. | Enforce max input/output token limits in code, per-user quotas, and hard billing caps at the model provider. |
| `AI-003` | Unguarded agentic tool calling or privileged actions | SEMI + MANUAL | **Critical** | Check LLM tool/function-calling handlers to confirm every tool enforces the calling user's permissions and validates arguments. | Treat LLM-generated tool arguments as untrusted input; enforce server-side RBAC, allowlists, and human confirmation for destructive actions. |
| `AI-004` | Sensitive PII or cross-tenant data leakage in prompts/logs | SEMI + MANUAL | **High** | Check RAG retrieval queries for tenant filtering and inspect LLM request/response logging for raw PII or secrets. | Enforce tenant metadata filters in vector/RAG queries and scrub PII/secrets from telemetry logs. |
| `AI-005` | Unvalidated LLM output written to DB, shell, or rendered as HTML | AUTO + SEMI | **High** | Check where model outputs flow: structured JSON parsing, SQL/code execution, or UI rendering. | Validate structured outputs against strict schemas (Zod/Pydantic), never eval() LLM output, and sanitize before rendering. |
| `AI-006` | Missing timeouts, retries, and fallback handling on LLM calls | AUTO + SEMI | **Medium** | Inspect LLM SDK initialization and API calls for explicit timeouts, bounded retries, and graceful error responses. | Configure request timeouts, bounded exponential backoff for 429/5xx, and user-safe fallback errors. |

## INF — Infrastructure Security (4 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `INF-003` | Overly permissive cloud IAM roles or wildcard policies | AUTO + MANUAL | **Critical** | Inspect Terraform, Bicep, CloudFormation, or serverless configs for wildcard actions/resources (e.g., *:*). | Apply least-privilege IAM roles scoped to exact required resources and actions. |
| `INF-005` | Insecure Docker or container configuration | AUTO + SEMI | **High** | Inspect Dockerfile and docker-compose.yml for privileged mode, exposed internal ports, or missing .dockerignore. | Add .dockerignore (excluding .env and .git), drop unnecessary capabilities, and use multi-stage minimal builds. |
| `INF-006` | Container configured to run as root user | AUTO | **High** | Check Dockerfiles for an explicit non-root USER instruction before CMD/ENTRYPOINT. | Create a dedicated unprivileged user in the Dockerfile and switch to it with USER appuser. |
| `INF-011` | Public object storage bucket exposure (S3/Azure Blob/Supabase Storage) | AUTO + MANUAL | **Critical** | Inspect storage bucket configs and upload logic for public-read ACLs on private user documents. | Keep user-file buckets private and serve authorized downloads via short-lived signed URLs. |

## DEP — Deployment Readiness (4 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DEP-001` | Missing environment variable validation and .env.example | AUTO + SEMI | **High** | Check for .env.example and fail-fast startup validation (e.g., Zod env schema or Pydantic BaseSettings). | Document all required env vars in .env.example and validate them at startup so misconfigured deploys fail immediately. |
| `DEP-003` | Debug mode or dev settings enabled in production | AUTO + SEMI | **High** | Search for DEBUG=True, FastAPI(debug=True), verbose stack traces, or dev auth bypasses left active. | Default debug flags to False and gate any dev helpers behind strict NODE_ENV/ENVIRONMENT checks. |
| `DEP-006` | Missing automated CI/CD build, lint, and test pipeline | AUTO + MANUAL | **Medium** | Check .github/workflows or equivalent CI configs for automated build, type-check, lint, and test gates. | Add a CI workflow running type checks, linting, tests, and secret scanning on every pull request. |
| `DEP-008` | Missing production health-check endpoint | AUTO + MANUAL | **Medium** | Search routes for /health, /healthz, or /api/health returning service and critical dependency status. | Add a lightweight GET /health endpoint verifying app liveness and DB connectivity for orchestrators/monitors. |

## PERF — Performance (2 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PERF-005` | Potential N+1 database query loops | AUTO + SEMI | **High** | Inspect loops (for/map/Promise.all) executing individual DB queries per item instead of batched joins/IN queries. | Replace per-item DB calls with eager loading, SQL JOINs, or batched IN queries. |
| `PERF-007` | Unbounded database queries / missing pagination | AUTO + SEMI | **High** | Check list endpoints for findMany()/SELECT * without LIMIT/take/cursor pagination. | Enforce default and maximum page limits (e.g., limit <= 100) on all list endpoints. |

## REL — Reliability & Resilience (3 checks)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `REL-001` | Missing centralized error handling or raw stack-trace leakage | AUTO + SEMI | **High** | Check global error handlers/middleware to ensure unhandled errors return sanitized JSON without internal stack traces. | Add a centralized exception handler that logs full details internally and returns safe error payloads to clients. |
| `REL-003` | Missing timeouts on outbound HTTP/API calls | AUTO + SEMI | **High** | Inspect fetch(), axios, httpx, and requests calls for missing explicit timeouts. | Set explicit connect/read timeouts (e.g., AbortSignal.timeout or timeout=(5, 30)) on all external network calls. |
| `REL-011` | Missing idempotency on critical mutations (payments/webhooks) | SEMI + MANUAL | **High** | Inspect checkout, billing, and webhook handlers to verify duplicate retries cannot double-charge or corrupt state. | Use idempotency keys and database unique constraints/transactions for financial and state-changing workflows. |

## CODE — Code Quality & Maintainability (1 check)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `CODE-003` | Missing automated tests for critical auth and business paths | AUTO | **Medium** | Check for test files covering authentication, authorization (cross-tenant denial), and core API flows. | Add automated integration/smoke tests verifying auth enforcement and primary happy/error paths. |

## OPS — Operational Readiness (1 check)

| ID | Check | Method | Priority | How to Inspect | Recommended Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `OPS-003` | Missing production error tracking, structured logging, and alerting | MANUAL | **High** | Check for structured logging, error monitoring SDKs (Sentry, OpenTelemetry, App Insights), and alert hooks. | Configure structured JSON logging (with secret scrubbing), error tracking, and uptime alerts before launch. |
