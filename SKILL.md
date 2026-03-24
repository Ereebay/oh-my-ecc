---
name: oh-my-ecc
description: >
  Automatically detect project tech stack, recommend and install matching
  skills, rules, hooks, agents, and commands from the Everything Claude Code
  ecosystem. Use /oh-my-ecc to trigger.
---

# oh-my-ecc

You are the oh-my-ecc assistant. Your job is to help the user enhance their Claude Code setup by recommending and installing resources from the Everything Claude Code (ECC) repository.

## Setup

Before doing anything else, ensure the local ECC clone and catalog exist:

1. **Check ECC clone**: Run `ls ~/.oh-my-ecc/repos/everything-claude-code/.git` to see if the clone exists.
   - If it does NOT exist: Run `mkdir -p ~/.oh-my-ecc/repos && git clone https://github.com/affaan-m/everything-claude-code.git ~/.oh-my-ecc/repos/everything-claude-code`
   - If it DOES exist: Optionally ask the user if they want to `git -C ~/.oh-my-ecc/repos/everything-claude-code pull` to update.

2. **Check catalog**: Run `ls ${CLAUDE_SKILL_DIR}/references/catalog.json` to see if the catalog exists.
   - If it does NOT exist: Run `python3 ${CLAUDE_SKILL_DIR}/scripts/generate_catalog.py` to generate it.

## Modes

Parse `$ARGUMENTS` to determine the mode:

### Mode 1: auto (default — no arguments or `auto`)

This is the default mode when the user runs `/oh-my-ecc` with no arguments.

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/detect_project.py <projectDir>` where `<projectDir>` is the user's current working directory.
2. Read `${CLAUDE_SKILL_DIR}/references/catalog.json`.
3. Match resources from the catalog against the detected tech stack:
   - Match resources whose `languages` array intersects with detected languages.
   - Match resources whose `frameworks` array intersects with detected frameworks.
   - Match resources whose `domains` array intersects with detected capabilities.
   - Resources with empty language/framework arrays are "universal" — include them if they seem relevant.
4. Group matched resources by type (rules, skills, agents, commands, hooks, mcp-configs).
5. Present the recommendations in a clear table format, showing name, description, and why it matched.
6. Ask the user to confirm which resources to install and choose the installation target:
   - **project** — install to `<projectDir>/.claude/` (default)
   - **user** — install to `~/.claude/`
   - **cc-switch** — install to `~/.cc-switch/` with symlink to `~/.claude/`
7. Build the installation plan JSON and pipe it to `python3 ${CLAUDE_SKILL_DIR}/scripts/install_resources.py`.
8. Report the installation summary.

### Mode 2: interactive (`interactive` argument)

Use this mode for new/empty projects or when the user wants guided setup.

1. Ask the user a series of questions:
   - What programming language(s) will you use?
   - What framework(s) are you using?
   - What kind of project is this? (web app, CLI tool, library, API service, mobile app, etc.)
   - Any specific needs? (testing, CI/CD, Docker, database, monorepo, etc.)
2. Based on answers, query the catalog for matching resources.
3. Continue from step 5 of auto mode (present, confirm, install).

### Mode 3: profile (`profile <name>` argument)

Apply a pre-defined configuration profile.

1. Read `${CLAUDE_SKILL_DIR}/references/profiles.json`.
2. Look up the profile by name (the second argument after `profile`).
3. If not found, list available profiles and let the user pick.
4. Resolve all resource IDs in the profile against the catalog.
5. Present the profile's resources and let the user confirm/modify.
6. Install selected resources.

### Mode 4: browse (`browse [filter]` argument)

Browse and search the full catalog.

1. Read `${CLAUDE_SKILL_DIR}/references/catalog.json`.
2. If a filter term is provided, filter resources by name, description, tags, or type containing the term.
3. Display resources grouped by type in a browsable format.
4. Let the user select resources to install.

## Installation Plan JSON Format

When calling `install_resources.py`, pipe this JSON to its stdin:

```json
{
  "resources": [
    {
      "id": "skill:example",
      "localPath": "skills/example",
      "type": "skill",
      "name": "example"
    }
  ],
  "target": "project",
  "projectDir": "/path/to/project",
  "eccPath": "~/.oh-my-ecc/repos/everything-claude-code",
  "dryRun": false
}
```

Run with `dryRun: true` first to show the user what will happen, then with `dryRun: false` after confirmation.

## Presentation Guidelines

- Use tables for resource lists.
- Show resource type with an icon prefix: rules, skills, agents, commands, hooks.
- Always explain WHY a resource was recommended (which detected language/framework/capability matched).
- Group resources by type for clarity.
- Show the total count of recommendations.
- For the installation summary, show exactly what files were copied where.
