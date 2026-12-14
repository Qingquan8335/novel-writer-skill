#!/usr/bin/env python3
"""novel-writer MCP server — stdio transport, Python standard library only.

Modes:
  python novel_writer_mcp.py                      stdio (desktop / CLI / IDE clients)
  python novel_writer_mcp.py --http [--port N]    HTTP at /mcp (remote connectors, e.g. Claude on Android)

Environment:
  NOVEL_WRITER_ROOT   folder holding the author's project files (default: current directory).
                      All file tools are sandboxed inside it.
  NOVEL_WRITER_TOKEN  REQUIRED in --http mode: clients must send  Authorization: Bearer <token>
  PORT                default port for --http (default 8000)
"""
import sys, os, json, subprocess, tempfile, hashlib, datetime, argparse, hmac, threading
from pathlib import Path

SERVER_INFO = {"name": "novel-writer", "version": "1.1.0"}
SUPPORTED = ["2025-06-18", "2025-03-26", "2024-11-05"]
HERE = Path(__file__).resolve().parent
SKILL = HERE.parent / "skills" / "novel-writer"
ROOT = Path(os.environ.get("NOVEL_WRITER_ROOT") or os.getcwd()).resolve()
READ_EXT = {".md", ".markdown", ".txt", ".yaml", ".yml", ".json", ".csv"}
WRITE_EXT = {".md", ".txt", ".yaml", ".yml"}
MAX_WRITE = 2 * 1024 * 1024
BACKUP_DIR = ".novel-writer-backups"

GUIDES = {
    "core": "SKILL.md",
    "dynamic-reading": "references/dynamic-reading.md",
    "protocol": "references/protocol.md",
    "craft": "references/craft.md",
    "polish-deai": "references/polish-deai.md",
    "genre-modules": "references/genre-modules.md",
    "card-templates": "assets/card-templates.md",
    "project-index-template": "assets/project-index-template.md",
    "style-profile-template": "assets/style-profile-template.md",
    "example-L1-deai": "examples/L1-deai-example.md",
    "example-L2-patch": "examples/L2-continuation-patch-example.md",
    "example-L3-redzone": "examples/L3-redzone-block-example.md",
}
INSTRUCTIONS = (
    "这是中文小说创作助手（设定守门员）。开始任何小说任务前，先调用 get_guide(topic='core') 读取核心规则，"
    "再按需调用其他 topic。读取作者文件用 list_project_files / read_project_file；只有工具实际返回文本才可标 [已读取]。"
    "保存文件必须先获得作者明确同意，且只有 write_project_file 返回读回校验通过才可标 [已写入]/[已核验]。"
)

def log(*a):
    print(*a, file=sys.stderr, flush=True)

def guide_text(topic):
    if topic not in GUIDES:
        raise ValueError("未知 topic：%s。可用：%s" % (topic, ", ".join(GUIDES)))
    return (SKILL / GUIDES[topic]).read_text(encoding="utf-8")

def safe_path(rel):
    p = (ROOT / (rel or ".")).resolve()
    try:
        p.relative_to(ROOT)
    except ValueError:
        raise ValueError("路径超出项目根目录（%s），已拒绝：%s" % (ROOT, rel))
    return p

def run_script(name, args, timeout=60):
    cmd = [sys.executable, str(SKILL / "scripts" / name)] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=timeout)
    out = (r.stdout or "") + (("\n[stderr] " + r.stderr) if r.stderr.strip() else "")
    return out.strip() or "(无输出)", r.returncode

# ---------------- tools ----------------
def t_get_guide(a):
    return guide_text(a.get("topic", "core"))

def t_list_project_files(a):
    base = safe_path(a.get("subdir", ""))
    if not base.is_dir():
        raise ValueError("不是目录：%s" % a.get("subdir", ""))
    rows = []
    for p in sorted(base.rglob("*")):
        rel = p.relative_to(ROOT)
        if any(part.startswith(".") for part in rel.parts) or not p.is_file():
            continue
        rows.append("%s  (%d B)" % (rel.as_posix(), p.stat().st_size))
        if len(rows) >= 300:
            rows.append("…（仅列出前 300 个）")
            break
    return "项目根目录：%s\n" % ROOT + ("\n".join(rows) or "(空)")

