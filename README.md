# PRAF Production Readiness — Agent Skill (45 Checks)

An open-source **Agent Skill** that equips AI coding agents (Claude Code, Cursor, Codex, Gemini CLI, GitHub Copilot) with the **45-check PRAF-Core v1.1 Production Readiness Assessment Framework**.

Turn your coding agent into a structured pre-launch auditor for AI-generated and full-stack web apps (**Next.js, React, Node.js, FastAPI, PostgreSQL, Supabase, Docker**).

---

## What It Checks (45 Prioritized Checks Across 11 Domains)

| Domain | Checks | Focus Areas |
| :--- | :---: | :--- |
| **SEC** — Application Security | 8 | Hardcoded secrets, client-exposed `service_role` keys, SQLi, XSS, CVEs, CORS |
| **IAM** — Identity & Access | 6 | Missing route auth, server-side RBAC, BOLA/IDOR, multi-tenant isolation |
| **DB** — Database Security | 5 | Public DB exposure, missing/permissive Supabase RLS, unsafe SQL, migrations |
| **API** — API Security | 5 | Exposed admin/debug routes, input validation, rate limits, webhook signatures |
| **AI** — AI / LLM Safety | 6 | Prompt injection, missing `max_tokens`/spend caps, unguarded tool calling, PII leaks |
| **INF** — Infrastructure | 4 | Wildcard cloud IAM, Docker root user, missing `.dockerignore`, public buckets |
| **DEP** — Deployment Readiness | 4 | `.env.example` validation, `debug=True`, CI/CD pipeline, `/health` endpoints |
| **PERF** — Performance | 2 | N+1 database queries, unbounded list queries / missing pagination |
| **REL** — Reliability | 3 | Centralized error handling, outbound HTTP timeouts, payment/webhook idempotency |
| **CODE** — Code Quality | 1 | Automated tests for critical auth & business-logic paths |
| **OPS** — Operations | 1 | Error tracking, structured logging, and production alerting |

---

## Installation

### Option 1: Install from your agent's plugin marketplace
```
# Claude Code
/plugin marketplace add adastratechin/production-readiness-audit-skill
/plugin install production-readiness-audit@praf
```

Marketplace manifests are included for Claude Code (`.claude-plugin/`), Codex (`.codex-plugin/`), GitHub Copilot (`.github/plugin/`), Grok (`.grok-plugin/`), Devin (`.devin-plugin/`), Qoder (`.qoder-plugin/`), and the universal agent marketplace spec (`.agents/plugins/`). Native adapters ship for Gemini CLI (`gemini-extension.json`), OpenCode (`opencode.json`), Cursor (`.cursor/rules/`), Cline (`.clinerules/`), Windsurf (`.windsurf/rules/`), Kiro (`.kiro/steering/`), GitHub Copilot (`AGENTS.md` + `.github/copilot-instructions.md`), Hermes (`plugin.yaml`), and OpenClaw (`.openclaw/skills/`).

### Option 2: Install via `skills` CLI (20+ agents: Cursor, Cline, Amp, Codex, etc.)
```bash
npx skills add adastratechin/production-readiness-audit-skill
```

### Option 3: Manual Install
Copy the `skills/production-readiness-audit` directory into your agent's skills folder:
```bash
# Project-level (Claude Code / Cursor / compatible agents)
mkdir -p .claude/skills
cp -r skills/production-readiness-audit .claude/skills/

# Or global user-level
mkdir -p ~/.claude/skills
cp -r skills/production-readiness-audit ~/.claude/skills/
```

---

## How to Use

Once installed, ask your coding agent in any repository:
> *"Run a PRAF production readiness audit on this repo before launch."*  
> *"Audit my Next.js + Supabase app for BOLA, RLS, and AI safety blockers using production-readiness-audit."*

The agent will:
1. Run `scripts/quick_static_check.py` (zero dependencies) to detect your stack and static blockers.
2. Walk through the **45 checks** in `references/praf-core-45-checks.md`.
3. Output an evidence-backed report (`NOT READY` / `CONDITIONALLY READY` / `READY WITH OBSERVATIONS`) with exact file/line references, redacting any detected secrets, and clearly separating `PASS` from `NOT ASSESSED`.

---

## Need a Human-Validated Pre-Launch Audit?

Automated and agent-driven checks catch fast static blockers, but cannot replace independent human verification, authorized runtime testing, and hands-on launch hardening.

Maintained by **[Ad Astra Tech](https://adastratech.in)** — Independent Production Readiness Assurance & Launch Hardening for AI-Built Applications.

## License

MIT License — see [LICENSE](LICENSE).
