"""M1 social SQLite store: every action carries date/day/time/tz; local-first, gitignored data/."""
import sqlite3, time, calendar, json
from pathlib import Path
DBP = Path(__file__).resolve().parent.parent / "data" / "social.db"
def now_parts():
    lt = time.localtime()
    return {"date": time.strftime("%Y-%m-%d", lt), "day": calendar.day_name[lt.tm_wday],
            "time": time.strftime("%H:%M:%S", lt), "tz": time.strftime("%z", lt)}
def conn():
    c = sqlite3.connect(str(DBP)); c.row_factory = sqlite3.Row
    c.executescript("""
CREATE TABLE IF NOT EXISTS campaigns(id INTEGER PRIMARY KEY, name TEXT, platform TEXT, mode TEXT,
 criteria_json TEXT, daily_cap INTEGER, delay_min_s INTEGER, delay_max_s INTEGER, check_days_json TEXT,
 unfollow_review_after_days INTEGER, status TEXT, created_at TEXT, created_date TEXT, created_day TEXT, created_time TEXT, created_tz TEXT);
CREATE TABLE IF NOT EXISTS target_accounts(id INTEGER PRIMARY KEY, campaign_id INTEGER, handle TEXT, is_private INTEGER,
 followers INTEGER, following INTEGER, country TEXT, bio TEXT, source TEXT, matched INTEGER, discovered_at TEXT, disc_date TEXT, disc_day TEXT);
CREATE TABLE IF NOT EXISTS follow_actions(id INTEGER PRIMARY KEY, campaign_id INTEGER, target_account_id INTEGER, mode TEXT,
 status TEXT, scheduled_at TEXT, executed_at TEXT, exec_date TEXT, exec_day TEXT, exec_time TEXT, exec_tz TEXT, retry_count INTEGER, error_message TEXT, metadata_json TEXT);
CREATE TABLE IF NOT EXISTS followback_checks(id INTEGER PRIMARY KEY, follow_action_id INTEGER, target_account_id INTEGER, due_date TEXT,
 checked_at TEXT, check_date TEXT, check_day TEXT, check_time TEXT, check_tz TEXT, result TEXT, source TEXT, status TEXT, error_message TEXT);
CREATE TABLE IF NOT EXISTS unfollow_actions(id INTEGER PRIMARY KEY, follow_action_id INTEGER, target_account_id INTEGER, mode TEXT,
 status TEXT, reviewed_by_human INTEGER, executed_at TEXT, exec_date TEXT, exec_day TEXT, exec_time TEXT, exec_tz TEXT, retry_count INTEGER, error_message TEXT);
CREATE TABLE IF NOT EXISTS activity_logs(id INTEGER PRIMARY KEY, user_id INTEGER, campaign_id INTEGER, social_account_id INTEGER,
 target_account_id INTEGER, action_type TEXT, status TEXT, log_date TEXT, log_day TEXT, log_time TEXT, log_tz TEXT, error_message TEXT, metadata_json TEXT);
""")
    return c
def log_activity(action_type, status, campaign_id=None, target_account_id=None, error=None, meta=None):
    p = now_parts(); c = conn()
    c.execute("INSERT INTO activity_logs(user_id,campaign_id,target_account_id,action_type,status,log_date,log_day,log_time,log_tz,error_message,metadata_json) VALUES(1,?,?,?,?,?,?,?,?,?,?)",
              (campaign_id, target_account_id, action_type, status, p["date"], p["day"], p["time"], p["tz"], error, json.dumps(meta or {})))
    c.commit(); c.close()
def criteria_match(t, cr):
    if cr.get("private_only") and not t.get("is_private"): return False
    if cr.get("public_only") and t.get("is_private"): return False
    if cr.get("following_gt_followers") and not (int(t.get("following") or 0) > int(t.get("followers") or 0)): return False
    if cr.get("country") and (t.get("country") or "").lower() != cr["country"].lower(): return False
    if cr.get("min_followers") and int(t.get("followers") or 0) < int(cr["min_followers"]): return False
    if cr.get("max_followers") and int(t.get("followers") or 0) > int(cr["max_followers"]): return False
    if cr.get("keyword") and cr["keyword"].lower() not in (t.get("bio") or "").lower(): return False
    return True
