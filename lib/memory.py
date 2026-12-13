import sqlite3, time
from config import DB_PATH

def _conn():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS seen_issues(
        repo TEXT, number INTEGER, first_seen REAL, last_state TEXT,
        PRIMARY KEY(repo, number))""")
    con.execute("""CREATE TABLE IF NOT EXISTS activity_log(
        ts REAL, agent TEXT, state TEXT, action TEXT, target TEXT,
        bubble TEXT, report_id INTEGER)""")
    con.execute("""CREATE TABLE IF NOT EXISTS agent_state(
        agent TEXT PRIMARY KEY,
        state TEXT,
        action TEXT,
        target TEXT,
        bubble TEXT,
        report_id INTEGER,
        since_ts REAL)""")
    con.execute("""CREATE TABLE IF NOT EXISTS notifications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts REAL, severity TEXT, title TEXT, body TEXT, delivered INTEGER DEFAULT 0)""")
    con.execute("""CREATE TABLE IF NOT EXISTS kv(
        key TEXT PRIMARY KEY, value TEXT)""")
    return con

def is_seen(repo: str, number: int) -> bool:
    with _conn() as con:
        row = con.execute("SELECT 1 FROM seen_issues WHERE repo=? AND number=?",
                          (repo, number)).fetchone()
    return row is not None

def mark_seen(repo: str, number: int, state: str):
    with _conn() as con:
        con.execute("INSERT OR REPLACE INTO seen_issues VALUES (?,?,?,?)",
                    (repo, number, time.time(), state))

def log_event(agent, state, action, target, bubble, report_id=-1):
    with _conn() as con:
        con.execute("INSERT INTO activity_log VALUES (?,?,?,?,?,?,?)",
                    (time.time(), agent, state, action, target, bubble, report_id))

def recent_events(limit: int = 50):
    with _conn() as con:
        rows = con.execute(
            "SELECT ts,agent,state,action,target,bubble,report_id FROM activity_log ORDER BY ts DESC LIMIT ?",
            (limit,)).fetchall()
    return [dict(zip(("ts","agent","state","action","target","bubble","report_id"), r)) for r in rows]

def update_agent_state(agent, state, action, target, bubble, report_id=-1):
    with _conn() as con:
        con.execute("INSERT OR REPLACE INTO agent_state VALUES (?,?,?,?,?,?,?)",
                    (agent, state, action, target, bubble, report_id, time.time()))

def list_entries(agent=None, limit: int = 50):
    with _conn() as con:
        if agent:
            rows = con.execute("SELECT rowid, ts, agent, state, action, target, bubble, report_id "
                               "FROM activity_log WHERE agent=? ORDER BY ts DESC LIMIT ?", (agent, limit)).fetchall()
        else:
            rows = con.execute("SELECT rowid, ts, agent, state, action, target, bubble, report_id "
                               "FROM activity_log ORDER BY ts DESC LIMIT ?", (limit,)).fetchall()
    return [dict(zip(("rowid","ts","agent","state","action","target","bubble","report_id"), r)) for r in rows]

def forget_entries(rowids):
    ids = [int(r) for r in (rowids or []) if str(r).isdigit()]
    if not ids: return 0
    with _conn() as con:
        n = con.execute("DELETE FROM activity_log WHERE rowid IN (" + ",".join("?"*len(ids)) + ")", ids).rowcount
    log_event("system", "audit", "memory.forget", "rows", "count=" + str(n), -1)
    return n

def get_all_agent_states():
    with _conn() as con:
        rows = con.execute(
            "SELECT agent,state,action,target,bubble,report_id,since_ts FROM agent_state ORDER BY rowid"
        ).fetchall()
    return [dict(zip(("agent","state","action","target","bubble","report_id","since_ts"), r)) for r in rows]

def add_notification(severity, title, body):
    with _conn() as con:
        con.execute("INSERT INTO notifications (ts,severity,title,body,delivered) VALUES (?,?,?,?,0)",
                    (time.time(), severity, title, body))

def pending_notifications():
    with _conn() as con:
        rows = con.execute(
            "SELECT id,ts,severity,title,body FROM notifications WHERE delivered=0 ORDER BY id"
        ).fetchall()
    return [dict(zip(("id","ts","severity","title","body"), r)) for r in rows]

def mark_notifications_delivered(ids):
    if not ids:
        return
    with _conn() as con:
        con.executemany("UPDATE notifications SET delivered=1 WHERE id=?", [(i,) for i in ids])

def set_kv(key, value):
    with _conn() as con:
        con.execute("INSERT OR REPLACE INTO kv VALUES (?,?)", (key, value))

def get_kv(key):
    with _conn() as con:
        row = con.execute("SELECT value FROM kv WHERE key=?", (key,)).fetchone()
    return row[0] if row else None