def t_scan_project(a):
    d = safe_path(a.get("subdir", ""))
    if not d.is_dir():
        raise ValueError("不是目录")
    out, _ = run_script("scan_project.py", [str(d)])
    return out

def t_read_project_file(a):
    p = safe_path(a["path"])
    if not p.is_file():
        raise ValueError("文件不存在：%s" % a["path"])
    if p.suffix.lower() not in READ_EXT:
        raise ValueError("暂不读取该格式（%s）；支持：%s" % (p.suffix, ", ".join(sorted(READ_EXT))))
    text = p.read_text(encoding="utf-8-sig", errors="replace")
    off = max(int(a.get("offset", 0)), 0)
    lim = min(max(int(a.get("max_chars", 60000)), 1), 200000)
    chunk = text[off:off + lim]
    tail = ""
    if off + lim < len(text):
        tail = "\n\n[已截断：共 %d 字符，本次返回 %d–%d；用 offset=%d 继续读取]" % (len(text), off, off + lim, off + lim)
    return chunk + tail

def t_lint_text(a):
    args, tmp = [], None
    try:
        if a.get("path"):
            args.append(str(safe_path(a["path"])))
        elif a.get("text"):
            tmp = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
            tmp.write(a["text"]); tmp.close()
            args.append(tmp.name)
        else:
            raise ValueError("需要 path 或 text")
        bans = [b for b in a.get("ban_words", []) if str(b).strip()]
        if bans:
            args += ["--ban", ",".join(bans)]
        if a.get("ban_file"):
            args += ["--ban-file", str(safe_path(a["ban_file"]))]
        out, _ = run_script("lint_text.py", args)
        return out
    finally:
        if tmp:
            try: os.unlink(tmp.name)
            except OSError: pass

