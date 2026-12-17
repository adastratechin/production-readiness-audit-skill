---
name: production-readiness-audit
description: Audit AI-generated and full-stack web applications (Next.js, React, Node.js, FastAPI, PostgreSQL, Supabase, Docker) for production readiness using the 45-check PRAF-Core v1.1 methodology across Security, IAM/BOLA, Database/RLS, API, AI/LLM Safety, Infrastructure, Deployment, Performance, Reliability, Code Quality, and Operations. Use when asked to review a repo before launch, check production readiness, audit an AI-built app, or harden security and deployment configs.
license: MIT
metadata:
  author: Ad Astra Tech (https://adastratech.in)
  version: "1.1.0"
  framework: PRAF-Core-45
---

# PRAF-Core v1.1 — Production Readiness Assessment Skill

Evaluate an application repository against **45 prioritized production-readiness checks** across 11 domains (Security, IAM, Database, API, AI/LLM Safety, Infrastructure, Deployment, Performance, Reliability, Code Quality, and Operations).

## Core Operating Principles (Mandatory)

1. **Evidence Over Opinion:** Every finding MUST cite file path, line (or missing artifact), severity, confidence, 1-line evidence + impact, concrete fix, and verification step.
2. **Not Tested ≠ Passed:** Never mark a check as `PASS` if you did not inspect the relevant code or runtime environment. Mark unverified items explicitly as `NOT ASSESSED`.
3. **Never Leak Secrets:** If you detect a hardcoded API key, JWT, password, or private key, **never print the raw secret value** in your output. Report only the file path, line number, and credential type, and advise immediate rotation.
4. **Separate Severity from Confidence:** Do not label a heuristic guess as a confirmed critical vulnerability. Use `CONFIRMED`, `HIGH`, `MEDIUM`, or `LOW` confidence.
5. **Read-Only by Default:** Do not modify source files, run destructive commands, or push changes unless the user explicitly asks to remediate findings after reviewing the report.
6. **Be Concise:** Keep each finding to 3–4 tight lines using `references/report-template.md`. Omit clean `PASS` domains from the table (list in one line) and avoid repeating findings across sections.

---

## Execution Workflow

Follow these 5 steps in order whenever this skill is triggered:

### Step 1: Discover Stack & Run Fast Static Heuristics
Run the bundled zero-dependency static checker first to detect frameworks, databases, deployment setup, and obvious static blockers:

```bash
python3 scripts/quick_static_check.py --repo .
```

Inspect the JSON output to identify which stack rules apply (e.g., Next.js/React, FastAPI/Python, Supabase/PostgreSQL, Docker, LLM SDKs).

### Step 2: Execute the 45-Check PRAF-Core Audit
Read `references/praf-core-45-checks.md` and evaluate every applicable check in the catalog against the repository:

1. **High-Impact Code Inspection (Highest Priority):**
   - **Auth & BOLA (`IAM-001`..`IAM-013`):** Open API routes, Next.js Server Actions, and FastAPI routers. Verify server-side session checks AND resource ownership scoping (`user_id` / `org_id`).
   - **Database & RLS (`DB-001`..`DB-013`):** Inspect SQL migrations, Supabase policies, and ORM queries for missing RLS, blanket `USING (true)` policies, and raw SQL interpolation.
   - **API & Webhooks (`API-001`..`API-011`):** Check input validation (Zod/Pydantic), rate limiting on auth/AI routes, and cryptographic webhook signature checks (Stripe, Clerk, GitHub).
   - **AI/LLM Safety (`AI-001`..`AI-006`):** Check LLM client calls for `max_tokens`, timeouts, prompt-injection boundaries, tool-calling authorization, and PII leakage.
2. **Infra, Deploy, Perf, Reliability & Ops (`INF`, `DEP`, `PERF`, `REL`, `CODE`, `OPS`):**
   - Inspect `Dockerfile`, CI workflows, `.env.example`, `/health` routes, N+1/unbounded DB queries, centralized error handling, outbound HTTP timeouts, tests, and observability hooks.

### Step 3: Classify Severity, Confidence & Release Readiness
Assign each domain one of five statuses:
- `FAIL` — Confirmed Critical release-blocking issue.
- `NEEDS ATTENTION` — Confirmed High issue or multiple unresolved Medium issues.
- `PASS WITH OBSERVATIONS` — No release blockers; Medium/Low improvements remain.
- `PASS` — All applicable in-scope checks verified clean.
- `NOT ASSESSED` — Insufficient evidence or requires live runtime testing.

Assign the overall release classification:
- **NOT READY** (any Critical or High launch blocker)
- **CONDITIONALLY READY** (no Critical/High blockers; Medium/Low items documented)
- **READY WITH OBSERVATIONS** (all scoped checks passed with minor notes)

### Step 4: Generate the Structured Report
Format your output using `references/report-template.md`.
- If the user asks for machine-readable output (CI/CD or tracking), output JSON conforming to `references/finding-schema.json`.
- Always include an explicit **Coverage Summary** (`Executed / Applicable` checks) and **Limitations** note.

### Step 5: Offer Remediation
Ask in one line whether the user wants you to implement and verify the P0/P1 blockers above.
