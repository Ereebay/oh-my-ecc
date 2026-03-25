#!/usr/bin/env python3
"""Detect project tech stack by scanning files and configuration."""

import json
import os
import re
import sys
from fnmatch import fnmatch
from pathlib import Path

SKIP_DIRS = {
    "node_modules", ".git", "target", "venv", ".venv", "env", ".env",
    "__pycache__", ".tox", "dist", "build", ".next", ".nuxt", "vendor",
    ".gradle", ".idea", ".vscode", "Pods", ".build", "DerivedData",
}

MAX_DEPTH = 3


def find_skill_dir():
    """Find the skill directory (where detection-rules.json lives)."""
    env = os.environ.get("CLAUDE_SKILL_DIR")
    if env:
        return Path(env)
    # Fallback: relative to this script
    return Path(__file__).resolve().parent.parent


def load_rules(skill_dir):
    rules_path = skill_dir / "references" / "detection-rules.json"
    with open(rules_path) as f:
        return json.load(f)


def scan_files(project_dir, max_depth=MAX_DEPTH):
    """Collect file paths up to max_depth, skipping ignored dirs."""
    files = []
    project = Path(project_dir)
    for root, dirs, filenames in os.walk(project):
        depth = len(Path(root).relative_to(project).parts)
        if depth >= max_depth:
            dirs.clear()
            continue
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in filenames:
            rel = os.path.relpath(os.path.join(root, fname), project_dir)
            files.append(rel)
    return files


def match_glob(pattern, files, project_dir):
    """Check if any file matches a glob/path pattern."""
    for f in files:
        if fnmatch(f, pattern):
            return True
    # Also check directory existence for patterns like "migrations/"
    if pattern.endswith("/"):
        return os.path.isdir(os.path.join(project_dir, pattern.rstrip("/")))
    # Check direct path existence (for directories like .github/workflows)
    if os.path.exists(os.path.join(project_dir, pattern)):
        return True
    return False


def detect_languages(rules, files, project_dir):
    """Detect programming languages used in the project."""
    detected = {}
    ext_counts = {}
    for f in files:
        ext = os.path.splitext(f)[1]
        if ext:
            ext_counts[ext] = ext_counts.get(ext, 0) + 1

    for lang, spec in rules["languages"].items():
        confidence = 0
        reasons = []

        # Check config files
        for pattern in spec["files"]:
            if match_glob(pattern, files, project_dir):
                confidence += 0.7
                reasons.append(f"found {pattern}")

        # Check extensions
        for ext in spec["extensions"]:
            count = ext_counts.get(ext, 0)
            if count > 0:
                confidence += min(0.3, count * 0.05)
                reasons.append(f"{count} {ext} files")

        if confidence > 0:
            detected[lang] = {
                "confidence": round(min(confidence, 1.0), 2),
                "reasons": reasons,
            }

    return detected


def read_file_safe(path, max_bytes=64 * 1024):
    """Read a file safely, returning empty string on failure."""
    try:
        with open(path, "r", errors="ignore") as f:
            return f.read(max_bytes)
    except (OSError, UnicodeDecodeError):
        return ""


def resolve_json_key(data, key_path):
    """Resolve a dotted key path in a JSON object."""
    parts = key_path.split(".")
    current = data
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def detect_frameworks(rules, files, project_dir):
    """Detect frameworks used in the project."""
    detected = {}
    json_cache = {}

    for fw, spec in rules["frameworks"].items():
        detect_files = spec["detect"]
        if isinstance(detect_files, str):
            detect_files = [detect_files]

        if "key" in spec:
            # JSON key-based detection (e.g., package.json dependencies)
            for det_file in detect_files:
                fpath = os.path.join(project_dir, det_file)
                if not os.path.isfile(fpath):
                    continue
                if fpath not in json_cache:
                    content = read_file_safe(fpath)
                    try:
                        json_cache[fpath] = json.loads(content)
                    except (json.JSONDecodeError, ValueError):
                        json_cache[fpath] = None
                data = json_cache[fpath]
                if data and resolve_json_key(data, spec["key"]) is not None:
                    detected[fw] = {"reason": f"{spec['key']} in {det_file}"}
                    break

        elif "pattern" in spec:
            # Pattern-based detection (grep through files)
            pattern = spec["pattern"]
            for det_file in detect_files:
                if "**" in det_file or "*" in det_file:
                    # Glob pattern — search matching files
                    for f in files:
                        if fnmatch(f, det_file):
                            content = read_file_safe(
                                os.path.join(project_dir, f)
                            )
                            if re.search(pattern, content, re.IGNORECASE):
                                detected[fw] = {
                                    "reason": f"'{pattern}' found in {f}"
                                }
                                break
                    if fw in detected:
                        break
                else:
                    fpath = os.path.join(project_dir, det_file)
                    if os.path.isfile(fpath):
                        content = read_file_safe(fpath)
                        if re.search(pattern, content, re.IGNORECASE):
                            detected[fw] = {
                                "reason": f"'{pattern}' found in {det_file}"
                            }
                            break

    return detected


def detect_capabilities(rules, files, project_dir):
    """Detect project capabilities (docker, CI/CD, testing, etc.)."""
    detected = {}
    for cap, spec in rules["capabilities"].items():
        for pattern in spec["files"]:
            if match_glob(pattern, files, project_dir):
                detected[cap] = {"reason": f"found {pattern}"}
                break
    return detected


def check_existing_config(project_dir):
    """Check for existing .claude/ configuration."""
    claude_dir = os.path.join(project_dir, ".claude")
    if not os.path.isdir(claude_dir):
        return None
    existing = {}
    for sub in ["skills", "rules", "agents", "commands"]:
        sub_dir = os.path.join(claude_dir, sub)
        if os.path.isdir(sub_dir):
            items = os.listdir(sub_dir)
            if items:
                existing[sub] = items
    settings = os.path.join(claude_dir, "settings.local.json")
    if os.path.isfile(settings):
        existing["settings.local.json"] = True
    return existing if existing else None


def main():
    if len(sys.argv) < 2:
        print("Usage: detect_project.py <project_dir>", file=sys.stderr)
        sys.exit(1)

    project_dir = os.path.abspath(sys.argv[1])
    if not os.path.isdir(project_dir):
        print(f"Error: {project_dir} is not a directory", file=sys.stderr)
        sys.exit(1)

    skill_dir = find_skill_dir()
    rules = load_rules(skill_dir)
    files = scan_files(project_dir)

    result = {
        "projectDir": project_dir,
        "isEmpty": len(files) == 0,
        "languages": detect_languages(rules, files, project_dir),
        "frameworks": detect_frameworks(rules, files, project_dir),
        "capabilities": detect_capabilities(rules, files, project_dir),
        "existingConfig": check_existing_config(project_dir),
        "fileCount": len(files),
    }

    json.dump(result, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
