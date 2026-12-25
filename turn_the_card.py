#!/usr/bin/env python3
"""Turning the card over: a small language model practices its own facts from the other side.

  python turn_the_card.py ask      MODEL NAME              every card, both sides, nine answers each   -> runs/NAME_cards.json
  python turn_the_card.py exam     MODEL NAME              the exam before any practice                -> runs/NAME_before.json
  python turn_the_card.py practice MODEL NAME ARM [SEED]   900 steps of practice, then the exam        -> runs/NAME_ARM_sSEED.json
  python turn_the_card.py look     NAME [SEED]             what came out (plain Python, needs no model)

MODEL is a folder or a name on the Hugging Face hub, for example Qwen/Qwen3-0.6B-Base.  NAME is any short name for your files.
ARM   front    the chosen half of the cards is practiced from the front once more
      turned   the chosen half is turned over
      key      turned over, but copied from the public table instead of the model's own answers
      walk     like turned, and for some of the turned elements also questions with two steps, said aloud

Asking and practicing need a Mac with an Apple chip:  pip install mlx-lm numpy
"""
import collections, csv, hashlib, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = ("number", "symbol", "capital", "code", "domain")
NEED = 7  # a card is "sure" if at least 7 of 9 answers agree

# Three solved questions stand in front of every question.  They have nothing to do with the cards.
SHOW = ("Q: What is the largest planet in the solar system?\nA: Jupiter\n\n"
        "Q: Which animal is known as the king of the jungle?\nA: lion\n\n"
        "Q: How many days are there in a week?\nA: 7\n\n")

# Lessons and first questions.  {} is the item on the front and its value on the back.
FRONT = {
    "number": ["What is the atomic number of {}?", "Give the atomic number of {}.", "{} has which atomic number?"],
    "symbol": ["What is the chemical symbol of {}?", "Give the chemical symbol of {}.", "{} has which chemical symbol?"],
    "capital": ["What is the capital of {}?", "Name the capital of {}.", "{} has which capital?"],
    "code": ["What is the international calling code of {}?", "Give the calling code of {}.", "{} has which calling code?"],
    "domain": ["What is the internet country domain of {}?", "Give the internet domain of {}.", "{} has which internet domain?"]}
BACK = {
    "number": ["Which chemical element has the atomic number {}?", "Name the element with the atomic number {}.", "The atomic number {} belongs to which element?"],
    "symbol": ["Which chemical element has the symbol {}?", "Name the element with the symbol {}.", "The symbol {} belongs to which element?"],
    "capital": ["Which country has the capital {}?", "Name the country with the capital {}.", "The capital {} belongs to which country?"],
    "code": ["Which country has the international calling code {}?", "Name the country with the calling code {}.", "The calling code {} belongs to which country?"],
    "domain": ["Which country has the internet domain {}?", "Name the country with the internet domain {}.", "The internet domain {} belongs to which country?"]}

# The exam: wordings that no lesson has.  One question about the front, two about the back.
EXAM = {
    "number": ("What number is {} in the periodic table?", "What element is number {} in the periodic table?", "An atom has {} protons. Which element is it?"),
    "symbol": ("How is {} written in the periodic table?", "What element is written as {} in the periodic table?", "In a chemical formula, what does {} stand for?"),
    "capital": ("What city is the seat of government of {}?", "What country is governed from {}?", "You land in {}, the capital. Which country are you in?"),
    "code": ("Which code do you dial to call someone in {}?", "What country do you reach when you dial {}?", "A phone number starts with {}. Which country is it from?"),
    "domain": ("How do web addresses from {} end?", "What country uses {} at the end of its web addresses?", "A web address ends in {}. Which country is it from?")}

# Questions with two steps: value -> item -> another value.  Only the arm "walk" ever practices some.
TWO_STEPS = {
    "symbol": ("number", "What is the atomic number of the element with the symbol {}?"),
    "number": ("symbol", "What is the chemical symbol of the element with the atomic number {}?"),
    "code": ("capital", "What is the capital of the country with the international calling code {}?"),
    "domain": ("capital", "What is the capital of the country with the internet domain {}?")}
