# 作家助手服务器 5.2 Gemini OAuth 兼容改造

- Android Termux 服务器新增 OAuth 2.1 authorization code flow + PKCE S256。
- 新增 OAuth authorization server metadata 与 protected resource metadata。
- 新增 Dynamic Client Registration endpoint。
- 新增 refresh token 与 access token；授权页面使用安装生成的本地授权确认密码。
- 保留原静态 Bearer Token 作为兼容性/本地测试方式。
- Gemini OAuth manual client redirect URI 采用 Google OAuth redirect allowlist；DCR client 使用注册时的 redirect URI 精确匹配。
- OAuth token/grant 目前仅存在服务器进程内存，服务器重启后需重新授权；Cloudflare Quick Tunnel 地址变化也会影响客户端重新连接。
- OAuth server implementation is an experimental single-user deployment, not a formally audited OAuth provider.
