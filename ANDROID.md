# Using novel-writer on Android

Phones can't launch local programs for an AI app, so the stdio plugin can't run there. Two workable paths:

## Path 1 — No server (easiest, recommended first)
1. On **claude.ai in a browser**: Customize → Skills → upload the skill ZIP (`作家助手5_1_1.skill`, or a ZIP of `skills/novel-writer/`; rename `.skill` → `.zip` if the dialog refuses it). Custom skills need code execution enabled.
2. Open the **Claude Android app** with the same account. Skills are account-level, so it should appear there too (I could not test this on a real phone).
3. Upload your settings / state card to the chat, or keep them in a Claude Project so they persist.
You lose the file tools (auto-save, exact lint); you copy the status patch into your own notes.

## Path 2 — Full plugin through a remote connector
Claude's Android app can use **remote** MCP connectors. Anthropic's docs say custom connectors connect **from Anthropic's cloud**, so the server must be reachable on the public internet; you add the connector on the web (claude.ai), and it then appears in the mobile app. Free accounts get one custom connector.

### A. Run the server in HTTP mode somewhere that stays online
```bash
export NOVEL_WRITER_TOKEN="$(python3 -c 'import secrets;print(secrets.token_urlsafe(32))')"   # keep it secret
export NOVEL_WRITER_ROOT=/srv/novel          # your manuscripts live here
python3 server/novel_writer_mcp.py --http --port 8000
```
Or with Docker (data kept in a volume):
```bash
docker build -t novel-writer .
docker run -d -p 8000:8000 -v novel-data:/data -e NOVEL_WRITER_TOKEN=YOUR_TOKEN novel-writer
```
The server refuses to start without a token (≥16 chars).

You need **public HTTPS** in front of it. Options:
- **A small VPS** with Docker + a reverse proxy (Caddy gives automatic HTTPS). Most reliable; costs a few dollars a month.
- **A home PC / Raspberry Pi + Cloudflare Tunnel** (`cloudflared tunnel --url http://localhost:8000` gives a temporary https address; it changes every run unless you set up a named tunnel).
- **Termux on the phone itself** (`pkg install python`, copy this folder, run the command above, plus a tunnel). Possible but fiddly: the phone must stay awake and online. I have not tested this route.
- Free "serverless" hosts usually have a **temporary disk** — your files would vanish on restart. Use a persistent volume.

### B. Add the connector (once, on claude.ai in a browser)
Settings/Customize → Connectors → **Add custom connector**
- URL: `https://YOUR-HOST/mcp`
- Authentication: none / no OAuth
- Request headers (advanced): `Authorization: Bearer YOUR_TOKEN`

### C. Use it on Android
In a chat tap **+** → Connectors → turn on **novel-writer**. Ask: "Read my project files and continue chapter 6."

## Be aware
- Your manuscripts are stored on that server and pass through Anthropic's cloud when Claude calls the tools. Only do this if you accept that.
- Anyone with the token can read/write your novel folder; use a long random token and HTTPS only.
- All file access is confined to `NOVEL_WRITER_ROOT`; writes need your approval, are backed up, and are read back and verified.
- Tested here: the HTTP mode (auth, tools, safety checks; `python3 tests/test_http.py`). Not tested against the real Claude mobile app.
