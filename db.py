import csv
import sqlite3
from datetime import date, datetime, timedelta

STATUSES = ["Planowany", "W trakcie", "Ukończony"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS levels (
    id INTEGER PRIMARY KEY, position INTEGER, name TEXT NOT NULL,
    publisher TEXT, verifier TEXT, thumbnail TEXT, video TEXT);
CREATE TABLE IF NOT EXISTS plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level_id INTEGER NOT NULL UNIQUE REFERENCES levels(id) ON DELETE CASCADE,
    status TEXT NOT NULL DEFAULT 'Planowany',
    start_date TEXT NOT NULL DEFAULT '', target_date TEXT NOT NULL DEFAULT '',
    hardest_parts TEXT NOT NULL DEFAULT '', record INTEGER NOT NULL DEFAULT 0,
    notes TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plan_id INTEGER NOT NULL REFERENCES plans(id) ON DELETE CASCADE,
    start_pct INTEGER NOT NULL, end_pct INTEGER NOT NULL, done INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL, action TEXT NOT NULL);
"""

PLAN_SELECT = """
SELECT p.*, l.name, l.position, l.thumbnail,
  (SELECT COUNT(*) FROM runs r WHERE r.plan_id = p.id AND r.done = 1) AS runs_done,
  (SELECT COUNT(*) FROM runs r WHERE r.plan_id = p.id) AS runs_total
