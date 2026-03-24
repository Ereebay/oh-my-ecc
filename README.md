# oh-my-ecc

[中文文档](README.zh-CN.md)

A Claude Code skill that automatically detects your project's tech stack and recommends matching resources (skills, rules, hooks, agents, commands) from the [Everything Claude Code](https://github.com/affaan-m/everything-claude-code) ecosystem.

## Installation

### 1. Clone this repository

```bash
git clone https://github.com/anthropics/oh-my-ecc.git
```

### 2. Install the skill

Choose one of the following installation targets:

**Project-level** (only available in a specific project):

```bash
cp -r oh-my-ecc /path/to/your/project/.claude/skills/oh-my-ecc
```

**User-level** (available globally for all projects):

```bash
cp -r oh-my-ecc ~/.claude/skills/oh-my-ecc
```

### 3. First run

On first use, oh-my-ecc will automatically:

1. Clone the ECC repository to `~/.oh-my-ecc/repos/everything-claude-code/`
2. Scan the repo and generate a resource catalog (279+ resources)

No manual setup needed — just run the skill.

## Usage

In any project directory, use one of the following commands in Claude Code:

### Auto mode (default)

```
/oh-my-ecc
```

Detects your project's tech stack automatically and recommends matching resources.

### Interactive mode

```
/oh-my-ecc interactive
```

Step-by-step questionnaire for new projects or when you want guided setup.

### Profile mode

```
/oh-my-ecc profile <name>
```

Apply a preset configuration. Available profiles:

| Profile | Description |
|---------|-------------|
| `rust-systems` | Rust systems programming |
| `typescript-webapp` | TypeScript web app (React/Next.js) |
| `python-django` | Python Django |
| `python-fastapi` | Python FastAPI |
| `kotlin-backend` | Kotlin backend (Ktor) |
| `java-springboot` | Java Spring Boot |
| `swift-ios` | Swift iOS/macOS (SwiftUI) |
| `agentic-ai` | AI agent development |

### Browse mode

```
/oh-my-ecc browse [filter]
```

Browse or search the full resource catalog.

## How it works

```
Detect project tech stack (languages, frameworks, capabilities)
        ↓
Match against 279+ resources from ECC catalog
        ↓
Present recommendations grouped by type
        ↓
User confirms selection + install target
        ↓
Copy resources from local ECC clone to target directory
```

## Install targets

When installing resources, you can choose where they go:

| Target | Path | Scope |
|--------|------|-------|
| `project` | `.claude/` in your project | Current project only |
| `user` | `~/.claude/` | All projects |
| `cc-switch` | `~/.cc-switch/` | Managed via cc-switch |

## Requirements

- Python 3.9+
- Git
- Claude Code

## Project structure

```
oh-my-ecc/
├── SKILL.md                          # Skill entry point
├── references/
│   ├── catalog.json                  # Auto-generated resource catalog
│   ├── detection-rules.json          # Tech stack detection rules
│   └── profiles.json                 # Preset configuration profiles
└── scripts/
    ├── detect_project.py             # Project tech stack detection
    ├── generate_catalog.py           # Catalog generator (scans ECC repo)
    └── install_resources.py          # Resource installer
```

## License

MIT
