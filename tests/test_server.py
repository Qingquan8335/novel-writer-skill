#!/usr/bin/env python3
"""End-to-end smoke test: spawns the server and speaks JSON-RPC over stdio."""
import json, subprocess, sys, os, tempfile, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SERVER = HERE.parent / "server" / "novel_writer_mcp.py"
root = pathlib.Path(tempfile.mkdtemp())
(root / "设定.md").write_text("【锚点｜测试书｜项目身份卡】\n- 题材：仙侠\n", encoding="utf-8")
(root / "稿件.txt").write_text("他感到一阵愤怒。与此同时，屋里很安静。他看着她。他看着窗。他看着门。他不禁笑了。不仅如此，他还有玄冰剑。总而言之，这就是命运。他走了。\n", encoding="utf-8")

p = subprocess.Popen([sys.executable, str(SERVER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, text=True, encoding="utf-8",
                     env={**os.environ, "NOVEL_WRITER_ROOT": str(root)})
_id = 0
def rpc(method, params=None, notify=False):
    global _id
    m = {"jsonrpc": "2.0", "method": method}
    if params is not None: m["params"] = params
    if not notify:
        _id += 1; m["id"] = _id
    p.stdin.write(json.dumps(m, ensure_ascii=False) + "\n"); p.stdin.flush()
    if notify: return None
    r = json.loads(p.stdout.readline())
    assert r["id"] == _id, r
    return r
def call(name, **args):
    r = rpc("tools/call", {"name": name, "arguments": args})["result"]
    return r["isError"], r["content"][0]["text"]
ok = lambda c, msg: print(("PASS " if c else "FAIL ") + msg) or (c or sys.exit(1))

r = rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "t", "version": "0"}})
ok(r["result"]["protocolVersion"] == "2025-06-18" and "instructions" in r["result"], "initialize + version negotiation")
rpc("notifications/initialized", notify=True)
ok(rpc("initialize", {"protocolVersion": "1999-01-01"})["result"]["protocolVersion"] == "2025-06-18", "unknown version falls back")
names = [t["name"] for t in rpc("tools/list")["result"]["tools"]]
ok(set(names) == {"get_guide", "list_project_files", "scan_project", "read_project_file", "lint_text", "write_project_file"}, "tools/list " + str(names))
e, t = call("get_guide", topic="core"); ok(not e and "权限三区" in t, "get_guide core")
e, t = call("get_guide", topic="nope"); ok(e, "get_guide rejects unknown topic")
e, t = call("list_project_files"); ok(not e and "设定.md" in t, "list_project_files")
e, t = call("scan_project"); ok(not e and "测试书" in t, "scan_project finds anchor project")
e, t = call("read_project_file", path="设定.md"); ok(not e and "仙侠" in t, "read_project_file")
e, t = call("read_project_file", path="../etc/passwd"); ok(e and "超出" in t, "path traversal rejected")
e, t = call("read_project_file", path="/etc/passwd"); ok(e, "absolute path rejected")
e, t = call("lint_text", path="稿件.txt", ban_words=["玄冰剑"]); ok(not e and "玄冰剑" in t and "与此同时" in t, "lint_text hits AI phrases + ban word")
e, t = call("lint_text", text="他感到一阵愤怒。"); ok(not e and "AI腔命中" in t, "lint_text inline text")
e, t = call("write_project_file", path="状态卡.md", content="x", author_confirmed=False); ok(e and "同意" in t, "write refused without confirmation")
e, t = call("write_project_file", path="状态卡.md", content="第一版\n", author_confirmed=True); ok(not e and "已核验" in t, "write + readback verify")
e, t = call("write_project_file", path="状态卡.md", content="第二版\n", author_confirmed=True); ok(e, "create_only refuses overwrite")
e, t = call("write_project_file", path="状态卡.md", content="第二版\n", mode="overwrite", author_confirmed=True)
ok(not e and (root / "状态卡.md").read_text(encoding="utf-8") == "第二版\n" and any((root / ".novel-writer-backups").iterdir()), "overwrite creates backup")
e, t = call("write_project_file", path="evil.py", content="x", author_confirmed=True); ok(e, "non-text extension refused")
e, t = call("write_project_file", path="../out.md", content="x", author_confirmed=True); ok(e, "write outside root refused")
ok("novel_writer_start" in str(rpc("prompts/list")["result"]), "prompts/list")
pr = rpc("prompts/get", {"name": "deai_polish", "arguments": {"text": "他感到一阵愤怒。"}})["result"]
ok("去 AI 味" in pr["messages"][0]["content"]["text"], "prompts/get deai_polish")
rs = rpc("resources/list")["result"]["resources"]; ok(len(rs) == 12, "resources/list 12")
ok("红区" in rpc("resources/read", {"uri": rs[0]["uri"]})["result"]["contents"][0]["text"], "resources/read")
ok("error" in rpc("bogus/method"), "unknown method -> JSON-RPC error")
p.stdin.close(); p.wait(timeout=5)
print("\nALL TESTS PASSED")
