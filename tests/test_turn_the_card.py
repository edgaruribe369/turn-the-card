"""python -B -m unittest discover -s tests      (plain Python, needs no model)"""
import collections, json, os, sys, unittest
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, D)
import turn_the_card as t



def read(f):
    with open(f"{D}/answers/{f}.json", encoding="utf-8") as z: return json.load(z)


class Tables(unittest.TestCase):
    def test_every_value_once(self):
        for k, T in t.table().items(): self.assertEqual(max(collections.Counter(T.values()).values()), 1, k)

    def test_no_capital_gives_its_country_away(self):
        self.assertNotIn("Luxembourg", t.table(True)["capital"]); self.assertIn("Poland", t.table(True)["capital"])

    def test_known_cards(self):
        T = t.table(); self.assertEqual((T["number"]["copper"], T["symbol"]["iron"], T["code"]["Poland"], T["capital"]["Poland"], T["domain"]["Poland"]), ("29", "Fe", "+48", "Warsaw", ".pl"))


class Reading(unittest.TestCase):
    def test_names(self):
        for a, b in (("The United States of America.", "USA"), ("Aluminum\nQ: next", "aluminium"), ("the Congo", "Republic of the Congo")): self.assertEqual(t.norm(a), t.norm(b))

    def test_calling_codes(self):
        self.assertEqual({t.written("code", x) for x in ("48", "+48", " +48.", "+ 48")}, {"+48"})

    def test_last_part_counts(self):
        d = dict(kind="number", item="berkelium", right="Bk")
        self.assertTrue(t.way_right(d, "The element with the atomic number 97 is berkelium, and the symbol of berkelium is Bk"))
        self.assertFalse(t.way_right(d, "berkelium")); self.assertEqual(t.said_kind(d, "berkelium"), "middle"); self.assertEqual(t.said_kind(d, "Au"), "goal"); self.assertEqual(t.said_kind(d, "97"), "other")


class Lessons(unittest.TestCase):
    def setUp(self): self.sure = t.sure_cards(read("cards"))

    def test_no_key_is_needed(self):
        "the lessons don't change if every right answer is taken out of the file"
        X = read("cards"); [d.update(right="?") for d in X]; self.assertEqual(t.sure_cards(X), self.sure)

    def test_only_the_chosen_half_is_turned(self):
        T = t.table(True)
        for arm in ("turned", "walk", "key"):
            base, other = t.lessons(self.sure, arm); U = {t.norm(i) for k in T for i in T[k] if t.half(i) == "U"}
            for q, a in other: self.assertNotIn(t.norm(a), U)

    def test_the_exam_has_other_words(self):
        E = {d["q"] for d in t.exam()}
        for arm in ("front", "turned", "key", "walk"):
            for part in t.lessons(self.sure, arm): self.assertFalse(E & {q for q, _ in part})

    def test_a_turned_card(self):
        self.assertEqual(t.half("Poland"), "P"); self.assertIn(("Which country has the international calling code +48?", "Poland"), t.lessons(self.sure, "turned")[1])

    def test_walks_only_for_elements(self):
        w = t.lessons(self.sure, "walk")[1][len(t.lessons(self.sure, "turned")[1]):]; self.assertTrue(w); self.assertTrue(all("symbol" in q or "atomic number" in q or "written" in q for q, _ in w))


class Results(unittest.TestCase):
    "the numbers of the paper, from the stored answers"
    def test_main(self):
        two = dict(exam=("back1", "back2"), kind=("number", "code"))
        for f, p, u in (("before", 11.3, 9.4), ("front_s0", 13.7, 9.7), ("turned_s0", 69.9, 8.5)):
            X = read(f); self.assertAlmostEqual(t.share(X, half="P", **two), p, delta=.06); self.assertAlmostEqual(t.share(X, half="U", **two), u, delta=.06)

    def test_forecast(self):
        F = t.forecast(t.sure_cards(read("cards")), read("before")); self.assertAlmostEqual(F["back1", "number"], 81.7, delta=.5); self.assertAlmostEqual(F["back1", "code"], 60.9, delta=.5)

    def test_it_stops_in_the_middle(self):
        X = [(d, x) for d, x in zip(t.exam(), read("turned_s0")) if d["exam"] == "two steps" and d["kind"] == "number"]
        for h, n, right in (("P", 54, 48), ("U", 60, 8)):
            Z = [(d, x) for d, x in X if d["half"] == h]; self.assertEqual(sum(t.said_kind(d, x) == "middle" for d, x in Z), n); self.assertEqual(sum(t.norm(x) == t.norm(d["item"]) for d, x in Z), right)


if __name__ == "__main__": unittest.main()
