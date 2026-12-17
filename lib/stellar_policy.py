import json, time, os, pathlib
from lib import memory

_B = pathlib.Path(__file__).resolve().parent.parent
_POLICY_FILE = _B / "stellar_policy.json"

def _load():
    if not _POLICY_FILE.exists():
        return {"daily_budget_xlm": 10.0, "approved_recipients": [], "kill_active": False, "spent_today": 0.0, "last_reset": 0}
    try: return json.loads(_POLICY_FILE.read_text(encoding="utf-8"))
    except: return {"daily_budget_xlm": 10.0, "approved_recipients": [], "kill_active": False, "spent_today": 0.0, "last_reset": 0}

def _save(p):
    _POLICY_FILE.write_text(json.dumps(p, indent=2), encoding="utf-8")

def _reset_if_new_day(p):
    today = int(time.time() / 86400)
    if p.get("last_reset", 0) < today:
        p["spent_today"] = 0.0
        p["last_reset"] = today
        _save(p)
    return p

def status():
    p = _reset_if_new_day(_load())
    return {"ok": True, "policy": p}

def set_budget(amount_xlm):
    p = _load()
    p["daily_budget_xlm"] = float(amount_xlm)
    _save(p)
    memory.log_event("system", "audit", "stellar.policy.budget", str(amount_xlm), "xlm/day set", -1)
    return status()

def add_recipient(addr):
    p = _load()
    if addr not in p["approved_recipients"]:
        p["approved_recipients"].append(addr)
        _save(p)
        memory.log_event("system", "audit", "stellar.policy.recipient.added", addr, "approved", -1)
    return status()

def remove_recipient(addr):
    p = _load()
    if addr in p["approved_recipients"]:
        p["approved_recipients"].remove(addr)
        _save(p)
        memory.log_event("system", "audit", "stellar.policy.recipient.removed", addr, "disapproved", -1)
    return status()

def set_kill(active):
    p = _load()
    p["kill_active"] = bool(active)
    _save(p)
    memory.log_event("system", "audit", "stellar.policy.kill", "active" if active else "inactive", "switch toggled", -1)
    return status()

def check_payment(dest, amount_xlm):
    p = _reset_if_new_day(_load())
    reasons = []
    if p["kill_active"]:
        reasons.append("kill-switch active")
    if dest not in p["approved_recipients"]:
        reasons.append("recipient not approved")
    if p["spent_today"] + float(amount_xlm) > p["daily_budget_xlm"]:
        reasons.append("would exceed daily budget")
    allowed = len(reasons) == 0
    memory.log_event("system", "audit", "stellar.payment.check", dest, 
                     "allowed" if allowed else "refused (" + ", ".join(reasons) + ")", -1)
    if allowed:
        p["spent_today"] += float(amount_xlm)
        _save(p)
    return {"ok": True, "allowed": allowed, "reasons": reasons, "spent_today": p["spent_today"], "budget": p["daily_budget_xlm"]}
