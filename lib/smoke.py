# lib/smoke.py - [ENGINE] pre-commit smoke: health, catalog 101, static configs 200, dryrun 400/200, POST cap 413.
import json, sys, urllib.request, urllib.error
B = "http://localhost:8765"
def get(p):
    with urllib.request.urlopen(B + p, timeout=10) as r: return r.status, r.read()
def post(p, body, raw=False):
    data = body if raw else json.dumps(body).encode()
    req = urllib.request.Request(B + p, data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
fails = []
s, _ = get("/health")
if s != 200: fails.append(("health", s))
s, b = get("/api/roles"); j = json.loads(b); names = j.get("roles", [])
if len(names) != 101: fails.append(("roles!=101", len(names)))
bad = [x for x in names if get("/static/roles/" + x.lower() + ".js")[0] != 200]
if bad: fails.append(("static404", bad))
s, _ = post("/api/growth/dryrun", {"quota": 9999})
if s != 400: fails.append(("quota400", s))
s, _ = post("/api/growth/dryrun", {"quota": 1, "list": [{"handle": "a", "followers": 1, "following": 1, "mutual": 0, "active_days": 1, "visibility": "public"}]})
if s != 200: fails.append(("dryrun200", s))
s, _ = post("/api/ask", b"x" * 9000, raw=True)
if s != 413: fails.append(("cap413", s))
if fails: print("SMOKE FAIL:", fails); sys.exit(1)
print("SMOKE PASS: health, catalog 101, static x%d, quota400, dryrun200, cap413" % len(names))
