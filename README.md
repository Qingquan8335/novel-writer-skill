<div align="center">

# ✍️ 中文小说作家助手 5.2

**给 AI 助手装上「设定守门员」：不乱编、不串台、不偷改你的正史。**

续写 · 润色去 AI 味 · 审稿校对 · 设定冲突检查 · 人物与支线设计

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-5.2-brightgreen.svg)](CHANGELOG-5.2-GEMINI-OAUTH.md)
[![GitHub stars](https://img.shields.io/github/stars/Qingquan8335/novel-writer-skill?style=social)](https://github.com/Qingquan8335/novel-writer-skill/stargazers)
[![MCP](https://img.shields.io/badge/MCP-server-orange.svg)](server/novel_writer_mcp.py)
[![Python](https://img.shields.io/badge/Python-3.8%2B%20stdlib-blue.svg)](server/novel_writer_mcp.py)

[核心机制](#-核心机制) · [快速开始](#-快速开始) · [目录结构](#-目录结构) · [常见问题](#-常见问题)

</div>

---

## 📖 这是什么

AI 写小说最怕三件事：**编造没写过的设定、把 A 书的设定串到 B 书、悄悄改掉你已定稿的正史。**

作家助手是一套创作规则 + 工具：核心创作规则为 5.1，5.2 增加 Gemini OAuth 与 Android MCP 部署组件。它管住 AI 的权限边界，让作者始终是最终决策者。

| 你担心的 | 作家助手怎么做 |
|---|---|
| 🤥 AI 乱编人物经历、数字、地点 | 红区无作者指令或正史依据必须阻断；润色默认不新增原稿外事实 |
| 🔀 多本书设定串台 | 废稿隔离 + 作品隔离，不跨作品混用设定 |
| 🕵️ AI 偷改已定稿内容 | 正史标签分级，只有写入并读回核验后才能标 `[已核验]` |
| 🧠 角色说出不该知道的事 | 认知边界：人物只知道他该知道的，不塞上帝视角 |
| 🤖 满篇 AI 腔 | 中文润色去 AI 味规则 + `lint_text.py` 机械检查 |

## 🛡️ 核心机制

### 红黄绿区权限

| 区域 | 范围 | AI 权限 |
|---|---|---|
| 🔴 **红区** | 核心设定、人物生死、主线走向 | 无作者指令或正史依据**必须阻断** |
| 🟡 **黄区** | 重要但可调整的内容 | 先提案，等作者确认再执行 |
| 🟢 **绿区** | 表达润色、格式校对等 | 可直接执行 |

### L1 / L2 / L3 通道

| 通道 | 适用任务 | 流程强度 |
|---|---|---|
| **L1 轻量** | 润色去 AI 味、校对 | 快速处理，保留原意与事实 |
| **L2 标准** | 续写、补丁式修改 | 先读上下文与设定账，再下笔 |
| **L3 重型** | 红区决策、新书建档 | 完整建档与冲突检查，作者拍板 |

### 其余守门规则

- **认知边界**：人物只知道他该知道的，AI 不得把上帝视角塞进角色嘴里。
- **废稿隔离**：废弃设定明确标记禁用，不与正史混用，不跨作品串台。
- **正史标签**：`[已确认正史]`、`[已定计划]`、`[候选]`、`[参考素材]`、`[待确认/冲突]`、`[❌废弃禁用]` 分开使用；只有实际写入并读回核验后才能标 `[已写入]`、`[已核验]`。
- **六维自检**：交付前查设定一致性、认知边界、时间线、人物声线、AI 腔、格式规范。

```mermaid
flowchart LR
    A[作者指令] --> B{任务分级}
    B -->|L1 轻量| C[润色 / 校对]
    B -->|L2 标准| D[读设定账后续写]
    B -->|L3 重型| E[建档 / 红区决策]
    C --> F{红黄绿区检查}
    D --> F
    E --> F
    F -->|🟢 绿区| G[执行 + 六维自检]
    F -->|🟡 黄区| H[提案等作者确认]
    F -->|🔴 红区无依据| I[阻断并说明]
    H --> G
```

## 🧩 两种打包方式

| 方式 | 适合谁 | 说明 |
|---|---|---|
| **MCP server**<br>`server/novel_writer_mcp.py` | 任何支持 MCP 的 AI 客户端 | Python 3.8+，纯标准库，无需 pip 安装。工具包括读项目文件、扫描项目、AI 腔机械检查、经作者确认后写入并读回核验。文件操作沙箱限定在 `NOVEL_WRITER_ROOT` 内，路径穿越与外链符号链接一律拒绝 |
| **Claude plugin**<br>`.claude-plugin/` + `skills/` + `.mcp.json` | Claude Code / Cowork 用户 | 一键安装，技能与服务器一起加载 |

## 🚀 快速开始

把配置里的 `/ABSOLUTE/PATH/...` 换成真实路径，`NOVEL_WRITER_ROOT` 指向你的小说项目文件夹。Windows 用 `python` 或 `py` 代替 `python3`。

| 客户端 | 方式 |
|---|---|
| Claude Code / Cowork | 从本目录 `claude plugin install`，启动前设置 `NOVEL_WRITER_ROOT` |
| Claude Desktop | 合并 `configs/claude-desktop.json` 到 `claude_desktop_config.json` 后重启 |
| Cursor | `configs/cursor-mcp.json` → `.cursor/mcp.json` |
| VS Code (Copilot) | `configs/vscode-mcp.json` → `.vscode/mcp.json` |
| Gemini CLI | 合并 `configs/gemini-cli-settings.json` 到 `~/.gemini/settings.json` |
| Codex | 参考 `configs/codex-config.toml` |

装好后对 AI 说一句即可开工，例如：

```text
用作家助手 L2 通道续写下一章，先读设定账，红区内容先问我。
```

## 📱 Android / Gemini OAuth 组件（5.2 新增）

`android/` 提供 Termux 部署：OAuth 2.1 authorization code + PKCE、metadata discovery、DCR、本地授权确认页、refresh token，让 Gemini 网页端 / App 通过 HTTPS MCP 连接手机上的小说文件夹。详见 `ANDROID.md` 与 `android/README-ANDROID-QUICKSTART.md`。

> ⚠️ **风险自负**：该组件会把本地文件夹通过隧道暴露为网络服务。Token 与 OAuth 凭据在安装时本地随机生成，请妥善保管、只用 HTTPS、不要把凭据发给任何人。部署前请自行审计 `android/install.sh` 与 `server/novel_writer_mcp.py`，作者不对部署后果负责。

## 📁 目录结构

```text
novel-writer-skill/
├── skills/novel-writer/     # 核心技能规则、references、模板、示例、辅助脚本
│   ├── SKILL.md
│   ├── references/          # 协议、技法、类型模块、润色去 AI 味、动态阅读
│   ├── assets/              # 人物卡 / 项目索引 / 文风档案模板
│   ├── examples/            # L1 去 AI 味、L2 续写补丁、L3 红区阻断示例
│   └── scripts/             # scan_project.py、lint_text.py
├── server/                  # MCP 服务器（纯标准库）
├── configs/                 # 各客户端配置示例
├── android/                 # Android 部署脚本与快速上手
└── tests/                   # 服务器与 HTTP/OAuth 测试
```

| 目录 | 作用 |
|---|---|
| `skills/novel-writer/` | 核心技能规则、references、模板、示例、辅助脚本（`scan_project.py`、`lint_text.py`） |
| `server/` | MCP 服务器 |
| `configs/` | 各客户端配置示例 |
| `android/` | Android 部署脚本与快速上手 |
| `tests/` | 服务器与 HTTP/OAuth 测试 |

## ❓ 常见问题

<details>
<summary><b>需要安装第三方依赖吗？</b></summary>

MCP server 为 Python 3.8+ 纯标准库实现，无需 pip 安装。Android 组件另有部署要求，见 `ANDROID.md`。
</details>

<details>
<summary><b>AI 会不会改我的原稿文件？</b></summary>

写入工具要求经作者确认，写入后读回核验；文件操作沙箱限定在 `NOVEL_WRITER_ROOT` 内，路径穿越与外链符号链接一律拒绝。
</details>

<details>
<summary><b>润色时会新增原稿没有的情节吗？</b></summary>

默认不会。润色只用原稿已有事实，不新增人物经历、物件、数字、地点、关系和因果；涉及黄区或红区时按权限流程先提案或阻断。
</details>

<details>
<summary><b>Android / Gemini OAuth 组件安全吗？</b></summary>

它会把本地文件夹通过隧道暴露为网络服务，风险自负。凭据在安装时本地随机生成，只用 HTTPS、不要把凭据发给任何人，部署前请自行审计脚本。
</details>

## 📄 许可证

[MIT](LICENSE) © Qingquan8335（梅狸猫）

<div align="center">

如果这个助手帮你守住了设定，欢迎点个 ⭐ Star

作者主页：[qingquan.ccwu.cc](https://qingquan.ccwu.cc) · X：[@plumcivetcat](https://x.com/plumcivetcat)

</div>
