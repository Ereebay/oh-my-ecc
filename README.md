# oh-my-ecc

[中文文档](README.zh-CN.md)

A Claude Code skill that automatically detects your project's tech stack and recommends matching resources (skills, rules, hooks, agents, commands) from the [Everything Claude Code](https://github.com/affaan-m/everything-claude-code) ecosystem.

## Installation

**Option A: Plugin marketplace (recommended)**

```
/plugin marketplace add user/oh-my-ecc
```

**Option B: Manual install (user-level)**

```bash
git clone https://github.com/user/oh-my-ecc.git /tmp/oh-my-ecc
cp -r /tmp/oh-my-ecc/skills/oh-my-ecc ~/.claude/skills/
```

**Option C: Project-level only**

```bash
git clone https://github.com/user/oh-my-ecc.git /tmp/oh-my-ecc
cp -r /tmp/oh-my-ecc/skills/oh-my-ecc /path/to/project/.claude/skills/
```

Then use `/oh-my-ecc` in Claude Code.

## Usage

| Command | Description |
|---------|-------------|
| `/oh-my-ecc` | Auto-detect tech stack and recommend resources |
| `/oh-my-ecc interactive` | Guided setup via Q&A |
| `/oh-my-ecc profile <name>` | Apply a preset profile |
| `/oh-my-ecc browse [filter]` | Browse the full catalog |

### Available Profiles

`rust-systems` · `typescript-webapp` · `python-django` · `python-fastapi` · `kotlin-backend` · `java-springboot` · `swift-ios` · `agentic-ai`

## How It Works

```
Detect tech stack → Match 279+ ECC resources → Present recommendations → Install to target
```

Install targets: **project** (`.claude/`), **user** (`~/.claude/`), or **cc-switch** (`~/.cc-switch/`)

## Requirements

- Python 3.9+
- Git
- Claude Code

## License

[MIT](LICENSE)
