#!/usr/bin/env python3
"""HTTP-mode test: auth, JSON-RPC over POST /mcp, notifications, safety checks."""
import json, os, subprocess, sys, tempfile, time, pathlib, socket, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "novel_writer_mcp.py"
TOKEN = "t" * 32
OAUTH_ID = "manual_client_abcdefghijkl"
OAUTH_SECRET = "manual_secret_abcdefghijklmnopqrstuvwxyz"
APPROVAL = "approval_secret_abcdefghijklmnop"
root = tempfile.mkdtemp()
ENV = {**os.environ, "NOVEL_WRITER_ROOT": root, "NOVEL_WRITER_TOKEN": TOKEN, "NOVEL_WRITER_OAUTH_CLIENT_ID": OAUTH_ID, "NOVEL_WRITER_OAUTH_CLIENT_SECRET": OAUTH_SECRET, "NOVEL_WRITER_OAUTH_APPROVAL": APPROVAL}
s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
ok = lambda c, m: print(("PASS " if c else "FAIL ") + m) or (c or sys.exit(1))

# refuses to start without token
r = subprocess.run([sys.executable, str(SERVER), "--http", "--port", str(port)], capture_output=True, text=True,
                   env={**os.environ, "NOVEL_WRITER_ROOT": root, "NOVEL_WRITER_TOKEN": "", "NOVEL_WRITER_OAUTH_CLIENT_ID": "", "NOVEL_WRITER_OAUTH_CLIENT_SECRET": "", "NOVEL_WRITER_OAUTH_APPROVAL": ""}, timeout=10)
ok(r.returncode != 0 and "NOVEL_WRITER_TOKEN" in (r.stderr + r.stdout), "refuses to start without token")

p = subprocess.Popen([sys.executable, str(SERVER), "--http", "--host", "127.0.0.1", "--port", str(port)],
                     env=ENV,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
base = "http://127.0.0.1:%d" % port
def req(path, body=None, token=TOKEN, method=None):
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if token: h["Authorization"] = "Bearer " + token
    rq = urllib.request.Request(base + path, data=None if body is None else json.dumps(body, ensure_ascii=False).encode(), headers=h, method=method)
    try:
        with urllib.request.urlopen(rq, timeout=10) as r:
            raw = r.read(); return r.status, (json.loads(raw) if raw and raw[:1] in b"{[" else raw)
    except urllib.error.HTTPError as e:
        return e.code, e.read()
try:
    for _ in range(50):
        try: urllib.request.urlopen(base + "/healthz", timeout=1); break
        except Exception: time.sleep(0.1)
    ok(req("/healthz")[0] == 200, "healthz")
    ok(req("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "ping"}, token=None)[0] == 401, "no token -> 401")
    ok(req("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "ping"}, token="wrong" * 8)[0] == 401, "wrong token -> 401")
    ok(req("/mcp", method="GET")[0] == 405, "GET /mcp -> 405")
    c, r = req("/mcp", {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}})
    ok(c == 200 and r["result"]["serverInfo"]["name"] == "novel-writer", "initialize")
    ok(req("/mcp", {"jsonrpc": "2.0", "method": "notifications/initialized"})[0] == 202, "notification -> 202")
    c, r = req("/mcp", {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    ok(len(r["result"]["tools"]) == 6, "tools/list")
    call = lambda i, n, a: req("/mcp", {"jsonrpc": "2.0", "id": i, "method": "tools/call", "params": {"name": n, "arguments": a}})[1]["result"]
    r = call(3, "write_project_file", {"path": "状态卡.md", "content": "手机写入\n", "author_confirmed": True})
    ok(not r["isError"] and "已核验" in r["content"][0]["text"], "write over HTTP + verify")
    ok((pathlib.Path(root) / "状态卡.md").read_text(encoding="utf-8") == "手机写入\n", "file really on server disk")
    r = call(4, "read_project_file", {"path": "状态卡.md"}); ok("手机写入" in r["content"][0]["text"], "read over HTTP")
    r = call(5, "read_project_file", {"path": "../../etc/passwd"}); ok(r["isError"], "traversal refused over HTTP")
    r = call(6, "write_project_file", {"path": "a.md", "content": "x", "author_confirmed": False}); ok(r["isError"], "write needs approval over HTTP")
    c, r = req("/mcp", [{"jsonrpc": "2.0", "id": 7, "method": "ping"}, {"jsonrpc": "2.0", "id": 8, "method": "ping"}])
    ok(c == 200 and isinstance(r, list) and len(r) == 2, "batch")
finally:
    p.terminate(); p.wait(timeout=5)
print("\nHTTP TESTS PASSED")
