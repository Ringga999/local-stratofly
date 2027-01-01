"""[Sesi 1 OWNED] X connector routes (official OAuth2 lane; server-side; NO extension).
Contract: handle(method, path, body, send_json). Only /api/x/* arrives here.
Sesi 1 implements: oauth start/callback, status, follow/unfollow/check via lib/x_adapter.py.
Never edit lib/api_server.py; never touch shared tables' columns.
"""
def handle(method, path, body, send_json):
    if path == "/api/x/health":
        send_json({"ok": True, "space": "reserved", "owner": "Sesi 1", "lane": "oauth_official_server_side", "implemented": False})
        return
    send_json({"ok": False, "error": "X connector not implemented yet (space reserved for Sesi 1)"}, 501)