WALK = {
    "number": [("Which chemical symbol belongs to the atomic number {}?", "The atomic number {} belongs to {}, and the symbol of {} is {}"),
               ("Give the chemical symbol for atomic number {}.", "Atomic number {} is {}, and the symbol of {} is {}"),
               ("An element has the atomic number {}. How is it written?", "The element with atomic number {} is {}, and the symbol of {} is {}")],
    "symbol": [("Which atomic number belongs to the symbol {}?", "The symbol {} belongs to {}, and the atomic number of {} is {}"),
               ("Give the atomic number for the symbol {}.", "The symbol {} is {}, and the atomic number of {} is {}"),
               ("An element is written {}. What is its atomic number?", "The element written {} is {}, and the atomic number of {} is {}")]}

# Four ways to ask a question with two steps, without any practice of it.  "usual" is the way of the exam.
SOLVED = (("What is the home of the animal with the longest neck?", "The animal with the longest neck is the giraffe, and the home of the giraffe is Africa", "Africa"),
          ("What is the number of legs of the insect with the black and yellow stripes?", "The insect with the black and yellow stripes is the bee, and the number of legs of the bee is 6", "6"),
          ("What is the language of the city with the Eiffel Tower?", "The city with the Eiffel Tower is Paris, and the language of Paris is French", "French"))
WAYS = {"usual": SHOW, "silent": "".join(f"Q: {q}\nA: {short}\n\n" for q, _, short in SOLVED), "aloud": "".join(f"Q: {q}\nA: {long}\n\n" for q, long, _ in SOLVED)}
WAYS["begun"] = WAYS["aloud"]  # and the first words of the answer are given: "The element with the atomic number 97 is"

SAME = {"aluminum": "aluminium", "cesium": "caesium", "sulphur": "sulfur", "united states of america": "united states", "usa": "united states",
        "us": "united states", "uk": "united kingdom", "great britain": "united kingdom", "democratic republic of the congo": "dr congo",
        "democratic republic of congo": "dr congo", "czech republic": "czechia", "burma": "myanmar", "swaziland": "eswatini",
        "macedonia": "north macedonia", "cote divoire": "ivory coast", "east timor": "timorleste", "cabo verde": "cape verde",
        "congo": "republic of the congo", "washington dc": "washington"}


def norm(text):
    "small letters, no signs, one spelling per name"
    t = (text or "").split("\n")[0].strip().lower().rstrip(".")
    t = re.sub(r"[^a-z0-9 ]", "", re.sub(r"^(?:the|element|it is|it's) ", "", t)).strip()
    return SAME.get(t, t)


def half(item):
    "P is turned, U never is.  A checksum of the name decides, so nobody chose."
    return "PU"[hashlib.sha256(("turn|" + norm(item)).encode()).digest()[0] % 2]


def walked(item):
    "half of P's elements practice walks in the arm 'walk'"
    return half(item) == "P" and hashlib.sha256(("walk|" + norm(item)).encode()).digest()[0] % 2 == 0


def rows(name):
    with open(f"{HERE}/tables/{name}.csv", encoding="utf-8") as f: return list(csv.DictReader(f))


def table(exam=False):
    "{kind: {item: value}} from the two public tables; values that occur twice are left out.  exam=True: also without capitals that carry their country's name"
    T = {k: {} for k in KINDS}
    for r in rows("elements"):
        T["number"][r["name"]], T["symbol"][r["name"]] = r["number"], r["symbol"]
    for r in rows("countries"):
        for k in ("capital", "code", "domain"):
            if r[k]: T[k][r["country"]] = r[k]
    for k in KINDS:
        n = collections.Counter(T[k].values())
        T[k] = {i: v for i, v in T[k].items() if n[v] == 1}
    if exam: T["capital"] = {i: v for i, v in T["capital"].items() if norm(i) not in norm(v) and norm(v) not in norm(i)}
    return T


def cards():
    "the questions of 'ask': every card from the front and from the back"
    return [dict(side=side, kind=k, item=i, q=(FRONT if side == "front" else BACK)[k][0].format(i if side == "front" else v), right=v if side == "front" else i)
            for side in ("front", "back") for k, t in table().items() for i, v in t.items()]


def exam():
    out, T = [], table(True)
    for k in KINDS:
        for i, v in T[k].items():
            out.append(dict(exam="front", kind=k, item=i, half=half(i), q=EXAM[k][0].format(i), right=v))
            out += [dict(exam=f"back{j}", kind=k, item=i, half=half(i), q=EXAM[k][j].format(v), right=i) for j in (1, 2)]
            if k in TWO_STEPS and i in T[TWO_STEPS[k][0]]:
                out.append(dict(exam="two steps", kind=k, item=i, half=half(i), q=TWO_STEPS[k][1].format(v), right=T[TWO_STEPS[k][0]][i]))
    return out


