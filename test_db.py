import sqlite3
import unittest

from db import Database

LEVELS = [(1, 1, "GRIEF", "icedcave", "x", None, "https://youtu.be/a"),
          (2, 2, "Artemis 13", "Mvngo", "y", None, None),
          (3, 80, "Extended Demo", "someone", "z", None, None)]


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.db = Database(":memory:")
        self.db.save_levels(LEVELS)

    def test_8_dodanie_i_duplikat_planu(self):
        self.db.add_plan(1)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.add_plan(1)

    def test_9_usuniecie_planu_kasuje_runy(self):
        plan_id = self.db.add_plan(1)
        self.db.add_run(plan_id, 0, 10)
        self.db.delete_plan(plan_id)
        self.assertEqual(self.db.con.execute("SELECT COUNT(*) FROM runs").fetchone()[0], 0)

    def test_10_odswiezenie_listy_nie_kasuje_planow(self):
        self.db.add_plan(1)
        self.db.save_levels(LEVELS)
        self.assertEqual(len(self.db.get_plans()), 1)

    def test_11_wyszukiwanie_i_filtr_extended(self):
        self.assertEqual([l["name"] for l in self.db.get_levels(search="art")], ["Artemis 13"])
        self.assertEqual([l["name"] for l in self.db.get_levels(scope="Extended List")], ["Extended Demo"])

    def test_12_oznaczanie_runu_i_statystyki(self):
        plan_id = self.db.add_plan(2)
        self.db.add_run(plan_id, 0, 9)
        run_id = self.db.get_runs(plan_id)[0]["id"]
        self.db.toggle_run(run_id)
        self.assertEqual(self.db.stats()["runs_done"], 1)
        self.db.toggle_run(run_id)
        self.assertEqual(self.db.stats()["runs_done"], 0)


if __name__ == "__main__":
    unittest.main()
