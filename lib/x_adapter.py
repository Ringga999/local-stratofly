"""[Sesi 1 OWNED] X official-API adapter stub (server-side).
Lane: OAuth2 user-context official endpoints ONLY. follow/unfollow/search supported by X API.
Rules: rate limits + daily cap + stop-on-error; tokens encrypted at rest (.x_tokens.json, gitignored);
no scraping/bypass; no tokens in logs/repo; unfollow default human review-list, auto only conscious opt-in.
"""
SUPPORTED = {"follow_api": True, "unfollow_api": True, "search_api": True, "lane": "oauth_official", "ui": "dashboard"}
def oauth_start(): raise NotImplementedError("Sesi 1 implements OAuth2 PKCE start (redirect localhost:8765/callback/x)")
def oauth_callback(code): raise NotImplementedError("Sesi 1 implements token exchange + encrypted storage")
def follow(handle, target): raise NotImplementedError("Sesi 1 implements official X follow")
def unfollow(handle, target): raise NotImplementedError("Sesi 1 implements official X unfollow")
def is_following_back(handle, target): raise NotImplementedError("Sesi 1 implements official X check")
