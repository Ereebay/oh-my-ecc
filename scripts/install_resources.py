#!/usr/bin/env python3
"""Install resources from local ECC clone to target directory."""

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

# Maps resource type to subdirectory in .claude/
TYPE_SUBDIRS = {
    "skill": "skills",
    "rule": "rules",
    "agent": "agents",
    "command": "commands",
    "hook": None,  # Hooks merge into settings.local.json
    "mcp-config": None,  # MCP configs merge into settings
}


def expand_path(p):
    return os.path.expanduser(p)


def resolve_target_dir(target, project_dir):
    """Resolve the base target directory."""
    if target == "project":
        return os.path.join(project_dir, ".claude")
    elif target == "user":
        return os.path.expanduser("~/.claude")
    elif target == "cc-switch":
        return os.path.expanduser("~/.cc-switch")
    else:
        raise ValueError(f"Unknown target: {target}")


def install_skill(resource, ecc_path, target_dir, dry_run):
    """Install a skill (copy directory)."""
    src = os.path.join(ecc_path, resource["localPath"])
    dest = os.path.join(target_dir, "skills", resource["name"])

    if not os.path.exists(src):
        return {"status": "error", "message": f"Source not found: {src}"}

    if os.path.exists(dest):
        return {"status": "skipped", "message": f"Already exists: {dest}"}

    if dry_run:
        return {"status": "would_install", "dest": dest}

    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.isdir(src):
        shutil.copytree(src, dest)
    else:
        os.makedirs(dest, exist_ok=True)
        shutil.copy2(src, os.path.join(dest, os.path.basename(src)))

    # Write provenance
    provenance = {
        "source": "everything-claude-code",
        "resourceId": resource["id"],
        "installedAt": datetime.now(timezone.utc).isoformat(),
        "localPath": resource["localPath"],
    }
    with open(os.path.join(dest, ".provenance.json"), "w") as f:
        json.dump(provenance, f, indent=2)

    return {"status": "installed", "dest": dest}


def install_single_file(resource, ecc_path, target_dir, subdir, dry_run):
    """Install a single-file resource (rule, agent, command)."""
    src = os.path.join(ecc_path, resource["localPath"])

    # Determine destination filename
    name = resource["name"]
    if not name.endswith(".md"):
        name += ".md"
    dest = os.path.join(target_dir, subdir, name)

    if not os.path.exists(src):
        # Source might be a directory, try finding the .md file inside
        if os.path.isdir(os.path.join(ecc_path, resource["localPath"])):
            src_dir = os.path.join(ecc_path, resource["localPath"])
            md_files = [f for f in os.listdir(src_dir) if f.endswith(".md")]
            if md_files:
                src = os.path.join(src_dir, md_files[0])
            else:
                return {
                    "status": "error",
                    "message": f"No .md file in: {src_dir}",
                }
        else:
            return {"status": "error", "message": f"Source not found: {src}"}

    if os.path.exists(dest):
        return {"status": "skipped", "message": f"Already exists: {dest}"}

    if dry_run:
        return {"status": "would_install", "dest": dest}

    os.makedirs(os.path.dirname(dest), exist_ok=True)
    if os.path.isdir(src):
        # Copy first .md file from directory
        for f in os.listdir(src):
            if f.endswith(".md"):
                shutil.copy2(os.path.join(src, f), dest)
                break
    else:
        shutil.copy2(src, dest)

    return {"status": "installed", "dest": dest}


def install_hook(resource, ecc_path, target_dir, dry_run):
    """Install a hook by merging into settings.local.json."""
    src = os.path.join(ecc_path, resource["localPath"])
    settings_path = os.path.join(target_dir, "settings.local.json")

    if not os.path.exists(src):
        return {"status": "error", "message": f"Source not found: {src}"}

    # Try to read hook config from source
    src_content = ""
    if os.path.isdir(src):
        for f in sorted(os.listdir(src)):
            if f.endswith(".json"):
                with open(os.path.join(src, f)) as fh:
                    src_content = fh.read()
                break
        if not src_content:
            for f in sorted(os.listdir(src)):
                if f.endswith(".md"):
                    return {
                        "status": "manual",
                        "message": f"Hook requires manual setup. See: {src}",
                    }
    else:
        with open(src) as fh:
            src_content = fh.read()

    if not src_content:
        return {
            "status": "manual",
            "message": f"Hook requires manual configuration. See: {src}",
        }

    try:
        hook_data = json.loads(src_content)
    except (json.JSONDecodeError, ValueError):
        return {
            "status": "manual",
            "message": f"Hook config is not JSON. See: {src}",
        }

    if dry_run:
        return {
            "status": "would_install",
            "message": f"Would merge hook config into {settings_path}",
        }

    # Load existing settings
    settings = {}
    if os.path.isfile(settings_path):
        with open(settings_path) as f:
            try:
                settings = json.load(f)
            except (json.JSONDecodeError, ValueError):
                pass

    # Merge hooks
    if "hooks" not in settings:
        settings["hooks"] = {}
    if "hooks" in hook_data:
        for event, hooks in hook_data["hooks"].items():
            if event not in settings["hooks"]:
                settings["hooks"][event] = []
            if isinstance(hooks, list):
                settings["hooks"][event].extend(hooks)
            else:
                settings["hooks"][event].append(hooks)
    else:
        # The whole file might be a hooks object
        for event, hooks in hook_data.items():
            if event not in settings["hooks"]:
                settings["hooks"][event] = []
            if isinstance(hooks, list):
                settings["hooks"][event].extend(hooks)
            else:
                settings["hooks"][event].append(hooks)

    os.makedirs(os.path.dirname(settings_path), exist_ok=True)
    with open(settings_path, "w") as f:
        json.dump(settings, f, indent=2)

    return {"status": "installed", "dest": settings_path}


