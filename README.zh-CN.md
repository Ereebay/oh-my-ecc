# oh-my-ecc

[English](README.md)

一个 Claude Code skill，自动检测项目技术栈，从 [Everything Claude Code](https://github.com/affaan-m/everything-claude-code) 生态中推荐并安装匹配的 skills、rules、hooks、agents、commands。

## 安装

**方式 A: 插件市场（推荐）**

```
/plugin marketplace add user/oh-my-ecc
```

**方式 B: 手动安装（用户级）**

```bash
git clone https://github.com/user/oh-my-ecc.git /tmp/oh-my-ecc
cp -r /tmp/oh-my-ecc/skills/oh-my-ecc ~/.claude/skills/
```

**方式 C: 仅项目级**

```bash
git clone https://github.com/user/oh-my-ecc.git /tmp/oh-my-ecc
cp -r /tmp/oh-my-ecc/skills/oh-my-ecc /path/to/project/.claude/skills/
```

然后在 Claude Code 中使用 `/oh-my-ecc`。

## 使用方法

| 命令 | 说明 |
|------|------|
| `/oh-my-ecc` | 自动检测技术栈并推荐资源 |
| `/oh-my-ecc interactive` | 通过问答引导设置 |
| `/oh-my-ecc profile <名称>` | 应用预设配置组合 |
| `/oh-my-ecc browse [过滤词]` | 浏览完整资源目录 |

### 可用 Profile

`rust-systems` · `typescript-webapp` · `python-django` · `python-fastapi` · `kotlin-backend` · `java-springboot` · `swift-ios` · `agentic-ai`

## 工作原理

```
检测技术栈 → 匹配 279+ 个 ECC 资源 → 展示推荐 → 安装到目标目录
```

安装目标：**project** (`.claude/`)、**user** (`~/.claude/`)、**cc-switch** (`~/.cc-switch/`)

## 环境要求

- Python 3.9+
- Git
- Claude Code

## 许可证

[MIT](LICENSE)
