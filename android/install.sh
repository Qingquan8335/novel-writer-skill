#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
HOME_PROJECT="$HOME/novel-project"
CONFIG="$HOME/.novel-writer-android"
mkdir -p "$HOME_PROJECT" "$CONFIG" "$HOME/.local/bin"
chmod 700 "$CONFIG"
if ! command -v python >/dev/null 2>&1; then pkg install python -y; fi
if ! command -v unzip >/dev/null 2>&1; then pkg install unzip -y; fi
if ! command -v cloudflared >/dev/null 2>&1; then
  echo "正在尝试从 Termux 软件源安装 cloudflared..."
  pkg install cloudflared -y || { echo "cloudflared 安装失败。请运行 pkg update 后重试。"; exit 1; }
fi
TOKEN_FILE="$CONFIG/token"
OAUTH_ID_FILE="$CONFIG/oauth-client-id"
OAUTH_SECRET_FILE="$CONFIG/oauth-client-secret"
OAUTH_APPROVAL_FILE="$CONFIG/oauth-approval"
if [ ! -f "$TOKEN_FILE" ]; then python -c 'import secrets;print(secrets.token_urlsafe(36))' > "$TOKEN_FILE"; fi
if [ ! -f "$OAUTH_ID_FILE" ]; then python -c 'import secrets;print("nw_manual_"+secrets.token_urlsafe(18))' > "$OAUTH_ID_FILE"; fi
if [ ! -f "$OAUTH_SECRET_FILE" ]; then python -c 'import secrets;print(secrets.token_urlsafe(32))' > "$OAUTH_SECRET_FILE"; fi
if [ ! -f "$OAUTH_APPROVAL_FILE" ]; then python -c 'import secrets;print(secrets.token_urlsafe(24))' > "$OAUTH_APPROVAL_FILE"; fi
chmod 600 "$TOKEN_FILE" "$OAUTH_ID_FILE" "$OAUTH_SECRET_FILE" "$OAUTH_APPROVAL_FILE"
cat > "$CONFIG/env" <<ENV
export NOVEL_WRITER_ROOT="$HOME_PROJECT"
export NOVEL_WRITER_TOKEN="$(cat "$TOKEN_FILE")"
export NOVEL_WRITER_OAUTH_CLIENT_ID="$(cat "$OAUTH_ID_FILE")"
export NOVEL_WRITER_OAUTH_CLIENT_SECRET="$(cat "$OAUTH_SECRET_FILE")"
export NOVEL_WRITER_OAUTH_APPROVAL="$(cat "$OAUTH_APPROVAL_FILE")"
ENV
chmod 600 "$CONFIG/env"
if [ -f "$CONFIG/novel_writer_mcp.py" ]; then cp -f "$CONFIG/novel_writer_mcp.py" "$CONFIG/novel_writer_mcp.py.bak"; fi
cp -f "$ROOT_DIR/server/novel_writer_mcp.py" "$CONFIG/novel_writer_mcp.py"
mkdir -p "$CONFIG/skills"
cp -r "$ROOT_DIR/skills/novel-writer" "$CONFIG/skills/"
cat > "$HOME/.local/bin/novel-writer-start" <<'START'
#!/data/data/com.termux/files/usr/bin/bash
set -euo pipefail
CONFIG="$HOME/.novel-writer-android"
source "$CONFIG/env"
mkdir -p "$CONFIG"
if [ -f "$CONFIG/server.pid" ] && kill -0 "$(cat "$CONFIG/server.pid")" 2>/dev/null; then echo "作家助手服务器似乎已运行。"; else
  nohup python "$CONFIG/novel_writer_mcp.py" --http --host 127.0.0.1 --port 8000 > "$CONFIG/server.log" 2>&1 &
  echo $! > "$CONFIG/server.pid"
fi
sleep 2
if ! curl -fsS http://127.0.0.1:8000/healthz >/dev/null; then echo "服务器启动失败，请检查 $CONFIG/server.log"; exit 1; fi
if [ -f "$CONFIG/tunnel.pid" ] && kill -0 "$(cat "$CONFIG/tunnel.pid")" 2>/dev/null; then echo "隧道似乎已运行。"; else
  nohup cloudflared tunnel --url http://127.0.0.1:8000 > "$CONFIG/tunnel.log" 2>&1 &
  echo $! > "$CONFIG/tunnel.pid"
fi
sleep 5
URL=$(grep -oE 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' "$CONFIG/tunnel.log" | tail -n 1 || true)
echo "本地服务器已启动。"
if [ -n "$URL" ]; then echo "临时 HTTPS 地址：$URL"; echo "MCP URL：${URL}/mcp"; else echo "隧道地址尚未解析，请稍后查看：$CONFIG/tunnel.log"; fi
echo "Bearer Token：$(cat "$CONFIG/token")"
echo "提醒：Quick Tunnel 地址通常会变化；此 Token 请勿公开。"
START
cat > "$HOME/.local/bin/novel-writer-stop" <<'STOP'
#!/data/data/com.termux/files/usr/bin/bash
CONFIG="$HOME/.novel-writer-android"
for f in tunnel.pid server.pid; do
  if [ -f "$CONFIG/$f" ]; then PID=$(cat "$CONFIG/$f"); kill "$PID" 2>/dev/null || true; rm -f "$CONFIG/$f"; fi
done
echo "已请求停止作家助手及隧道进程。"
STOP
cat > "$HOME/.local/bin/novel-writer-status" <<'STATUS'
#!/data/data/com.termux/files/usr/bin/bash
CONFIG="$HOME/.novel-writer-android"
if curl -fsS http://127.0.0.1:8000/healthz >/dev/null 2>&1; then echo "本地服务器：运行中"; else echo "本地服务器：未运行"; fi
if [ -f "$CONFIG/tunnel.pid" ] && kill -0 "$(cat "$CONFIG/tunnel.pid")" 2>/dev/null; then echo "隧道进程：运行中"; else echo "隧道进程：未运行"; fi
[ -f "$CONFIG/tunnel.log" ] && grep -oE 'https://[a-zA-Z0-9.-]+\.trycloudflare\.com' "$CONFIG/tunnel.log" | tail -n 1 || true
STATUS
chmod 700 "$HOME/.local/bin/novel-writer-start" "$HOME/.local/bin/novel-writer-stop" "$HOME/.local/bin/novel-writer-status"
if ! grep -q 'HOME/.local/bin' "$HOME/.bashrc" 2>/dev/null; then echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"; fi
cat <<MSG
安装完成！
项目目录：$HOME_PROJECT
配置/Token：$CONFIG
请重新打开 Termux 或执行：source ~/.bashrc
启动：novel-writer-start
停止：novel-writer-stop
状态：novel-writer-status
MSG
