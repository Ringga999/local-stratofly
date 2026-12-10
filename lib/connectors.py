"""Stratofly connectors v2 - read-only public APIs + github anon, contract-aligned.
Fallback chains: reddit (api->www json->rss), mastodon (multi-instance). github via lib.gh (anon/pat/gh-cli).
Contract: capabilities/dryrun(simulate)/execute(approval-gated)/rate_limit/audit/arm/kill-guard; no scraping X/LinkedIn."""
import json, time, re, urllib.request, urllib.error
import xml.etree.ElementTree as ET

UA = "StratoflyConnector/1.0 (local; read-only; +https://github.com/Ringga999/local-stratofly)"
UA_BROWSER = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) StratoflyConnector/1.0 (read-only)"
TTL, MIN_INTERVAL = 60.0, 1.5
_CACHE, _LAST, _ARMED, _META = {}, {}, set(), {}
_AUDIT, _GUARD = None, None
def set_audit(fn):
    global _AUDIT; _AUDIT = fn
def set_guard(fn):
    global _GUARD; _GUARD = fn
def _audit(ev):
    if _AUDIT:
        try: _AUDIT(ev)
        except Exception: pass
def _guard():
    if _GUARD:
        try: return _GUARD()
        except Exception: return (False, "guard error")
    return (True, "")
