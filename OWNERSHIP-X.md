# OWNERSHIP X CONNECTOR (space reserved 1 Jan 2027 by Sesi 2; lane: server-side official OAuth2, dashboard UI, NO extension)
OWNED BY SESI 1 (Sesi 2 will not touch): lib/x_routes.py, lib/x_adapter.py, static/x_ui.js, .x_tokens.json (gitignored).
OWNED BY SESI 2 (Sesi 1 must NOT edit): lib/api_server.py, lib/work.html, lib/index.html, lib/social_db.py, extension/*, lib/memory.py, shared settings keys.
DELEGATION: /api/x/* -> lib/x_routes.handle(method, path, body, send_json). UI mount: #x-mount + /static/x_ui.js (installed once by Sesi 2).
DB: shared social.db; platform='x' in existing tables; new tables prefix x_; never alter shared columns.
NAMESPACE: settings keys x_*; audit tags x.*; commit label [Sesi 1][x-connector].
RED LINES: official OAuth2 only; rate limits + daily cap + stop-on-error; tokens encrypted at rest, never in repo/logs; unfollow default human review-list, auto only conscious opt-in; no scraping/bypass; no identity claim without provider verification.
GATES before commit: python -c import lib.x_routes, lib.x_adapter; node --check static/x_ui.js; curl /api/x/health; real OAuth flow proof; cap/stop-on-error negative+positive proofs; journal note in ZPRO-Jurnal stratofly.