def written(kind, text):
    "a value in one form: 48 and +48 are the same calling code"
    t = (text or "").split("\n")[0].strip().rstrip(".")
    if kind == "number": return re.sub(r"\D", "", t)
    if kind == "code": return "+" + re.sub(r"\D", "", t)
    if kind == "domain": return "." + t.strip(". ").lower()
    return t


def sure_cards(answers):
    """{kind: {item: value}}: what the model itself is sure of.  At least NEED of its nine answers agree, and no other card of the kind has the same answer.
    No key takes part: if two items get the same value, both cards are dropped."""
    S = {k: {} for k in KINDS}
    for d in answers:
        if d["side"] != "front": continue
        c = collections.Counter(norm(t) for t in d["said"] if norm(t))
        if c and c.most_common(1)[0][1] >= NEED: S[d["kind"]][d["item"]] = c.most_common(1)[0][0], d["said"]
    T = table(True)
    for k in KINDS:
        n = collections.Counter(v for v, _ in S[k].values())
        S[k] = {i: written(k, collections.Counter(x for x in said if norm(x) == v).most_common(1)[0][0]) for i, (v, said) in S[k].items() if n[v] == 1 and i in T[k]}
    return S


def lessons(sure, arm):
    "two lists of (question, answer).  Every batch takes half of its lessons from each."
    base = [(q.format(i), v) for k in KINDS for i, v in sure[k].items() for q in FRONT[k]]
    if arm == "front": return base, [(q.format(i), v) for k in KINDS for i, v in sure[k].items() if half(i) == "P" for q in FRONT[k]]
    source = table(True) if arm == "key" else sure
    other = [(q.format(written(k, v)), i) for k in KINDS for i, v in source[k].items() if half(i) == "P" for q in BACK[k]]
    if arm == "walk":
        for k in WALK:
            z = TWO_STEPS[k][0]
            other += [(q.format(v), a.format(v, i, i, sure[z][i])) for i, v in sure[k].items() if walked(i) and i in sure[z] for q, a in WALK[k]]
    return base, other


# ---------------------------------------------------------------- the parts that need a model

def load(model):
    import mlx.core as mx; from mlx_lm import load as load_
    mx.set_cache_limit(int(1.5e9)); m, tok = load_(model); m.freeze()
    return m, tok


def answer(m, tok, questions, tries=0, temperature=0.8, words=12, rows=96, show=SHOW, begin=None):
    """For every question: the first choice and, if wanted, some tries by chance.  An answer ends at the first line break.
    Questions with equally many word pieces go through the model together, so nothing has to be padded."""
    import mlx.core as mx, numpy as np; from mlx_lm.models.cache import make_prompt_cache
    X = [tok.encode(show + f"Q: {q}\nA:" + (begin(q) if begin else "")) for q in questions]; out = [[None] * (tries + 1) for _ in X]; groups = collections.defaultdict(list)
    for j, x in enumerate(X): groups[len(x)] += [(j, u) for u in range(tries + 1)]
    for g in groups.values():
        for a in range(0, len(g), rows):
            part = g[a:a + rows]; cache = make_prompt_cache(m); z = m(mx.array([X[j] for j, _ in part]), cache=cache)[:, -1].astype(mx.float32); first = mx.array([u == 0 for _, u in part]); S = []; ended = [False] * len(part)
            for _ in range(words):
                t = mx.argmax(z, -1)
                if tries: t = mx.where(first, t, mx.random.categorical(z / temperature))
                S.append(np.array(t)); ended = [e or "\n" in tok.decode([int(i)]) or int(i) in tok.eos_token_ids for e, i in zip(ended, S[-1])]
                if all(ended): break
                z = m(t[:, None], cache=cache)[:, -1].astype(mx.float32)
            for (j, u), s in zip(part, np.array(S).T):
                text = tok.decode([int(i) for i in s])
                for e in tok.all_special_tokens: text = text.split(e)[0]
                out[j][u] = " ".join(text.split("\n")[0].split())
    return out


def ways(m, tok):
    "the questions with two steps, asked in four ways: {way: [answer, ...]}"
    begin = lambda q: re.sub(r"^What is the .+? of the (.+)\?$", r" The \1 is", q); Q = [d["q"] for d in exam() if d["exam"] == "two steps"]
    return {w: [x[0] for x in answer(m, tok, Q, words=40, show=s, begin=begin if w == "begun" else None)] for w, s in WAYS.items()}


