<p align="center">
  <img src="assets/banner.svg" alt="中文小说作家助手 5.2 —— 给 AI 助手装上设定守门员：不乱编、不串台、不偷改你的正史" width="100%">
</p>

<p align="center">
  <b>AI 可以帮你写，但不能替你做主。</b><br>
  作家助手是一套中文小说创作规则 + MCP 工具：续写、润色去 AI 味、审稿、查设定冲突之前，先把「AI 能改什么、不能碰什么」说清楚，作者始终是最终决策者。
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="License: MIT"></a>
  <a href="CHANGELOG-5.2-GEMINI-OAUTH.md"><img src="https://img.shields.io/badge/version-5.2-brightgreen.svg" alt="Version 5.2"></a>
  <img src="https://img.shields.io/badge/Python-3.8%2B-yellow.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/MCP-server-purple.svg" alt="MCP server">
  <img src="https://img.shields.io/badge/依赖-纯标准库%20·%20免%20pip-orange.svg" alt="纯标准库，免 pip 安装">
</p>

<p align="center">
  <a href="#-你是不是也遇到过这些事">😖 痛点</a> ·
  <a href="#-功能一览每项都能直接开口用">✨ 功能</a> ·
  <a href="#-核心机制设定守门员怎么守门">🛡️ 核心机制</a> ·
  <a href="#-参数细节">📐 参数细节</a> ·
  <a href="#-安装小白分步照着做就行">🔧 安装</a> ·
  <a href="#-android--gemini-oauth-组件52-新增">📱 Android</a> ·
  <a href="#-常见问题">❓ 常见问题</a>
</p>

> **一句话版本**：核心创作规则为 5.1，5.2 增加 Gemini OAuth 与 Android MCP 部署组件。装好之后，你只管像平时一样对 AI 说「续写下一章」「把这段去 AI 味」——守门的事，它自己做。

---

## 😖 你是不是也遇到过这些事

用 AI 写长篇，翻车的方式来来回回就这几种。作家助手就是逐项堵这些洞的：

| 😱 翻车现场 | 🛡️ 作家助手怎么堵 |
|---|---|
| **乱编设定**：主角突然觉醒了从没提过的血脉，还自带一套规则 | 🔴 红区无作者指令或正史依据**必须阻断**，先问你，不许自己发明 |
| **串台**：A 书的人名、境界、世界观跑进 B 书 | 先锁定项目再动笔，废稿隔离、作品隔离，不跨作品混用设定 |
| **偷改正史**：你定稿的情节被 AI 悄悄改了，还说「已保存」 | 正史标签分级；只有真的写入并读回核验后，才准标 `[已核验]` |
| **上帝视角**：配角说出了他根本不可能知道的秘密 | 认知边界：人物只知道他该知道的，谁知道什么，账上有记录 |
| **一股 AI 腔**：「眼神复杂」「气氛紧张」「命运的安排」 | 中文润色去 AI 味规则 + `lint_text.py` 机械扫描双保险 |
| **润色变改写**：让你润个色，它给你加了新人物新情节 | 润色默认只用原稿已有事实，不新增原稿外的人、物、数字和因果 |

---

## ✨ 功能一览：每项都能直接开口用

不用学命令、不用记参数。装好之后，在你的 AI 客户端里像聊天一样说话就行。下面每项都写了它解决什么、怎么用、可以直接抄的示例指令。

### ✍️ 续写章节（L2 标准通道）

- **解决什么**：AI 续写时忘设定、忘人物状态、写完还不告诉你改了什么。
- **怎么用**：它会先读你的设定账和上一章状态，再下笔；正文后面附一份 ≤5 行的「状态更新补丁」，把时空进度、人物状态、谁新知道了什么、新增伏笔列清楚，你点头才保存。
- **示例指令**：

```text
用作家助手续写第 13 章，先读设定账和第 12 章结尾。红区内容先问我，正文后附状态更新补丁。
```

