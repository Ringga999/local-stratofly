# lib/api_server.py v2 - Stratofly control-room server (Phase 1).
# Fixes: bubble state shows real idle/ready (not "not implemented yet").
# Adds: /api/agent/<id> endpoint for detail modal.
# Adds: Free APIs menu data via /api/free-apis.
# Still serves lib/app.html at /. ThreadingHTTPServer.
import json, os, sys, time, threading, hashlib, re
from pathlib import Path
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
from lib import memory, settings, model_kind, ask_handler, scheduler, mock
from lib import onboard, persona, chain_relay, role_registry, plugin_manager
from lib import growth
from lib import concordium_read
from lib import connectors
from lib import stellar_adapter
from lib import stellar_policy
from lib import ccd_adapter
from lib import work_settings
from config import REPORTS_DIR

_ALLOWED = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-"
def _safe_err(e):
    print("[internal]", repr(e))
    return "internal error"

HERE = Path(__file__).resolve().parent
APP_HTML = HERE / "app.html"
DEFAULT_PORT = 8765
BRAIN_NAMES = ["WORKHORSE", "SPECIALIST", "LIFELINE"]
ROLE_NAMES = role_registry.role_names()
ALLOWED_AGENT = {"enabled", "autonomous", "cadence_hours", "brain", "division", "role", "killed"}

def _sf_wire_connector_guard():
    try:
        from lib import connectors as _C
        def _g():
            try:
                ags = (settings.load().get("agents") or {})
                killed = sorted([k for k, v in ags.items() if bool((v or {}).get("killed"))])
                if killed: return (False, "kill-switch active: " + ",".join(killed))
                return (True, "")
            except Exception:
                return (False, "guard error")
        _C.set_guard(_g)
    except Exception:
        pass
_sf_wire_connector_guard()

_MOCK_STOP = threading.Event()
_MOCK_STOP.set()
_MOCK_THREAD = None
_PATROL_LOCK = threading.Lock()

FREE_APIS = [
    {"name": "NVIDIA NIM", "url": "https://build.nvidia.com/settings/api-keys",
     "desc": "Free serverless APIs for development (default brain provider)"},
    {"name": "Groq", "url": "https://console.groq.com/keys",
     "desc": "Fast inference, free tier available"},
    {"name": "OpenRouter", "url": "https://openrouter.ai/keys",
     "desc": "Unified API for many models, free models available"},
    {"name": "DeepSeek", "url": "https://platform.deepseek.com/api_keys",
     "desc": "Strong coding models, free tier"},
    {"name": "Mistral", "url": "https://console.mistral.ai/api-keys/",
     "desc": "European LLM provider, free tier"},
    {"name": "GitHub (tokenless)", "url": "https://github.com/settings/tokens",
     "desc": "Public repos readable without token; private needs token"},
]

def _page():
    return APP_HTML.read_text(encoding="utf-8")

def _env_status():
    d = onboard._read_env()
    return {"nvidia": bool(d.get("NVIDIA_API_KEY")), "github": bool(d.get("GITHUB_TOKEN"))}

def _state():
    cfg = settings.load()
    live = {}
    try:
        for e in memory.get_all_agent_states():
            live[e.get("agent")] = e
    except Exception:
        live = {}
    agents = []
    for aid, a in (cfg.get("agents") or {}).items():
        lv = live.get(aid, {})
        state = lv.get("state") or "idle"
        bubble = lv.get("bubble") or ""
        # Filter useless bubbles from old mock/patrol runs
        useless = ["not implemented", "waiting..."]
        if state == "idle" and (not bubble or any(u in bubble.lower() for u in useless)):
            bubble = "ready - waiting for task"
        elif not bubble:
            bubble = state
        agents.append({
            "id": aid,
            "division": a.get("division", "General"),
            "role": a.get("role", "Operator"),
            "brain": a.get("brain", "WORKHORSE"),
            "cadence_hours": a.get("cadence_hours", 6),
            "autonomous": bool(a.get("autonomous", True)),
            "enabled": bool(a.get("enabled", True)),
            "killed": bool(a.get("killed", False)),
            "state": state,
            "action": lv.get("action", "-"),
            "target": lv.get("target", "-"),
            "bubble": bubble,
            "since_ts": lv.get("since_ts", 0),
        })
    per = settings.agents_per_provider(cfg)
    caps = cfg.get("limits", {})
    total = sum(1 for a in (cfg.get("agents") or {}).values() if a.get("enabled", True))
    return {"schema": 2, "online": True, "ts": time.time(), "agents": agents,
            "per_provider": per, "max_per_provider": caps.get("max_per_provider", 10),
            "max_total": caps.get("max_total_agents", 30)}

def _agent_detail(aid):
    cfg = settings.load()
    agents = cfg.get("agents") or {}
    if aid not in agents:
        return None
    a = agents[aid]
    live = {}
    try:
        for e in memory.get_all_agent_states():
            if e.get("agent") == aid:
                live = e; break
    except Exception:
        pass
    events = []
    try:
        events = memory.recent_events(10)
        events = [e for e in events if e.get("agent") == aid]
    except Exception:
        pass
    brain_chain = cfg.get("brains", {}).get(a.get("brain", "WORKHORSE"), [])
    brain_detail = []
    for entry in brain_chain:
        m = entry.get("model", "")
        brain_detail.append({
            "provider": entry.get("provider"),
            "model": m,
            "kind": model_kind.classify(m),
            "badge": model_kind.badge(m),
        })
    role = a.get("role", "Operator")
    role_modules = {
        "Solver": ["upload", "delegation", "simulation", "draft_queue"],
        "Architect": ["audit_viewer", "dependency_graph", "redesign_editor"],
        "Crafter": ["spec_input", "code_diff", "test_runner", "pr_creator"],
        "Analyst": ["research_input", "source_list", "trend_chart", "report_gen"],
        "Communicator": ["platform_selector", "tone_selector", "draft_composer", "approval_queue", "mention_monitor"],
        "Sentinel": ["scope_selector", "cve_dashboard", "breaking_flags", "compliance_checklist"],
        "Operator": ["routine_list", "handoff_timeline", "pipeline_health", "ops_summary", "alert_log"],
    }
    return {
        "id": aid, "division": a.get("division", "General"),
        "role": role, "brain": a.get("brain", "WORKHORSE"),
        "brain_chain": brain_detail,
        "cadence_hours": a.get("cadence_hours", 6),
        "autonomous": bool(a.get("autonomous", True)),
        "enabled": bool(a.get("enabled", True)),
        "state": live.get("state", "idle"),
        "bubble": live.get("bubble") or "ready - waiting for task",
        "action": live.get("action", "-"),
        "recent_events": events[:5],
        "modules": role_modules.get(role) or role_registry.modules_for(role),
        "template_role": a.get("template_role", aid),
    }

def _apply_patch(patch):
    d = settings.load()
    changed = []
    if "repos" in patch and isinstance(patch["repos"], list):
        d["repos"] = [r for r in patch["repos"] if isinstance(r, str) and "/" in r]
        changed.append("repos")
    if "limits" in patch and isinstance(patch["limits"], dict):
        for k in ("max_total_agents", "max_per_provider"):
            v = patch["limits"].get(k)
            if isinstance(v, int) and v >= 1:
                d["limits"][k] = v
                changed.append("limits." + k)
    if "agents" in patch and isinstance(patch["agents"], dict):
        for aid, fields in patch["agents"].items():
            if aid not in d.get("agents", {}) or not isinstance(fields, dict):
                continue
            for f, v in fields.items():
                if f not in ALLOWED_AGENT:
                    continue
                if f == "cadence_hours" and not (isinstance(v, int) and 1 <= v <= 168):
                    continue
                if f == "brain" and v not in BRAIN_NAMES:
                    continue
                if f == "role" and v not in ROLE_NAMES:
                    continue
                if f in ("enabled", "autonomous", "killed") and not isinstance(v, bool):
                    continue
                if f == "division" and not isinstance(v, str):
                    continue
                d["agents"][aid][f] = v
                changed.append("agents." + aid + "." + f)
    if changed:
        settings.save(d)
    return changed

