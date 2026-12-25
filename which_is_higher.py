#!/usr/bin/env python3
"""Facts and ways: a turned card helps with that card only.  Does a practiced WAY help with things nobody practiced?

  python which_is_higher.py exam     MODEL NAME               the exam before any practice      -> runs/NAME_higher_before.json
  python which_is_higher.py practice MODEL NAME FORM [SEED]   300 steps of practice, then the exam -> runs/NAME_higher_FORM_sSEED.json
  python which_is_higher.py look     NAME [SEED]              what came out (plain Python, needs no model)

The question is "Which chemical element has the higher atomic number, iron or gold?".  The answers in the lessons come from the model's own sure numbers.
FORM  bare      gold
      numbers   iron is number 26, gold is number 79. So it is gold.
      aloud     iron is number 26, gold is number 79. 79 is more than 26. So it is gold.
Half of every batch are single cards from the front.  Needs runs/NAME_cards.json (turn_the_card.py ask).
"""
import hashlib, json, os, random, sys, time

import turn_the_card as t

ASK = {"number": ("Which chemical element has the higher atomic number, {} or {}?", "Of {} and {}, which element comes later in the periodic table?"),
       "code": ("Which country has the higher calling code, {} or {}?",)}
FORMS = ("bare", "numbers", "aloud")


def kept(a, b):
    "one pair in five is never a lesson"
    return hashlib.sha256("|".join(sorted((a, b))).encode()).digest()[0] % 5 == 0


def line(form, a, x, b, y):
    high, low = ((a, x), (b, y)) if x > y else ((b, y), (a, x)); s = f"{a} is number {x}, {b} is number {y}."
    return {"bare": high[0], "numbers": f"{s} So it is {high[0]}.", "aloud": f"{s} {high[1]} is more than {low[1]}. So it is {high[0]}."}[form]


def pairs(items, n, seed):
    r = random.Random(seed); S, items = set(), sorted(items)
    for _ in range(20 * n):
        if len(S) < n and len(items) > 1: S.add(tuple(r.sample(items, 2)))
    return sorted(S)


def lessons(sure, form):
    "two lists of (question, answer): single cards from the front, and pairs of elements of the practiced half"
    N = {i: int(v) for i, v in sure["number"].items() if v.isdigit()}
    return ([(q.format(i), str(v)) for i, v in N.items() for q in t.FRONT["number"]],
            [(ASK["number"][0].format(a, b), line(form, a, N[a], b, N[b])) for a, b in pairs([i for i in N if t.half(i) == "P"], 700, 5) if N[a] != N[b] and not kept(a, b)])


def exam():
    T = t.table(True); D = []; number = {i: int(v) for i, v in T["number"].items()}; code = {i: int(v[1:]) for i, v in T["code"].items() if 1 < len(v) <= 4}
    for name, items, value, k in (("practiced elements, new pairs", [i for i in number if t.half(i) == "P"], number, "number"), ("elements nobody compared", [i for i in number if t.half(i) == "U"], number, "number"), ("calling codes", list(code), code, "code")):
        X = [p for p in pairs(items, 900, 9) if (not name.startswith("practiced") or kept(*p)) and value[p[0]] != value[p[1]]][:160]
        for j, q in enumerate(ASK[k]): D += [dict(exam=name + (", other words" if j else ""), a=a, b=b, q=q.format(a, b), right=a if value[a] > value[b] else b) for a, b in X]
    return D + [dict(exam="single cards", a=i, b="", q=t.EXAM["number"][0].format(i), right=str(n)) for i, n in number.items()]


def right(d, text):
    low_ = lambda s: s.lower().replace("aluminum", "aluminium").replace("cesium", "caesium").replace("sulphur", "sulfur"); s = low_(text or "")
    if "so it is" in s: s = s.split("so it is")[-1]
    if not d["b"]: return t.norm(s) == t.norm(d["right"])
    other = d["b"] if d["right"] == d["a"] else d["a"]; i, j = s.find(low_(d["right"])), s.find(low_(other))
    return i >= 0 and (j < 0 or i < j)


def results(answers, sure):
    D = exam(); S = {e: t.percent(right(d, x) for d, x in zip(D, answers) if d["exam"] == e) for e in dict.fromkeys(d["exam"] for d in D)}
    S["calling codes, both sure"] = t.percent(right(d, x) for d, x in zip(D, answers) if d["exam"] == "calling codes" and d["a"] in sure["code"] and d["b"] in sure["code"]); return S


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("exam", "practice", "look") or (a[0] == "practice" and (len(a) < 4 or a[3] not in FORMS)): sys.exit(__doc__)
    R = f"{t.HERE}/runs"; os.makedirs(R, exist_ok=True); t0 = time.time()

    def read(f):
        with open(f"{R}/{f}.json", encoding="utf-8") as z: return json.load(z)

    def write(f, x):
        with open(f"{R}/{f}.json", "w", encoding="utf-8") as z: json.dump(x, z, ensure_ascii=False)
    ask = lambda m, tok: [x[0] for x in t.answer(m, tok, [d["q"] for d in exam()], words=48)]
    if a[0] == "exam":
        m, tok = t.load(a[1]); write(f"{a[2]}_higher_before", ask(m, tok)); print(f"{len(exam())} questions, {time.time() - t0:.0f} s")
    elif a[0] == "practice":
        name, form, seed = a[2], a[3], a[4] if len(a) > 4 else "0"; L = lessons(t.sure_cards(read(f"{name}_cards")), form); print(f"{len(L[0])} single cards, {len(L[1])} pairs", flush=True)
        m, tok = t.load(a[1]); t.practice(m, tok, L, int(seed), steps=300, say=lambda s: print(s, flush=True)); write(f"{name}_higher_{form}_s{seed}", ask(m, tok)); print(f"{time.time() - t0:.0f} s")
    else:
        name, seed = a[1], a[2] if len(a) > 2 else "0"; sure = t.sure_cards(read(f"{name}_cards")); X = {}
        for form in ("before",) + FORMS:
            f = f"{name}_higher_before" if form == "before" else f"{name}_higher_{form}_s{seed}"
            if os.path.exists(f"{R}/{f}.json"): X[form] = results(read(f), sure)
        if not X: sys.exit("no answers yet: run 'exam' and 'practice' first")
        print(f"{'right answers in %':44}| " + " | ".join(f"{x:>7}" for x in X) + " |")
        for e in next(iter(X.values())): print(f"{e:44}| " + " | ".join(f"{v[e]:7.1f}" for v in X.values()) + " |")


if __name__ == "__main__": main()
