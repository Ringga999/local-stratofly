import subprocess, sys, json, pathlib
root = pathlib.Path(__file__).resolve().parent
p = subprocess.Popen([sys.executable, str(root/"lib"/"mcp_server.py")],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
def send(o):
    p.stdin.write(json.dumps(o)+"\n"); p.stdin.flush()
def recv():
    line = p.stdout.readline()
    if not line: raise RuntimeError("server closed / no response")
    return json.loads(line)
send({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"probe","version":"1"}}})
ini = recv(); assert ini["result"]["serverInfo"]["name"] == "stratofly-connectors", ini
print("INIT ok:", ini["result"]["protocolVersion"])
send({"jsonrpc":"2.0","method":"notifications/initialized"})
send({"jsonrpc":"2.0","id":2,"method":"tools/list"})
tl = recv(); names = [t["name"] for t in tl["result"]["tools"]]
print("TOOLS:", names); assert names == ["connector_list","connector_status","connector_read"], names
send({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"connector_read","arguments":{"platform":"hackernews","limit":2}}})
rc = recv(); pay = json.loads(rc["result"]["content"][0]["text"])
print("READ via MCP ok:", pay.get("ok"), "| items:", len(pay.get("items", [])))
assert pay.get("ok") and len(pay.get("items", [])) >= 1
send({"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"connector_read","arguments":{"platform":"x"}}})
rx = recv(); px = json.loads(rx["result"]["content"][0]["text"])
print("REFUSE via MCP:", not px.get("ok"), "|", px.get("error", "")[:60])
assert not px.get("ok")
send({"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"connector_status","arguments":{}}})
rs = recv(); st = json.loads(rs["result"]["content"][0]["text"])
print("STATUS via MCP:", [(s["id"], s["live_read"]) for s in st])
p.terminate()
print("MCP-TEST PASS")