def _add_agent(body):
    d = settings.load()
    aid = (body.get("id") or "").strip()
    if not aid or not all(c.isalnum() or c in "_-" for c in aid):
        return {"ok": False, "msg": "invalid id (a-z0-9_-)"}
    if aid in d.get("agents", {}):
        return {"ok": False, "msg": "id already exists"}
    role = body.get("role") if body.get("role") in ROLE_NAMES else "Operator"
    brain = body.get("brain") if body.get("brain") in BRAIN_NAMES else "WORKHORSE"
    cad = body.get("cadence_hours")
    cad = cad if isinstance(cad, int) and 1 <= cad <= 168 else 6
    chain = d.get("brains", {}).get(brain, [])
    prov = chain[0].get("provider", "nvidia") if chain else "nvidia"
    allowed, reason = settings.check_per_provider(d, prov)
    if not allowed:
        return {"ok": False, "msg": "REFUSED (HARD limit): " + reason}
    d.setdefault("agents", {})[aid] = {
        "enabled": True, "autonomous": bool(body.get("autonomous", True)),
        "brain": brain, "role": role, "cadence_hours": cad,
        "division": (body.get("division") or "General"), "template_role": aid,
    }
    settings.save(d)
    chain_relay.anchor_memory_async(aid, "agent_added:" + aid + ":" + role + ":" + brain)
    _, warn = settings.check_total(d)
    msg = "+ agent '" + aid + "' as " + role + " on " + prov + "/" + brain
    if warn:
        msg += "  |  NOTE (SOFT): " + warn
    return {"ok": True, "msg": msg}

def _remove_agent(body):
    d = settings.load()
    aid = (body.get("id") or "").strip()
    if aid in d.get("agents", {}):
        d.setdefault("agents_archive", {})[aid] = d["agents"].pop(aid)
        settings.save(d)
        chain_relay.anchor_memory_async(aid, "agent_removed:" + aid)
        return {"ok": True, "msg": "removed " + aid + " (archived; restore available)"}
    return {"ok": False, "msg": "no such agent"}

def _restore_agent(body):
    d = settings.load()
    aid = (body.get("id") or "").strip()
    arc = (d.get("agents_archive") or {}).get(aid)
    if not arc:
        return {"ok": False, "msg": "no archived agent"}
    if aid in (d.get("agents") or {}):
        return {"ok": False, "msg": "id already exists"}
    d.setdefault("agents", {})[aid] = arc
    del d["agents_archive"][aid]
    settings.save(d)
    chain_relay.anchor_memory_async(aid, "agent_restored:" + aid)
    return {"ok": True, "msg": "restored " + aid}

def _onboard(body):
    key = (body.get("key") or "").strip()
    if not key:
        return {"ok": False, "msg": "empty key"}
    d = onboard._read_env()
    d["NVIDIA_API_KEY"] = key
    onboard._write_env(d)
    return {"ok": True, "msg": "NVIDIA key saved to .env"}

def _ask(body):
    prompt = (body.get("prompt") or "").strip()
    agent = (body.get("agent_id") or "scout").strip()
    if not prompt:
        return {"ok": False, "answer": "", "error": "empty prompt"}
    try:
        ans = ask_handler.ask(prompt, agent_id=agent)
        chain_relay.anchor_memory_async(agent, "ask:" + prompt[:64])
        return {"ok": True, "answer": ans}
    except Exception as e:
        return {"ok": False, "answer": "", "error": _safe_err(e)}

def _patrol_async():
    if not _PATROL_LOCK.acquire(blocking=False):
        return {"ok": False, "msg": "patrol already running"}
    def _job():
        try:
            scheduler.run_once()
        except Exception:
            pass
        finally:
            _PATROL_LOCK.release()
    threading.Thread(target=_job, daemon=True).start()
    return {"ok": True, "msg": "patrol dispatched in background"}

def _mock_loop():
    import random
    agents = list(mock.MOCK_AGENTS.keys())
    states = mock.STATES
    while not _MOCK_STOP.is_set():
        aid = random.choice(agents)
        st = random.choice(states)
        ac = random.choice(mock.MOCK_AGENTS[aid]["actions"])
        bub = mock.MOCK_AGENTS[aid]["emoji"] + " " + aid + " is " + ac + "..."
        try:
            memory.update_agent_state(aid, st, ac, "-", bub, -1)
            memory.log_event(aid, st, ac, "-", bub, -1)
        except Exception:
            pass
        _MOCK_STOP.wait(3)

def _mock_start():
    global _MOCK_THREAD
    if not _MOCK_STOP.is_set():
        return {"ok": False, "msg": "mock already running"}
    _MOCK_STOP.clear()
    _MOCK_THREAD = threading.Thread(target=_mock_loop, daemon=True)
    _MOCK_THREAD.start()
    return {"ok": True, "msg": "mock running (offline demo mode)"}

def _mock_stop():
    _MOCK_STOP.set()
    return {"ok": True, "msg": "mock stopped"}


def _solve(body):
    prompt = (body.get("prompt") or "").strip()
    agent = (body.get("agent_id") or "scout").strip()
    if not prompt:
        return {"ok": False, "answer": "", "error": "empty prompt"}
    try:
        # Import persona module to get SOLVER_PERSONA
        from lib import persona
        system_prompt = getattr(persona, "SOLVER_PERSONA", None)
        # Call provider_hub.think with Solver persona
        from lib import provider_hub
        # Get agent brain chain
        cfg = settings.load()
        agent_cfg = (cfg.get("agents") or {}).get(agent, {})
        brain = agent_cfg.get("brain", "WORKHORSE")
        response = provider_hub.think(
            brain=brain,
            system=system_prompt or "",
            user=prompt,
            agent_id=agent,
            temperature=0.7,
            max_tokens=2048
        )
        return {"ok": True, "answer": response}
    except Exception as e:
        return {"ok": False, "answer": "", "error": _safe_err(e)}


def _parse_delegations(raw, agents):
    dels = []
    seen = set()
    for m in re.findall(r"\[DELEGATE:\s*([^\|\]]+)\|([^\]]+)\]", raw or ""):
        tid = m[0].strip(); tsk = m[1].strip()
        if not tid or not tsk:
            continue
        if "<" in tid or ">" in tid or "<" in tsk or ">" in tsk:
            continue
        if tid not in agents:
            continue
        key = (tid.lower(), tsk.lower())
        if key in seen:
            continue
        seen.add(key)
        dels.append({"agent": tid, "task": tsk, "valid": True})
        if len(dels) >= 4:
            break
    return dels


