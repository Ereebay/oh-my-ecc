#!/usr/bin/env python3
"""Scan local ECC clone and generate catalog.json."""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_ECC_PATH = os.path.expanduser(
    "~/.oh-my-ecc/repos/everything-claude-code"
)

# Known resource directories in ECC repo
RESOURCE_DIRS = {
    "skills": "skill",
    "agents": "agent",
    "commands": "command",
    "hooks": "hook",
    "rules": "rule",
    "mcp-configs": "mcp-config",
}

# Language keywords for tag inference
LANGUAGE_KEYWORDS = {
    "rust": ["rust", "cargo", "rustfmt", "clippy"],
    "python": ["python", "django", "fastapi", "flask", "pytest", "pip"],
    "typescript": ["typescript", "ts", "tsx", "deno"],
    "javascript": ["javascript", "js", "jsx", "node", "npm", "react", "vue",
                    "next", "nuxt", "express"],
    "golang": ["go", "golang"],
    "java": ["java", "spring", "maven", "gradle"],
    "kotlin": ["kotlin", "ktor", "android"],
    "swift": ["swift", "swiftui", "ios", "macos", "xcode"],
    "cpp": ["cpp", "c++", "cmake"],
    "csharp": ["csharp", "c#", "dotnet", ".net"],
    "php": ["php", "laravel", "composer"],
    "perl": ["perl"],
}

FRAMEWORK_KEYWORDS = {
    "react": ["react", "jsx", "tsx"],
    "nextjs": ["next", "nextjs", "next.js"],
    "vue": ["vue", "vuex"],
    "nuxt": ["nuxt"],
    "django": ["django"],
    "fastapi": ["fastapi"],
    "springboot": ["spring-boot", "springboot", "spring boot"],
    "laravel": ["laravel"],
    "ktor": ["ktor"],
    "swiftui": ["swiftui"],
}

DOMAIN_KEYWORDS = {
    "testing": ["test", "testing", "jest", "pytest", "vitest", "spec"],
    "ci-cd": ["ci", "cd", "github-actions", "pipeline", "deploy"],
    "docker": ["docker", "container", "dockerfile"],
    "database": ["database", "db", "sql", "prisma", "migration"],
    "security": ["security", "auth", "authentication", "encryption"],
    "performance": ["performance", "optimization", "cache", "profiling"],
    "coding-standards": ["lint", "format", "style", "convention", "pattern",
                         "best-practice", "idiomatic"],
    "documentation": ["doc", "documentation", "readme", "comment"],
    "ai": ["ai", "llm", "agent", "prompt", "ml", "machine-learning"],
    "monorepo": ["monorepo", "workspace", "turborepo", "nx", "lerna"],
    "api": ["api", "rest", "graphql", "grpc", "endpoint"],
}


