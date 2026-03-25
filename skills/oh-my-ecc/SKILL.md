---
name: oh-my-ecc
description: >
  Recommend and install Claude Code resources (skills, rules, hooks, agents,
  commands) from the Everything Claude Code (ECC) ecosystem. Detects project
  tech stack automatically and matches relevant resources. Use when: (1) user
  runs /oh-my-ecc, (2) user wants to set up or enhance their Claude Code
  configuration, (3) user asks about ECC resources, (4) user wants to
  bootstrap a new project with Claude Code best practices. Supports auto
  detection, interactive setup, preset profiles, and catalog browsing.
---

## Setup

Ensure the local ECC clone and catalog exist before any operation:

1. Check `~/.oh-my-ecc/repos/everything-claude-code/.git` existence.
   - Missing → `mkdir -p ~/.oh-my-ecc/repos && git clone https://github.com/affaan-m/everything-claude-code.git ~/.oh-my-ecc/repos/everything-claude-code`
   - Exists → optionally offer `git -C ~/.oh-my-ecc/repos/everything-claude-code pull`
2. Check `${CLAUDE_SKILL_DIR}/references/catalog.json` existence.
   - Missing → `python3 ${CLAUDE_SKILL_DIR}/scripts/generate_catalog.py`

## Modes

Parse `$ARGUMENTS` to select mode:

### auto (default)

1. `python3 ${CLAUDE_SKILL_DIR}/scripts/detect_project.py <CWD>` — outputs JSON with detected languages, frameworks, capabilities.
2. Read `${CLAUDE_SKILL_DIR}/references/catalog.json`.
3. Match resources: intersect catalog `languages`/`frameworks`/`domains` with detection results. Include universal resources (empty arrays) when relevant.
4. Present matches grouped by type in a table with name, description, match reason.
5. User confirms selection and picks install target: **project** (`.claude/`), **user** (`~/.claude/`), or **cc-switch** (`~/.cc-switch/`).
6. Pipe install plan JSON to `python3 ${CLAUDE_SKILL_DIR}/scripts/install_resources.py`. Run `dryRun: true` first, then `dryRun: false` after confirmation.
7. Report summary.

### interactive

For new/empty projects. Ask: languages, frameworks, project type, specific needs (testing/CI/Docker/DB/monorepo). Then match catalog and continue from auto step 4.

### profile `<name>`

Read `${CLAUDE_SKILL_DIR}/references/profiles.json`. Look up profile by name, resolve resource IDs against catalog, present for confirmation, install. If not found, list available profiles: `rust-systems`, `typescript-webapp`, `python-django`, `python-fastapi`, `kotlin-backend`, `java-springboot`, `swift-ios`, `agentic-ai`.

### browse `[filter]`

Read catalog. Filter by name/description/tags/type if filter provided. Display grouped by type. Let user select resources to install.

## Install Plan Format

Pipe to `install_resources.py` stdin:

```json
{
  "resources": [
    {"id": "skill:example", "localPath": "skills/example", "type": "skill", "name": "example"}
  ],
  "target": "project",
  "projectDir": "/path/to/project",
  "eccPath": "~/.oh-my-ecc/repos/everything-claude-code",
  "dryRun": false
}
```

## Presentation

- Table format, grouped by type.
- Explain WHY each resource matched.
- Show total count. Show install summary with file paths.