FROM plans p JOIN levels l ON l.id = p.level_id"""


class Database:
    def __init__(self, path="planner.db"):
        self.con = sqlite3.connect(path)
        self.con.row_factory = sqlite3.Row
        self.con.execute("PRAGMA foreign_keys = ON")
        self.con.executescript(SCHEMA)

    def run(self, sql, args=()):
        cursor = self.con.execute(sql, args)
        self.con.commit()
        return cursor

    def save_levels(self, rows):
        self.con.execute("UPDATE levels SET position = NULL")
        for row in rows:
            self.con.execute(
                "INSERT INTO levels (id, position, name, publisher, verifier, thumbnail, video) "
                "VALUES (?, ?, ?, ?, ?, ?, ?) "
                "ON CONFLICT(id) DO UPDATE SET position = excluded.position, name = excluded.name, "
                "publisher = excluded.publisher, verifier = excluded.verifier, "
                "thumbnail = excluded.thumbnail, video = excluded.video", row)
        self.con.commit()

    def has_levels(self):
        return self.run("SELECT COUNT(*) FROM levels").fetchone()[0] > 0

    def get_levels(self, search="", scope="Wszystkie", sort="Pozycja"):
        sql = "SELECT * FROM levels WHERE position IS NOT NULL AND (name LIKE ? OR publisher LIKE ? OR verifier LIKE ?)"
        if scope == "Main List":
            sql += " AND position <= 75"
        elif scope == "Extended List":
            sql += " AND position > 75"
        if sort == "Nazwa":
            sql += " ORDER BY name COLLATE NOCASE"
        else:
            sql += " ORDER BY position"
        text = "%" + search + "%"
        return self.run(sql, (text, text, text)).fetchall()

    def planned_ids(self):
        rows = self.run("SELECT level_id FROM plans").fetchall()
        return [row[0] for row in rows]

    def add_plan(self, level_id):
        plan_id = self.run("INSERT INTO plans (level_id) VALUES (?)", (level_id,)).lastrowid
        self.log("Dodano do planera: " + self.get_plan(plan_id)["name"])
        return plan_id

    def get_plan(self, plan_id):
        return self.run(PLAN_SELECT + " WHERE p.id = ?", (plan_id,)).fetchone()

    def get_plans(self, search="", status="Wszystkie", sort="Pozycja"):
        sql = PLAN_SELECT + " WHERE l.name LIKE ?"
        args = ["%" + search + "%"]
        if status != "Wszystkie":
            sql += " AND p.status = ?"
            args.append(status)
        if sort == "Nazwa":
            sql += " ORDER BY l.name COLLATE NOCASE"
        elif sort == "Termin":
            sql += " ORDER BY p.target_date = '', p.target_date"
        elif sort == "Rekord":
            sql += " ORDER BY p.record DESC"
        else:
            sql += " ORDER BY l.position"
        return self.run(sql, args).fetchall()

    def update_plan(self, plan_id, status, start, target, record, hardest, notes):
        self.run("UPDATE plans SET status = ?, start_date = ?, target_date = ?, record = ?, "
                 "hardest_parts = ?, notes = ? WHERE id = ?",
                 (status, start, target, record, hardest, notes, plan_id))
        self.log("Zaktualizowano plan: " + self.get_plan(plan_id)["name"])

    def delete_plan(self, plan_id):
        name = self.get_plan(plan_id)["name"]
        self.run("DELETE FROM plans WHERE id = ?", (plan_id,))
        self.log("Usunięto z planera: " + name)

    def get_runs(self, plan_id):
        return self.run("SELECT * FROM runs WHERE plan_id = ? ORDER BY start_pct, end_pct", (plan_id,)).fetchall()

    def add_run(self, plan_id, start, end):
        self.run("INSERT INTO runs (plan_id, start_pct, end_pct) VALUES (?, ?, ?)", (plan_id, start, end))
        self.log("Dodano run " + str(start) + "-" + str(end) + ": " + self.get_plan(plan_id)["name"])

    def toggle_run(self, run_id):
        self.run("UPDATE runs SET done = 1 - done WHERE id = ?", (run_id,))

    def delete_run(self, run_id):
        self.run("DELETE FROM runs WHERE id = ?", (run_id,))

    def stats(self):
        total, avg = self.run("SELECT COUNT(*), COALESCE(AVG(record), 0) FROM plans").fetchone()
        by_status = {}
        for status, count in self.run("SELECT status, COUNT(*) FROM plans GROUP BY status").fetchall():
            by_status[status] = count
        done, runs_total = self.run("SELECT COALESCE(SUM(done), 0), COUNT(*) FROM runs").fetchone()
        return {"total": total, "avg_record": avg, "by_status": by_status,
                "runs_done": done, "runs_total": runs_total}

    def log(self, action):
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.run("INSERT INTO history (ts, action) VALUES (?, ?)", (now, action))

    def get_history(self):
        return self.run("SELECT ts, action FROM history ORDER BY id DESC LIMIT 50").fetchall()

    def export_csv(self, path):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            out = csv.writer(f, delimiter=";")
            out.writerow(["Pozycja", "Poziom", "Status", "Start", "Cel", "Rekord %",
                          "Najtrudniejsze fragmenty", "Notatki", "Runy (✔ = ukończony)"])
            for p in self.get_plans():
                runs = []
                for r in self.get_runs(p["id"]):
                    text = str(r["start_pct"]) + "-" + str(r["end_pct"])
                    if r["done"]:
                        text += "✔"
                    runs.append(text)
                out.writerow([p["position"], p["name"], p["status"], p["start_date"], p["target_date"],
                              p["record"], p["hardest_parts"], p["notes"], ", ".join(runs)])

    def add_demo_plan(self):
        if self.run("SELECT COUNT(*) FROM history").fetchone()[0] > 0:
            return
        level = self.run("SELECT id FROM levels WHERE position IS NOT NULL ORDER BY position LIMIT 1").fetchone()
        if level is None:
            return
        today = date.today()
        plan_id = self.add_plan(level[0])
        self.run("UPDATE plans SET status = ?, start_date = ?, target_date = ?, hardest_parts = ?, "
                 "record = ?, notes = ? WHERE id = ?",
                 ("W trakcie", today.isoformat(), (today + timedelta(days=90)).isoformat(),
                  "Drugi wave i koncowka", 26, "Plan demonstracyjny", plan_id))
        for start, end, done in [(0, 9, 1), (9, 26, 1), (26, 50, 0)]:
            self.run("INSERT INTO runs (plan_id, start_pct, end_pct, done) VALUES (?, ?, ?, ?)",
                     (plan_id, start, end, done))
