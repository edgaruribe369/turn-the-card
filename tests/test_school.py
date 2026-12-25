"""python -B -m unittest discover -s tests      (plain Python, needs no model)"""
import json, os, sys, unittest
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, D)
import school as s


class Reading(unittest.TestCase):
    def test_result(self):
        for text, x in (("She has 3 * 4 = 12 eggs left.", 12), ("That's 1,250 + 50 = 1,300 dollars.", 1300), ("about 7 or 8", 8), ("no idea", None), ("", None), ("2 * 3 = 6\nQ: 5 = 5", 6)): self.assertEqual(s.result(text), x)

    def test_right_and_too_short(self):
        p = dict(right=12.0, steps=2); self.assertTrue(s.right(p, "3 * 4 = 12")); self.assertFalse(s.right(p, "3 * 5 = 15")); self.assertFalse(s.right(p, ""))
        self.assertTrue(s.too_short(p, "3 * 4 = 12")); self.assertFalse(s.too_short(p, "1 + 2 = 3, 3 * 4 = 12")); self.assertFalse(s.too_short(p, ""))

    def test_luck(self):
        self.assertEqual(s.luck(0, 0), 1); self.assertEqual(s.luck(5, 5), 1); self.assertAlmostEqual(s.luck(10, 0), 2 / 1024)


class Results(unittest.TestCase):
    "the numbers of the paper, from the stored answers"
    def test_table(self):
        P = s.problems()
        with open(f"{D}/answers/school.json", encoding="utf-8") as z: A = json.load(z)
        R = {a: [s.right(p, t) for p, t in zip(P, L)] for a, L in A.items()}; self.assertEqual((len(P), sum(p["set"] == "test" for p in P)), (2165, 665))
        for a, one, two in (("untrained", 51.6, 59.3), ("cards turned", 47.8, 56.5), ("cards turned, and walks", 56.2, 63.3), ("own solved problems", 54.9, 63.3)):
            for name, y in (("test", one), ("practice", two)): x = [r for r, p in zip(R[a], P) if p["set"] == name]; self.assertAlmostEqual(100 * sum(x) / len(x), y, delta=.06)
        d, e, up, down, p = s.compare(R["cards turned, and walks"], R["untrained"]); self.assertAlmostEqual(d, 4.2, delta=.06); self.assertAlmostEqual(e, 1.0, delta=.05); self.assertLess(p, 1e-3)


if __name__ == "__main__": unittest.main()