def t_write_project_file(a):
    if a.get("author_confirmed") is not True:
        raise ValueError("未获作者明确同意（author_confirmed 必须为 true）。请先向作者展示将写入的内容并取得同意。")
    p = safe_path(a["path"])
    if p.suffix.lower() not in WRITE_EXT:
        raise ValueError("仅允许写入 %s" % ", ".join(sorted(WRITE_EXT)))
    content = a["content"]
    data = content.encode("utf-8")
    if len(data) > MAX_WRITE:
        raise ValueError("内容超过 2 MB 上限")
    mode = a.get("mode", "create_only")
    if mode not in ("create_only", "overwrite", "append"):
        raise ValueError("mode 必须是 create_only / overwrite / append")
    backup_note = "无（新文件）"
    if p.exists():
        if mode == "create_only":
            raise ValueError("文件已存在；如需修改请用 mode=overwrite 或 append")
        bdir = ROOT / BACKUP_DIR
        bdir.mkdir(exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        bpath = bdir / ("%s.%s.bak" % (p.name, stamp))
        bpath.write_bytes(p.read_bytes())
        backup_note = bpath.relative_to(ROOT).as_posix()
        if mode == "append":
            data = p.read_bytes() + data
    p.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(p.parent), prefix=".nw-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    back = p.read_bytes()
    ok = hashlib.sha256(back).hexdigest() == hashlib.sha256(data).hexdigest()
    status = "[已写入] [已核验]：读回校验通过" if ok else "[已写入] 但读回校验失败，请勿标 [已核验]"
    return "%s\n路径：%s（%d 字节）\n备份：%s\nsha256：%s" % (
        status, p.relative_to(ROOT).as_posix(), len(back), backup_note, hashlib.sha256(back).hexdigest()[:16])

def S(props, req=()):
    return {"type": "object", "properties": props, "required": list(req)}

TOOLS = {
    "get_guide": (t_get_guide, "取回小说技能的规则/模板/示例。开始任务前先取 topic=core。", S({"topic": {"type": "string", "enum": list(GUIDES), "default": "core"}}), {"readOnlyHint": True}),
    "list_project_files": (t_list_project_files, "列出作者项目根目录下的文件（跳过隐藏文件）。", S({"subdir": {"type": "string"}}), {"readOnlyHint": True}),
    "scan_project": (t_scan_project, "按【锚点】标题盘点项目文件、识别项目归属与空模板。脚本解析不等于已读取。", S({"subdir": {"type": "string"}}), {"readOnlyHint": True}),
    "read_project_file": (t_read_project_file, "读取项目文件文本（支持 md/txt/yaml/json/csv），可分段。", S({"path": {"type": "string"}, "offset": {"type": "integer", "minimum": 0}, "max_chars": {"type": "integer", "maximum": 200000}}, ["path"]), {"readOnlyHint": True}),
    "lint_text": (t_lint_text, "机械扫描稿件：AI 腔、情绪贴标签、废弃词、句长与句首重复。结果仅为线索。", S({"path": {"type": "string"}, "text": {"type": "string"}, "ban_words": {"type": "array", "items": {"type": "string"}}, "ban_file": {"type": "string"}}), {"readOnlyHint": True}),
    "write_project_file": (t_write_project_file, "保存补丁/卡片到项目目录。必须先获作者同意（author_confirmed=true）；覆盖前自动备份；写后读回校验。", S({"path": {"type": "string"}, "content": {"type": "string"}, "mode": {"type": "string", "enum": ["create_only", "overwrite", "append"], "default": "create_only"}, "author_confirmed": {"type": "boolean"}}, ["path", "content", "author_confirmed"]), {"readOnlyHint": False, "destructiveHint": True, "idempotentHint": False}),
}

# ---------------- prompts / resources ----------------
PROMPTS = {
    "novel_writer_start": ("启动作家助手：加载完整规则并开始本轮任务", [{"name": "task", "description": "本轮要做什么（续写/润色/审稿…）", "required": False}]),
    "deai_polish": ("对一段文字做 L1 去 AI 味润色", [{"name": "text", "description": "待润色的段落", "required": True}]),
}

def get_prompt(name, args):
    args = args or {}
    if name == "novel_writer_start":
        body = guide_text("core") + "\n\n---\n本轮任务：" + (args.get("task") or "（请先询问作者要做什么）")
    elif name == "deai_polish":
        body = (guide_text("core") + "\n\n---\n" + guide_text("polish-deai") +
                "\n\n---\n请按 L1 通道对下面这段做去 AI 味润色，输出“核心问题简诊（≤3条）+完整终稿”，不新增情节：\n\n" + args.get("text", ""))
    else:
        raise ValueError("未知 prompt：%s" % name)
    return {"description": PROMPTS[name][0], "messages": [{"role": "user", "content": {"type": "text", "text": body}}]}

# ---------------- JSON-RPC ----------------
def mk(id_, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": id_}
    if error is not None: msg["error"] = error
    else: msg["result"] = result
    return msg

def emit(msg):
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()

_LOCK = threading.Lock()

def handle(m):
    method, id_, p = m.get("method"), m.get("id"), m.get("params") or {}
    if method is None or id_ is None and method.startswith("notifications/"):
        return None
    try:
        if method == "initialize":
            want = p.get("protocolVersion")
            ver = want if want in SUPPORTED else SUPPORTED[0]
            res = {"protocolVersion": ver, "capabilities": {"tools": {}, "prompts": {}, "resources": {}},
                   "serverInfo": SERVER_INFO, "instructions": INSTRUCTIONS}
        elif method == "ping":
            res = {}
        elif method == "tools/list":
            res = {"tools": [{"name": n, "description": d, "inputSchema": s, "annotations": ann} for n, (_, d, s, ann) in TOOLS.items()]}
        elif method == "tools/call":
            name = p.get("name")
            if name not in TOOLS:
                return mk(id_, error={"code": -32602, "message": "未知工具：%s" % name})
            try:
                with _LOCK:
                    text, err = TOOLS[name][0](p.get("arguments") or {}), False
            except Exception as e:
                text, err = "错误：%s" % e, True
            res = {"content": [{"type": "text", "text": text}], "isError": err}
        elif method == "prompts/list":
            res = {"prompts": [{"name": n, "description": d, "arguments": a} for n, (d, a) in PROMPTS.items()]}
        elif method == "prompts/get":
            res = get_prompt(p.get("name"), p.get("arguments"))
        elif method == "resources/list":
            res = {"resources": [{"uri": "novelwriter://guide/" + n, "name": n, "mimeType": "text/markdown", "description": "novel-writer 指南：" + n} for n in GUIDES]}
        elif method == "resources/templates/list":
            res = {"resourceTemplates": []}
        elif method == "resources/read":
            uri = p.get("uri", "")
            res = {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": guide_text(uri.rsplit("/", 1)[-1])}]}
        else:
            if id_ is not None:
                return mk(id_, error={"code": -32601, "message": "Method not found: %s" % method})
            return None
        return mk(id_, res) if id_ is not None else None
    except Exception as e:
        log("handler error:", repr(e))
        return mk(id_, error={"code": -32603, "message": str(e)}) if id_ is not None else None

def run_stdio():
    for stream in (sys.stdin, sys.stdout):
        try: stream.reconfigure(encoding="utf-8")
        except Exception: pass
    log("novel-writer MCP (stdio) ready; root=%s" % ROOT)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            emit(mk(None, error={"code": -32700, "message": "Parse error"})); continue
        for m in (msg if isinstance(msg, list) else [msg]):
            r = handle(m)
            if r is not None:
                emit(r)

MAX_BODY = 4 * 1024 * 1024

def run_http(host, port):
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
    from urllib.parse import urlparse, parse_qs, urlencode
    import secrets, time, base64, re, html
    token = os.environ.get("NOVEL_WRITER_TOKEN", "")
    oauth_client_id = os.environ.get("NOVEL_WRITER_OAUTH_CLIENT_ID", "")
    oauth_client_secret = os.environ.get("NOVEL_WRITER_OAUTH_CLIENT_SECRET", "")
    oauth_approval = os.environ.get("NOVEL_WRITER_OAUTH_APPROVAL", "")
    issuer = os.environ.get("NOVEL_WRITER_OAUTH_ISSUER", "")
    if len(token) < 16 or len(oauth_client_id) < 12 or len(oauth_client_secret) < 24 or len(oauth_approval) < 16:
        sys.exit("拒绝启动：缺少有效 NOVEL_WRITER_TOKEN 或 OAuth 配置（安装脚本应生成 OAuth client 与授权确认密码）。")
    # OAuth credential state is intentionally in-memory; restart invalidates grants.
    clients = {oauth_client_id: {"secret": oauth_client_secret, "redirect_uris": [], "name": "Gemini manual client"}}
    codes, access_tokens, refresh_tokens = {}, {}, {}
    def url_for(path, origin=None): return (origin or issuer).rstrip("/") + path
    def cleanup():
        now=time.time()
        for store in (codes, access_tokens, refresh_tokens):
            for k,v in list(store.items()):
                if v.get("exp",0)<now: store.pop(k,None)
    class H(BaseHTTPRequestHandler):
        server_version = "novel-writer-mcp/5.2"
        def log_message(self, fmt, *a): log("http:", fmt % a)
        def _send(self, code, body=b"", ctype="application/json; charset=utf-8", extra=None):
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k,v in (extra or {}).items(): self.send_header(k,v)
            self.end_headers()
            if body: self.wfile.write(body)
        def _json(self, code, obj, extra=None): self._send(code,json.dumps(obj).encode(),extra=extra)
        def _origin(self):
            configured=issuer.strip()
            if configured: return configured.rstrip("/")
            host=self.headers.get("Host", "127.0.0.1:%d"%port)
            # Cloudflare tunnel and other HTTPS proxies set Host but not trusted forwarding headers.
            return "https://"+host
        def _form(self):
            n=min(int(self.headers.get("Content-Length") or 0),65536)
            return parse_qs(self.rfile.read(n).decode("utf-8",errors="replace"))
        def _authed(self):
            got=self.headers.get("Authorization","")
            if token and hmac.compare_digest(got.encode(),("Bearer "+token).encode()): return True
            if got.startswith("Bearer "):
                val=got[7:]; cleanup()
                return val in access_tokens and access_tokens[val].get("exp",0)>time.time()
            return False
        def do_GET(self):
            path=urlparse(self.path).path
            if path=="/healthz": return self._send(200,b"ok","text/plain")
            origin=self._origin()
            if path in ("/.well-known/oauth-authorization-server", "/.well-known/openid-configuration"):
                return self._json(200,{"issuer":origin,"authorization_endpoint":url_for("/oauth/authorize",origin),"token_endpoint":url_for("/oauth/token",origin),"registration_endpoint":url_for("/oauth/register",origin),"response_types_supported":["code"],"grant_types_supported":["authorization_code","refresh_token"],"code_challenge_methods_supported":["S256"],"token_endpoint_auth_methods_supported":["client_secret_post"],"scopes_supported":["mcp"]})
            if path in ("/.well-known/oauth-protected-resource", "/mcp/.well-known/oauth-protected-resource", "/.well-known/oauth-protected-resource/mcp"):
                return self._json(200,{"resource":url_for("/mcp",origin),"authorization_servers":[origin],"scopes_supported":["mcp"],"bearer_methods_supported":["header"]})
            if path=="/oauth/authorize":
                q=parse_qs(urlparse(self.path).query)
                required=["client_id","redirect_uri","response_type","state","code_challenge","code_challenge_method"]
                if any(not q.get(k) for k in required) or q.get("response_type",[""])[0]!="code" or q.get("code_challenge_method",[""])[0]!="S256": return self._send(400,b"Invalid OAuth request","text/plain")
                cid=q["client_id"][0]; redirect=q["redirect_uri"][0]
                if cid not in clients: return self._send(400,b"Unknown client","text/plain")
                if clients[cid]["redirect_uris"] and redirect not in clients[cid]["redirect_uris"]: return self._send(400,b"Redirect URI mismatch","text/plain")
                if not clients[cid]["redirect_uris"]:
                    approved_google_redirects=("https://oauth-redirect.googleusercontent.com/r/", "https://oauth-redirect-sandbox.googleusercontent.com/r/", "https://oauth-redirect-test.googleusercontent.com/r/", "https://oauth-redirect.googleusercontent.com/a/", "https://oauth-redirect-sandbox.googleusercontent.com/a/", "https://oauth-redirect-test.googleusercontent.com/a/")
                    if not any(redirect.startswith(x) for x in approved_google_redirects): return self._send(400,b"Redirect URI not allowlisted","text/plain")
                if not redirect.startswith("https://") and not redirect.startswith("http://127.0.0.1") and not redirect.startswith("http://localhost"): return self._send(400,b"Unsafe redirect URI","text/plain")
                hidden={k:q[k][0] for k in required}
                for k in ("scope","resource"): hidden[k]=q.get(k,[""])[0]
                fields="".join('<input type="hidden" name="%s" value="%s">'%(html.escape(k),html.escape(v)) for k,v in hidden.items())
                page=('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>作家助手 OAuth 授权</title>'
                '<body style="font:18px sans-serif;max-width:600px;margin:2em auto;padding:1em"><h2>作家助手 5.2 授权确认</h2><p>您正在允许 Gemini 访问此 Termux 服务器上的小说项目文件和写入工具。</p><p>请输入 Termux 安装时显示的本地授权确认密码。此密码不会发送给 Gemini。</p>'
                '<form method=post action=/oauth/approve>'+fields+'<label>本地确认密码</label><input name=approval type=password required style="display:block;width:100%;padding:12px;margin:12px 0"><button name=decision value=approve style="padding:12px">同意授权</button><button name=decision value=deny style="padding:12px" formaction=/oauth/deny>拒绝</button></form></body>')
                return self._send(200,page.encode(),"text/html; charset=utf-8")
            if path=="/oauth/approve": return self._send(405,b"POST required","text/plain",{"Allow":"POST"})
            if path=="/mcp": return self._send(405,b"POST required","text/plain",{"Allow":"POST"})
            self._send(404,b"not found","text/plain")
        def do_POST(self):
            path=urlparse(self.path).path
            if path=="/oauth/register":
                try: body=json.loads(self._read_body().decode())
                except Exception: return self._json(400,{"error":"invalid_request"})
                redirects=body.get("redirect_uris") or []
                if not redirects or not all(isinstance(x,str) and (x.startswith("https://") or x.startswith("http://localhost") or x.startswith("http://127.0.0.1")) for x in redirects): return self._json(400,{"error":"invalid_redirect_uri"})
                cid="nw_"+secrets.token_urlsafe(18); secret=secrets.token_urlsafe(32)
                clients[cid]={"secret":secret,"redirect_uris":redirects,"name":str(body.get("client_name","Gemini MCP client"))[:120]}
                return self._json(201,{"client_id":cid,"client_secret":secret,"client_id_issued_at":int(time.time()),"client_secret_expires_at":0,"redirect_uris":redirects,"token_endpoint_auth_method":"client_secret_post"})
            if path=="/oauth/approve" or path=="/oauth/deny":
                f=self._form(); q={k:v[0] for k,v in f.items() if v}
                cid=q.get("client_id"); redirect=q.get("redirect_uri"); state=q.get("state")
                if path=="/oauth/deny" or q.get("decision")=="deny": return self._send(403,b"Authorization denied","text/plain")
                if not hmac.compare_digest(q.get("approval","").encode(),oauth_approval.encode()): return self._send(403,b"Incorrect local approval password","text/plain")
                if cid not in clients or not redirect or not state: return self._send(400,b"Invalid request","text/plain")
                if clients[cid]["redirect_uris"] and redirect not in clients[cid]["redirect_uris"]: return self._send(400,b"Redirect URI mismatch","text/plain")
                verifier=q.get("code_challenge",""); code=secrets.token_urlsafe(32); codes[code]={"exp":time.time()+300,"client_id":cid,"redirect_uri":redirect,"challenge":verifier,"scope":q.get("scope","mcp"),"resource":q.get("resource","")}
                return self._send(302,b"",extra={"Location":redirect+("&" if "?" in redirect else "?")+urlencode({"code":code,"state":state})})
            if path=="/oauth/token":
                f=self._form(); q={k:v[0] for k,v in f.items() if v}; cleanup()
                cid=q.get("client_id",""); c=clients.get(cid)
                if not c or not hmac.compare_digest(q.get("client_secret","").encode(),c["secret"].encode()): return self._json(401,{"error":"invalid_client"})
                if q.get("grant_type")=="authorization_code":
                    code=q.get("code",""); entry=codes.pop(code,None)
                    if not entry or entry["exp"]<time.time() or entry["client_id"]!=cid or entry["redirect_uri"]!=q.get("redirect_uri"): return self._json(400,{"error":"invalid_grant"})
                    verifier=q.get("code_verifier",""); digest=base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
                    if not hmac.compare_digest(digest,entry["challenge"]): return self._json(400,{"error":"invalid_grant"})
                    at=secrets.token_urlsafe(32); rt=secrets.token_urlsafe(40)
                    access_tokens[at]={"exp":time.time()+3600,"client_id":cid}; refresh_tokens[rt]={"exp":time.time()+30*86400,"client_id":cid}
                    return self._json(200,{"access_token":at,"token_type":"Bearer","expires_in":3600,"refresh_token":rt,"scope":entry.get("scope","mcp")})
                if q.get("grant_type")=="refresh_token":
                    rt=q.get("refresh_token",""); ent=refresh_tokens.get(rt)
                    if not ent or ent["exp"]<time.time() or ent["client_id"]!=cid: return self._json(400,{"error":"invalid_grant"})
                    at=secrets.token_urlsafe(32); access_tokens[at]={"exp":time.time()+3600,"client_id":cid}
                    return self._json(200,{"access_token":at,"token_type":"Bearer","expires_in":3600,"refresh_token":rt,"scope":"mcp"})
                return self._json(400,{"error":"unsupported_grant_type"})
            if path!="/mcp": return self._send(404,b"not found","text/plain")
            if not self._authed(): return self._json(401,{"error":"unauthorized"},{"WWW-Authenticate":"Bearer resource_metadata="+url_for("/.well-known/oauth-protected-resource",self._origin())})
            try: msg=json.loads(self._read_body().decode("utf-8"))
            except Exception: return self._send(400,json.dumps(mk(None,error={"code":-32700,"message":"Parse error"})).encode())
            batch=isinstance(msg,list); out=[r for r in (handle(m) for m in (msg if batch else [msg])) if r is not None]
            if not out: return self._send(202)
            self._send(200,json.dumps(out if batch else out[0],ensure_ascii=False).encode("utf-8"))
        def _read_body(self):
            n=int(self.headers.get("Content-Length") or 0)
            if n>MAX_BODY: raise ValueError("too large")
            return self.rfile.read(n)
        def do_DELETE(self): self._send(405,b"method not allowed","text/plain")
    srv=ThreadingHTTPServer((host,port),H)
    log("novel-writer MCP OAuth HTTP server listening on %s:%d/mcp; root=%s"%(host,port,ROOT))
    try: srv.serve_forever()
    except KeyboardInterrupt: pass

def main():
    ap = argparse.ArgumentParser(description="novel-writer MCP server")
    ap.add_argument("--http", action="store_true", help="serve over HTTP at /mcp instead of stdio")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    a = ap.parse_args()
    run_http(a.host, a.port) if a.http else run_stdio()

if __name__ == "__main__":
    main()
