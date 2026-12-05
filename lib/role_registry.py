# lib/role_registry.py - data-driven role catalog (additive layer over persona.py).
import json
from datetime import datetime
from pathlib import Path
from lib import settings, persona, plugin_manager, memory

BASE_ROLES = ["Solver", "Architect", "Crafter", "Analyst", "Communicator", "Sentinel", "Operator"]
ROLES_DIR = Path(__file__).resolve().parent.parent / "roles"

def _load():
    out = {}
    if ROLES_DIR.exists():
        for f in sorted(ROLES_DIR.glob("*.json")):
            if f.name.startswith("_"):
                continue
            try:
                d = json.loads(f.read_text(encoding="utf-8"))
                out[d.get("name") or f.stem] = d
            except Exception:
                pass
    return out

def catalog():
    return _load()

def role_names():
    extra = [n for n in _load() if n not in BASE_ROLES]
    return BASE_ROLES + extra

def modules_for(role):
    return (_load().get(role) or {}).get("modules") or []

def _now_block():
    try:
        n = datetime.now().astimezone()
        return ("CURRENT TIME (real-time, local): " + n.isoformat(timespec="seconds")
                + " | " + n.strftime("%A, %d %B %Y %H:%M %Z"))
    except Exception:
        return ""

def system_prompt(agent_id, extra=""):
    cfg = settings.load()
    a = (cfg.get("agents") or {}).get(agent_id) or {}
    role = a.get("role") or "Operator"
    d = _load().get(role)
    if d and d.get("persona"):
        base = d["persona"]
        if extra:
            base = base + "\n" + extra
    else:
        try:
            base = persona.system_prompt(agent_id, extra=extra)
        except Exception:
            base = "You are " + str(role) + ". Draft-first; human final authority; seeds are examples (simulate)." + (("\n" + extra) if extra else "")
    k = 5
    try:
        k = int(settings.load().get("memory_recall_k", 5))
    except Exception:
        k = 5
    if k > 0:
        try:
            evs = [e for e in memory.recent_events(200) if (e.get("agent") or "") == agent_id][:k]
        except Exception:
            evs = []
        if evs:
            lines = []
            for e in reversed(evs):
                tag = " (anchored on-chain)" if (e.get("state") or "") == "chain" else ""
                lines.append("- [" + str(e.get("state") or "") + "] " + str(e.get("action") or "") + ": " + str(e.get("bubble") or "") + tag)
            base = base + "\n\nRECENT MEMORY (local log):\n" + "\n".join(lines)
    selfb = []
    if d:
        if d.get("description"):
            selfb.append("MISSION: " + str(d["description"]))
        caps = d.get("capabilities") or []
        if caps:
            selfb.append("CAPABILITIES: " + ", ".join(str(c) for c in caps))
        mods = d.get("modules") or []
        if mods:
            selfb.append("WORKBENCH MODULES: " + ", ".join(str(m) for m in mods))
        pv = d.get("privileges")
        if isinstance(pv, dict) and pv:
            allowed = [k for k, v in pv.items() if v]
            denied = [k for k, v in pv.items() if not v]
            selfb.append("ALLOWED: " + (", ".join(allowed) or "none"))
            selfb.append("DENIED (must refuse explicitly and offer the draft/approval path instead): " + (", ".join(denied) or "none"))
        elif isinstance(pv, list) and pv:
            selfb.append("ALLOWED: " + ", ".join(str(x) for x in pv))
            selfb.append("DENIED: anything not listed above (must refuse explicitly and offer the draft/approval path instead)")
        if d.get("agency_ref"):
            selfb.append("VOICE REFERENCE: " + str(d["agency_ref"]))
    if selfb:
        base = base + "\n\nSELF-KNOWLEDGE (who you are):\n" + "\n".join(selfb)
    packs = plugin_manager.packs_for(agent_id)
    if packs:
        base = base + "\n\nENABLED SKILL PACKS:\n" + packs
    nb = _now_block()
    if nb:
        base = base + "\n\n" + nb
    return base
