---
title: Production Readiness Audit
inclusion: manual
---

# Production Readiness Audit

When asked to audit a repository before launch, check production readiness, or harden an AI-built / full-stack app for release, read `skills/production-readiness-audit/SKILL.md` and follow it exactly.

That skill defines the 45-check PRAF-Core v1.1 workflow: run `scripts/quick_static_check.py`, evaluate the checks in `references/praf-core-45-checks.md`, and report using `references/report-template.md`.

Non-negotiables:

- Cite the exact file path and line for every finding.
- Mark any check you did not verify as `NOT ASSESSED`, never `PASS`.
- Never print a detected secret; report its location, type, and advise rotation.
- Stay read-only unless the user explicitly asks for remediation.