def install_mcp_config(resource, ecc_path, target_dir, dry_run):
    """Install an MCP config by merging into settings.local.json."""
    src = os.path.join(ecc_path, resource["localPath"])
    settings_path = os.path.join(target_dir, "settings.local.json")

    if not os.path.exists(src):
        return {"status": "error", "message": f"Source not found: {src}"}

    src_content = ""
    if os.path.isdir(src):
        for f in sorted(os.listdir(src)):
            if f.endswith(".json"):
                with open(os.path.join(src, f)) as fh:
                    src_content = fh.read()
                break
    elif src.endswith(".json"):
        with open(src) as fh:
            src_content = fh.read()

    if not src_content:
        return {
            "status": "manual",
            "message": f"MCP config requires manual setup. See: {src}",
        }

    try:
        mcp_data = json.loads(src_content)
    except (json.JSONDecodeError, ValueError):
        return {
            "status": "manual",
            "message": f"MCP config is not valid JSON. See: {src}",
        }

    if dry_run:
        return {
            "status": "would_install",
            "message": f"Would merge MCP config into {settings_path}",
        }

    settings = {}
    if os.path.isfile(settings_path):
        with open(settings_path) as f:
            try:
                settings = json.load(f)
            except (json.JSONDecodeError, ValueError):
                pass

    if "mcpServers" not in settings:
        settings["mcpServers"] = {}
    if "mcpServers" in mcp_data:
        settings["mcpServers"].update(mcp_data["mcpServers"])
    else:
        settings["mcpServers"].update(mcp_data)

    os.makedirs(os.path.dirname(settings_path), exist_ok=True)
    with open(settings_path, "w") as f:
        json.dump(settings, f, indent=2)

    return {"status": "installed", "dest": settings_path}


def setup_cc_switch_symlink(target_dir):
    """For cc-switch target, create symlink from ~/.claude to cc-switch dir."""
    claude_home = os.path.expanduser("~/.claude")
    if os.path.islink(claude_home):
        current = os.readlink(claude_home)
        if current == target_dir:
            return  # Already linked
    # Don't overwrite existing non-symlink ~/.claude
    if os.path.exists(claude_home) and not os.path.islink(claude_home):
        return


def main():
    # Read install plan from stdin
    try:
        plan = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"Error reading install plan: {e}", file=sys.stderr)
        sys.exit(1)

    resources = plan.get("resources", [])
    target = plan.get("target", "project")
    project_dir = expand_path(plan.get("projectDir", "."))
    ecc_path = expand_path(plan.get("eccPath",
                                     "~/.oh-my-ecc/repos/everything-claude-code"))
    dry_run = plan.get("dryRun", False)

    target_dir = resolve_target_dir(target, project_dir)

    results = []
    for resource in resources:
        rtype = resource.get("type", "")
        rid = resource.get("id", "")
        name = resource.get("name", "")

        if rtype == "skill":
            result = install_skill(resource, ecc_path, target_dir, dry_run)
        elif rtype in ("rule", "agent", "command"):
            subdir = TYPE_SUBDIRS.get(rtype, rtype + "s")
            result = install_single_file(
                resource, ecc_path, target_dir, subdir, dry_run
            )
        elif rtype == "hook":
            result = install_hook(resource, ecc_path, target_dir, dry_run)
        elif rtype == "mcp-config":
            result = install_mcp_config(
                resource, ecc_path, target_dir, dry_run
            )
        else:
            result = {"status": "error", "message": f"Unknown type: {rtype}"}

        results.append({
            "id": rid,
            "name": name,
            "type": rtype,
            **result,
        })

    # Handle cc-switch symlink
    if target == "cc-switch" and not dry_run:
        setup_cc_switch_symlink(target_dir)

    output = {
        "target": target,
        "targetDir": target_dir,
        "dryRun": dry_run,
        "results": results,
        "summary": {
            "installed": sum(
                1 for r in results if r.get("status") == "installed"
            ),
            "skipped": sum(
                1 for r in results if r.get("status") == "skipped"
            ),
            "errors": sum(
                1 for r in results if r.get("status") == "error"
            ),
            "manual": sum(
                1 for r in results if r.get("status") == "manual"
            ),
            "wouldInstall": sum(
                1 for r in results if r.get("status") == "would_install"
            ),
        },
    }

    json.dump(output, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
