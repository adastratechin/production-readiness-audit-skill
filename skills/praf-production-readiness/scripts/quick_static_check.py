#!/usr/bin/env python3
"""
PRAF-Core v1.1 Zero-Dependency Quick Static Checker
Designed for AI coding agents to run safely inside any repository without installing packages.
Never prints raw secret values.
"""

import argparse
import json
import os
import re
from pathlib import Path

IGNORE_DIRS = {
    ".git", "node_modules", ".next", "dist", "build", "__pycache__",
    ".venv", "venv", ".pytest_cache", "coverage", ".turbo", ".nuxt"
}

CODE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".sql"}

SECRET_PATTERNS = [
    ("SEC-001", "Potential OpenAI/Anthropic API key", re.compile(r"\bsk-(?:proj-|ant-)?[a-zA-Z0-9_-]{20,}\b")),
    ("SEC-001", "Potential AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("SEC-001", "Potential GitHub Personal Access Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{24,}\b")),
    ("SEC-003", "Private key header committed", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

CODE_PATTERNS = [
    ("SEC-002", "SEC", "critical", "high", "Client-exposed Supabase service_role key",
     re.compile(r"(?:NEXT_PUBLIC_|VITE_)SUPABASE_SERVICE_ROLE_KEY")),
    ("DB-004", "DB", "critical", "medium", "Potentially overly permissive RLS policy (USING true / WITH CHECK true)",
     re.compile(r"(?i)CREATE\s+POLICY[\s\S]{0,200}(?:USING|WITH\s+CHECK)\s*\(\s*true\s*\)")),
    ("SEC-006", "SEC", "high", "medium", "Use of dangerouslySetInnerHTML (verify sanitization)",
     re.compile(r"dangerouslySetInnerHTML")),
    ("SEC-018", "SEC", "high", "high", "Wildcard CORS origin with credentials",
     re.compile(r"(?s)allow_origins\s*=\s*\[\s*[\"']\*[\"']\s*\].{0,120}allow_credentials\s*=\s*True")),
    ("DEP-003", "DEP", "high", "high", "Hardcoded debug=True in Python app",
     re.compile(r"(?:FastAPI|app\.run)\([^)]*debug\s*=\s*True|^\s*DEBUG\s*=\s*True\b", re.MULTILINE)),
    ("SEC-005", "SEC", "critical", "medium", "Potential raw SQL string interpolation in execute()",
     re.compile(r"\.execute\(\s*f[\"']|text\(\s*f[\"']")),
    ("AI-002", "AI", "high", "medium", "LLM chat completion call (verify max_tokens & timeout)",
     re.compile(r"\.chat\.completions\.create\(")),
]

def walk_repo(repo: Path):
    files = []
    for root, dirs, filenames in os.walk(repo):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for fname in filenames:
            files.append(Path(root) / fname)
    return files

def detect_stack(repo: Path, rel_paths):
    stack = {"frameworks": [], "databases": [], "deployment": [], "languages": []}
    pkg = repo / "package.json"
    if pkg.exists():
        txt = pkg.read_text(errors="ignore")
        stack["languages"].append("JavaScript/TypeScript")
        if '"next"' in txt: stack["frameworks"].append("Next.js")
        if '"react"' in txt: stack["frameworks"].append("React")
        if '"express"' in txt: stack["frameworks"].append("Node.js/Express")
        if '"@supabase/supabase-js"' in txt: stack["databases"].append("Supabase")
        if any(k in txt for k in ('"pg"', '"prisma"', '"drizzle-orm"')): stack["databases"].append("PostgreSQL")
    req_txt = ""
    for name in ("requirements.txt", "pyproject.toml", "Pipfile"):
        p = repo / name
        if p.exists():
            req_txt += p.read_text(errors="ignore").lower() + "\n"
    if req_txt or any(p.endswith(".py") for p in rel_paths):
        stack["languages"].append("Python")
        if "fastapi" in req_txt: stack["frameworks"].append("Python/FastAPI")
        if "django" in req_txt: stack["frameworks"].append("Python/Django")
        if "flask" in req_txt: stack["frameworks"].append("Python/Flask")
        if any(k in req_txt for k in ("psycopg", "asyncpg", "sqlalchemy")) and "PostgreSQL" not in stack["databases"]:
            stack["databases"].append("PostgreSQL")
        if "supabase" in req_txt and "Supabase" not in stack["databases"]:
            stack["databases"].append("Supabase")
    if any(os.path.basename(p) == "Dockerfile" or os.path.basename(p).startswith("Dockerfile.") for p in rel_paths):
        stack["deployment"].append("Docker")
    if any(p.startswith(".github/workflows/") for p in rel_paths):
        stack["deployment"].append("GitHub Actions")
    if (repo / "vercel.json").exists():
        stack["deployment"].append("Vercel")
    return stack

def scan(repo: Path):
    files = walk_repo(repo)
    rel_paths = [str(f.relative_to(repo)) for f in files]
    stack = detect_stack(repo, rel_paths)
    findings = []

    def add(fid, domain, sev, conf, fpath, line, desc):
        findings.append({
            "finding_id": fid,
            "domain": domain,
            "severity": sev,
            "confidence": conf,
            "file": fpath,
            "line_start": line,
            "description": desc
        })

    # SEC-004: Committed .env files
    for p in rel_paths:
        base = os.path.basename(p)
        if (base == ".env" or base.startswith(".env.")) and not any(base.endswith(s) for s in (".example", ".sample", ".template", ".dist")):
            add("SEC-004", "SEC", "high", "confirmed", p, 1, f"Environment file '{p}' committed to repository.")

    # DEP-001: Missing .env.example
    if not any(os.path.basename(p) in (".env.example", ".env.sample", ".env.template") for p in rel_paths):
        add("DEP-001", "DEP", "medium", "high", "repository root", 1, "No .env.example template found.")

    # DEP-006: Missing CI/CD
    if not any(p.startswith(".github/workflows/") or p in (".gitlab-ci.yml", "Jenkinsfile", "azure-pipelines.yml") for p in rel_paths):
        add("DEP-006", "DEP", "medium", "confirmed", "repository root", 1, "No CI/CD pipeline configuration detected.")

    # CODE-003: Missing tests
    if not any(re.search(r'(^|/)(tests?|__tests__|spec)/|\.(test|spec)\.(ts|tsx|js|jsx|py)$|_test\.py$', p, re.I) for p in rel_paths):
        add("CODE-003", "CODE", "medium", "confirmed", "repository root", 1, "No automated test files detected.")

    # DB-013: Missing migrations when DB detected
    if stack["databases"] and not any(any(k in p.lower() for k in ("migrations", "alembic", "drizzle")) for p in rel_paths):
        add("DB-013", "DB", "medium", "medium", "repository root", 1, f"Database detected ({', '.join(stack['databases'])}) without versioned migrations directory.")

    # INF-006 / INF-005: Dockerfiles
    for f in files:
        if f.name == "Dockerfile" or f.name.startswith("Dockerfile."):
            rel = str(f.relative_to(repo))
            txt = f.read_text(errors="ignore")
            if not re.search(r'^\s*USER\s+(?!root\b)\S+', txt, re.M):
                add("INF-006", "INF", "high", "confirmed", rel, 1, "Dockerfile does not specify a non-root USER.")
            if not (repo / ".dockerignore").exists():
                add("INF-005", "INF", "medium", "confirmed", rel, 1, "Dockerfile present without a .dockerignore file.")

    # DEP-008: Health endpoint + Code/Secret pattern scan
    has_health = False
    health_re = re.compile(r'["\'](/api)?/health(z)?["\']|/healthcheck', re.I)
    for f in files:
        if f.suffix not in CODE_EXTS or f.stat().st_size > 1_000_000:
            continue
        rel = str(f.relative_to(repo))
        txt = f.read_text(errors="ignore")
        if health_re.search(txt):
            has_health = True
        for fid, label, pat in SECRET_PATTERNS:
            m = pat.search(txt)
            if m:
                line_no = txt[:m.start()].count("\n") + 1
                add(fid, "SEC", "critical", "high", rel, line_no, f"{label} matched (value redacted).")
        for fid, dom, sev, conf, label, pat in CODE_PATTERNS:
            for m in pat.finditer(txt):
                line_no = txt[:m.start()].count("\n") + 1
                # For AI-002, skip if max_tokens / max_completion_tokens is nearby
                if fid == "AI-002":
                    snippet = txt[m.start():m.start() + 300]
                    if "max_tokens" in snippet or "max_completion_tokens" in snippet:
                        continue
                add(fid, dom, sev, conf, rel, line_no, label)

    if not has_health:
        add("DEP-008", "DEP", "medium", "medium", "application routes", 1, "No /health or /api/health endpoint pattern detected.")

    return {
        "framework": "PRAF-Core-1.1",
        "detected_stack": stack,
        "files_scanned": len(files),
        "static_findings_count": len(findings),
        "findings": findings
    }

def main():
    parser = argparse.ArgumentParser(description="PRAF-Core v1.1 Quick Static Checker")
    parser.add_argument("--repo", default=".", help="Path to target repository")
    args = parser.parse_args()
    print(json.dumps(scan(Path(args.repo).resolve()), indent=2))

if __name__ == "__main__":
    main()