### 🌱 开新书建档（L3 重型通道）

- **解决什么**：新书设定散在脑子里，AI 一上来就乱写，越写越对不上。
- **怎么用**：把你的大纲、设定集、已有章节丢给它，它自动草拟项目身份卡和剧情状态卡（你不用填表），没定的地方标 `[待确认]`，逐项等你拍板。
- **示例指令**：

```text
这是我的新书大纲和前三章。用作家助手 L3 通道建档：先出身份卡和状态卡，缺的设定标待确认，不要自己补。
```

### 🧹 润色去 AI 味（L1 轻量通道）

- **解决什么**：文字一股模板味——情绪贴标签、空洞形容、高频连接词、段尾强行升华。
- **怎么用**：贴一段文字过去，它先给 ≤3 条「核心问题简诊」，再给完整终稿。人物、事件、口吻不变，**不新增情节**。
- **示例指令**：

```text
用作家助手 L1 通道把下面这段去 AI 味，只改表达，不新增原稿没有的事实：
（粘贴你的段落）
```

> 效果长这样（仓库 `skills/novel-writer/examples/L1-deai-example.md` 有完整示例）：
> 原稿「他感到一阵愤怒，眼神复杂地看着她……」→ 终稿「他把茶杯放回桌上，瓷底磕出一声脆响。她没抬头，只用指甲一下下刮着袖口的线头……」

### 🔍 审稿与设定冲突检查

- **解决什么**：写到第 30 章才发现和第 5 章的设定打架，或者人物知道了不该知道的事。
- **怎么用**：让它对照设定账逐项查：串台、来源伪造、红区越权、认知超前、因果断裂、废弃设定复用。**只报告问题，不擅自改正史**，改不改你说了算。
- **示例指令**：

```text
用作家助手审第 28 章：对照设定账查冲突、时间线和人物认知边界，只列问题清单，先不要改原文。
```

### 👥 人物与支线设计

- **解决什么**：新人物一出场就抢主线，支线越写越偏，配角反应不合人设。
- **怎么用**：黄区内容先提案、等你确认再执行；设计时会守住人物性格底线和认知边界，不新造世界规则、不改变既定胜负。
- **示例指令**：

```text
给周管事设计一条支线：不能改变主线胜负，不能让他知道账本被调包。先给两个候选方案，我选了再写。
```

### 📌 状态更新补丁（写完自动记账）

- **解决什么**：长篇写久了，谁受伤了、谁知道了什么、哪条伏笔还没回收，全靠脑子记。
- **怎么用**：每次续写后附 Diff 补丁（时空进度 / 人物状态 / 认知更新 / 伏笔设定 / 废弃隔离），你确认后才写入文件，写入后读回核验。每约 10 章它还会提议做一次状态卡压缩快照，防止上下文膨胀。
- **示例指令**：

```text
把刚才那份状态更新补丁保存到设定账，保存后读回给我核对。
```

### 🎨 文风画像与题材模块

- **解决什么**：AI 写出来不像你的文风，或者仙侠写出都市味、悬疑提前泄底。
- **怎么用**：填一份文风画像（叙事视角、句式、节奏、用词、对话习惯），润色和续写会尽量贴合；内置仙侠 / 都市职场 / 科幻 / 悬疑 / 言情的题材约束模块。文风只管表达，**不能覆盖正史事实**。
- **示例指令**：

```text
按我的文风画像润色这一章，句式和节奏向我前几章靠拢，事实一个字都不要动。
```

### 🧰 MCP 文件工具（装在客户端里的那部分）

- **解决什么**：纯聊天时 AI 读不到你的本地文件，只能靠你粘贴，还容易假装「已保存」。
- **怎么用**：通过 MCP server，AI 能真正盘点、读取你小说文件夹里的文件，机械扫描 AI 腔和废弃词，经你确认后写入并读回校验。所有文件操作被沙箱锁在你指定的小说文件夹内（`NOVEL_WRITER_ROOT`），路径穿越和外链符号链接一律拒绝。
- **示例指令**：

