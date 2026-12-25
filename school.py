#!/usr/bin/env python3
"""Does practicing flashcards change how well a model does math?  The lessons contain no calculation.

  python school.py ask  MODEL NAME ARM [WEIGHTS]     school problems, one first answer each    -> runs/NAME_school.json
  python school.py look [FILE]                       what came out (plain Python, needs no model)

ARM      any short name for this version of the model, for example untrained, turned or walk
WEIGHTS  the folder that "turn_the_card.py practice" left behind, for example runs/qwen_walk_s0_weights.  Leave it out for the untrained model.
FILE     answers/school.json if you leave it out: our own answers to 2,165 problems

The problems come from GSM8K (Cobbe et al. 2021, MIT license): 665 of its test set and 1,500 of its practice set.
Asking needs a Mac with an Apple chip:  pip install mlx-lm numpy
"""
import json, math, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))

# Two solved problems stand in front of every question.
SHOW = ("Q: How many days are there in 2 years of 365 days?\nA: 2 years have 365 * 2 = 730 days.\n\n"
        "Q: How many players are there in 4 soccer teams of 11 players and 3 referees?\n"
        "A: The teams have 4 * 11 = 44 players. With the referees there are 44 + 3 = 47 people.\n\n")
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def problems():
    with open(f"{HERE}/tables/school.json", encoding="utf-8") as f: return json.load(f)


def tidy(text):
    "the first line, 1,000 written as 1000"
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", (text or "").split("\n")[0].split("<|")[0])


def result(text):
    "the first number after the last equals sign; without an equals sign the last number of the line"
    t = tidy(text); x = NUMBER.findall(t.rsplit("=", 1)[1]) if "=" in t else NUMBER.findall(t)[-1:]
    return float(x[0]) if x else None


def right(problem, text):
    a, y = result(text), problem["right"]
    return a is not None and abs(a - y) < 1e-6 * max(1, abs(y))


def too_short(problem, text):
    "fewer calculations than the official solution"
    return bool(text) and tidy(text).count("=") < problem["steps"]


def luck(up, down):
    "chance that a fair coin splits up + down questions at least as unevenly (sign test, two sides)"
    n, k = up + down, min(up, down)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0


def compare(a, b):
    "two lists of right and wrong: difference in points, its standard error, questions won and lost, sign test"
    d = [int(x) - int(y) for x, y in zip(a, b)]; n = len(d); m = sum(d) / n; up, down = d.count(1), d.count(-1)
    return 100 * m, 100 * math.sqrt(sum((x - m) ** 2 for x in d) / (n - 1) / n), up, down, luck(up, down)


def ask(model, name, arm, weights=None, rows=96, words=200):
    import mlx.core as mx; from mlx_lm import load; from mlx_lm.generate import BatchGenerator
    mx.set_cache_limit(int(1.5e9)); m, tok = load(model, adapter_path=weights); P = problems(); X = [tok.encode(SHOW + f"Q: {p['q']}\nA:") for p in P]; t0 = time.time(); out = {}
    stop = set(tok.eos_token_ids); line = lambda T: tok.decode(T).lstrip()
    for a in range(0, len(P), 4 * rows):
        # first choices, many problems side by side; a problem leaves the group as soon as its answer has reached the end of the line
        g = BatchGenerator(m, stop_tokens=[[t] for t in stop], completion_batch_size=rows, prefill_batch_size=16); part = range(a, min(a + 4 * rows, len(P))); who = dict(zip(g.insert([X[i] for i in part], [words] * len(part)), part)); T = {u: [] for u in who}
        while R := g.next_generated():
            gone = []
            for r in R:
                if who[r.uid] in out: continue
                if r.finish_reason != "stop": T[r.uid].append(r.token)
                if r.finish_reason == "stop" or "\n" in line(T[r.uid]):
                    out[who[r.uid]] = line(T[r.uid]).split("\n")[0].strip()
                    if r.finish_reason is None: gone.append(r.uid)
                elif r.finish_reason: out[who[r.uid]] = ""       # an answer without an end counts as wrong
            if gone: g.remove(gone)
        g.close(); print(f"{len(out)} of {len(P)}, {time.time() - t0:.0f} s", flush=True)
    L = [out[i] for i in range(len(P))]; os.makedirs(f"{HERE}/runs", exist_ok=True); f = f"{HERE}/runs/{name}_school.json"; D = {}
    if os.path.exists(f):
        with open(f, encoding="utf-8") as z: D = json.load(z)
    D[arm] = L
    with open(f, "w", encoding="utf-8") as z: json.dump(D, z, ensure_ascii=False)
    print(f"{arm}: {100 * sum(right(p, t) for p, t in zip(P, L)) / len(P):.1f}% of {len(P)} right")


def look(file=None):
    with open(file or f"{HERE}/answers/school.json", encoding="utf-8") as z: D = json.load(z)
    P = problems(); R = {a: [right(p, t) for p, t in zip(P, L)] for a, L in D.items()}; first = next(iter(D)); show = lambda x: f"{100 * sum(x) / len(x):5.1f}"
    sets = {"test set, seen first": [i for i, p in enumerate(P) if p["set"] == "test"], "practice set, foretold": [i for i, p in enumerate(P) if p["set"] == "practice"], "all": list(range(len(P)))}
    print("right answers in %".ljust(24) + " | ".join(f"{s} ({len(I)})" for s, I in sets.items()) + " | words | too short")
    for a, L in D.items():
        said = [t for t in L if t]
        print(a.ljust(24) + " | ".join(show([R[a][i] for i in I]).rjust(len(f"{s} ({len(I)})")) for s, I in sets.items()) + f" | {sum(len(t.split()) for t in said) / len(said):5.1f} | {100 * sum(too_short(p, t) for p, t in zip(P, L)) / len(P):5.1f}%")
    print()
    for a in list(D)[1:]:
        for s, I in sets.items(): d, e, up, down, p = compare([R[a][i] for i in I], [R[first][i] for i in I]); print(f"{a} against {first}, {s}: {d:+.1f} +- {e:.1f} points ({up} questions won, {down} lost; by luck alone {p:.1g})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["look"]: look(*a[1:2])
    elif a[:1] == ["ask"] and len(a) in (4, 5): ask(*a[1:])
    else: sys.exit(__doc__)
