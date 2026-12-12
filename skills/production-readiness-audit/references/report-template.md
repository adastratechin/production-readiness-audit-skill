# Production Readiness Assessment Report (PRAF-Core v1.1)

**Application:** `<App / Repo Name>`  
**Detected Stack:** `<Frameworks / Databases / Deployment>`  
**Release Classification:** `NOT READY | CONDITIONALLY READY | READY WITH OBSERVATIONS`  
**Coverage:** `<Executed> / <Applicable>` PRAF-Core checks executed (`Not Tested != Passed`)

> **Disclaimer:** This assessment reflects point-in-time repository analysis based on PRAF-Core v1.1. Automated and agent-assisted checks do not guarantee the absence of vulnerabilities or replace authorized runtime penetration testing.

---

## 1. Domain Readiness Matrix

| Domain | Status | Critical | High | Medium | Low |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **SEC** — Application Security | | 0 | 0 | 0 | 0 |
| **IAM** — Identity & Access | | 0 | 0 | 0 | 0 |
| **DB** — Database Security | | 0 | 0 | 0 | 0 |
| **API** — API Security | | 0 | 0 | 0 | 0 |
| **AI** — AI / LLM Safety | | 0 | 0 | 0 | 0 |
| **INF** — Infrastructure | | 0 | 0 | 0 | 0 |
| **DEP** — Deployment | | 0 | 0 | 0 | 0 |
| **PERF** — Performance | | 0 | 0 | 0 | 0 |
| **REL** — Reliability | | 0 | 0 | 0 | 0 |
| **CODE** — Code Quality | | 0 | 0 | 0 | 0 |
| **OPS** — Operations | | 0 | 0 | 0 | 0 |

---

## 2. Prioritized Findings

### 1. `[<CHECK-ID>]` `<Finding Title>`
- **Domain:** `<DOMAIN>` | **Severity:** `<CRITICAL/HIGH/MEDIUM/LOW>` | **Confidence:** `<CONFIRMED/HIGH/MEDIUM/LOW>`
- **Location:** `<path/to/file>:<line>`
- **Evidence:** `<Concise factual description — NEVER include raw secret values>`
- **Business Impact:** `<What breaks or leaks in production>`
- **Recommended Fix:** `<Concrete code/config remediation>`
- **Estimated Effort:** `<e.g., 30 mins / 2 hours>`
- **Verification:**
  - [ ] `<Step to verify the fix works and does not regress>`

---

## 3. Prioritized Remediation Plan
1. **P0 (Block Launch):** `<List Critical findings>`
2. **P1 (Fix Before Launch):** `<List High findings>`
3. **P2 (Post-Launch Hardening):** `<List Medium/Low findings>`

## 4. Explicit Limitations & Not-Assessed Areas
- List any checks marked `NOT ASSESSED` (e.g., live TLS headers, staging cross-tenant runtime tests, cloud IAM console settings, backup restoration drills).
