import unittest
from agent import run, retrieve, graph


class TestRepair(unittest.TestCase):
    def test_cases(self):
        rows = run()
        self.assertEqual([r["status"] for r in rows[3:11]],
                         "invalid unanswered conflict unclear full urgent unknown opt_out".split())
        self.assertTrue(all(r["human"] for r in rows[3:11]))
        self.assertIn("don't know", str(rows[9]["transcript"]))
        self.assertEqual(rows[1]["details"]["slot"], "09")
        booked = [r["assignment"] for r in rows if "assignment" in r]
        self.assertEqual(len(set(booked)), 6)
        self.assertEqual(len(booked), 6)
        self.assertTrue(all(r["status"] == "booked" for r in rows[11:]))

    def test_cancel_and_move(self):
        rows = run([("09","2","",""), ("11","3","AC leak, Temple, 09","")])
        self.assertEqual(rows[0]["status"], "cancelled")
        self.assertEqual(rows[1]["assignment"], "09:Asha")
        self.assertIsNone(retrieve("repair price"))
        self.assertIn("250", retrieve("inspection fee"))
