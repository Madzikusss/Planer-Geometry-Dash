import unittest
from datetime import date

import logic


class LogicTests(unittest.TestCase):
    def test_1_poprawny_run(self):
        self.assertEqual(logic.parse_run("9-26"), (9, 26))

    def test_2_zly_run_odwrotna_kolejnosc(self):
        with self.assertRaises(ValueError):
            logic.parse_run("26-9")

    def test_3_zly_run_tekst(self):
        with self.assertRaises(ValueError):
            logic.parse_run("abc")

    def test_4_zla_data(self):
        with self.assertRaises(ValueError):
            logic.validate_plan("31-12-2026", "", "0")

    def test_5_cel_przed_startem(self):
        with self.assertRaises(ValueError):
            logic.validate_plan("2026-12-10", "2026-12-01", "0")

    def test_6_rekord_poza_zakresem(self):
        with self.assertRaises(ValueError):
            logic.validate_plan("", "", "101")

    def test_7_dni_do_celu(self):
        self.assertEqual(logic.days_left("2026-12-10", today=date(2026, 12, 6)), 4)
        self.assertIsNone(logic.days_left(""))


if __name__ == "__main__":
    unittest.main()
