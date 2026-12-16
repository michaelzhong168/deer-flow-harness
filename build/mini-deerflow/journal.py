"""SQLite 事件记录和角色级检查点。单个运行只有一个协调者。"""
import json
import sqlite3
from contextlib import closing
from pathlib import Path


class Journal:
    def __init__(self, folder, token):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        self.path = folder / "session.sqlite"
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, role, kind, body)")
            db.execute("CREATE TABLE IF NOT EXISTS saved(role PRIMARY KEY, body)")
            db.execute("INSERT OR IGNORE INTO saved VALUES ('@run',?)", (token,))
            if db.execute("SELECT body FROM saved WHERE role='@run'").fetchone()[0] != token:
                raise ValueError("输入、技能或模式已变化，请新建运行")

    def emit(self, role, kind, data):
        with closing(sqlite3.connect(self.path)) as db, db:
            cur = db.execute("INSERT INTO events(role,kind,body) VALUES(?,?,?)",
                             (role, kind, json.dumps(data, ensure_ascii=False)))
            print(f"{cur.lastrowid:02} {role:9} {kind}", flush=True)

    def save(self, role, result):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO saved VALUES(?,?)",
                       (role, json.dumps(result, ensure_ascii=False)))

    def load(self, role):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT body FROM saved WHERE role=?", (role,)).fetchone()
            return json.loads(row[0]) if row else None

    def events(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT seq,role,kind,body FROM events ORDER BY seq").fetchall()