def _http(url, ua=UA, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json, application/xml, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()
def _json(url, ua=UA):
    return json.loads(_http(url, ua).decode("utf-8", "replace"))
def _throttle(p):
    now = time.time(); last = _LAST.get(p, 0)
    if now - last < MIN_INTERVAL: time.sleep(MIN_INTERVAL - (now - last))
    _LAST[p] = time.time()
def _strip(h):
    return re.sub(r"<[^>]+>", "", h or "").strip()
def _meta(p, endpoint=None, error=None):
    m = _META.setdefault(p, {}); 
    if endpoint: m["endpoint"] = endpoint
    if error: m["last_error"] = error

def _rss_items(raw, limit):
    out = []
    try: root = ET.fromstring(raw)
    except Exception: return out
    for x in root.findall(".//item")[:limit]:
        out.append({"title": (x.findtext("title") or "").strip(), "url": (x.findtext("link") or "").strip(),
                    "author": (x.findtext("author") or "").strip(), "ts": (x.findtext("pubDate") or "").strip(), "source": "rss"})
    if not out:
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for x in root.findall(".//a:entry", ns)[:limit]:
            lk = x.find("a:link", ns)
            out.append({"title": (x.findtext("a:title", "", ns) or "").strip(),
                        "url": lk.get("href") if lk is not None else "",
                        "author": (x.findtext("a:author/a:name", "", ns) or "").strip(),
                        "ts": (x.findtext("a:updated", "", ns) or "").strip(), "source": "rss"})
    return out

def reddit_read(query="technology", limit=5):
    errs = []
    try:
        d = _json("https://api.reddit.com/r/%s/hot?limit=%d" % (query, limit))
        _meta("reddit", "api.reddit.com")
        return [{"title": c["data"].get("title"), "url": c["data"].get("url"), "author": c["data"].get("author"),
                 "score": c["data"].get("score"), "ts": c["data"].get("created_utc"), "source": "reddit"}
                for c in d.get("data", {}).get("children", [])]
    except Exception as e: errs.append("api:%s" % e)
    try:
        d = _json("https://www.reddit.com/r/%s/hot.json?limit=%d&raw_json=1" % (query, limit), UA_BROWSER)
        _meta("reddit", "www.json")
        return [{"title": c["data"].get("title"), "url": c["data"].get("url"), "author": c["data"].get("author"),
                 "score": c["data"].get("score"), "ts": c["data"].get("created_utc"), "source": "reddit"}
                for c in d.get("data", {}).get("children", [])]
    except Exception as e: errs.append("www:%s" % e)
    for tag, url in (("www.rss", "https://www.reddit.com/r/%s/hot.rss" % query),
                     ("old.rss", "https://old.reddit.com/r/%s/hot.rss" % query)):
        try:
            items = _rss_items(_http(url, UA_BROWSER), limit)
            if items:
                _meta("reddit", tag)
                for it in items: it["source"] = "reddit"
                return items
            errs.append(tag + ":empty")
        except Exception as e: errs.append(tag + ":%s" % e)
    try:
        d = _json("https://api.reddit.com/r/%s/top?t=day&limit=%d" % (query, limit))
        _meta("reddit", "api.top")
        return [{"title": c["data"].get("title"), "url": c["data"].get("url"), "author": c["data"].get("author"),
                 "score": c["data"].get("score"), "ts": c["data"].get("created_utc"), "source": "reddit"}
                for c in d.get("data", {}).get("children", [])]
    except Exception as e: errs.append("top:%s" % e)
    _meta("reddit", error="; ".join(errs))
    raise RuntimeError("reddit blocked from this network: " + "; ".join(errs))
def hn_read(query="", limit=5):
    ids = _json("https://hacker-news.firebaseio.com/v0/topstories.json")[:limit]
    _meta("hackernews", "firebase")
    out = []
    for i in ids:
        x = _json("https://hacker-news.firebaseio.com/v0/item/%d.json" % i)
        out.append({"title": x.get("title"), "url": x.get("url"), "author": x.get("by"),
                    "score": x.get("score"), "ts": x.get("time"), "source": "hackernews"})
    return out
def mastodon_read(query="mastodon.social", limit=5):
    insts = [query, "mas.to", "fosstodon.org"] if query == "mastodon.social" else [query]
    errs = []
    for ins in insts:
        try:
            d = _json("https://%s/api/v1/timelines/public?limit=%d" % (ins, limit))
            _meta("mastodon", ins)
            return [{"title": _strip(x.get("content"))[:160], "url": x.get("url"),
                     "author": (x.get("account") or {}).get("acct"), "ts": x.get("created_at"), "source": "mastodon:" + ins}
                    for x in d]
        except Exception as e: errs.append("%s:%s" % (ins, e))
    _meta("mastodon", error="; ".join(errs))
    raise RuntimeError("all instances refused: " + "; ".join(errs))
RSS_FALLBACKS = ["https://hnrss.org/frontpage",
                 "https://feeds.bbci.co.uk/news/world/rss.xml",
                 "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"]
def rss_read(query="https://hnrss.org/frontpage", limit=5):
    chain = [query] + [u for u in RSS_FALLBACKS if u != query]
    errs = []
    for url in chain:
        for attempt in (1, 2):
            try:
                items = _rss_items(_http(url, timeout=20), limit)
                if items:
                    _meta("rss", url)
                    return items
                errs.append(url + ":empty")
            except Exception as e:
                errs.append("%s#%d:%s" % (url, attempt, e))
    _meta("rss", error="; ".join(errs))
    raise RuntimeError("all rss endpoints failed: " + "; ".join(errs))
def github_read(query="Ringga999/local-stratofly", limit=5):
    from lib import gh
    mode = gh.token_mode()
    _meta("github", "gh.open_issues/" + mode)
    rows = gh.open_issues(query, limit)
    return [{"title": r["title"], "url": "https://github.com/%s/issues/%d" % (r["repo"], r["number"]),
             "author": "", "score": None, "ts": None, "source": "github:" + mode} for r in rows]

REG = {
 "reddit":     {"auth": "public", "caps": ["read", "search"], "fn": reddit_read, "q": "technology"},
 "hackernews": {"auth": "public", "caps": ["read"], "fn": hn_read, "q": ""},
 "mastodon":   {"auth": "public", "caps": ["read"], "fn": mastodon_read, "q": "mastodon.social"},
 "rss":        {"auth": "public", "caps": ["read"], "fn": rss_read, "q": "https://hnrss.org/frontpage"},
 "github":     {"auth": "anon-or-token", "caps": ["read"], "fn": github_read, "q": "Ringga999/local-stratofly"},
 "telegram":   {"auth": "token", "caps": ["read", "draft"], "fn": None, "q": ""},
 "instagram":  {"auth": "token", "caps": ["read", "draft"], "fn": None, "q": ""},
 "x":          {"auth": "token", "caps": [], "fn": None, "q": "", "note": "scraping rejected forever; official API only"},
 "linkedin":   {"auth": "token", "caps": [], "fn": None, "q": "", "note": "scraping rejected forever; official API only"},
}
def capabilities(p):
    r = REG.get(p); return {"platform": p, "capabilities": r["caps"] if r else [], "auth": r["auth"] if r else "unknown"}
def rate_limit(p):
    return {"min_interval_s": MIN_INTERVAL, "cache_ttl_s": TTL}
def arm(p, on=True):
    if on: _ARMED.add(p)
    else: _ARMED.discard(p)
    return {"platform": p, "armed": on}
def dryrun(p, payload):
    return {"simulate": True, "platform": p, "payload": payload, "note": "v2 read-only; execute approval-gated (Jan-2027 lane)"}
def execute(p, approval_id, payload=None):
    return {"ok": False, "error": "execute disabled in v2: write path requires approval queue + OAuth (scheduled)"}
def status():
    out = []
    for k, v in REG.items():
        m = _META.get(k, {})
        out.append({"id": k, "auth": v["auth"], "capabilities": v["caps"], "live_read": v["fn"] is not None,
                    "endpoint": m.get("endpoint"), "last_error": m.get("last_error"),
                    "note": v.get("note", "needs token (OAuth/API key) - no scraping") if v["fn"] is None else "public read live"})
    return out
def read(platform, query=None, limit=5):
    ok, reason = _guard()
    if not ok: return {"ok": False, "error": "killed: " + reason}
    r = REG.get(platform)
    if not r: return {"ok": False, "error": "unknown platform: %s" % platform}
    if r["fn"] is None:
        return {"ok": False, "error": "%s needs token (OAuth/API key); official-API lane scheduled; no scraping" % platform}
    q = query if query not in (None, "") else r["q"]
    key = (platform, q, limit); now = time.time()
    hit = _CACHE.get(key)
    if hit and now - hit[0] < TTL:
        return {"ok": True, "platform": platform, "query": q, "items": hit[1], "cached": True, "endpoint": _META.get(platform, {}).get("endpoint")}
    _throttle(platform)
    try:
        items = r["fn"](q, limit)
    except urllib.error.HTTPError as e:
        _meta(platform, error="HTTP %s" % e.code); _audit({"ev": "connector.read", "platform": platform, "ok": False, "error": "HTTP %s" % e.code})
        return {"ok": False, "error": "HTTP %s from %s" % (e.code, platform)}
    except Exception as e:
        _meta(platform, error=str(e)); _audit({"ev": "connector.read", "platform": platform, "ok": False, "error": str(e)})
        return {"ok": False, "error": "%s: %s" % (platform, e)}
    _CACHE[key] = (now, items)
    _audit({"ev": "connector.read", "platform": platform, "ok": True, "count": len(items)})
    return {"ok": True, "platform": platform, "query": q, "items": items, "cached": False, "endpoint": _META.get(platform, {}).get("endpoint")}