```text
先扫描我的小说文件夹，告诉我有哪些设定文件和章节，再读设定账和最新一章。
```

工具清单和权限见下方[📐 参数细节](#-参数细节)。

---

## 🛡️ 核心机制：设定守门员怎么守门

整套规则就两句话：**先按区域定权限，再按通道定流程强度。** 任务越重，流程越完整；但所有通道最后都过红黄绿区检查。

<p align="center">
  <img src="assets/zones.svg" alt="核心机制图：红黄绿区权限（红区必须阻断、黄区先提案、绿区可直接执行）与 L1 轻量、L2 标准、L3 重型三条通道" width="100%">
</p>

图里是总览，具体边界和例子在[📐 参数细节](#-参数细节)里。图外还有四条守门规则，同样重要：

- 🧠 **认知边界** —— 人物只知道他该知道的。谁在第几章获知了什么，状态补丁里有账；AI 不得把上帝视角塞进角色嘴里。
- 🗑️ **废稿隔离** —— 你否决过的内容立刻打 `[❌废弃禁用]`，只作围栏、严禁换个说法写回来，也不跨作品串台。
- 🏷️ **正史标签** —— `[已确认正史]`、`[已定计划]`、`[候选]`、`[参考素材]`、`[待确认/冲突]`、`[❌废弃禁用]` 分开使用；未来计划严禁写成既成事实，候选提案不许伪造出处。
- ✅ **六维自检** —— 交付前内部查一遍：串台、来源伪造、红区越权、认知超前、因果断裂、否决项复用。有代码环境时还会跑 `lint_text.py` 机械扫描 AI 腔和废弃词。

> 红区之外不许写成干瘪流水账——把「已知结果如何一步步达成」写得有张力，是这套规则的另一半职责。守门不是为了让 AI 不敢写，是为了让它**在该放开的地方放心写**。

---

## 📐 参数细节

机制图讲的是「大概怎么分」，这一节讲「具体怎么判」。拿不准某件事归哪区、走哪条通道时，查这里。

### 🔴🟡🟢 红黄绿区：权限边界表

| 区域 | 管什么 | AI 权限 | 典型例子 | 你要做什么 |
|---|---|---|---|---|
| 🔴 **红区** | 核心规则、升级机制、神器/传承条件、人物生死/立场/身份揭露、决胜底牌、结局转向 | 无作者指令或正史依据**绝对阻断**；只许留白、切视角、写准备过程，或提 1 个最小必要问题 | 主角身世、血脉觉醒规则、关键人物存亡、世界观根基 | 给依据或下指令；想让它提案时，它会以 `[候选]` 给方向供你选 |
| 🟡 **黄区** | 局部阻碍、临场策略、配角反应、已知规则的直接推演、重要但可调整的内容 | 可设计合理波折与战术拉扯，用最小假设；禁止新造世界规则、超纲技能、改变既定胜负 | 新增重要支线、调整关键道具用途、配角临场反应 | 看提案，点头或打回；确认后才执行 |
| 🟢 **绿区** | 不改既定事实的局部表达：感官、环境、动作微操、潜台词、情绪、格式校对 | 可直接执行、表达拉满；禁止改人物性格底线与叙事视角，禁止 AI 套话 | 去 AI 味、标点与格式校对、场景氛围描写 | 基本不用管，交付前它会过六维自检 |

### ⚡🚗🚀 L1 / L2 / L3 通道：流程强度表

| 通道 | 适用任务 | 流程 | 产出 |
|---|---|---|---|
| ⚡ **L1 轻量** | 润色、去 AI 味、校对、局部扩缩写 | 跳过建档与状态更新；锁定原意与人物口吻；只在绿区工作 | 核心问题简诊（≤3 条）+ 完整终稿 |
| 🚗 **L2 标准** | 常规续写、过渡章、人物/支线设计、补丁式修改 | 核对身份卡 + 状态卡 → 严守认知边界 → 绿黄区创作 → 六维自检 | 正文 + ≤5 行状态更新补丁（说「只要正文」可隐藏） |
| 🚀 **L3 重型** | 新书/首次建档、主线高潮、战斗结算、揭秘反转、设定冲突、纠错回滚 | 六步流：锁定项目 → 建关键事件依据卡 → 红区审查 → 高张力创作 → 六维自检 → 输出补丁与待确认项 | 正文/档案 + Diff 补丁 + 待确认清单，红区由你拍板 |

拿不准走哪条时不用你判断：涉及红区、核心事实变更、因果重构或设定冲突自动按 L3；有现成文本只求局部优化按 L1；其余 L2。

### 🏷️ 内容状态标签（只用这 6 个）

| 标签 | 含义 | 红线 |
|---|---|---|
| `[已确认正史]` | 已定稿或作者确认 | 未经你明确修订，持续有效 |
| `[已定计划]` | 未来才发生 | **严禁写成既成事实** |
| `[候选]` | 草稿 / 提案 / 合理推导 | 须标明是推导，不伪造出处 |
| `[参考素材]` | 灵感与考据 | 不自动变成设定 |
| `[待确认/冲突]` | 信息缺口或来源冲突 | 等你裁决，不许自己选边 |
| `[❌废弃禁用]` | 被否决内容 | 只作围栏，**严禁复用** |

操作进度另用 `[待写入]` / `[已写入]` / `[已核验]`，和内容状态分开记：只有真的调用文件工具写入成功才准标 `[已写入]`，重新读回确认无误才准标 `[已核验]`。

### 🧰 MCP 工具表

| 工具 | 干什么 | 读 / 写 |
|---|---|---|
| `get_guide` | 取回技能规则、模板、示例（开始任务前先取 core） | 只读 |
| `list_project_files` | 列出小说文件夹里的文件 | 只读 |
| `scan_project` | 按标题盘点项目文件、识别项目归属与空模板 | 只读 |
| `read_project_file` | 真正读取文件文本（md/txt/yaml/json/csv，可分段） | 只读 |
| `lint_text` | 机械扫描 AI 腔、情绪贴标签、废弃词、句长与句首重复 | 只读 |
| `write_project_file` | 保存补丁/卡片；**必须先经你明确同意**，覆盖前自动备份，写后读回校验 | 写入（需确认） |

另有两个现成入口（prompt）：`novel_writer_start`（启动作家助手）和 `deai_polish`（L1 去 AI 味），在支持 prompt 的客户端里可以直接点选。

### 📦 两种打包方式，怎么选

| 方式 | 适合谁 | 说明 |
|---|---|---|
| **MCP server**（`server/novel_writer_mcp.py`） | Claude Desktop、Cursor、VS Code (Copilot)、Gemini CLI、Codex | 通用方式。Python 3.8+ 纯标准库，**无需 pip 安装任何依赖**；仓库放哪都行，客户端配置里写脚本的绝对路径即可 |
| **Claude plugin**（`.claude-plugin/` + `skills/` + `.mcp.json`） | Claude Code / Cowork | 一键安装，技能与服务器一起加载，不用手写配置路径 |

---

## 🔧 安装：小白分步，照着做就行

全程大约 5 分钟。你只需要准备三样东西：**① Python 3.8 或更高**（免费，系统可能已经有了）、**② 一个支持 MCP 的 AI 客户端**（Claude Code / Cowork、Claude Desktop、Cursor、VS Code (Copilot)、Gemini CLI、Codex，任选你正在用的一个）、**③ 你的小说项目文件夹**（章节和设定账放的地方，没有就新建一个空的）。

下面每一步都写了：**在哪操作 → 做什么 → ✅ 成功标志 → ⚠️ 出错怎么办**。

### 第 0 步：确认 Python 能用

📍 **在哪操作**：电脑的终端（macOS 打开「终端」，Windows 打开 PowerShell）。

⌨️ **做什么**：输入这一行，回车：

```bash
python3 --version
```

✅ **成功标志**：屏幕上出现类似 `Python 3.11.x` 的版本号，且不低于 3.8。

⚠️ **出错怎么办**：Windows 上命令通常叫 `python` 或 `py`，把上面换成 `python --version` 再试；还是报错就去 [python.org](https://www.python.org/downloads/) 下载安装（Windows 安装时记得勾选 **Add Python to PATH**），装完关掉终端重开再试。记住你成功用的那个命令名（`python3` / `python` / `py`），第 3 步配置时要用。

### 第 1 步：下载本仓库

📍 **在哪操作**：终端，或者浏览器（二选一）。

⌨️ **方法 A（推荐，方便以后更新）**：在终端里找个你打算长期放工具的位置，运行：

```bash
git clone https://github.com/Qingquan8335/novel-writer-skill.git
cd novel-writer-skill
```

⌨️ **方法 B（不用 git）**：浏览器打开仓库主页 <https://github.com/Qingquan8335/novel-writer-skill>，点绿色 **Code** 按钮 → **Download ZIP**，解压到一个固定位置（例如 `~/tools/` 或 `D:\tools\`）。解压出的目录名通常是 `novel-writer-skill-main`，可以改名为 `novel-writer-skill`。

✅ **成功标志**：你能打开这个文件夹，里面能看到 `server/`、`configs/`、`skills/` 等子文件夹。

⚠️ **出错怎么办**：`git` 命令不存在就改用方法 B。**重要**：装好后不要再移动或改名这个文件夹，否则客户端会找不到服务器文件。

### 第 2 步：记下两个路径

📍 **在哪操作**：文件管理器 / 访达里看，或者终端里运行 `pwd`。

⌨️ **做什么**：配置时要填两个**绝对路径**（从根目录写起的完整路径），先记下来：

1. **服务器脚本路径** = 第 1 步下载的仓库文件夹 + `/server/novel_writer_mcp.py`
   例：`/Users/you/tools/novel-writer-skill/server/novel_writer_mcp.py`
2. **小说文件夹路径** = 你放章节和设定账的文件夹
   例：`/Users/you/novels/my-book`

✅ **成功标志**：两个路径都写在手边（记事本里就行），且确认文件夹真实存在。

⚠️ **出错怎么办**：不知道绝对路径怎么看——macOS 在访达里右键文件按住 Option 选「拷贝路径」；Windows 在文件资源管理器里 Shift + 右键选「复制文件地址」。Windows 路径填进 JSON 时，把反斜杠 `\` 换成正斜杠 `/` 最省事（例：`D:/tools/novel-writer-skill/server/novel_writer_mcp.py`）。

### 第 3 步：把作家助手加进你的客户端

📍 **在哪操作**：你选的那个 AI 客户端的配置文件里。**只看你用的那一个客户端**，其他五个跳过。

仓库 `configs/` 目录里有每个客户端的现成示例，思路都一样：把示例里的两处 `/ABSOLUTE/PATH/...` 换成第 2 步记下的真实路径。Claude Code / Cowork 用户走插件安装，不用改路径。

<details open>
<summary><b>🟠 Claude Code / Cowork（插件安装，不用改路径）</b></summary>

1. 📍 在终端里进入仓库目录，执行插件安装（或按你的 Claude 客户端的插件安装入口选择本目录）：

```bash
cd novel-writer-skill
claude plugin install
```

2. 📍 启动客户端**之前**，在终端里告诉它你的小说文件夹在哪（换成你的真实路径）：

```bash
# macOS / Linux
export NOVEL_WRITER_ROOT=/path/to/your-novel-folder
```

```powershell
# Windows PowerShell
$env:NOVEL_WRITER_ROOT="D:\path\to\your-novel-folder"
```

✅ **成功标志**：启动后技能与 MCP 服务器一起加载，能在工具列表里看到 `novel-writer`。

⚠️ **出错怎么办**：保持仓库目录结构完整，不要拆散 `.claude-plugin/`、`skills/`、`.mcp.json`——插件靠它们定位技能与服务器。AI 读不到小说文件，多半是 `NOVEL_WRITER_ROOT` 没设或设错了目录。

</details>

<details>
<summary><b>🟠 Claude Desktop</b></summary>

1. 📍 打开配置文件 `claude_desktop_config.json`（macOS 在 `~/Library/Application Support/Claude/`；Windows 在 `%APPDATA%\Claude\`）。没有这个文件就新建一个。
2. 📍 把下面这段合并进去（仓库示例：`configs/claude-desktop.json`），两处路径换成你的：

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

✅ **成功标志**：保存后**完全退出并重启** Claude Desktop（只关窗口不算），工具列表里出现 `novel-writer`。

⚠️ **出错怎么办**：文件里已有其他 `mcpServers` 时，只把 `novel-writer` 这一项并进去，**不要整文件覆盖**。重启后没出现，先查 JSON 语法（多逗号、少括号最常见），再查路径是不是忘了换。

</details>

<details>
<summary><b>🖱️ Cursor</b></summary>

1. 📍 把仓库示例 `configs/cursor-mcp.json` 复制为你小说项目里的 `.cursor/mcp.json`（只对该项目生效），或合并到全局 `~/.cursor/mcp.json`（所有项目生效）。
2. 📍 两处路径换成你的：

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

✅ **成功标志**：Cursor 的 MCP 设置里 `novel-writer` 状态为已启用，工具列表能展开。

⚠️ **出错怎么办**：状态是红的或工具展开为空，检查路径是否真实存在、`command` 是否该换成你第 0 步验证过的命令名（Windows 常用 `python`）。

</details>

<details>
<summary><b>💙 VS Code (Copilot)</b></summary>

1. 📍 把仓库示例 `configs/vscode-mcp.json` 复制为工作区里的 `.vscode/mcp.json`。
2. 📍 两处路径换成你的。**注意**：VS Code 的顶层键是 `servers` 不是 `mcpServers`，且带 `"type": "stdio"`，示例里已写好，不要改键名：

```json
{
  "servers": {
    "novel-writer": {
      "type": "stdio",
      "command": "python3",
      "args": ["/ABSOLUTE/PATH/novel-writer-skill/server/novel_writer_mcp.py"],
      "env": { "NOVEL_WRITER_ROOT": "/ABSOLUTE/PATH/to/your-novel-folder" }
    }
  }
}
```

✅ **成功标志**：VS Code 里能启动 `novel-writer` 服务器，Copilot 的工具列表里能看到它的工具。

⚠️ **出错怎么办**：工具不出现，先确认文件确实放在 `.vscode/mcp.json`、顶层键是 `servers`，再确认路径已换成真实绝对路径。

</details>

<details>
<summary><b>♊ Gemini CLI</b></summary>

1. 📍 打开 `~/.gemini/settings.json`，把仓库示例 `configs/gemini-cli-settings.json` 里的 `mcpServers` 合并进去（与已有设置合并，不要覆盖整个文件）。
2. 📍 两处路径换成你的：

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

✅ **成功标志**：重启 Gemini CLI 后，能看到 `novel-writer` 的工具。

⚠️ **出错怎么办**：先查 settings.json 的 JSON 语法和两处路径；合并时注意别把原有设置弄丢。

</details>

<details>
<summary><b>🤖 Codex</b></summary>

1. 📍 打开 `~/.codex/config.toml`，把下面这段追加到文件末尾（仓库示例：`configs/codex-config.toml`）。
2. 📍 两处路径换成你的。TOML 格式，`env` 写成行内表，路径用双引号包住：

```toml
[mcp_servers.novel-writer]
command = "python3"
args = ["/ABSOLUTE/PATH/novel-writer-skill/server/novel_writer_mcp.py"]
env = { NOVEL_WRITER_ROOT = "/ABSOLUTE/PATH/to/your-novel-folder" }
```

✅ **成功标志**：重启 Codex 后，工具列表里出现 `novel-writer`。

⚠️ **出错怎么办**：启动报错先查 TOML 语法（等号、引号、方括号），再查路径；Windows 上 `command` 可能要改成 `python` 或 `py`。

</details>

### 第 4 步：重启客户端，验证装好了

📍 **在哪操作**：你的 AI 客户端。

⌨️ **做什么**：完全退出客户端再重新打开（Claude Desktop 只关窗口不算退出），然后在工具 / MCP 列表里找 `novel-writer`。

✅ **成功标志**：能看到 `novel-writer` 服务器和它的工具（`get_guide`、`read_project_file`、`lint_text` 等）。

⚠️ **出错怎么办**：看不到就回到第 3 步对一遍：配置文件位置对不对、JSON/TOML 语法有没有错、路径换没换。还想单独验证服务器本身没问题，可以在终端运行下面这行，能打印用法说明就说明 Python 环境和脚本都正常（正式使用时由客户端自动启动它，不用你手动运行）：

```bash
python3 server/novel_writer_mcp.py --help
```

### 第 5 步：说第一句话

📍 **在哪操作**：客户端的聊天框。

⌨️ **做什么**：发一句测试指令：

```text
用作家助手 L2 通道续写下一章，先读设定账，红区内容先问我。
```

✅ **成功标志**：它先去读你的设定文件、确认项目和状态，再开始写（或在红区问题上先停下来问你）——这就说明守门员上岗了 🎉

⚠️ **出错怎么办**：它说读不到文件，多半是 `NOVEL_WRITER_ROOT` 指错了目录——注意它指向的是**你的小说文件夹**，不是本仓库目录。写入被拒绝则是沙箱在正常工作：文件必须放在小说文件夹内。

### 🔄 更新与卸载

- **更新（git clone 装的）**：在仓库目录运行 `git pull`，重启客户端。你的客户端配置不受影响。
- **更新（ZIP 装的）**：重新下载 ZIP，解压覆盖原目录（保持目录名和位置不变，配置里的路径就不用改），重启客户端。
- **更新（Claude plugin）**：更新仓库文件后重新执行插件安装 / 重启客户端。
- **卸载**：从客户端配置里删掉 `novel-writer` 这一项（Claude Code / Cowork 则卸载插件），重启客户端，再删除本地仓库目录。你的小说文件夹不受任何影响。

### 🩹 安装排查速查表

| 症状 | 常见原因 | 处理 |
|---|---|---|
| 客户端里看不到 `novel-writer` 工具 | 配置文件放错位置、JSON 语法错误（多逗号/少括号）、改完没重启 | 对照第 3 步核对文件路径；检查语法；完全退出客户端再打开 |
| 服务器启动失败 / 找不到文件 | `args` 里还是示例的 `/ABSOLUTE/PATH/...`，或仓库目录被移动、改名过 | 换成服务器脚本的真实绝对路径；移动过目录就同步更新配置 |
| 提示找不到 `python3` | Windows 命令名不同，或 Python 没装 / 没进 PATH | `command` 改成 `python` 或 `py`；先在终端验证版本号能输出 |
| AI 读不到我的小说文件 | `NOVEL_WRITER_ROOT` 指错了目录 | 改成小说项目文件夹的绝对路径（不是仓库目录） |
| 写入被拒绝 | 目标文件在小说文件夹之外，或经符号链接跳出沙箱 | 这是沙箱的正常保护；把文件放进小说文件夹内再操作 |
| Windows 路径解析失败 | JSON 里反斜杠没转义 | 路径改用正斜杠 `/`，或把 `\` 写成 `\\` |

---

## 📱 Android / Gemini OAuth 组件（5.2 新增）

想在手机上用？`android/` 提供 Termux 部署：OAuth 2.1 authorization code + PKCE、metadata discovery、DCR、本地授权确认页、refresh token，让 Gemini 网页端 / App 通过 HTTPS MCP 连接手机上的小说文件夹。部署步骤详见 `ANDROID.md` 与 `android/README-ANDROID-QUICKSTART.md`；日常运行、停止重启、日志排查、备份恢复见 [📱 安卓端维护手册（Termux）](docs/安卓端维护手册.md)。

> ⚠️ **风险自负**：该组件会把本地文件夹通过隧道暴露为网络服务。Token 与 OAuth 凭据在安装时本地随机生成，请妥善保管、只用 HTTPS、不要把凭据发给任何人。部署前请自行审计 `android/install.sh` 与 `server/novel_writer_mcp.py`，作者不对部署后果负责。

---

## ❓ 常见问题

<details>
<summary><b>需要安装第三方依赖吗？</b></summary>

不需要。MCP server 是 Python 3.8+ 纯标准库实现，免 pip 安装。Android 组件另有部署要求，见 `ANDROID.md`。
</details>

<details>
<summary><b>AI 会不会改我的原稿文件？</b></summary>

不会偷偷改。写入工具要求先经你明确同意，覆盖前自动备份，写入后读回核验；文件操作沙箱限定在你的小说文件夹（`NOVEL_WRITER_ROOT`）内，路径穿越与外链符号链接一律拒绝。
</details>

<details>
<summary><b>润色时会新增原稿没有的情节吗？</b></summary>

默认不会。润色只用原稿已有事实，不新增人物经历、物件、数字、地点、关系和因果；涉及黄区或红区时按权限流程先提案或阻断。
</details>

<details>
<summary><b>我没有现成的设定账，能用吗？</b></summary>

能。把大纲、设定集、已有章节放进小说文件夹，让它走 L3 建档：身份卡和状态卡由它自动草拟，你不用填表，没定的地方标 `[待确认]` 等你拍板。文件夹是空的也可以先建一个空的，边写边建账。
</details>

<details>
<summary><b>装好后工具不出现 / 服务器启动失败怎么办？</b></summary>

先看[🩹 安装排查速查表](#-安装排查速查表)：多数情况是配置路径没换成真实绝对路径、JSON 语法错误，或改完配置没有完全重启客户端。
</details>

<details>
<summary><b>Android / Gemini OAuth 组件安全吗？</b></summary>

它会把本地文件夹通过隧道暴露为网络服务，风险自负。凭据在安装时本地随机生成，只用 HTTPS、不要把凭据发给任何人，部署前请自行审计脚本。详见上方 Android 章节的风险提示。
</details>

---

## 📁 目录结构

<details>
<summary><b>展开目录树</b></summary>

```text
novel-writer-skill/
├── assets/                  # README 横幅与机制图
├── skills/novel-writer/     # 核心技能规则、references、模板、示例、辅助脚本
│   ├── SKILL.md
│   ├── references/          # 协议、技法、类型模块、润色去 AI 味、动态阅读
│   ├── assets/              # 人物卡 / 项目索引 / 文风档案模板
│   ├── examples/            # L1 去 AI 味、L2 续写补丁、L3 红区阻断示例
│   └── scripts/             # scan_project.py、lint_text.py
├── server/                  # MCP 服务器（纯标准库）
├── configs/                 # 六个客户端的配置示例
├── android/                 # Android 部署脚本与快速上手
├── docs/                    # 安卓端维护手册（Termux 日常运维）
└── tests/                   # 服务器与 HTTP/OAuth 测试
```

</details>

## 📄 许可证

[MIT](LICENSE) © Qingquan8335（梅狸猫）

---

<p align="center">
  如果这个守门员帮你守住了设定，欢迎点个 ⭐ Star。<br>
  作者主页：<a href="https://qingquan.ccwu.cc">qingquan.ccwu.cc</a> · X：<a href="https://x.com/plumcivetcat">@plumcivetcat</a>
</p>
