<div align="center">

<img src="assets/banner.svg" alt="中文小说作家助手 5.2 —— 给 AI 助手装上设定守门员" width="100%">

**给 AI 助手装上「设定守门员」：不乱编、不串台、不偷改你的正史。**

续写 · 润色去 AI 味 · 审稿校对 · 设定冲突检查 · 人物与支线设计

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-5.2-brightgreen.svg)](CHANGELOG-5.2-GEMINI-OAUTH.md)
[![GitHub stars](https://img.shields.io/github/stars/Qingquan8335/novel-writer-skill?style=social)](https://github.com/Qingquan8335/novel-writer-skill/stargazers)
[![MCP](https://img.shields.io/badge/MCP-server-orange.svg)](server/novel_writer_mcp.py)
[![Python](https://img.shields.io/badge/Python-3.8%2B%20stdlib-blue.svg)](server/novel_writer_mcp.py)

[核心机制](#-核心机制) · [安装指南](#-安装指南) · [目录结构](#-目录结构) · [常见问题](#-常见问题)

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

<img src="assets/zones.svg" alt="红黄绿区权限与 L1/L2/L3 通道示意图" width="100%">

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

## 🚀 安装指南

### 第 0 步：前置条件

| 需要什么 | 说明 |
|---|---|
| Python 3.8 或更高 | MCP server 纯标准库实现，**无需 pip 安装任何依赖**。终端运行 `python3 --version` 能看到版本号即可；Windows 上命令通常是 `python` 或 `py` |
| 一个支持 MCP 的 AI 客户端 | Claude Code / Cowork、Claude Desktop、Cursor、VS Code (Copilot)、Gemini CLI、Codex 任选其一（配置见第 3 步） |
| 你的小说项目文件夹 | 章节、设定账等文件所在目录，安装时通过 `NOVEL_WRITER_ROOT` 指向它；没有现成文件夹也可以先建一个空的 |

### 第 1 步：下载本仓库

**方式 A：git clone（推荐，方便以后更新）**

```bash
git clone https://github.com/Qingquan8335/novel-writer-skill.git
cd novel-writer-skill
```

**方式 B：下载 ZIP**

1. 打开仓库主页 <https://github.com/Qingquan8335/novel-writer-skill>，点绿色 **Code** 按钮 → **Download ZIP**。
2. 解压到一个固定位置（例如 `~/tools/` 或 `D:\tools\`），解压后目录名通常是 `novel-writer-skill-main`，可以改名为 `novel-writer-skill`。
3. 记住这个目录的**绝对路径**，第 3 步配置时要填。装好后不要再移动或改名，否则客户端会找不到服务器文件。

### 第 2 步：选择打包方式

**方式 A：MCP server（通用，适合除 Claude Code / Cowork 外的所有客户端）**

- 不需要把文件拷进客户端的任何目录：仓库放在第 1 步的位置即可，客户端配置里写服务器脚本的绝对路径，启动时由客户端自动拉起。
- 配置里要改两处：`args` 中的 `/ABSOLUTE/PATH/.../server/novel_writer_mcp.py` 换成你的真实路径；环境变量 `NOVEL_WRITER_ROOT` 指向你的小说项目文件夹（AI 只能读写这个文件夹内的文件，沙箱外一律拒绝）。
- Windows 用户把命令 `python3` 换成 `python` 或 `py`；JSON 配置里路径的反斜杠要写成双反斜杠 `\\`，或者直接用正斜杠 `/`，两种都可以。

**方式 B：Claude plugin（适合 Claude Code / Cowork）**

- 保持仓库目录结构完整，不要拆散 `.claude-plugin/`、`skills/`、`.mcp.json`——插件靠它们定位技能与服务器（`.mcp.json` 已用 `${CLAUDE_PLUGIN_ROOT}` 指向服务器脚本，无需改路径）。
- 在仓库目录中执行 `claude plugin install` 安装（或按你的 Claude 客户端的插件安装入口选择本目录）。
- 启动客户端前设置环境变量 `NOVEL_WRITER_ROOT` 指向你的小说项目文件夹，例如 macOS / Linux：`export NOVEL_WRITER_ROOT=/path/to/your-novel-folder`；Windows PowerShell：`$env:NOVEL_WRITER_ROOT="D:\path\to\your-novel-folder"`。

### 第 3 步：配置你的客户端

仓库 `configs/` 目录里有每个客户端的现成配置示例，复制过去、把两处 `/ABSOLUTE/PATH/...` 换成真实路径即可。通用结构长这样（Claude Desktop / Cursor / Gemini CLI 都是这个形状）：

```json
{
  "mcpServers": {
    "novel-writer": {
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/novel-writer-skill/server/novel_writer_mcp.py"],
      "env": { "NOVEL_WRITER_ROOT": "/ABSOLUTE/PATH/to/your-novel-folder" }
    }
  }
}
```

| 客户端 | 配置文件放哪 | 要点 |
|---|---|---|
| **Claude Code / Cowork** | 无需手写配置，走第 2 步方式 B 的插件安装 | 启动前设置 `NOVEL_WRITER_ROOT`；技能与 MCP 服务器一起加载 |
| **Claude Desktop** | 合并 `configs/claude-desktop.json` 到 `claude_desktop_config.json`（macOS：`~/Library/Application Support/Claude/`；Windows：`%APPDATA%\Claude\`） | 若文件里已有其他 `mcpServers`，只把 `novel-writer` 这一项并进去，不要整文件覆盖；改完**完全退出并重启** Claude Desktop |
| **Cursor** | `configs/cursor-mcp.json` 复制为项目内 `.cursor/mcp.json`（只对该项目生效），或合并到全局 `~/.cursor/mcp.json` | 在 Cursor 的 MCP 设置里确认 `novel-writer` 状态为已启用、工具列表能展开 |
| **VS Code (Copilot)** | `configs/vscode-mcp.json` 复制为工作区 `.vscode/mcp.json` | 注意顶层键是 `servers` 不是 `mcpServers`，且带 `"type": "stdio"`，示例里已写好，不要改键名 |
| **Gemini CLI** | 合并 `configs/gemini-cli-settings.json` 的 `mcpServers` 到 `~/.gemini/settings.json` | 与已有设置合并，不要覆盖整个 settings 文件；重启 Gemini CLI 后生效 |
| **Codex** | 参考 `configs/codex-config.toml`，把 `[mcp_servers.novel-writer]` 一段追加到 `~/.codex/config.toml` | TOML 格式，`env` 写成行内表 `{ NOVEL_WRITER_ROOT = "..." }`，路径用双引号包住 |

### 第 4 步：启用验证

1. **重启客户端**（Claude Desktop 要完全退出再打开，只关窗口不算）。
2. 在客户端的工具 / MCP 列表里确认能看到 `novel-writer` 服务器及其工具。
3. 发一句测试指令，能正常回应即安装成功：

```text
用作家助手 L2 通道续写下一章，先读设定账，红区内容先问我。
```

4. 想先在命令行自检服务器本身：`python3 server/novel_writer_mcp.py --help` 能打印用法说明，说明 Python 环境与脚本都没问题（正式使用时由客户端以 stdio 方式启动它，不用手动运行）。

### 更新方法

- **git clone 安装的**：在仓库目录执行 `git pull`，然后重启客户端。你的客户端配置在客户端自己的配置文件里，不受更新影响。
- **ZIP 安装的**：重新下载 ZIP，解压后覆盖原目录（保持目录名和位置不变，配置里的绝对路径就不用改），再重启客户端。
- **Claude plugin**：更新仓库文件后重新执行插件安装 / 重启客户端即可。

### 卸载

1. 从客户端配置中删掉 `novel-writer` 这一项（Claude Code / Cowork 则卸载该插件），重启客户端。
2. 删除本地的仓库目录。
3. 你的小说项目文件夹（`NOVEL_WRITER_ROOT` 指向的目录）不受任何影响，作家助手不会在其中留下自己的文件。

### 安装排查

| 症状 | 常见原因 | 处理 |
|---|---|---|
| 客户端里看不到 `novel-writer` 工具 | 配置文件没改对位置、JSON 语法错误（多逗号/少括号）、改完没重启 | 对照第 3 步表格核对文件路径；用 JSON 校验工具检查语法；完全退出客户端再打开 |
| 服务器启动失败 / 报错找不到文件 | `args` 里的路径还是示例的 `/ABSOLUTE/PATH/...`，或仓库目录被移动、改名过 | 把路径换成服务器脚本的真实绝对路径；移动过目录就同步更新配置 |
| 提示找不到 `python3` | Windows 上命令名不同，或 Python 没装 / 没进 PATH | Windows 把 `command` 改成 `python` 或 `py`；先在终端运行 `python3 --version`（Windows：`python --version`）确认能输出版本号 |
| AI 读不到我的小说文件 | `NOVEL_WRITER_ROOT` 指错了目录 | 改成小说项目文件夹的绝对路径；注意它指向的是**小说文件夹**，不是本仓库目录 |
| 写入被拒绝 | 目标文件在 `NOVEL_WRITER_ROOT` 之外，或路径经过符号链接跳出沙箱 | 这是沙箱的正常保护；把文件放进小说项目文件夹内再操作 |
| Windows 路径配置后解析失败 | JSON 里反斜杠没转义 | 路径改用正斜杠 `/`，或把 `\` 写成 `\\` |

## 📱 Android / Gemini OAuth 组件（5.2 新增）

`android/` 提供 Termux 部署：OAuth 2.1 authorization code + PKCE、metadata discovery、DCR、本地授权确认页、refresh token，让 Gemini 网页端 / App 通过 HTTPS MCP 连接手机上的小说文件夹。详见 `ANDROID.md` 与 `android/README-ANDROID-QUICKSTART.md`。

> ⚠️ **风险自负**：该组件会把本地文件夹通过隧道暴露为网络服务。Token 与 OAuth 凭据在安装时本地随机生成，请妥善保管、只用 HTTPS、不要把凭据发给任何人。部署前请自行审计 `android/install.sh` 与 `server/novel_writer_mcp.py`，作者不对部署后果负责。

## 📁 目录结构

```text
novel-writer-skill/
├── assets/                  # README 配图（横幅、机制示意图）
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
| `assets/` | README 配图（横幅、红黄绿区与通道示意图） |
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
<summary><b>装好后工具不出现 / 服务器启动失败怎么办？</b></summary>

先看[安装排查](#安装排查)表：多数情况是配置路径没换成真实绝对路径、JSON 语法错误，或改完配置没有完全重启客户端。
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