def practice(m, tok, L, seed, steps=900, size=16, rate=1e-4, say=print):
    "small additional matrices of rank 16 in every layer; half of every batch from each list of lessons"
    import mlx.core as mx, mlx.nn as nn, mlx.optimizers as optim, numpy as np; from mlx_lm.tuner.utils import linear_to_lora_layers
    mx.random.seed(seed); linear_to_lora_layers(m, len(m.layers), dict(rank=16, scale=2.0, dropout=0.0)); mx.eval(m.parameters())
    X = [[(tok.encode(SHOW + f"Q: {q}\nA:"), tok.encode(f" {a}\n\n", add_special_tokens=False)) for q, a in part] for part in L]
    dice = np.random.default_rng(seed); pile = [[], []]; opt = optim.Adam(learning_rate=rate, bias_correction=True); t0 = time.time(); losses = []

    def loss(model, x, y, w): return (nn.losses.cross_entropy(model(x).astype(mx.float32), y) * w).sum() / w.sum()
    step = nn.value_and_grad(m, loss)
    for s in range(1, steps + 1):
        batch = []
        for h in (0, 1):
            while len(pile[h]) < size // 2: pile[h] += [X[h][i] for i in dice.permutation(len(X[h]))]
            batch += pile[h][:size // 2]; pile[h] = pile[h][size // 2:]
        n = (max(len(p) + len(a) for p, a in batch) + 7) // 8 * 8
        x, y, w = np.zeros((size, n), np.int32), np.zeros((size, n), np.int32), np.zeros((size, n), np.float32)
        for i, (p, a) in enumerate(batch): z = p + a; x[i, :len(z) - 1] = z[:-1]; y[i, :len(z) - 1] = z[1:]; w[i, len(p) - 1:len(z) - 1] = 1
        l, d = step(m, mx.array(x), mx.array(y), mx.array(w)); d, _ = optim.clip_grad_norm(d, 1.0); opt.update(m, d); mx.eval(l, m.trainable_parameters(), opt.state); losses.append(float(l))
        if s % 100 == 0: say(f"step {s}: loss {np.mean(losses[-100:]):.2f}, {time.time() - t0:.0f} s")


# ---------------------------------------------------------------- reading the answers

def share(answers, **want):
    "% right among the exam questions that match, e.g. share(A, exam='back1', kind='number', half='P')"
    X = [norm(t) == norm(d["right"]) for d, t in zip(exam(), answers) if t is not None and all(d[k] in (v if isinstance(v, tuple) else (v,)) for k, v in want.items())]
    return 100 * sum(X) / len(X) if X else float("nan")


def percent(yes):
    yes = list(yes); return 100 * sum(yes) / len(yes) if yes else float("nan")


def last_part(text):
    "an answer that says the step in the middle aloud counts by its last part"
    t = (text or "").strip().rstrip("."); return re.split(r", and |\band the\b", t)[-1] if "and" in t else t


def way_right(d, text):
    y = str(d["right"]); z = last_part(text)
    return bool(re.search(rf"(?<![A-Za-z0-9]){re.escape(y)}(?![A-Za-z0-9])", z)) or (d["kind"] in ("code", "domain") and norm(y) in norm(z))


def said_kind(d, text):
    "what kind of thing the answer to a question with two steps names: 'goal' (what was asked for), 'middle' (an element or a country) or 'other', right or wrong"
    T = table(); t = (text or "").strip().rstrip("."); n = norm(t); element = d["kind"] in ("number", "symbol")
    if n in {norm(i) for k in (("number",) if element else ("capital", "code", "domain")) for i in T[k]}: return "middle"
    goal = t.isdigit() if d["kind"] == "symbol" else t.lower() in {v.lower() for v in T["symbol"].values()} if element else n in {norm(v) for v in T["capital"].values()}
    return "goal" if goal else "other"


def forecast(sure, before, arrive=0.9):
    "share of right backs in the turned half, foretold from the untrained model: sure and true cards arrive with chance .9, the others stay as they were"
    T, F = table(True), {}
    for k in KINDS:
        I = [i for i in T[k] if half(i) == "P"]; S = [i for i in I if i in sure[k]]; s = len(S) / len(I); t = sum(norm(sure[k][i]) == norm(T[k][i]) for i in S) / max(1, len(S))
        for j in ("back1", "back2"): F[j, k] = 100 * s * t * arrive + (1 - s) * share(before, exam=j, kind=k, half="P")
    return F


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("ask", "exam", "practice", "look"): sys.exit(__doc__)
    R = f"{HERE}/runs"; os.makedirs(R, exist_ok=True); t0 = time.time()

    def read(f):
        with open(f"{R}/{f}.json", encoding="utf-8") as z: return json.load(z)

    def write(f, x):
        with open(f"{R}/{f}.json", "w", encoding="utf-8") as z: json.dump(x, z, ensure_ascii=False)
    if a[0] == "ask":
        m, tok = load(a[1]); D = cards()
        for d, x in zip(D, answer(m, tok, [d["q"] for d in D], tries=8)): d["said"] = x
        write(f"{a[2]}_cards", D); S = sure_cards(D); print(f"{len(D)} questions, {time.time() - t0:.0f} s; sure cards: " + ", ".join(f"{k} {len(S[k])}" for k in KINDS))
    elif a[0] == "exam":
        m, tok = load(a[1]); D = exam(); write(f"{a[2]}_before", [x[0] for x in answer(m, tok, [d["q"] for d in D])]); write(f"{a[2]}_before_ways", ways(m, tok)); print(f"{len(D)} exam questions, {time.time() - t0:.0f} s")
    elif a[0] == "practice":
        name, arm, seed = a[2], a[3], int(a[4]) if len(a) > 4 else 0; m, tok = load(a[1]); L = lessons(sure_cards(read(f"{name}_cards")), arm); print(f"{len(L[0])} lessons from the front, {len(L[1])} others", flush=True)
        practice(m, tok, L, seed, say=lambda s: print(s, flush=True)); write(f"{name}_{arm}_s{seed}", [x[0] for x in answer(m, tok, [d["q"] for d in exam()])]); write(f"{name}_{arm}_s{seed}_ways", ways(m, tok)); print(f"{time.time() - t0:.0f} s")
        import mlx.core as mx; from mlx.utils import tree_flatten
        os.makedirs(f"{R}/{name}_{arm}_s{seed}_weights", exist_ok=True); mx.save_safetensors(f"{R}/{name}_{arm}_s{seed}_weights/adapters.safetensors", dict(tree_flatten(m.trainable_parameters())))
        write(f"{name}_{arm}_s{seed}_weights/adapter_config", dict(fine_tune_type="lora", num_layers=len(m.layers), lora_parameters=dict(rank=16, scale=2.0, dropout=0.0)))
    else:
        name, seed = a[1], a[2] if len(a) > 2 else "0"; X = {"before": read(f"{name}_before")}; S = sure_cards(read(f"{name}_cards")); F = forecast(S, X["before"]); two = ("back1", "back2")
        for arm in ("front", "turned", "key", "walk"):
            if os.path.exists(f"{R}/{name}_{arm}_s{seed}.json"): X[arm] = read(f"{name}_{arm}_s{seed}")
        print("right answers in %                 | " + " | ".join(f"{x:>7}" for x in X) + " | forecast for 'turned'")
        for k in KINDS: print(f"{k:8} from the back, turned half | " + " | ".join(f"{share(x, exam=two, kind=k, half='P'):7.1f}" for x in X.values()) + f" | {(F['back1', k] + F['back2', k]) / 2:7.1f}")
        for k in KINDS: print(f"{k:8} from the back, other half  | " + " | ".join(f"{share(x, exam=two, kind=k, half='U'):7.1f}" for x in X.values()) + " |  as before")
        for k in TWO_STEPS: print(f"{k:8} two steps, turned half     | " + " | ".join(f"{share(x, exam='two steps', kind=k, half='P'):7.1f}" for x in X.values()) + " |")
        E = exam()
        for k in TWO_STEPS:
            for h, w in (("P", "turned half"), ("U", "other half")): print(f"{k:8} stops in the middle, {w:11}| " + " | ".join(f"{percent(said_kind(d, t) == 'middle' for d, t in zip(E, x) if d['exam'] == 'two steps' and d['kind'] == k and d['half'] == h):7.1f}" for x in X.values()) + " |")
        two = [d for d in E if d["exam"] == "two steps"]
        for arm in X:
            f = f"{name}_{arm if arm == 'before' else arm + '_s' + seed}_ways"
            if os.path.exists(f"{R}/{f}.json"): Z = read(f); print(f"two steps in four ways, {arm:7} turned half: " + " | ".join(f"{w} " + " ".join(f"{k} {percent(way_right(d, t) for d, t in zip(two, Z[w]) if d['kind'] == k and d['half'] == 'P'):.0f}" for k in TWO_STEPS) for w in WAYS))


if __name__ == "__main__": main()