def _solve_plan(body):
    prompt = (body.get("prompt") or "").strip()
    agent = (body.get("agent_id") or "scout").strip()
    if not prompt:
        return {"ok": False, "answer": "", "delegations": [], "error": "empty prompt"}
    try:
        from lib import provider_hub
        cfg = settings.load()
        agents = cfg.get("agents") or {}
        agent_cfg = agents.get(agent, {})
        brain = agent_cfg.get("brain", "WORKHORSE")
        crew = "\n".join(("- " + aid + " (role: " + (a.get("role") or "Operator") + ")") for aid, a in agents.items())
        sys_prompt = (getattr(persona, "SOLVER_PERSONA", "") or "") + (
            "\n\nAVAILABLE CREW - you may delegate ONLY to these exact ids:\n" + crew +
            "\n\nDELEGATION EXAMPLES (follow this format EXACTLY):"
            "\n[DELEGATE: scout | Conduct market research on e-commerce platforms]"
            "\n[DELEGATE: scribe | Draft technical documentation]"
            "\n[DELEGATE: crafter | Implement backend API]"
            "\n\nYou MUST use the bracket format [DELEGATE: <id> | <task>] if delegating."
            "\nIf single-step work, output ZERO delegation lines."
        )
        # Append concrete examples to user prompt for stronger compliance
        prompt = prompt + "\n\n---\nDELEGATION FORMAT EXAMPLE (copy this style):\n[DELEGATE: scout | Research market]\n[DELEGATE: scribe | Write docs]"
        raw = provider_hub.think(brain=brain, system=sys_prompt, user=prompt, agent_id=agent, temperature=0.6, max_tokens=2048)
        dels = _parse_delegations(raw, agents)
        return {"ok": True, "answer": raw or "", "delegations": dels}
    except Exception as e:
        return {"ok": False, "answer": "", "delegations": [], "error": _safe_err(e)}

def _delegate(body):
    to_agent = (body.get("to_agent") or "").strip()
    task = (body.get("task") or "").strip()
    frm = (body.get("from_solver") or "solver").strip()
    if not to_agent or not task:
        return {"ok": False, "answer": "", "error": "missing to_agent or task"}
    try:
        from lib import provider_hub
        cfg = settings.load()
        agents = cfg.get("agents") or {}
        if to_agent not in agents:
            return {"ok": False, "answer": "", "error": "unknown agent: " + to_agent}
        brain = agents[to_agent].get("brain", "WORKHORSE")
        sys_p = role_registry.system_prompt(to_agent, extra="")
        ans = provider_hub.think(brain=brain, system=sys_p, user=task, agent_id=to_agent, temperature=0.6, max_tokens=1024)
        try:
            memory.log_event(frm, "delegate", "dispatch", to_agent, "delegated: " + task[:48], -1)
            memory.log_event(to_agent, "working", "sub_task", frm, "executing for " + frm + ": " + task[:40], -1)
        except Exception:
            pass
        chain_relay.anchor_memory_async(to_agent, "delegated:" + frm + "->" + to_agent + ":" + task[:64])
        return {"ok": True, "answer": ans or "", "agent": to_agent}
    except Exception as e:
        return {"ok": False, "answer": "", "error": _safe_err(e)}

def _reports_list():
    out = []
    try:
        for f in sorted(REPORTS_DIR.glob("report_*.md"), key=lambda x: x.stat().st_mtime, reverse=True):
            stem = f.name[len("report_"):-len(".md")]
            try:
                rid = int(stem)
            except Exception:
                continue
            sz = f.stat().st_size
            out.append({"id": rid, "bytes": sz, "empty": sz == 0, "mtime": int(f.stat().st_mtime)})
    except Exception:
        pass
    return {"schema": 2, "reports": out}

def _roles():
    return {"roles": role_registry.role_names(), "catalog": role_registry.catalog()}

def _validate_growth(q):
    errs = []
    def _int(name, lo, hi):
        v = q.get(name)
        if v is None or v == "":
            errs.append(name + ": missing"); return
        try:
            iv = int(v)
        except Exception:
            errs.append(name + ": must be integer"); return
        if iv < lo or iv > hi:
            errs.append(name + ": must be " + str(lo) + "-" + str(hi))
    _int("quota", 0, 1000)
    _int("mutual_min", 0, 20)
    _int("active_days", 0, 90)
    if q.get("visibility", "any") not in ("any", "public", "private"):
        errs.append("visibility: must be any/public/private")
    if q.get("ratio", "any") not in ("any", "lt", "gt"):
        errs.append("ratio: must be any/lt/gt")
    if q.get("not_bot", "0") not in ("0", "1"):
        errs.append("not_bot: must be 0 or 1")
    rows = [x for x in (q.get("list") or "").split("\n") if x.strip()]
    if len(rows) > 500:
        errs.append("list: max 500 rows")
    for i, row in enumerate(rows[:500], 1):
        parts = [p.strip() for p in row.split(",")]
        if len(parts) != 6:
            errs.append("row " + str(i) + ": expected 6 fields"); continue
        for idx, nm in ((1, "followers"), (2, "following"), (3, "mutual")):
            if parts[idx] not in ("", "null", "None"):
                try: float(parts[idx])
                except Exception: errs.append("row " + str(i) + ": " + nm + " not numeric")
        if parts[4] not in ("", "null", "None"):
            try: float(parts[4])
            except Exception: errs.append("row " + str(i) + ": active_days not numeric")
        if parts[5].lower() not in ("", "public", "private"):
            errs.append("row " + str(i) + ": visibility must be public/private")
    return errs

def _plugins():
    return plugin_manager.status()

def _plugin_toggle(body):
    aid = (body.get("agent_id") or "").strip()
    pid = (body.get("plugin_id") or "").strip()
    on = bool(body.get("enabled"))
    result = plugin_manager.toggle(aid, pid, on)
    try:
        if isinstance(result, dict) and result.get("ok"):
            memory.log_event(aid or "plugin", "audit", "packs.on" if on else "packs.off", pid, "plugin toggle: " + pid + " -> " + ("ON" if on else "OFF"), -1)
    except Exception:
        pass
    return result


def _prepare_anchor(body):
    agent_id = (body.get("agent_id") or "").strip()
    payload = (body.get("payload") or "").strip()
    user_address = (body.get("user_address") or "").strip()
    if not agent_id or not payload or not user_address:
        return {"ok": False, "error": "missing agent_id, payload, or user_address"}
    return chain_relay.prepare_anchor_payload(agent_id, payload, user_address)

def _memory_signer(body):
    m = chain_relay.set_signer(body.get("signer") or "")
    return {"ok": True, "signer": m, "status": chain_relay.get_status()}

def _confirm_anchor(body):
    aid = (body.get("agent_id") or "").strip()
    tx = (body.get("tx") or "").strip()
    ua = (body.get("user_address") or "").strip()
    if not aid or not tx:
        return {"ok": False, "error": "missing agent_id or tx"}
    return chain_relay.confirm_user_anchor(aid, tx, ua)

def _memory_status():
    return chain_relay.get_status()

def _memory_mode(body):
    m = chain_relay.set_mode(body.get("mode") or "")
    return {"ok": True, "mode": m, "status": chain_relay.get_status()}

