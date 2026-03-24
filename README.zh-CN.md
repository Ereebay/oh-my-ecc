# oh-my-ecc

[English](README.md)

一个 Claude Code skill，自动检测项目技术栈，从 [Everything Claude Code](https://github.com/affaan-m/everything-claude-code) 生态中推荐并安装匹配的 skills、rules、hooks、agents、commands。

## 安装

### 1. 克隆本仓库

```bash
git clone https://github.com/anthropics/oh-my-ecc.git
```

### 2. 安装 skill

选择以下安装方式之一：

**项目级**（仅在特定项目中可用）：

```bash
cp -r oh-my-ecc /path/to/your/project/.claude/skills/oh-my-ecc
```

**用户级**（所有项目全局可用）：

```bash
cp -r oh-my-ecc ~/.claude/skills/oh-my-ecc
```

### 3. 首次运行

首次使用时，oh-my-ecc 会自动：

1. 将 ECC 仓库克隆到 `~/.oh-my-ecc/repos/everything-claude-code/`
2. 扫描仓库并生成资源目录（279+ 个资源）

无需手动配置，直接运行即可。

## 使用方法

在任意项目目录下，在 Claude Code 中使用以下命令：

### 自动模式（默认）

```
/oh-my-ecc
```

自动检测项目技术栈并推荐匹配资源。

### 交互模式

```
/oh-my-ecc interactive
```

通过逐步问答引导设置，适用于新项目或需要定制化配置时。

### 配置组合模式

```
/oh-my-ecc profile <名称>
```

直接应用预设的配置组合。可用的 profile：

| Profile | 说明 |
|---------|------|
| `rust-systems` | Rust 系统编程 |
| `typescript-webapp` | TypeScript Web 应用 (React/Next.js) |
| `python-django` | Python Django |
| `python-fastapi` | Python FastAPI |
| `kotlin-backend` | Kotlin 后端 (Ktor) |
| `java-springboot` | Java Spring Boot |
| `swift-ios` | Swift iOS/macOS (SwiftUI) |
| `agentic-ai` | AI Agent 开发 |

### 浏览模式

```
/oh-my-ecc browse [过滤词]
```

浏览或搜索完整资源目录。

## 工作原理

```
检测项目技术栈（语言、框架、能力）
        ↓
从 279+ 个 ECC 资源中匹配
        ↓
按类型分组展示推荐列表
        ↓
用户确认选择 + 安装目标
        ↓
从本地 ECC 克隆复制文件到目标目录
```

## 安装目标

安装资源时可选择目标位置：

| 目标 | 路径 | 作用范围 |
|------|------|----------|
| `project` | 项目下的 `.claude/` | 仅当前项目 |
| `user` | `~/.claude/` | 所有项目 |
| `cc-switch` | `~/.cc-switch/` | 通过 cc-switch 管理 |

## 环境要求

- Python 3.9+
- Git
- Claude Code

## 项目结构

```
oh-my-ecc/
├── SKILL.md                          # Skill 入口文件
├── references/
│   ├── catalog.json                  # 自动生成的资源目录
│   ├── detection-rules.json          # 技术栈检测规则
│   └── profiles.json                 # 预设配置组合
└── scripts/
    ├── detect_project.py             # 项目技术栈检测
    ├── generate_catalog.py           # 目录生成器（扫描 ECC 仓库）
    └── install_resources.py          # 资源安装器
```

## 许可证

MIT
