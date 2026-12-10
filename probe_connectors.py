import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from lib import connectors as C
core = ["hackernews", "mastodon", "rss", "github"]
fails = 0
r = C.read("reddit", None, 3)
if r.get("ok"):
    print("LIVE reddit | endpoint:", r.get("endpoint"), "| items:", len(r["items"]))
else:
    print("WARN reddit |", r.get("error"))
for p in core:
    r = C.read(p, None, 3)
    if r.get("ok"):
        print("LIVE", p, "| endpoint:", r.get("endpoint"), "| items:", len(r["items"]))
        for it in r["items"][:2]: print("   -", (it.get("title") or "")[:90])
    else:
        fails += 1; print("FAIL", p, "|", r.get("error"))
g2 = C.read("github", "upstash/context7", 2)
print("GITHUB-PARSE-PROOF:", "ok items=%d" % len(g2.get("items", [])) if g2.get("ok") else g2.get("error"))
for p in ["telegram", "instagram", "x", "linkedin"]:
    r = C.read(p, None, 3)
    print("REFUSE" if not r.get("ok") else "UNEXPECTED-LIVE", p, "|", r.get("error"))
print("PROBE", "PASS" if fails == 0 else "FAIL(%d)" % fails)
sys.exit(0 if fails == 0 else 1)