class Handler(BaseHTTPRequestHandler):
    def _send_json(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def _send_html(self, html, status=200):
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def _read_body(self):
        n = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(n).decode("utf-8") if n else "{}"
        try:
            return json.loads(raw)
        except Exception:
            return {}
    def do_GET(self):
        if self.path.startswith("/api/voice/wav"):
            try:
                import subprocess, tempfile as _tf, os as _os
                from urllib.parse import urlparse, parse_qs
                q = parse_qs(urlparse(self.path).query)
                text = (q.get("text", [""])[0] or "")[:600]
                if not text.strip():
                    self.send_response(400); self.send_header("Content-Type", "application/json"); self.end_headers()
                    self.wfile.write(b'{"error":"text: required"}'); return
                tf = _tf.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8"); tf.write(text); tf.close()
                wf = _tf.NamedTemporaryFile("w", suffix=".wav", delete=False); wf.close()
                cmd = "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; $s.SetOutputToWaveFile('" + wf.name.replace("\\", "/") + "'); $s.Speak([IO.File]::ReadAllText('" + tf.name.replace("\\", "/") + "')); $s.Dispose()"
                r = subprocess.run(["powershell", "-NoProfile", "-Command", cmd], timeout=25, capture_output=True)
                data = b""
                try:
                    with open(wf.name, "rb") as fh: data = fh.read()
                finally:
                    for p in (tf.name, wf.name):
                        try: _os.remove(p)
                        except Exception: pass
                if r.returncode != 0 or len(data) < 100:
                    import sys as _sys
                    _win = _sys.platform == "win32"
                    self.send_response(501 if not _win else 500); self.send_header("Content-Type", "application/json"); self.end_headers()
                    self.wfile.write(('{"error":"' + ("voice/wav: Windows-only host (System.Speech required); live OS preview in Voice tab works on all platforms" if not _win else "voice render failed on host (System.Speech)") + '"}').encode()); return
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Content-Disposition", "attachment; filename=stratofly-voice.wav")
                self.end_headers(); self.wfile.write(data)
            except Exception as e:
                self.send_response(500); self.send_header("Content-Type", "application/json"); self.end_headers()
                self.wfile.write(('{"error":"voice: ' + str(e).replace('"', "'") + '"}').encode())
            return

        try:
            p = self.path
            if p == "/" or p.startswith("/index") or p.startswith("/app"):
                self._send_html(_page())
            elif p == "/api/state":
                self._send_json(_state())
            elif p == "/api/settings":
                self._send_json(settings.load())
            elif p.startswith("/api/x/"):
                from lib import x_routes as _xr
                _xr.handle("GET", p, {}, self._send_json)
            elif p == "/api/social/rundebug":
                self._send_json({"ok": True, "rundebug": (settings.load().get("rundebug") or [])})
            elif p == "/api/social/queue":
                self._send_json({"ok": True, "queue": (settings.load().get("social_queue") or [])[-30:]})
            elif p == "/api/campaigns":
                from lib import social_db as _sdb
                c = _sdb.conn(); rows = [dict(r) for r in c.execute("SELECT * FROM campaigns ORDER BY id DESC")]; c.close()
                self._send_json({"ok": True, "campaigns": rows})
            elif p.startswith("/api/campaigns/") and p.endswith("/targets"):
                from lib import social_db as _sdb
                cid = int(p.split("/")[3]); c = _sdb.conn()
                rows = [dict(r) for r in c.execute("SELECT * FROM target_accounts WHERE campaign_id=? ORDER BY id DESC", (cid,))]; c.close()
                self._send_json({"ok": True, "targets": rows})
            elif p.startswith("/api/campaigns/") and p.endswith("/follows"):
                from lib import social_db as _sdb
                cid = int(p.split("/")[3]); c = _sdb.conn()
                rows = [dict(r) for r in c.execute("SELECT * FROM follow_actions WHERE campaign_id=? ORDER BY id DESC", (cid,))]; c.close()
                self._send_json({"ok": True, "follows": rows})
            elif p.split("?")[0] == "/api/social/activity":
                from lib import social_db as _sdb
                from urllib.parse import urlparse, parse_qs
                qs = parse_qs(urlparse(self.path).query)
                c = _sdb.conn(); q = "SELECT * FROM activity_logs WHERE 1=1"; args = []
                if qs.get("date"): q += " AND log_date=?"; args.append(qs["date"][0])
                if qs.get("day"): q += " AND log_day=?"; args.append(qs["day"][0])
                if qs.get("status"): q += " AND status=?"; args.append(qs["status"][0])
                rows = [dict(r) for r in c.execute(q + " ORDER BY id DESC LIMIT 200", args)]; c.close()
                self._send_json({"ok": True, "events": rows})
            elif p == "/api/social/accounts":
                import time as _t
                d = settings.load()
                pend = d.get("social_pair_pending") or None
                if pend and pend.get("expires", 0) < _t.time(): pend = None
                self._send_json({"ok": True, "accounts": d.get("social_accounts") or [], "pair": pend})
            elif p == "/api/social/pair":
                import time as _t, random as _r
                d = settings.load()
                code = "%06d" % _r.randint(0, 999999)
                exp = int(_t.time()) + 300
                d["social_pair_pending"] = {"code": code, "expires": exp, "platform": "instagram"}
                settings.save(d)
                try: memory.log_event("social", "audit", "social.pair.issued", "pair", "pair code issued (5 min, single-use)", -1)
                except Exception: pass
                self._send_json({"ok": True, "code": code, "expires": exp})
            elif p == "/api/env-status":
                self._send_json(_env_status())
            elif p == "/api/free-apis":
                self._send_json({"apis": FREE_APIS})
            elif p.startswith("/api/agent/"):
                aid = p.split("/api/agent/")[1].split("?")[0]
                detail = _agent_detail(aid)
                if detail:
                    self._send_json(detail)
                else:
                    self._send_json({"error": "agent not found"}, 404)
            elif p.startswith("/api/activity"):
                limit = 50
                if "limit=" in p:
                    try:
                        limit = int(p.split("limit=")[1].split("&")[0])
                    except Exception:
                        pass
                self._send_json({"schema": 2, "events": memory.recent_events(limit)})
            elif p == "/api/reports":
                self._send_json(_reports_list())
            elif p.startswith("/api/report/"):
                try:
                    rid = int(p.split("/api/report/")[1])
                    f = REPORTS_DIR / ("report_" + str(rid) + ".md")
                    if f.exists():
                        if not rid or any(c not in _ALLOWED for c in str(rid)):
                            self._send_json({"error": "bad id"}, 400); return
                        self._send_json({"schema": 2, "id": rid, "markdown": f.read_text(encoding="utf-8")})
                    else:
                        self._send_json({"error": "report not found"}, 404)
                except Exception:
                    self._send_json({"error": "invalid id"}, 400)
            elif p.startswith("/api/memory/anchor"):
                aid = ""
                if "agent=" in p:
                    aid = p.split("agent=")[1].split("&")[0]
                self._send_json(chain_relay.read_anchor(aid or "scout"))
            elif p.startswith("/api/memory/checkpoint-status"):
                aid = ""
                if "agent=" in p:
                    aid = p.split("agent=")[1].split("&")[0]
                self._send_json(chain_relay.checkpoint_status(aid or "scout"))
            elif p.startswith("/api/memory/entries"):
                import urllib.parse as _up3
                q3 = _up3.parse_qs(_up3.urlparse(p).query)
                ag = (q3.get("agent") or [None])[0]
                try: lm = int((q3.get("limit") or ["50"])[0])
                except Exception: lm = 50
                self._send_json({"ok": True, "entries": memory.list_entries(ag, min(lm, 500))})
            elif p.startswith("/api/stellar/policy"):
                self._send_json(stellar_policy.status())
            elif p.startswith("/api/stellar/proof"):
                import urllib.parse as _up5
                ag5 = (_up5.parse_qs(_up5.urlparse(p).query).get("agent") or [""])[0]
                self._send_json(stellar_adapter.proof(ag5))
            elif p == "/api/memory/status":
                self._send_json(_memory_status())
            elif p == "/api/roles":
                self._send_json(_roles())
            elif p == "/api/plugins":
                self._send_json(_plugins())
            elif p.startswith("/static/roles/"):
                nm = p.split("/static/roles/")[1].split("?")[0]
                if not nm.endswith(".js") or not all(c in _ALLOWED for c in nm[:-3]):
                    self._send_json({"error": "bad role file"}, 400); return
                fp = Path(__file__).resolve().parent / "static" / "roles" / nm
                if fp.exists():
                    body = fp.read_bytes()
                    self.send_response(200); self.send_header("Content-Type", "text/javascript; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
                else:
                    self._send_json({"error": "not found"}, 404)
            elif p == "/static/concordium-web-sdk.js":
                body = (Path(__file__).resolve().parent / "static" / "concordium-web-sdk.js").read_bytes()
                self.send_response(200); self.send_header("Content-Type", "text/javascript; charset=utf-8"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            elif p == "/ccd":
                self._send_html((Path(__file__).resolve().parent / "ccd.html").read_text(encoding="utf-8"))
            elif p == "/api/ccd/status":
                self._send_json(ccd_adapter.status())
            elif p.startswith("/api/ccd/"):
                q = {}
                if "?" in p:
                    for kv in p.split("?", 1)[1].split("&"):
                        if "=" in kv:
                            k, v = kv.split("=", 1); q[k] = v
                r = p.split("/api/ccd/")[1].split("?")[0]
                if r == "check-badge": self._send_json(concordium_read.check_badge(q.get("badge", "")))
                elif r == "agents": self._send_json(concordium_read.agents(q.get("network", "testnet"), q.get("q", "")))
                else: self._send_json({"error": "not found"}, 404)
            elif p.startswith("/api/growth/"):
                import urllib.parse
                q = {}
                if "?" in p:
                    for kv in p.split("?", 1)[1].split("&"):
                        if "=" in kv:
                            k, v = kv.split("=", 1); q[k] = urllib.parse.unquote_plus(v)
                r = p.split("/api/growth/")[1].split("?")[0]
                if r == "dryrun":
                    ag = q.get("agent", "")
                    if ag and bool((settings.load().get("agents") or {}).get(ag, {}).get("killed")):
                        self._send_json({"ok": False, "error": "kill-switch active for this agent (server-persisted)"}, 403); return
                    errs = _validate_growth(q)
                    if errs:
                        self._send_json({"ok": False, "errors": errs}, 400); return
                    self._send_json(growth.dryrun(q))
                else: self._send_json({"error": "not found"}, 404)
            elif p == "/memory":
                self._send_html((Path(__file__).resolve().parent / "memory.html").read_text(encoding="utf-8"))
            elif p.startswith("/work"):
                self._send_html((Path(__file__).resolve().parent / "work.html").read_text(encoding="utf-8"))
            elif p.startswith("/api/work/settings"):
                import urllib.parse as _up
                q = _up.parse_qs(_up.urlparse(p).query)
                ag = (q.get("agent") or [""])[0]
                self._send_json({"ok": True, "source": "server",
                                 "settings": work_settings.load(ag) if ag else work_settings.load_all()})
            elif p.startswith("/api/connectors/"):
                import urllib.parse as _up2
                q2 = _up2.parse_qs(_up2.urlparse(p).query)
                r2 = p.split("/api/connectors/")[1].split("?")[0]
                if r2 == "status":
                    self._send_json({"ok": True, "connectors": connectors.status()})
                elif r2 == "read":
                    plat = (q2.get("platform") or [""])[0]
                    qq = (q2.get("query") or [""])[0]
                    try: lm = int((q2.get("limit") or ["5"])[0])
                    except Exception: lm = 5
                    res = connectors.read(plat, qq or None, lm)
                    try:
                        memory.log_event("connector", "working", "read", plat,
                                         ("ok " if res.get("ok") else "err ") + str(len(res.get("items", []))), -1)
                    except Exception:
                        pass
                    self._send_json(res)
                else:
                    self._send_json({"error": "not found"}, 404)
            elif p == "/health":
                self._send_json({"status": "ok"})
            else:
                self._send_json({"error": "not found"}, 404)
        except Exception as e:
            self._send_json({"error": _safe_err(e)}, 500)
    def do_POST(self):
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            self._send_json({"error": "unsupported media type"}, 415); return
        org = self.headers.get("Origin") or self.headers.get("Referer") or ""
        if org:
            from urllib.parse import urlparse
            if (urlparse(org).hostname or "") not in ("localhost", "127.0.0.1") and not org.startswith("chrome-extension://"):
                self._send_json({"error": "forbidden origin"}, 403); return
        try:
            p = self.path
            n = int(self.headers.get("Content-Length", 0) or 0)
            if n > 8192:
                self._send_json({"ok": False, "error": "body too large (max 8192 bytes)"}, 413); return
            b = self._read_body()
            if p == "/api/settings":
                self._send_json({"ok": True, "changed": _apply_patch(b)})
            elif p == "/api/agent/add":
                self._send_json(_add_agent(b))
            elif p == "/api/agent/remove":
                self._send_json(_remove_agent(b))
            elif p == "/api/agent/restore":
                self._send_json(_restore_agent(b))
            elif p == "/api/onboard":
                self._send_json(_onboard(b))
            elif p == "/api/solve":
                self._send_json(_solve_plan(b))
            elif p == "/api/delegate":
                self._send_json(_delegate(b))
            elif p == "/api/ask":
                self._send_json(_ask(b))
            elif p == "/api/patrol":
                self._send_json(_patrol_async())
            elif p == "/api/mock/start":
                self._send_json(_mock_start())
            elif p == "/api/mock/stop":
                self._send_json(_mock_stop())
            elif p == "/api/memory/prepare-anchor":
                self._send_json(_prepare_anchor(b))
            elif p == "/api/memory/signer":
                self._send_json(_memory_signer(b))
            elif p == "/api/memory/confirm-anchor":
                self._send_json(_confirm_anchor(b))
            elif p == "/api/memory/checkpoint":
                aid = (b.get("agent") or "").strip()
                if not aid:
                    self._send_json({"ok": False, "error": "missing agent"}, 400); return
                if chain_relay.get_signer() == "user":
                    ua = (b.get("user_address") or "").strip()
                    if not ua:
                        self._send_json({"ok": False, "error": "missing user_address"}, 400); return
                    self._send_json(chain_relay.checkpoint_prepare(aid, ua))
                else:
                    self._send_json(chain_relay.checkpoint_admin(aid))
            elif p == "/api/memory/checkpoint-confirm":
                aid = (b.get("agent") or "").strip()
                tx = (b.get("tx") or "").strip()
                if not aid or not tx:
                    self._send_json({"ok": False, "error": "missing agent or tx"}, 400); return
                self._send_json(chain_relay.checkpoint_confirm(aid, tx))
            elif p.startswith("/api/memory/forget"):
                import urllib.parse as _up4
                ids = (_up4.parse_qs(_up4.urlparse(p).query).get("rowids") or [""])[0].split(",")
                if not isinstance(ids, list) or len(ids) > 200:
                    self._send_json({"ok": False, "error": "rowids must be list (<=200)"}, 400); return
                n = memory.forget_entries(ids)
                self._send_json({"ok": True, "deleted": n})
            elif p.startswith("/api/stellar/kill"):
                import urllib.parse as _up7
                params7 = _up7.parse_qs(_up7.urlparse(p).query)
                active7 = (params7.get("active") or ["true"])[0].lower() == "true"
                self._send_json(stellar_policy.set_kill(active7))
            elif p.startswith("/api/stellar/pay"):
                import urllib.parse as _up8
                params8 = _up8.parse_qs(_up8.urlparse(p).query)
                dest8 = (params8.get("dest") or [""])[0]
                amt8 = (params8.get("amount") or ["0"])[0]
                self._send_json(stellar_policy.check_payment(dest8, float(amt8)))
            elif p.startswith("/api/stellar/anchor"):
                import urllib.parse as _up6
                ag6 = (_up6.parse_qs(_up6.urlparse(p).query).get("agent") or [""])[0]
                self._send_json(stellar_adapter.anchor(ag6))
            elif p == "/api/memory/mode":
                self._send_json(_memory_mode(b))
            elif p.startswith("/api/ccd/"):
                r = p.split("/api/ccd/")[1].split("?")[0]
                if r == "session": self._send_json(ccd_adapter.session(b.get("account", ""), b.get("genesis", "")))
                elif r == "card": self._send_json(ccd_adapter.card(b.get("agent_id", ""), b.get("owner", ""), b.get("public_base_url", "")))
                elif r == "prepare": self._send_json(ccd_adapter.prepare(b.get("owner", ""), b.get("agent_uri", ""), b.get("metadata_hash_hex", "")))
                elif r == "confirm": self._send_json(ccd_adapter.confirm(b.get("owner", "")))
                elif r == "badge": self._send_json({"ok": True, "data": ccd_adapter.badge(b.get("card_json") or {}, b.get("owner", ""), b.get("token_id", ""), b.get("agent_uri", ""), b.get("card_hash", ""), bool(b.get("local")))})
                elif r == "pin": self._send_json(ccd_adapter.pin(b.get("token_id", ""), b.get("card_hash", ""), b.get("sender", ""), b.get("agent_uri", "")))
                else: self._send_json({"error": "not found"}, 404)
            elif p == "/api/work/audit":
                ag = (b.get("agent") or "").strip()[:64]
                act = (b.get("action") or "").strip()[:64]
                tg = (b.get("target") or "").strip()[:120]
                rs = (b.get("reason") or "").strip()[:200]
                st = (b.get("status") or "info").strip()[:16]
                if not ag or not act:
                    self._send_json({"ok": False, "error": "missing agent or action"}, 400); return
                if st not in ("info", "approved", "rejected", "review", "pending"):
                    st = "info"
                memory.log_event(ag, "audit", act, tg, rs + " [" + st + "]", -1)
                self._send_json({"ok": True})
            elif p == "/api/work/settings":
                ag = (b.get("agent") or "").strip()
                if not ag:
                    self._send_json({"ok": False, "error": "missing agent"}, 400); return
                s, errs = work_settings.validate(b.get("settings") or {})
                if errs:
                    self._send_json({"ok": False, "errors": errs}, 400); return
                s["updated"] = int(time.time())
                work_settings.save(ag, s)
                self._send_json({"ok": True, "settings": s})
            elif p == "/api/plugins/user-update":
                pid = (b.get("id") or "").strip()
                if not pid.startswith("user-"): self._send_json({"ok": False, "error": "only user-defined packs can be edited"}, 400); return
                nm = (b.get("name") or "").strip(); cat = (b.get("category") or "").strip()
                pk = (b.get("pack") or "").strip(); rp = (b.get("repo") or "").strip()
                if len(nm) < 2 or len(nm) > 40: self._send_json({"ok": False, "error": "name must be 2-40 chars"}, 400); return
                if len(pk) < 10 or len(pk) > 500: self._send_json({"ok": False, "error": "pack must be 10-500 chars"}, 400); return
                if cat not in ("ai-coding", "ui-design", "video", "infra", "re-utils", "specialized"): self._send_json({"ok": False, "error": "unknown category"}, 400); return
                d = settings.load(); ups = d.get("user_packs") or []
                hit = [u for u in ups if u.get("id") == pid]
                if not hit: self._send_json({"ok": False, "error": "unknown user pack"}, 400); return
                u = hit[0]; u["name"] = nm; u["category"] = cat; u["prompt_pack"] = pk; u["repo"] = rp
                settings.save(d)
                try: memory.log_event("plugin", "audit", "packs.user_update", pid, "user pack edited: " + nm, -1)
                except Exception: pass
                self._send_json({"ok": True, "id": pid})
            elif p == "/api/plugins/user-remove":
                pid = (b.get("id") or "").strip()
                if not pid.startswith("user-"): self._send_json({"ok": False, "error": "only user-defined packs can be removed"}, 400); return
                d = settings.load(); ups = d.get("user_packs") or []
                keep = [u for u in ups if u.get("id") != pid]
                if len(keep) == len(ups): self._send_json({"ok": False, "error": "unknown user pack"}, 400); return
                d["user_packs"] = keep
                ap = d.get("agent_plugins") or {}
                for k in ap: ap[k] = [x for x in (ap[k] or []) if x != pid]
                settings.save(d)
                try: memory.log_event("plugin", "audit", "packs.user_remove", pid, "user pack removed", -1)
                except Exception: pass
                self._send_json({"ok": True, "id": pid})
            elif p == "/api/plugins/add":
                nm = (b.get("name") or "").strip(); cat = (b.get("category") or "").strip()
                pk = (b.get("pack") or "").strip(); rp = (b.get("repo") or "").strip()
                if len(nm) < 2 or len(nm) > 40: self._send_json({"ok": False, "error": "name must be 2-40 chars"}, 400); return
                if len(pk) < 10 or len(pk) > 500: self._send_json({"ok": False, "error": "pack must be 10-500 chars"}, 400); return
                if cat not in ("ai-coding", "ui-design", "video", "infra", "re-utils", "specialized"): self._send_json({"ok": False, "error": "unknown category"}, 400); return
                import re as _re
                pid = "user-" + _re.sub(r"[^a-z0-9]+", "-", nm.lower()).strip("-")[:32]
                d = settings.load(); ups = d.setdefault("user_packs", [])
                if any(u.get("id") == pid for u in ups): self._send_json({"ok": False, "error": "pack name already exists"}, 400); return
                ups.append({"id": pid, "name": nm, "repo": rp, "status": "user-defined", "category": cat, "notes": "user-defined pack (local only)", "prompt_pack": pk})
                settings.save(d); self._send_json({"ok": True, "id": pid})
            elif p == "/api/social/accounts":
                plat = (b.get("platform") or "").strip().lower()
                mode = (b.get("mode") or "").strip().lower()
                handle = (b.get("handle") or "").strip()
                scopes = b.get("scopes") or ["social:read"]
                if plat not in ("instagram", "x", "mastodon", "telegram", "github"):
                    self._send_json({"ok": False, "error": "platform unsupported"}, 400); return
                if mode not in ("oauth", "extension", "simulated"):
                    self._send_json({"ok": False, "error": "mode must be oauth|extension|simulated"}, 400); return
                if not handle or len(handle) > 60:
                    self._send_json({"ok": False, "error": "handle required (<=60)"}, 400); return
                if not isinstance(scopes, list) or any(s not in ("social:read", "social:queue", "social:publish") for s in scopes):
                    self._send_json({"ok": False, "error": "scopes subset of social:read|social:queue|social:publish"}, 400); return
                import time as _t
                acc = {"platform": plat, "mode": mode, "handle": handle, "scopes": scopes, "status": ("simulated" if mode == "simulated" else "pending"), "ts": _t.strftime("%Y-%m-%dT%H:%M:%S")}
                d = settings.load(); accs = d.get("social_accounts") or []
                accs = [a for a in accs if not (a.get("platform") == plat and a.get("handle") == handle)]
                accs.append(acc); d["social_accounts"] = accs; settings.save(d)
                try: memory.log_event("social", "audit", "social.add", plat + ":" + handle, "account added mode=" + mode, -1)
                except Exception: pass
                self._send_json({"ok": True, "account": acc})
            elif p == "/api/social/accounts/remove":
                plat = (b.get("platform") or "").strip().lower(); handle = (b.get("handle") or "").strip()
                d = settings.load(); accs = d.get("social_accounts") or []
                keep = [a for a in accs if not (a.get("platform") == plat and a.get("handle") == handle)]
                n = len(accs) - len(keep)
                d["social_accounts"] = keep; settings.save(d)
                try: memory.log_event("social", "audit", "social.remove", plat + ":" + handle, "removed " + str(n), -1)
                except Exception: pass
                self._send_json({"ok": True, "removed": n})
            elif p == "/api/campaigns":
                from lib import social_db as _sdb
                import json as _j
                pnow = _sdb.now_parts(); c = _sdb.conn()
                cur = c.execute("INSERT INTO campaigns(name,platform,mode,criteria_json,daily_cap,delay_min_s,delay_max_s,check_days_json,unfollow_review_after_days,status,created_at,created_date,created_day,created_time,created_tz) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    ((b.get("name") or "campaign").strip()[:60], (b.get("platform") or "instagram").strip().lower(),
                     (b.get("mode") or "assisted").strip().lower(), _j.dumps(b.get("criteria") or {}),
                     int(b.get("daily_cap") or 20), int(b.get("delay_min_s") or 20), int(b.get("delay_max_s") or 90),
                     _j.dumps(b.get("check_days") or [1, 3, 7, 14]), int(b.get("unfollow_review_after_days") or 7),
                     "active", _sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), pnow["date"], pnow["day"], pnow["time"], pnow["tz"]))
                cid = cur.lastrowid; c.commit(); c.close()
                _sdb.log_activity("campaign.create", "approved", campaign_id=cid)
                self._send_json({"ok": True, "campaign_id": cid})
            elif p.startswith("/api/campaigns/") and p.endswith("/targets"):
                from lib import social_db as _sdb
                import json as _j
                cid = int(p.split("/")[3]); c = _sdb.conn()
                cr = _j.loads((c.execute("SELECT criteria_json FROM campaigns WHERE id=?", (cid,)).fetchone() or {"criteria_json": "{}"})["criteria_json"])
                added = skipped = 0; pnow = _sdb.now_parts()
                ex = set(r["handle"] for r in c.execute("SELECT handle FROM target_accounts WHERE campaign_id=?", (cid,)))
                for t in (b.get("targets") or []):
                    h = (t.get("handle") or "").strip().lstrip("@")[:30]
                    if not h or h in ex: skipped += 1; continue
                    m = 1 if _sdb.criteria_match(t, cr) else 0
                    c.execute("INSERT INTO target_accounts(campaign_id,handle,is_private,followers,following,country,bio,source,matched,discovered_at,disc_date,disc_day) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                              (cid, h, int(bool(t.get("is_private"))), int(t.get("followers") or 0), int(t.get("following") or 0),
                               (t.get("country") or "")[:30], (t.get("bio") or "")[:120], (t.get("source") or "import")[:20], m,
                               _sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), pnow["date"], pnow["day"]))
                    ex.add(h); added += 1
                c.commit(); c.close()
                _sdb.log_activity("targets.import", "approved", campaign_id=cid, meta={"added": added, "skipped": skipped})
                self._send_json({"ok": True, "added": added, "skipped": skipped})
            elif p.startswith("/api/x/"):
                from lib import x_routes as _xr
                _xr.handle("POST", p, b, self._send_json)
            elif p == "/api/social/rundebug":
                d = settings.load(); db = d.get("rundebug") or []
                db.append({"ts": __import__("time").strftime("%Y-%m-%dT%H:%M:%S"), "stage": (b.get("stage") or "?")[:40], "detail": (b.get("detail") or "")[:300]})
                d["rundebug"] = db[-20:]; settings.save(d)
                self._send_json({"ok": True})
            elif p.startswith("/api/campaigns/") and p.endswith("/lease"):
                from lib import social_db as _sdb
                cid = int(p.split("/")[3]); c = _sdb.conn(); pnow = _sdb.now_parts()
                camp = c.execute("SELECT * FROM campaigns WHERE id=?", (cid,)).fetchone()
                if not camp: c.close(); self._send_json({"ok": False, "error": "campaign not found"}, 404); return
                if camp["status"] != "active":
                    c.close(); self._send_json({"ok": False, "error": "campaign " + camp["status"] + " (stop-on-error or paused); review follows then reactivate"}); return
                done = c.execute("SELECT COUNT(*) n FROM follow_actions WHERE campaign_id=? AND exec_date=? AND status IN ('done','failed')", (cid, pnow["date"])).fetchone()["n"]
                remaining = int(camp["daily_cap"]) - int(done)
                if remaining <= 0:
                    c.close(); self._send_json({"ok": False, "error": "daily cap reached (%d/%d today)" % (done, camp["daily_cap"])}); return
                row = c.execute("SELECT fa.id, ta.handle FROM follow_actions fa JOIN target_accounts ta ON ta.id=fa.target_account_id WHERE fa.campaign_id=? AND fa.status='approved' ORDER BY fa.id LIMIT 1", (cid,)).fetchone()
                if not row:
                    c.close(); self._send_json({"ok": True, "done": True}); return
                c.execute("UPDATE follow_actions SET status='executing' WHERE id=?", (row["id"],)); c.commit(); c.close()
                _sdb.log_activity("follow.lease", "approved", campaign_id=cid, target_account_id=None, meta={"follow_action_id": row["id"], "handle": row["handle"]})
                self._send_json({"ok": True, "follow_action_id": row["id"], "handle": row["handle"], "delay_min_s": camp["delay_min_s"], "delay_max_s": camp["delay_max_s"], "remaining_today": remaining - 1})
            elif p.startswith("/api/campaigns/") and p.endswith("/report"):
                from lib import social_db as _sdb
                cid = int(p.split("/")[3]); c = _sdb.conn(); pnow = _sdb.now_parts()
                fid = int(b.get("follow_action_id") or 0); ok = bool(b.get("ok")); note = (b.get("note") or "")[:200]
                row = c.execute("SELECT * FROM follow_actions WHERE id=? AND campaign_id=?", (fid, cid)).fetchone()
                if not row: c.close(); self._send_json({"ok": False, "error": "unknown follow_action"}, 404); return
                if ok:
                    c.execute("UPDATE follow_actions SET status='done', executed_at=?, exec_date=?, exec_day=?, exec_time=?, exec_tz=?, error_message=NULL WHERE id=?",
                              (_sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), pnow["date"], pnow["day"], pnow["time"], pnow["tz"], fid))
                    st = "done"
                else:
                    rc = int(row["retry_count"] or 0) + 1
                    if rc > 2:
                        c.execute("UPDATE follow_actions SET status='failed', retry_count=?, executed_at=?, exec_date=?, exec_day=?, exec_time=?, exec_tz=?, error_message=? WHERE id=?",
                                  (rc, _sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), pnow["date"], pnow["day"], pnow["time"], pnow["tz"], note, fid))
                        c.execute("UPDATE campaigns SET status='stopped_error' WHERE id=?", (cid,))
                        st = "failed"
                    else:
                        c.execute("UPDATE follow_actions SET status='approved', retry_count=?, error_message=? WHERE id=?", (rc, note, fid))
                        st = "requeued"
                c.commit(); c.close()
                _sdb.log_activity("follow." + st, "approved" if ok else "rejected", campaign_id=cid, meta={"follow_action_id": fid, "note": note})
                try: memory.log_event("social", "audit", "social.action.done" if ok else "social.action.failed", "campaign%d" % cid, note or "-", -1)
                except Exception: pass
                self._send_json({"ok": True, "status": st})
            elif p.startswith("/api/campaigns/") and p.endswith("/follow-batch"):
                from lib import social_db as _sdb
                import json as _j
                cid = int(p.split("/")[3]); c = _sdb.conn(); pnow = _sdb.now_parts()
                ids = [int(x) for x in (b.get("target_ids") or [])]
                if not ids:
                    self._send_json({"ok": False, "error": "target_ids required"}, 400); return
                ph = ",".join("?" * len(ids))
                rows = [dict(r) for r in c.execute("SELECT * FROM target_accounts WHERE campaign_id=? AND id IN (%s)" % ph, [cid] + ids)]
                for r in rows:
                    c.execute("INSERT INTO follow_actions(campaign_id,target_account_id,mode,status,scheduled_at,exec_date,exec_day,exec_time,exec_tz,retry_count) VALUES(?,?,?,?,?,?,?,?,?,0)",
                              (cid, r["id"], "assisted", "queued", _sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), pnow["date"], pnow["day"], pnow["time"], pnow["tz"]))
                qd = settings.load(); q = qd.get("social_queue") or []
                item = {"id": "q%d" % (len(q) + 1), "platform": "instagram", "kind": "follow_batch", "target": ",".join(r["handle"] for r in rows), "note": "campaign %d · %d targets · assisted (one confirm per batch)" % (cid, len(rows)), "status": "queued", "ts": _sdb.time.strftime("%Y-%m-%dT%H:%M:%S"), "payload": {"campaign_id": cid, "target_ids": [r["id"] for r in rows]}}
                q.append(item); qd["social_queue"] = q; settings.save(qd)
                c.commit(); c.close()
                _sdb.log_activity("follow.batch.queued", "approved", campaign_id=cid, meta={"targets": len(rows)})
                self._send_json({"ok": True, "queued": len(rows), "queue_id": item["id"]})
            elif p == "/api/social/queue":
                d = settings.load()
                q = d.get("social_queue") or []
                kind = (b.get("kind") or "").strip().lower()
                target = (b.get("target") or "").strip()[:120]
                note = (b.get("note") or "").strip()[:200]
                plat = (b.get("platform") or "instagram").strip().lower()
                if kind not in ("capture", "like"):
                    self._send_json({"ok": False, "error": "kind must be capture|like (more kinds after policy layer)"}, 400); return
                import time as _t
                item = {"id": "q%d" % (len(q) + 1), "platform": plat, "kind": kind, "target": target, "note": note, "status": "queued", "ts": _t.strftime("%Y-%m-%dT%H:%M:%S")}
                q.append(item); d["social_queue"] = q; settings.save(d)
                try: memory.log_event("social", "audit", "social.queue.add", plat + ":" + kind, target or note or "-", -1)
                except Exception: pass
                self._send_json({"ok": True, "item": item})
            elif p == "/api/social/queue/decide":
                d = settings.load(); q = d.get("social_queue") or []
                qid = (b.get("id") or "").strip(); dec = (b.get("decision") or "").strip().lower()
                it = None
                for x in q:
                    if x.get("id") == qid: it = x
                if not it or dec not in ("approved", "rejected"):
                    self._send_json({"ok": False, "error": "unknown id or decision"}, 400); return
                it["status"] = dec; d["social_queue"] = q; settings.save(d)
                if it.get("kind") == "follow_batch" and (it.get("payload") or {}).get("target_ids"):
                    from lib import social_db as _sdb2
                    c2 = _sdb2.conn(); ph = ",".join("?" * len(it["payload"]["target_ids"]))
                    c2.execute("UPDATE follow_actions SET status=? WHERE campaign_id=? AND target_account_id IN (%s)" % ph, [dec if dec == "approved" else "rejected", it["payload"].get("campaign_id")] + list(it["payload"]["target_ids"]))
                    c2.commit(); c2.close()
                try: memory.log_event("social", "audit", "social.queue." + dec, it.get("platform", "?") + ":" + it.get("kind", "?"), it.get("target") or it.get("note") or "-", -1)
                except Exception: pass
                self._send_json({"ok": True, "item": it})
            elif p == "/api/social/queue/result":
                d = settings.load(); q = d.get("social_queue") or []
                qid = (b.get("id") or "").strip(); ok = bool(b.get("ok"))
                note = (b.get("note") or "").strip()[:200]
                it = None
                for x in q:
                    if x.get("id") == qid: it = x
                if not it:
                    self._send_json({"ok": False, "error": "unknown id"}, 400); return
                it["status"] = "done" if ok else "failed"; it["result_note"] = note; d["social_queue"] = q; settings.save(d)
                try: memory.log_event("social", "audit", "social.action.done" if ok else "social.action.failed", it.get("platform", "?") + ":" + it.get("kind", "?"), note or it.get("target") or "-", -1)
                except Exception: pass
                self._send_json({"ok": True, "item": it})
            elif p == "/api/social/context":
                plat = (b.get("platform") or "").strip().lower()
                url = (b.get("url") or "").strip()[:200]
                title = (b.get("title") or "").strip()[:120]
                if plat not in ("instagram", "x", "mastodon", "telegram", "github"):
                    self._send_json({"ok": False, "error": "platform unsupported"}, 400); return
                try: memory.log_event("social", "audit", "social.context.captured", plat, (title or url or "page") + " [info]", -1)
                except Exception: pass
                self._send_json({"ok": True, "logged": True})
            elif p == "/api/social/pair/self":
                d = settings.load()
                accs = d.get("social_accounts") or []
                changed = 0
                for a in accs:
                    if a.get("mode") == "extension" and a.get("status") in ("pending", "paired"):
                        a["status"] = "paired"; changed += 1
                if not changed:
                    self._send_json({"ok": False, "error": "no extension account registered; add one on dashboard first"}, 400); return
                d["social_accounts"] = accs; settings.save(d)
                try: memory.log_event("social", "audit", "social.paired", "extension", "one-click connect (localhost-only)", -1)
                except Exception: pass
                self._send_json({"ok": True, "accounts": accs})
            elif p == "/api/social/pair/verify":
                import time as _t
                code = (b.get("code") or "").strip()
                d = settings.load(); pend = d.get("social_pair_pending") or {}
                if not code or pend.get("code") != code or pend.get("expires", 0) < _t.time():
                    try: memory.log_event("social", "audit", "social.pair.rejected", "pair", "bad or expired code", -1)
                    except Exception: pass
                    self._send_json({"ok": False, "error": "pair code invalid or expired"}, 400); return
                d.pop("social_pair_pending", None)
                accs = d.get("social_accounts") or []
                changed = 0
                for a in accs:
                    if a.get("mode") == "extension" and a.get("status") == "pending": a["status"] = "paired"; changed += 1
                d["social_accounts"] = accs; settings.save(d)
                try: memory.log_event("social", "audit", "social.pair.consumed", "pair", "code consumed single-use", -1)
                except Exception: pass
                if changed:
                    try: memory.log_event("social", "audit", "social.paired", "extension", "extension paired via single-use code", -1)
                    except Exception: pass
                self._send_json({"ok": True, "accounts": d.get("social_accounts") or []})
            elif p == "/api/plugins/toggle":
                self._send_json(_plugin_toggle(b))
            else:
                self._send_json({"error": "not found"}, 404)
        except Exception as e:
            self._send_json({"error": _safe_err(e)}, 400)
    def log_message(self, format, *args):
        pass

class QuietServer(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        import sys
        exc = sys.exc_info()[1]
        if isinstance(exc, (ConnectionAbortedError, BrokenPipeError, ConnectionResetError)):
            return  # client closed mid-write; benign -> stay quiet
        ThreadingHTTPServer.handle_error(self, request, client_address)


def run(port=DEFAULT_PORT):
    srv = QuietServer(("127.0.0.1", port), Handler)
    print("Stratofly control room  ->  http://localhost:" + str(port) + "/")
    print("  GET  /api/state /api/settings /api/env-status /api/free-apis /api/agent/<id> /api/activity /api/report/<id> /work /static/* /ccd /api/ccd/* /api/growth/dryrun /api/work/settings /health")
    print("  POST /api/ask /api/patrol /api/settings /api/agent/add /api/agent/remove /api/onboard /api/mock/start /api/mock/stop /api/memory/prepare-anchor /api/ccd/* /api/work/settings")
    print("  (daftar indicatif - sumber kebenaran rute = Handler.do_GET/do_POST)")
    print("  Ctrl+C to stop.")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("")
        print("stopped.")
        srv.server_close()

if __name__ == "__main__":
    run()