def find_skill_dir():
    env = os.environ.get("CLAUDE_SKILL_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parent.parent


def read_file_safe(path, max_bytes=64 * 1024):
    try:
        with open(path, "r", errors="ignore") as f:
            return f.read(max_bytes)
    except (OSError, UnicodeDecodeError):
        return ""


def extract_frontmatter(content):
    """Extract YAML frontmatter from markdown content."""
    match = re.match(r"^---\s*\n(.*?)\n---", content, re.DOTALL)
    if not match:
        return {}
    fm = {}
    for line in match.group(1).split("\n"):
        # Simple key: value parsing
        m = re.match(r"^(\w[\w-]*):\s*(.+)$", line.strip())
        if m:
            key = m.group(1).strip()
            val = m.group(2).strip().strip("'\"")
            fm[key] = val
    return fm


def extract_description(content):
    """Extract description from frontmatter or first paragraph."""
    fm = extract_frontmatter(content)
    if "description" in fm:
        return fm["description"]
    # Try first non-empty, non-heading line after frontmatter
    body = re.sub(r"^---.*?---\s*", "", content, flags=re.DOTALL)
    for line in body.split("\n"):
        line = line.strip()
        if line and not line.startswith("#"):
            return line[:200]
    return ""


def extract_name(content, fallback):
    """Extract name from frontmatter or use fallback."""
    fm = extract_frontmatter(content)
    return fm.get("name", fallback)


def infer_tags(name, description, rel_path):
    """Infer language, framework, and domain tags from metadata."""
    text = f"{name} {description} {rel_path}".lower()
    # Remove common stop words to reduce false positives
    languages = []
    frameworks = []
    domains = []

    for lang, keywords in LANGUAGE_KEYWORDS.items():
        for kw in keywords:
            # Word boundary matching to avoid partial matches
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                languages.append(lang)
                break

    for fw, keywords in FRAMEWORK_KEYWORDS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                frameworks.append(fw)
                break

    for domain, keywords in DOMAIN_KEYWORDS.items():
        for kw in keywords:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                domains.append(domain)
                break

    # Also infer from directory path (e.g., rules/rust/ → rust)
    path_parts = rel_path.lower().replace("\\", "/").split("/")
    for part in path_parts:
        for lang, keywords in LANGUAGE_KEYWORDS.items():
            if part in keywords and lang not in languages:
                languages.append(lang)

    return languages, frameworks, domains


def scan_directory_resource(ecc_path, dir_name, resource_type):
    """Scan a resource directory and yield resource entries."""
    dir_path = os.path.join(ecc_path, dir_name)
    if not os.path.isdir(dir_path):
        return

    for entry in sorted(os.listdir(dir_path)):
        entry_path = os.path.join(dir_path, entry)

        if os.path.isdir(entry_path):
            # Directory-based resource (e.g., skills/my-skill/)
            # Look for SKILL.md, README.md, or any .md file
            md_file = None
            for candidate in ["SKILL.md", "README.md"]:
                cpath = os.path.join(entry_path, candidate)
                if os.path.isfile(cpath):
                    md_file = cpath
                    break
            if not md_file:
                # Find first .md file
                for f in sorted(os.listdir(entry_path)):
                    if f.endswith(".md"):
                        md_file = os.path.join(entry_path, f)
                        break

            content = read_file_safe(md_file) if md_file else ""
            name = extract_name(content, entry)
            description = extract_description(content)
            rel_path = f"{dir_name}/{entry}"
            languages, frameworks, domains = infer_tags(
                name, description, rel_path
            )

            yield {
                "id": f"{resource_type}:{entry}",
                "name": name,
                "type": resource_type,
                "localPath": rel_path,
                "description": description,
                "languages": languages,
                "frameworks": frameworks,
                "domains": domains,
                "tags": list(set(languages + frameworks + domains)),
            }

        elif entry.endswith(".md") and not entry.startswith("."):
            # Single-file resource
            content = read_file_safe(entry_path)
            stem = os.path.splitext(entry)[0]
            name = extract_name(content, stem)
            description = extract_description(content)
            rel_path = f"{dir_name}/{entry}"
            languages, frameworks, domains = infer_tags(
                name, description, rel_path
            )

            yield {
                "id": f"{resource_type}:{stem}",
                "name": name,
                "type": resource_type,
                "localPath": rel_path,
                "description": description,
                "languages": languages,
                "frameworks": frameworks,
                "domains": domains,
                "tags": list(set(languages + frameworks + domains)),
            }


def scan_rules_with_subdirs(ecc_path):
    """Scan rules/ directory which may have language subdirectories."""
    rules_dir = os.path.join(ecc_path, "rules")
    if not os.path.isdir(rules_dir):
        return

    for entry in sorted(os.listdir(rules_dir)):
        entry_path = os.path.join(rules_dir, entry)

        if os.path.isdir(entry_path):
            # Subdirectory like rules/rust/, rules/python/
            for f in sorted(os.listdir(entry_path)):
                if f.endswith(".md") and not f.startswith("."):
                    fpath = os.path.join(entry_path, f)
                    content = read_file_safe(fpath)
                    stem = os.path.splitext(f)[0]
                    name = extract_name(content, stem)
                    description = extract_description(content)
                    rel_path = f"rules/{entry}/{f}"
                    languages, frameworks, domains = infer_tags(
                        name, description, rel_path
                    )
                    # The subdirectory name is often the language
                    if entry in LANGUAGE_KEYWORDS and entry not in languages:
                        languages.append(entry)

                    yield {
                        "id": f"rule:{entry}/{stem}",
                        "name": name,
                        "type": "rule",
                        "localPath": rel_path,
                        "description": description,
                        "languages": languages,
                        "frameworks": frameworks,
                        "domains": domains,
                        "tags": list(set(languages + frameworks + domains)),
                    }

        elif entry.endswith(".md") and not entry.startswith("."):
            content = read_file_safe(entry_path)
            stem = os.path.splitext(entry)[0]
            name = extract_name(content, stem)
            description = extract_description(content)
            rel_path = f"rules/{entry}"
            languages, frameworks, domains = infer_tags(
                name, description, rel_path
            )

            yield {
                "id": f"rule:{stem}",
                "name": name,
                "type": "rule",
                "localPath": rel_path,
                "description": description,
                "languages": languages,
                "frameworks": frameworks,
                "domains": domains,
                "tags": list(set(languages + frameworks + domains)),
            }


def try_load_manifest(ecc_path):
    """Try loading ECC's own manifest for richer metadata."""
    for candidate in [
        "manifests/install-components.json",
        "manifest.json",
        "catalog.json",
    ]:
        fpath = os.path.join(ecc_path, candidate)
        if os.path.isfile(fpath):
            try:
                with open(fpath) as f:
                    return json.load(f)
            except (json.JSONDecodeError, ValueError):
                pass
    return None


def main():
    ecc_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_ECC_PATH
    ecc_path = os.path.expanduser(ecc_path)

    if not os.path.isdir(ecc_path):
        print(f"Error: ECC path not found: {ecc_path}", file=sys.stderr)
        print(
            "Run: git clone https://github.com/affaan-m/everything-claude-code.git "
            f"{ecc_path}",
            file=sys.stderr,
        )
        sys.exit(1)

    manifest = try_load_manifest(ecc_path)
    resources = []

    # Scan rules with special subdirectory handling
    for r in scan_rules_with_subdirs(ecc_path):
        resources.append(r)

    # Scan other resource directories
    for dir_name, resource_type in RESOURCE_DIRS.items():
        if dir_name == "rules":
            continue  # Already handled above
        for r in scan_directory_resource(ecc_path, dir_name, resource_type):
            resources.append(r)

    # Deduplicate by id
    seen = set()
    unique = []
    for r in resources:
        if r["id"] not in seen:
            seen.add(r["id"])
            unique.append(r)
    resources = unique

    catalog = {
        "version": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "eccPath": ecc_path,
        "resourceCount": len(resources),
        "resources": resources,
    }

    # Write to references/catalog.json
    skill_dir = find_skill_dir()
    output_path = skill_dir / "references" / "catalog.json"
    with open(output_path, "w") as f:
        json.dump(catalog, f, indent=2)

    print(f"Generated catalog with {len(resources)} resources", file=sys.stderr)
    print(f"Written to: {output_path}", file=sys.stderr)

    # Also print summary by type
    by_type = {}
    for r in resources:
        by_type.setdefault(r["type"], []).append(r)
    for t, items in sorted(by_type.items()):
        print(f"  {t}: {len(items)}", file=sys.stderr)


if __name__ == "__main__":
    main()
