# 作家助手 5.1 Android 部署包（Termux）

> 本部署包面向 Android + Termux。无需 Root、无需电脑，但远程 AI 连接仍取决于 AI 客户端支持 MCP 与认证。
> Cloudflare Quick Tunnel 是临时地址，不保证稳定或永久，适合测试，不建议将其当作长期生产服务。

## 1. 准备
1. 从官方渠道安装 Termux：F-Droid 或 Termux GitHub Releases。避免混装不同签名来源的 Termux/插件。
2. 在 Termux 执行：
   ```bash
   pkg update && pkg upgrade -y
   termux-setup-storage
   pkg install bash curl python unzip cloudflared -y
   ```
3. 将本 ZIP 放入手机 Download 文件夹。授予 Termux 存储权限。

## 2. 解压
```bash
# 如果您已经安装过 5.1，先停止旧服务（项目稿件不会被删除）
novel-writer-stop
mkdir -p ~/nw-install-52
unzip ~/storage/downloads/作家助手5.2-Gemini-OAuth-Android.zip -d ~/nw-install-52
cd ~/nw-install-52/novel-writer-plugin/android
bash install.sh
```
如果 ZIP 文件名或解压目录不同，请按实际情况调整路径。

## 3. 启动与停止
安装脚本创建命令：
- `novel-writer-start`：启动 MCP 服务及 Cloudflare Quick Tunnel。
- `novel-writer-status`：查看本地服务/隧道状态。
- `novel-writer-stop`：停止进程。

启动后会显示临时 HTTPS 地址与 Bearer Token。Gemini 兼容 OAuth 服务器支持 OAuth 2.1 授权码 + PKCE、元数据发现和 DCR。首次授权时，浏览器页面会要求输入安装时显示的本地 OAuth 授权确认密码。此密码用于本地同意页，不是 MCP Token。

远程 MCP URL 通常为：
`https://<临时域名>/mcp`

## 4. 连接 Gemini App

在 Gemini 网页端 Connected Apps / MCP 连接器中填写 HTTPS MCP URL（`https://<临时域名>/mcp`），先让 Gemini 使用 OAuth discovery + DCR 自动配置，不需要将旧 Bearer Token 填入 Client ID/Secret。若页面明确提示需要手动凭据，使用安装时输出的 OAuth Client ID/Client Secret。首次 OAuth 授权浏览器页面需输入本地确认密码。授权完成后，连接器可在 Gemini App 使用。


在客户端支持的连接器设置中，Gemini Connected Apps 可通过 OAuth 发现与动态客户端注册连接。若界面要求手动 Client ID/Secret，则使用安装脚本显示的 OAuth Client ID 和 Client Secret。不要填入旧 Bearer Token。

## 5. 文件
小说项目默认根目录：`~/novel-project`
插件配置与服务器文件：`~/.novel-writer-android`
旧式 Bearer Token：`~/.novel-writer-android/token`（权限设为 600）
OAuth 凭据和本地确认密码：同目录的 `oauth-client-id`、`oauth-client-secret`、`oauth-approval`（权限设为 600）
日志：`~/.novel-writer-android/server.log` 和 `tunnel.log`

## 6. 安全与稳定性
- Quick Tunnel 地址会变动，重启后可能需要重新配置客户端。
- Token 可访问该服务器授权范围内的项目文件；不要截图公开或发送给陌生人。
- 本服务限制在 `NOVEL_WRITER_ROOT` 目录；仍建议只放入愿意交由连接 AI 读取/修改的文件。
- 写入工具要求作者确认参数，自动备份并读回验证。
- Android 可能杀死后台进程；可尝试禁用 Termux 的电池优化、允许后台活动，并保持网络连接。系统设置名称因厂商不同而异。
- 如果服务运行在远程 AI 云端，小说资料会通过该 AI 服务传输；请确认隐私政策和数据处理条件。
- Quick Tunnel 是 Cloudflare 提供的临时隧道方案；长期稳定运行应考虑 Named Tunnel、专属域名及更严格的访问控制。

## 7. 诊断
```bash
novel-writer-status
cat ~/.novel-writer-android/server.log
cat ~/.novel-writer-android/tunnel.log
```

本包是自动化部署辅助，不是 Android 原生应用。首次安装仍需在 Termux 执行命令。
