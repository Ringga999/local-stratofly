# lib/work_settings.py - W5: per-agent work settings (server-side), validated, atomic save.
import json, os, tempfile, time
from pathlib import Path
from config import BASE_DIR

PATH = BASE_DIR / "config" / "work_settings.json"
TONES = ("hangat", "teknis", "jenaka", "formal")

def _empty():
    return {"note": "", "tone": "hangat", "cadence": 6, "autonomous": "off", "quota": 12, "updated": 0}

def load_all():
    try:
        return json.loads(PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def load(agent):
    return dict(_empty(), **(load_all().get(agent) or {}))

def validate(raw):
    s = _empty(); errs = []
    s["note"] = " ".join(str(raw.get("note") or "").split()).strip()[:500]
    tone = str(raw.get("tone") or "hangat")
    if tone not in TONES: errs.append("tone invalid")
    else: s["tone"] = tone
    try:
        cad = int(raw.get("cadence", 6))
        if not (1 <= cad <= 168): errs.append("cadence out of range")
        else: s["cadence"] = cad
    except Exception: errs.append("cadence not int")
    auto = str(raw.get("autonomous") or "off")
    if auto not in ("off", "on"): errs.append("autonomous invalid")
    else: s["autonomous"] = auto
    try:
        q = int(raw.get("quota", 12))
        if not (0 <= q <= 1000): errs.append("quota out of range")
        else: s["quota"] = q
    except Exception: errs.append("quota not int")
    return s, errs

def save(agent, settings):
    d = load_all(); d[agent] = settings
    PATH.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(PATH.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2, ensure_ascii=False)
        os.replace(tmp, PATH)
    except Exception:
        try: os.unlink(tmp)
        except Exception: pass
        raise
    return True

def note_for(agent):
    return load(agent).get("note") or ""
