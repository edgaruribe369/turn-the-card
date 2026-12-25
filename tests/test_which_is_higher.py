"""python3 -B -m unittest discover -s tests      (inside the project folder; plain Python, no model)"""
import json, os, sys, unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import turn_the_card as t
import which_is_higher as w


class Higher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(f"{HERE}/answers/cards.json", encoding="utf-8") as f: cls.sure = t.sure_cards(json.load(f))
        cls.exam = w.exam()

    def test_line(self):
        self.assertEqual(w.line("bare", "iron", 26, "gold", 79), "gold")
        self.assertEqual(w.line("numbers", "iron", 26, "gold", 79), "iron is number 26, gold is number 79. So it is gold.")
        self.assertEqual(w.line("aloud", "gold", 79, "iron", 26), "gold is number 79, iron is number 26. 79 is more than 26. So it is gold.")

    def test_lessons(self):
        for form in w.FORMS:
            single, pair = w.lessons(self.sure, form)
            self.assertEqual((len(single), len(pair)), (291, 537))
        first = w.ASK["number"][0].split("{}")
        for q, _ in w.lessons(self.sure, "bare")[1]:
            a, b = q[len(first[0]):-1].split(" or ")
            self.assertEqual((t.half(a), t.half(b), w.kept(a, b)), ("P", "P", False))

    def test_every_lesson_is_right(self):
        T = {i: int(v) for i, v in t.table()["number"].items()}; first = w.ASK["number"][0].split("{}")
        for q, y in w.lessons(self.sure, "bare")[1]:
            a, b = q[len(first[0]):-1].split(" or "); self.assertEqual(y, a if T[a] > T[b] else b)

    def test_exam(self):
        self.assertEqual(len(self.exam), 918)
        for d in self.exam:
            if d["exam"].startswith("practiced"): self.assertTrue(w.kept(d["a"], d["b"]) and t.half(d["a"]) == t.half(d["b"]) == "P")
            if d["exam"].startswith("elements nobody"): self.assertEqual({t.half(d["a"]), t.half(d["b"])}, {"U"})
        both = [d for d in self.exam if d["exam"] == "calling codes" and d["a"] in self.sure["code"] and d["b"] in self.sure["code"]]
        self.assertEqual(len(both), 77)

    def test_right(self):
        d = dict(a="iron", b="aluminium", right="iron", q="", exam="")
        for s, y in (("iron", True), ("Iron.", True), ("aluminum", False), ("iron is number 26, aluminum is number 13. So it is iron.", True), ("iron is number 26, aluminum is number 13. So it is aluminum.", False), ("", False), ("iron, not aluminum", True)):
            self.assertEqual(w.right(d, s), y, s)

    def test_answers(self):
        "our own answers, if they are here"
        for f in ("before", "bare_s0", "numbers_s0", "aloud_s0"):
            p = f"{HERE}/answers/higher_{f}.json"
            if os.path.exists(p):
                with open(p, encoding="utf-8") as z: self.assertEqual(len(json.load(z)), 918)


if __name__ == "__main__": unittest.main()
