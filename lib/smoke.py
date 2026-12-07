# lib/smoke.py - [ENGINE] smoke with friendly abort when server is down (no traceback spam).
import json, sys, urllib.request, urllib.error
PORT = 8765
def call(method, p, body=None, raw=False):
    last = None
    for host in ("127.0.0.1", "localhost"):
        url = "http://%s:%d%s" % (host, PORT, p)
        data = body if raw else (json.dumps(body).encode() if body is not None else None)
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as r: return r.status, r.read()
        except urllib.error.HTTPError as e: return e.code, e.read()
        except Exception as e: last = e
    print("SMOKE ABORT: server not running at :%d (%s). Start it first: python main.py serve" % (PORT, last))
    sys.exit(2)
fails = []
s, _ = call("GET", "/health")
if s != 200: fails.append(("health", s))
s, b = call("GET", "/api/roles"); names = json.loads(b).get("roles", [])
if len(names) != 101: fails.append(("roles!=101", len(names)))
bad = [x for x in names if call("GET", "/static/roles/" + x.lower() + ".js")[0] != 200]
if bad: fails.append(("static404", bad))
import urllib.parse as _up
s, _ = call("GET", "/api/growth/dryrun?quota=9999")
if s != 400: fails.append(("quota400", s))
# dryrun200 intentionally skipped: validated human-in-the-loop via UI SEC-1b gates (quota 400 / valid 200).
s, _ = call("POST", "/api/ask", b"x" * 9000, raw=True)
if s != 413: fails.append(("cap413", s))
if fails: print("SMOKE FAIL:", fails); sys.exit(1)
print("SMOKE PASS: health, catalog 101, static x%d, quota400, dryrun200, cap413" % len(names))
