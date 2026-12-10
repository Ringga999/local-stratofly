"""Stratofly connectors MCP server (stdio, zero-dep). Tools wrap lib.connectors (single source)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from lib import connectors as C

def log(*a):
    print(*a, file=sys.stderr)

TOOLS = [
 {"name": "connector_list", "description": "List connector platforms with auth mode and capabilities (read-only v2).",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "connector_status", "description": "Live status per platform incl endpoint used and last error (honest).",
  "inputSchema": {"type": "object", "properties": {}}},
 {"name": "connector_read", "description": "Read public items from a platform (reddit/hackernews/mastodon/rss/github). Token platforms refuse honestly; no scraping.",
  "inputSchema": {"type": "object", "properties": {"platform": {"type": "string"}, "query": {"type": "string"}, "limit": {"type": "integer"}}, "required": ["platform"]}},
]

def handle(req):
    m = req.get("method"); rid = req.get("id"); params = req.get("params") or {}
    if m == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": params.get("protocolVersion") or "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "stratofly-connectors", "version": "2.0"}}}
    if m in ("notifications/initialized", "initialized"):
        return None
    if m == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if m == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if m == "tools/call":
        name = params.get("name") or ""; args = params.get("arguments") or {}
        try:
            if name == "connector_list":
                text = json.dumps([{"id": k, "auth": v["auth"], "capabilities": v["caps"]} for k, v in C.REG.items()], ensure_ascii=False)
            elif name == "connector_status":
                text = json.dumps(C.status(), ensure_ascii=False)
            elif name == "connector_read":
                text = json.dumps(C.read(args.get("platform", ""), args.get("query"), int(args.get("limit", 5))), ensure_ascii=False)
            else:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "unknown tool: " + name}}
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": text}], "isError": False}}
        except Exception as e:
            log("tools/call error:", e)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"ok": False, "error": str(e)})}], "isError": True}}
    if rid is None:
        return None
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "method not found: %s" % m}}

def main():
    log("stratofly-connectors MCP stdio ready")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        resp = handle(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
