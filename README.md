# 中文小说作家助手 5.2（novel-writer）

给 AI 助手装上「设定守门员」：续写、润色去 AI 味、审稿校对、设定冲突检查、人物与支线设计，一套规则管住 AI 不乱编、不串台、不偷改你的正史。

核心创作规则为 5.1，5.2 增加 Gemini OAuth 与 Android MCP 部署组件。

## 核心机制

- **红黄绿区权限**：红区（核心设定、人物生死、主线走向）无作者指令或正史依据必须阻断；黄区先提案等确认；绿区可直接执行。
- **认知边界**：人物只知道他该知道的，AI 不得把上帝视角塞进角色嘴里。
- **废稿隔离**：废弃设定明确标记禁用，不与正史混用，不跨作品串台。
- **正史标签**：`[已确认正史]`、`[已定计划]`、`[候选]`、`[参考素材]`、`[待确认/冲突]`、`[❌废弃禁用]` 分开使用；只有实际写入并读回核验后才能标 `[已写入]`、`[已核验]`。
- **L1/L2/L3 通道**：L1 轻量（润色去 AI 味、校对）、L2 标准（续写、补丁式修改）、L3 重型（红区决策、新书建档），按任务风险选通道。
- **六维自检**：交付前查设定一致性、认知边界、时间线、人物声线、AI 腔、格式规范。

## 两种打包方式

1. **MCP server**（`server/novel_writer_mcp.py`）：任何支持 MCP 的 AI 客户端都能接。Python 3.8+，纯标准库，无需 pip 安装。工具包括读项目文件、扫描项目、AI 腔机械检查、经作者确认后写入并读回核验。文件操作沙箱限定在 `NOVEL_WRITER_ROOT` 内，路径穿越与外链符号链接一律拒绝。
2. **Claude plugin**（`.claude-plugin/` + `skills/` + `.mcp.json`）：Claude Code / Cowork 一键安装，技能与服务器一起加载。

## 安装

把配置里的 `/ABSOLUTE/PATH/...` 换成真实路径，`NOVEL_WRITER_ROOT` 指向你的小说项目文件夹。Windows 用 `python` 或 `py` 代替 `python3`。

| 客户端 | 方式 |
|---|---|
| Claude Code / Cowork | 从本目录 `claude plugin install`，启动前设置 `NOVEL_WRITER_ROOT` |
| Claude Desktop | 合并 `configs/claude-desktop.json` 到 `claude_desktop_config.json` 后重启 |
| Cursor | `configs/cursor-mcp.json` → `.cursor/mcp.json` |
| VS Code (Copilot) | `configs/vscode-mcp.json` → `.vscode/mcp.json` |
| Gemini CLI | 合并 `configs/gemini-cli-settings.json` 到 `~/.gemini/settings.json` |
| Codex | 参考 `configs/codex-config.toml` |

## Android / Gemini OAuth 组件（5.2 新增）

`android/` 提供 Termux 部署：OAuth 2.1 authorization code + PKCE、metadata discovery、DCR、本地授权确认页、refresh token，让 Gemini 网页端/App 通过 HTTPS MCP 连接手机上的小说文件夹。详见 `ANDROID.md` 与 `android/README-ANDROID-QUICKSTART.md`。

⚠️ **风险自负**：该组件会把本地文件夹通过隧道暴露为网络服务。Token 与 OAuth 凭据在安装时本地随机生成，请妥善保管、只用 HTTPS、不要把凭据发给任何人。部署前请自行审计 `android/install.sh` 与 `server/novel_writer_mcp.py`，作者不对部署后果负责。

## 目录

- `skills/novel-writer/`：核心技能规则、references、模板、示例、辅助脚本（`scan_project.py`、`lint_text.py`）
- `server/`：MCP 服务器
- `configs/`：各客户端配置示例
- `android/`：Android 部署脚本与快速上手
- `tests/`：服务器与 HTTP/OAuth 测试

## 许可证

MIT © Qingquan8335 / 梅狸猫
