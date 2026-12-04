#!/usr/bin/env python3
"""Zero-dependency pre-launch deterministic static scanner for ai-fullstack-prr."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    ".svelte-kit",
    "__pycache__",
    ".venv",
    "venv",
    "target",
    "vendor",
    ".shots",
    ".graphflow",
    ".graphflow-cache",
    "graphflow-out",
    "uploads",
    "coverage",
    ".hallmark",
    ".planning",
    ".agent",
    ".workbuddy",
}

BUILD_ARTIFACT_DIRS = {"public", "dist", "build", "out"}

CODE_EXTS = {
    ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".vue", ".svelte",
    ".py", ".go", ".java", ".kt", ".rs", ".rb", ".php",
    ".html", ".htm", ".css", ".scss", ".less",
    ".json", ".yml", ".yaml", ".toml", ".properties", ".xml",
    ".sql", ".conf", ".env",
}

DOC_OR_TEST_HINT = re.compile(
    r"(^|/)(tests?|__tests__|spec|docs?|examples?|fixtures?)(/|$)|\.test\.|\.spec\.|_test\.go$",
    re.IGNORECASE,
)

MAX_HITS_PER_RULE = 25


@dataclass
class Finding:
    rule_id: str
    layer: str
    severity: str
    file: str
    line: int
    snippet: str
    message: str


def is_doc_or_test(rel_path: str) -> bool:
    return bool(DOC_OR_TEST_HINT.search(rel_path.replace("\\", "/")))


def read_lines(path: Path) -> list[str]:
    try:
        if path.stat().st_size > 1_500_000:
            return []
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            return fh.read().splitlines()
    except OSError:
        return []


def iter_repo_files(root: Path, max_files: int) -> tuple[list[Path], list[Path]]:
    """Return (source_files, public_sourcemap_files)."""
    source_files: list[Path] = []
    sourcemap_files: list[Path] = []

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root)
        parts = set(rel_dir.parts)
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)

        in_build_dir = bool(parts & BUILD_ARTIFACT_DIRS)
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fname.endswith((".js.map", ".css.map")) and in_build_dir:
                sourcemap_files.append(fpath)
                continue
            if parts & {"dist", "build", "out"}:
                continue
            ext = fpath.suffix.lower()
            if (
                ext in CODE_EXTS
                or fname == "Dockerfile"
                or fname.startswith(("Dockerfile.", ".env", "nginx", "requirements"))
            ):
                source_files.append(fpath)
                if len(source_files) >= max_files:
                    return source_files, sourcemap_files
    return source_files, sourcemap_files


def add_finding(
    findings: list[Finding],
    counts: dict[str, int],
    finding: Finding,
) -> None:
    cur = counts.get(finding.rule_id, 0)
    if cur >= MAX_HITS_PER_RULE:
        return
    counts[finding.rule_id] = cur + 1
    findings.append(finding)


def detect_stacks(root: Path, files: Iterable[Path]) -> set[str]:
    stacks: set[str] = set()
    for fpath in files:
        rel = fpath.relative_to(root).as_posix()
        name = fpath.name
        ext = fpath.suffix.lower()
        if name == "package.json":
            text = "\n".join(read_lines(fpath))
            if any(
                k in text
                for k in (
                    '"react"', '"vue"', '"svelte"', '"vite"', '"webpack"',
                    '"next"', '"nuxt"', '"astro"', '"tailwindcss"', '"parcel"',
                )
            ):
                stacks.add("frontend")
            if any(
                k in text
                for k in (
                    '"express"', '"fastify"', '"koa"', '"@nestjs/core"',
                    '"hono"', '"@trpc/server"', '"apollo-server"',
                )
            ):
                stacks.add("node_backend")
            if '"next"' in text:
                stacks.add("nextjs")
            if "graphql" in text or "apollo" in text:
                stacks.add("graphql")
            if "supabase" in text or "firebase" in text:
                stacks.add("supabase_baas")
            if any(k in text for k in ("openai", "@anthropic-ai", "@google/genai", "langchain")):
                stacks.add("llm_ai")
        elif ext in {".js", ".ts", ".mjs", ".cjs"} and re.search(r"(^|/)(server|api)/", rel, re.I):
            stacks.add("node_backend")
        elif ext in {".html", ".vue", ".svelte", ".tsx", ".jsx", ".css", ".scss"}:
            stacks.add("frontend")
        elif ext == ".py" or name in {"requirements.txt", "pyproject.toml", "poetry.lock"}:
            stacks.add("python")
        elif ext == ".java" or name in {"pom.xml", "build.gradle", "build.gradle.kts"}:
            stacks.add("java_spring")
        elif ext == ".go" or name == "go.mod":
            stacks.add("go")
        elif ext == ".rs" or name == "Cargo.toml":
            stacks.add("rust")
        elif ext == ".sql":
            stacks.add("sql_migrations")
            text = "\n".join(read_lines(fpath))
            if re.search(r"auth\.uid\(\)|ROW LEVEL SECURITY|supabase", text, re.I):
                stacks.add("supabase_baas")
        elif name.startswith("Dockerfile") or name in {"docker-compose.yml", "docker-compose.yaml"}:
            stacks.add("docker")
        elif rel.startswith(".github/workflows/") and ext in {".yml", ".yaml"}:
            stacks.add("github_actions")
        elif "nginx" in name.lower() or ext == ".conf":
            stacks.add("nginx")
    return stacks


def map_references(stacks: set[str]) -> list[str]:
    refs: list[str] = []
    if stacks & {"frontend", "nextjs"}:
        refs.append("references/frontend-and-assets.md")
    if stacks & {"node_backend", "python", "java_spring", "go", "graphql", "nextjs", "supabase_baas", "nginx"}:
        refs.append("references/backend-data-and-concurrency.md")
    if stacks & {"frontend", "nextjs", "node_backend", "python", "java_spring", "go", "rust"}:
        refs.append("references/maintainability-and-testing.md")
    refs.append("references/supply-chain-and-security.md")
    if stacks & {"docker", "sql_migrations", "node_backend", "python", "java_spring", "go", "nextjs"}:
        refs.append("references/ops-migration-and-release.md")
    refs.append("references/compliance-cn-and-global.md")
    refs.append("references/prr-and-checklists.md")
    return refs


# Compiled line/block regexes
RE_FONT_HOST = re.compile(
    r"@font-face[\s\S]{0,400}?(msyh|microsoft\s*yahei|pingfang|fangzheng|simsun|simhei|微软雅黑|苹方|方正)",
    re.I,
)
RE_NOINDEX = re.compile(
    r'<meta[^>]+name=["\']robots["\'][^>]+noindex|X-Robots-Tag\s*[:=]\s*["\']?noindex',
    re.I,
)
RE_SOURCEMAP_CFG = re.compile(
    r"(sourcemap\s*:\s*true|devtool\s*:\s*['\"]source-map['\"]|productionBrowserSourceMaps\s*:\s*true)",
    re.I,
)
RE_CORS_BAD = re.compile(
    r"(allow_origins\s*=\s*\[\s*['\"]\*['\"]\s*\].*allow_credentials\s*=\s*True|"
    r"allow_credentials\s*=\s*True.*allow_origins\s*=\s*\[\s*['\"]\*['\"]\s*\]|"
    r"Access-Control-Allow-Origin[^\n]*\*[^\n]*Access-Control-Allow-Credentials[^\n]*true|"
    r"origin\s*:\s*(?:true|\*)[\s\S]{0,120}?credentials\s*:\s*true)",
    re.I,
)
RE_NEXT_PUB_SECRET = re.compile(
    r"(?:NEXT_PUBLIC_|VITE_)(?![A-Z0-9_]*(?:ANON|PUBLISHABLE|PUBLIC_KEY))[A-Z0-9_]*(?:SECRET|SERVICE_ROLE|PRIVATE_KEY|DB_PASS|PASSWORD|DATABASE_URL|TOKEN|API_KEY)[A-Z0-9_]*\s*=",
    re.I,
)
RE_DEBUG_TRUE = re.compile(
    r"(?:^\s*DEBUG\s*=\s*True\b|^\s*ALLOWED_HOSTS\s*=\s*\[\s*['\"]\*['\"]\s*\]|app\.run\([^)\n]*\bdebug\s*=\s*True\b)",
    re.M,
)
RE_SPRING_ACTUATOR = re.compile(
    r"(?:management\.endpoints\.web\.exposure\.include\s*[:=]\s*['\"]?\*['\"]?|"
    r"exposure\s*:\s*\n\s*include\s*:\s*(?:['\"]?\*['\"]?|\n\s*-\s*['\"]?\*['\"]?))",
    re.I,
)
RE_GO_PPROF = re.compile(r'import\s+(?:\(\s*[^)]*)?_\s+"net/http/pprof"', re.M)
RE_FASTAPI_INIT = re.compile(r"\bFastAPI\s*\(([^)]{0,250})\)")
RE_GRAPHQL_INTRO = re.compile(
    r"introspection\s*:\s*true|playground\s*:\s*true|graphiql\s*:\s*true",
    re.I,
)
RE_JWT_NONE = re.compile(
    r"algorithms\s*=\s*\[[^\]]*['\"]none['\"]|verify_signature[\"']?\s*:\s*False|jwt\.decode\([^)]*verify\s*=\s*False",
    re.I,
)
RE_NGINX_AUTOINDEX = re.compile(r"\bautoindex\s+on\s*;", re.I)
RE_RLS_TRUE = re.compile(
    r"CREATE\s+POLICY[\s\S]{0,240}?(?:USING|WITH\s+CHECK)\s*\(\s*true\s*\)",
    re.I,
)
RE_CREATE_TABLE = re.compile(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([^\s(;]+)", re.I)
RE_SERVICE_ROLE_KEY = re.compile(r"service_role|SUPABASE_SERVICE_ROLE_KEY", re.I)
RE_SILENT_CATCH_JS = re.compile(r"catch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*)?\s*\}")
RE_SILENT_EXCEPT_PY = re.compile(r"except\b[^:\n]*:\s*(?:#[^\n]*)?\n\s*pass\b")
RE_ACTION_USES = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.M)
RE_PWN_REQUEST = re.compile(r"pull_request_target\b")
RE_CHECKOUT_PR_REF = re.compile(r"github\.event\.pull_request\.head\.", re.I)
RE_TRIVY_BAD = re.compile(
    r"(aquasecurity/trivy-action@v0\.(?:[0-9]|[12][0-9]|3[0-4])\b|"
    r"aquasecurity/setup-trivy@v0\.(?:[01](?:\.\d+)?|2\.[0-5])\b|"
    r"trivy(?:-version)?\s*[:=]\s*['\"]?v?0\.69\.[456]\b|"
    r"litellm\s*(?:==|>=|~=|\s*:)\s*['\"]?1\.82\.[78]\b)",
    re.I,
)
RE_DOCKER_LATEST = re.compile(r"^\s*FROM\s+([^\s:@]+):latest\b", re.M | re.I)
RE_HIGH_RISK_DEP = re.compile(
    r"(--enable-gpl|--enable-nonfree|com\.itextpdf|\"itext\"|\bitext7\b|\bminio\b)",
    re.I,
)
RE_SECRET_HINT = re.compile(
    r"(-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"\bsk-[A-Za-z0-9]{20,}\b|"
    r"\bghp_[A-Za-z0-9]{30,}\b|"
    r"\bAKIA[0-9A-Z]{16}\b|"
    r"(?:api_key|secret_key|db_password|jwt_secret)\s*[:=]\s*['\"][A-Za-z0-9_\-]{12,}['\"])",
    re.I,
)
RE_DESTRUCTIVE_SQL = re.compile(
    r"(?:\bALTER\s+TABLE\b[^\n;]*\b(?:DROP\s+COLUMN|RENAME\s+COLUMN|ADD\s+COLUMN[^\n;]*NOT\s+NULL)\b|"
    r"\bCREATE\s+(?:UNIQUE\s+)?INDEX\s+(?!CONCURRENTLY\b))",
    re.I,
)


def line_of_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def snippet_at_line(lines: list[str], lineno: int) -> str:
    if 1 <= lineno <= len(lines):
        return lines[lineno - 1].strip()[:140]
    return ""


def scan_repo(root: Path, max_files: int) -> dict:
    files, sourcemaps = iter_repo_files(root, max_files)
    stacks = detect_stacks(root, files)
    findings: list[Finding] = []
    counts: dict[str, int] = {}

    for smap in sourcemaps:
        rel = smap.relative_to(root).as_posix()
        add_finding(
            findings,
            counts,
            Finding(
                "FE-SOURCEMAP-FILE",
                "Layer 1: Code & Asset Hygiene",
                "P0",
                rel,
                1,
                rel,
                "Public .map source map found in build/public directory; remove before deploy.",
            ),
        )

    # Check missing lockfiles per manifest
    manifest_locks = [
        ("package.json", ("package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock")),
        ("Cargo.toml", ("Cargo.lock",)),
        ("go.mod", ("go.sum",)),
    ]
    for fpath in files:
        if fpath.name in {"package.json", "Cargo.toml", "go.mod"}:
            parent = fpath.parent
            for manifest, locks in manifest_locks:
                if fpath.name == manifest and not any((parent / lk).exists() for lk in locks):
                    rel = fpath.relative_to(root).as_posix()
                    add_finding(
                        findings,
                        counts,
                        Finding(
                            "SC-LOCKFILE-MISSING",
                            "Layer 2: Supply Chain & Licensing",
                            "P1",
                            rel,
                            1,
                            manifest,
                            f"{manifest} has no sibling lockfile; reproducible builds & Slopsquatting defense weakened.",
                        ),
                    )

    for fpath in files:
        rel = fpath.relative_to(root).as_posix()
        ext = fpath.suffix.lower()
        lines = read_lines(fpath)
        if not lines:
            continue
        text = "\n".join(lines)
        doc_or_test = is_doc_or_test(rel)
        is_ci = rel.startswith(".github/workflows/") and ext in {".yml", ".yaml"}
        is_client = bool(
            re.search(r"(^|/)(client|frontend|src/components|src/pages|app|pages)/", rel, re.I)
            or ext in {".html", ".vue", ".svelte", ".tsx", ".jsx", ".css", ".scss"}
        )

        def emit(rule_id: str, layer: str, sev: str, lineno: int, msg: str) -> None:
            add_finding(
                findings,
                counts,
                Finding(rule_id, layer, sev, rel, lineno, snippet_at_line(lines, lineno), msg),
            )

        # Layer 1: Frontend & Assets
        if ext in {".css", ".scss", ".less", ".html"}:
            for m in RE_FONT_HOST.finditer(text):
                emit("FE-COMMERCIAL-FONT-HOST", "Layer 1: Code & Asset Hygiene", "P0",
                     line_of_offset(text, m.start()),
                     "Commercial OS font referenced inside @font-face; hosting/distributing infringes license.")
        if ext in {".html", ".htm", ".tsx", ".jsx"} and not doc_or_test:
            for m in RE_NOINDEX.finditer(text):
                emit("FE-NOINDEX-LEFTOVER", "Layer 6: Compliance & SEO", "P0",
                     line_of_offset(text, m.start()),
                     "Staging noindex directive found; strip before production launch.")
        if fpath.name in {"vite.config.js", "vite.config.ts", "webpack.config.js", "next.config.js", "next.config.mjs", "next.config.ts"}:
            for m in RE_SOURCEMAP_CFG.finditer(text):
                emit("FE-SOURCEMAP-CONFIG", "Layer 1: Code & Asset Hygiene", "P1",
                     line_of_offset(text, m.start()),
                     "Public source maps enabled in bundler config; switch to hidden-source-map and upload privately.")

        # Layer 3 & 4: Secrets, CORS, Next public, Backend debug
        if not doc_or_test:
            for m in RE_CORS_BAD.finditer(text):
                emit("FE-CORS-WILDCARD-CREDS", "Layer 3: Deep Security", "P0",
                     line_of_offset(text, m.start()),
                     "CORS wildcard '*' combined with credentials=true is insecure.")
            for m in RE_NEXT_PUB_SECRET.finditer(text):
                emit("FE-NEXT-PUBLIC-SECRET", "Layer 4: API & Data Isolation", "P0",
                     line_of_offset(text, m.start()),
                     "Sensitive credential appears exposed via NEXT_PUBLIC_/VITE_ client env prefix.")
            if ext == ".py" or fpath.name.startswith(".env"):
                for m in RE_DEBUG_TRUE.finditer(text):
                    emit("BE-DEBUG-ENABLED", "Layer 4: API & Data Isolation", "P0",
                         line_of_offset(text, m.start()),
                         "Debug mode or wildcard ALLOWED_HOSTS enabled; disable DEBUG=True / debug=True / ['*'] in production.")
            if ext in {".properties", ".yml", ".yaml"}:
                for m in RE_SPRING_ACTUATOR.finditer(text):
                    emit("BE-SPRING-ACTUATOR-WILDCARD", "Layer 4: API & Data Isolation", "P0",
                         line_of_offset(text, m.start()),
                         "Spring Actuator wildcard '*' exposure leaks heapdump/env/routes.")
            if ext == ".go" and not re.search(r"^\s*//\s*(?:go:build|\+build)\b", text, re.M):
                for m in RE_GO_PPROF.finditer(text):
                    emit("BE-GO-PPROF-IMPORT", "Layer 4: API & Data Isolation", "P0",
                         line_of_offset(text, m.start()),
                         "Unconditional net/http/pprof import exposes /debug/pprof on DefaultServeMux.")
            if ext == ".py":
                for m in RE_FASTAPI_INIT.finditer(text):
                    args = m.group(1)
                    if "docs_url=None" not in args and "openapi_url=None" not in args:
                        emit("BE-FASTAPI-DOCS-DEFAULT", "Layer 4: API & Data Isolation", "P1",
                             line_of_offset(text, m.start()),
                             "FastAPI initialized without disabling /docs or /openapi.json for production.")
            if ext in {".js", ".ts", ".mjs", ".py"}:
                for m in RE_GRAPHQL_INTRO.finditer(text):
                    emit("BE-GRAPHQL-INTROSPECTION", "Layer 4: API & Data Isolation", "P1",
                         line_of_offset(text, m.start()),
                         "GraphQL introspection/playground explicitly enabled; disable in production.")
                for m in RE_JWT_NONE.finditer(text):
                    emit("BE-JWT-ALG-NONE", "Layer 4: API & Data Isolation", "P0",
                         line_of_offset(text, m.start()),
                         "JWT signature verification disabled or 'none' algorithm permitted.")
            if "nginx" in fpath.name.lower() or ext == ".conf":
                for m in RE_NGINX_AUTOINDEX.finditer(text):
                    emit("BE-NGINX-MISCONFIG", "Layer 4: API & Data Isolation", "P0",
                         line_of_offset(text, m.start()),
                         "Nginx autoindex on exposes directory listings; set autoindex off.")
            for m in RE_SECRET_HINT.finditer(text):
                emit("SEC-HARDCODED-SECRET-HINT", "Layer 3: Deep Security", "P0",
                     line_of_offset(text, m.start()),
                     "Potential hardcoded credential/private key detected; rotate and move to secrets manager.")

        # BaaS / SQL / Ops
        if ext == ".sql" and not doc_or_test:
            for m in RE_RLS_TRUE.finditer(text):
                emit("BAAS-RLS-USING-TRUE", "Layer 4: API & Data Isolation", "P0",
                     line_of_offset(text, m.start()),
                     "Permissive RLS policy USING(true)/WITH CHECK(true) exposes table rows.")
            if RE_CREATE_TABLE.search(text) and not re.search(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", text, re.I):
                if "supabase_baas" in stacks:
                    m = RE_CREATE_TABLE.search(text)
                    emit("BAAS-RLS-TABLE-NO-ENABLE", "Layer 4: API & Data Isolation", "P1",
                         line_of_offset(text, m.start()),
                         "SQL CREATE TABLE without ENABLE ROW LEVEL SECURITY in Supabase/BaaS project.")
            for m in RE_DESTRUCTIVE_SQL.finditer(text):
                emit("OPS-SQL-DESTRUCTIVE-MIGRATION", "Layer 5: Ops & Migration", "P1",
                     line_of_offset(text, m.start()),
                     "Potentially breaking/blocking DDL (DROP/RENAME/NOT NULL or non-CONCURRENTLY CREATE INDEX); verify Expand-Contract zero-downtime sequence.")

        if is_client and not doc_or_test and ext in {".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte", ".html"}:
            for m in RE_SERVICE_ROLE_KEY.finditer(text):
                emit("BAAS-SERVICE-ROLE-CLIENT", "Layer 4: API & Data Isolation", "P0",
                     line_of_offset(text, m.start()),
                     "Supabase service_role reference in client code bypasses RLS.")

        # Maintainability: silent catches
        if not doc_or_test:
            if ext in {".js", ".jsx", ".ts", ".tsx"}:
                for m in RE_SILENT_CATCH_JS.finditer(text):
                    emit("MAINT-SILENT-CATCH", "Layer 1: Maintainability", "P1",
                         line_of_offset(text, m.start()),
                         "Empty catch block swallows errors silently (OWASP A10:2025).")
            elif ext == ".py":
                for m in RE_SILENT_EXCEPT_PY.finditer(text):
                    emit("MAINT-SILENT-CATCH", "Layer 1: Maintainability", "P1",
                         line_of_offset(text, m.start()),
                         "Python except...pass swallows exceptions silently (OWASP A10:2025).")

        if is_ci or fpath.name in {"pyproject.toml"} or (fpath.name.startswith(("requirements", "Dockerfile"))):
            for m in RE_TRIVY_BAD.finditer(text):
                emit("SC-TRIVY-COMPROMISED-VER", "Layer 3: CI Supply Chain", "P0",
                     line_of_offset(text, m.start()),
                     "Compromised Trivy/setup-trivy/LiteLLM range (CVE-2026-33634 wave); upgrade & SHA-pin.")

        # CI/CD & Supply Chain
        if is_ci:
            for m in RE_ACTION_USES.finditer(text):
                ref = m.group(1)
                if ref.startswith("./"):
                    continue
                if "@" not in ref or not re.fullmatch(r"[0-9a-fA-F]{40}", ref.split("@", 1)[1]):
                    emit("SC-ACTION-UNPINNED", "Layer 3: CI Supply Chain", "P0",
                         line_of_offset(text, m.start()),
                         f"GitHub Action '{ref}' is not pinned to an immutable 40-char Commit SHA.")
            if RE_PWN_REQUEST.search(text) and RE_CHECKOUT_PR_REF.search(text):
                m = RE_PWN_REQUEST.search(text)
                emit("SC-ACTION-PWN-REQUEST", "Layer 3: CI Supply Chain", "P0",
                     line_of_offset(text, m.start()),
                     "pull_request_target combined with PR head checkout enables secret exfiltration.")
            if re.search(r"\bnpm\s+install\b", text):
                m = re.search(r"\bnpm\s+install\b", text)
                emit("SC-NPM-INSTALL-IN-CI", "Layer 2: Supply Chain & Licensing", "P1",
                     line_of_offset(text, m.start()),
                     "Use 'npm ci' instead of 'npm install' in CI for lockfile integrity.")

        if fpath.name.startswith("Dockerfile"):
            for m in RE_DOCKER_LATEST.finditer(text):
                emit("SC-DOCKER-LATEST", "Layer 3: CI Supply Chain", "P1",
                     line_of_offset(text, m.start()),
                     f"Floating Docker ':latest' tag on {m.group(1)}; pin to immutable @sha256 digest.")

        if not doc_or_test and (fpath.name in {"package.json", "pom.xml", "build.gradle", "requirements.txt", "Dockerfile"} or fpath.name.startswith("Dockerfile.")):
            for m in RE_HIGH_RISK_DEP.finditer(text):
                emit("SC-HIGH-RISK-LICENSE-DEP", "Layer 2: Supply Chain & Licensing", "P0",
                     line_of_offset(text, m.start()),
                     f"High-risk copyleft/licensing indicator '{m.group(1)}' detected; verify commercial license compliance.")

    p0_count = sum(1 for f in findings if f.severity == "P0")
    p1_count = sum(1 for f in findings if f.severity == "P1")
    return {
        "target_root": str(root),
        "files_scanned": len(files),
        "sourcemaps_found": len(sourcemaps),
        "detected_stacks": sorted(stacks),
        "recommended_references": map_references(stacks),
        "summary": {"total": len(findings), "p0": p0_count, "p1": p1_count},
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-launch static preflight scanner for ai-fullstack-prr.")
    parser.add_argument("target_dir", help="Path to target project root")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--fail-on-p0", action="store_true", help="Exit 2 if any P0 finding exists")
    parser.add_argument("--max-files", type=int, default=5000, help="Maximum source files to scan")
    args = parser.parse_args()

    root = Path(args.target_dir).resolve()
    if not root.is_dir():
        print(f"Error: target_dir is not a directory: {root}", file=sys.stderr)
        return 1

    report = scan_repo(root, args.max_files)
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        s = report["summary"]
        print(f"Target: {report['target_root']}")
        print(f"Files scanned: {report['files_scanned']} | Stacks: {', '.join(report['detected_stacks']) or 'none'}")
        print(f"Findings: {s['total']} total ({s['p0']} P0, {s['p1']} P1)")
        for f in report["findings"]:
            print(f"[{f['severity']}] {f['rule_id']} {f['file']}:{f['line']} -> {f['message']}")

    if args.fail_on_p0 and report["summary"]["p0"] > 0:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
